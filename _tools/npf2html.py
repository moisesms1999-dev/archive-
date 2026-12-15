import json,html,re,os,io,urllib.request
from PIL import Image
NPFC={'#ff4930':'joey','#ff8a00':'monica','#00cf35':'ross','#ff62ce':'niles'}  # azul (#00b8ff), morado (#7c5cff) y amarillo van con style: sus nombres de clase no coinciden con los de Tumblr
e=lambda s:html.escape(s,quote=False)
def fmt_text(t,F):
    if not F: return e(t).replace('\n','<br/>')
    cuts={0,len(t)}
    for f in F: cuts.add(max(0,min(len(t),f['start']))); cuts.add(max(0,min(len(t),f['end'])))
    cuts=sorted(cuts); out=''
    order={'link':0,'mention':0,'bold':1,'italic':2,'strikethrough':3,'small':4,'color':5}
    for a,b in zip(cuts,cuts[1:]):
        seg=e(t[a:b]).replace('\n','<br/>')
        act=sorted([f for f in F if f['start']<=a and f['end']>=b and f['type'] in order],key=lambda f:-order[f['type']])
        for f in act:
            ty=f['type']
            if ty=='link': seg='<a href="'+html.escape(f['url'])+'">'+seg+'</a>'
            elif ty=='mention': seg='<a href="https://www.tumblr.com/'+html.escape(f['blog'].get('name',''))+'">'+seg+'</a>'
            elif ty=='bold': seg='<b>'+seg+'</b>'
            elif ty=='italic': seg='<i>'+seg+'</i>'
            elif ty=='strikethrough': seg='<s>'+seg+'</s>'
            elif ty=='small': seg='<small>'+seg+'</small>'
            elif ty=='color':
                hx=f['hex'].lower(); seg=('<span class="npf_color_'+NPFC[hx]+'">' if hx in NPFC else '<span style="color:'+hx+'">')+seg+'</span>'
        out+=seg
    return out
def get_img(url,dest):
    import glob
    ex=glob.glob(dest+'.*')
    if ex: return os.path.basename(ex[0])
    data=urllib.request.urlopen(url,timeout=60).read()
    fmt=Image.open(io.BytesIO(data)).format
    ext={'JPEG':'jpg','PNG':'png','GIF':'gif','WEBP':'webp'}[fmt]
    p=dest+'.'+ext; open(p,'wb').write(data); return os.path.basename(p)
def blocks_html(blocks,pid,mediadir,counter):
    out=[];i=0
    def one(b):
        t=b['type']
        if t=='text':
            st=b.get('subtype'); body=fmt_text(b['text'].rstrip(),b.get('formatting'))
            if not b['text'].strip().strip('﻿'): return ''
            if st=='heading1': return '<h1>'+body+'</h1>'
            if st=='heading2': return '<h2>'+body+'</h2>'
            if st in('quote','chat','quirky'): return '<p class="npf_'+st+'">'+body+'</p>'
            F=b.get('formatting') or []
            if any(f['type']=='link' and f['start']==0 and f['end']>=len(b['text'].rstrip()) for f in F): return '<p class="npf_text">'+body+'</p>'
            return '<p>'+body+'</p>'
        if t=='image':
            fn=get_img(b['media'][0]['url'],os.path.join(mediadir,f'{pid}_{counter[0]}')); counter[0]+=1
            return '<p><img src="MEDIA/'+fn+'"/></p>'
        if t=='video' and b.get('provider')=='tumblr':
            dest=os.path.join(mediadir,f'{pid}_{counter[0]}.mp4');counter[0]+=1
            if not os.path.exists(dest): open(dest,'wb').write(urllib.request.urlopen(b['url'],timeout=120).read())
            return '<p><video src="VIDBASE/'+os.path.basename(dest)+'" controls playsinline preload="metadata" style="max-width:100%"></video></p>'
        if t=='link':
            return '<p><a href="'+html.escape(b['url'])+'">'+e(b.get('title') or b['url'])+'</a></p>'
        if t=='video' and b.get('provider')=='youtube':
            u=b.get('url') or ''; m=re.search(r'(?:shorts/|v=|youtu\.be/|embed/)([\w-]{6,})',u); vid=m.group(1) if m else ''
            return '<figure class="tmblr-embed tmblr-full" data-provider="youtube" data-url="'+html.escape(u)+'"><iframe allowfullscreen="" frameborder="0" height="305" src="https://www.youtube.com/embed/'+vid+'?feature=oembed" width="540"></iframe></figure>'
        raise Exception('unsupported '+t)
    while i<len(blocks):
        b=blocks[i];st=b.get('subtype')
        if b['type']=='text' and st=='indented':
            g=[]
            while i<len(blocks) and blocks[i]['type']=='text' and blocks[i].get('subtype')=='indented': g.append(one(blocks[i]));i+=1
            out.append('<blockquote>'+''.join(g)+'</blockquote>');continue
        if b['type']=='text' and st in('unordered-list-item','ordered-list-item'):
            tag='ul' if st[0]=='u' else 'ol';g=[]
            while i<len(blocks) and blocks[i]['type']=='text' and blocks[i].get('subtype')==st: g.append('<li>'+fmt_text(blocks[i]['text'].rstrip(),blocks[i].get('formatting'))+'</li>');i+=1
            out.append(f'<{tag}>'+''.join(g)+f'</{tag}>');continue
        out.append(one(b));i+=1
    return ''.join(out)
def post_html(p,mediadir):
    pid=p['idString'];C=p['content'];counter=[0]
    ask=[l for l in p['layout'] if l['type']=='ask']
    if ask:
        ab=ask[0]['blocks'];assert ab==list(range(len(ab))),ab
        att=ask[0].get('attribution');who=((att or {}).get('blog') or {}).get('name') or 'Anonymous'
        return '<p><b>'+e(who)+' asked:</b></p><blockquote>'+blocks_html(C[:len(ab)],pid,mediadir,counter)+'</blockquote>'+blocks_html(C[len(ab):],pid,mediadir,counter),counter[0],True
    # legacy reblog header: "blog:" linked, then indented
    if C and C[0]['type']=='text' and re.fullmatch(r'[\w-]+:\s*',C[0]['text']) and C[0].get('formatting'):
        name=C[0]['text'].strip()[:-1];url=C[0]['formatting'][0]['url'];rid=url.rstrip('/').split('/')[-1]
        k=1;g=[]
        while k<len(C) and (C[k].get('subtype')=='indented' or C[k]['type']=='image'): k+=1
        # images between indented blocks belong to the quoted part
        inner=[dict(b,subtype=None) if b.get('subtype')=='indented' else b for b in C[1:k]]
        inner=[{x:y for x,y in b.items() if not(x=='subtype' and y is None)} for b in inner]
        return f'<!--reblog {name} {rid}--><p><a href="{html.escape(url)}">{e(name)}</a>:</p><blockquote>'+blocks_html(inner,pid,mediadir,counter)+'</blockquote>'+blocks_html(C[k:],pid,mediadir,counter),counter[0],False
    rows=[l for l in p.get('layout') or [] if l.get('type')=='rows' and isinstance(l.get('truncateAfter',l.get('truncate_after')),int)]
    if rows:
        t=rows[0].get('truncateAfter',rows[0].get('truncate_after'))
        if 0<=t<len(C)-1:
            a=blocks_html(C[:t+1],pid,mediadir,counter);b=blocks_html(C[t+1:],pid,mediadir,counter)
            return a+'<!-- more -->'+b,counter[0],False
    return blocks_html(C,pid,mediadir,counter),counter[0],False
