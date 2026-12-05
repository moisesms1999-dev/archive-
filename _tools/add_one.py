import json,html,re,os,shutil,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from npf2html import post_html
from datetime import datetime,timedelta
R=os.environ.get('RENACER_REPO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)));BASE='https://moisesms1999-dev.github.io/archive-/'
src,FOLDER,NAME,TITLE,ABOUT,EXPORT_ADD=sys.argv[1:7]
P=json.load(open(src));pid=list(P)[0];p=P[pid]
md=R+'/'+FOLDER+'/media';os.makedirs(md,exist_ok=True)
H,ni,isask=post_html(p,md)
RB=None
if p.get('trail'):
    t=p['trail'][0];tb=t['blog']['name'];tid=t['post']['id']
    TH,tn,task=post_html({'idString':tid,'content':t['content'],'layout':t.get('layout') or []},md)
    H=f'<!--reblog {tb} {tid}--><p><a href="https://www.tumblr.com/{tb}/{tid}">{tb}</a>:</p><blockquote>'+TH+'</blockquote>'+H
    RB=(tb,tid,t['content'])
tags=[t.replace('\\','') for t in p['tags']]
dt=datetime.strptime(p['date'],'%Y-%m-%d %H:%M:%S GMT')+timedelta(hours=1)
first=' '.join(next((b['text'] for b in p['content']+[x for t in (p.get('trail') or [])[-1:] for x in t['content']] if b['type']=='text' and b['text'].strip() and not b['text'].strip().startswith('Anonymous asked')),'').split())
_att=([l for l in p['layout'] if l['type']=='ask'] or [{}])[0].get('attribution');_who=((_att or {}).get('blog') or {}).get('name') or 'Anonymous'
lab=(_who+' asked: ' if isask else '')+first
if RB: lab='Reblog: '+first
lab=lab if len(lab)<=80 else lab[:80].rstrip()+'…'
MES=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];btn=f'Choco, {dt.day} {MES[dt.month-1]} {dt:%H:%M} · '+lab
js=lambda s:json.dumps(s,ensure_ascii=False).replace('</','<\\/')
nimg=len(re.findall(r'<img ',H));nv=len(re.findall(r'<video ',H));cnt=f'{nimg} img'+(f' · {nv} vídeo' if nv else '')
def page_H(folder): return H.replace('VIDBASE/','https://raw.githubusercontent.com/moisesms1999-dev/archive-/main/'+folder+'/media/')
tpl=open(R+'/choco-perfect-doc-7nov/index.html').read()
a=tpl.find('<title>');b=tpl.find('</title>');out=tpl[:a+7]+html.escape(TITLE)+tpl[b:]
a=out.find('<body>');b=out.find('<script>const P=')
out=out[:a]+'<body><h1>'+html.escape(TITLE)+'</h1><p class="l">'+html.escape(ABOUT)+'</p><button type="button" id="tg">Copy tags</button><p class="st" id="tst"></p><button type="button" class="go" data-i="0"><span class="n">1</span><span class="t">'+html.escape(btn)+'</span><span class="h">'+cnt+'</span></button><p class="st" id="s0"></p>'+out[b:]
out=re.sub(r'<script>const P=\[.*?\];\nconst TAGS=.*?;const O=',lambda m:'<script>const P=['+js(page_H(FOLDER))+'];\nconst TAGS='+js(', '.join(tags))+';const O=',out,count=1,flags=re.S)
out=re.sub(r'<script>const TG=\[.*?\];</script>',lambda m:'<script>const TG=['+json.dumps(tags,ensure_ascii=False)+'];</script>',out,count=1,flags=re.S)
out=re.sub(r"const O='https://raw\.githubusercontent\.com/moisesms1999-dev/archive-/main/[\w-]+/media/';","const O='https://raw.githubusercontent.com/moisesms1999-dev/archive-/main/"+FOLDER+"/media/';",out)
open(R+'/'+FOLDER+'/index.html','w').write(out)
cf=open(R+'/_config.yml').read()
if FOLDER+'/media' not in cf: open(R+'/_config.yml','w').write(cf.replace('  - "shared.json"','  - "'+FOLDER+'/media"\n  - "shared.json"'))
EX='choco-export-27oct-plus';ph=R+'/'+EX+'/index.html';h=open(ph).read()
N0=len(re.findall(r'class="go"',h));N=N0+1
for x in [f'({N0} posts)']: assert h.count(x)==2;h=h.replace(x,f'({N} posts)')
k=f'<p class="st" id="s{N0-1}"></p>';assert h.count(k)==1
h=h.replace(k,k+f'<button type="button" class="go" data-i="{N0}"><span class="n">{N}</span><span class="t">'+html.escape(btn)+f'</span><span class="h">{cnt}</span></button><p class="st" id="s{N0}"></p>')
m=re.search(r'(<script>const P=\[.*?)\];\n',h,re.S);h=h[:m.end(1)]+', '+js(page_H(EX))+h[m.end(1):]
m=re.search(r'(<script>const TG=\[.*?)\];</script>',h,re.S);h=h[:m.end(1)]+', '+json.dumps(tags,ensure_ascii=False)+h[m.end(1):]
m=re.search(r'const TAGS=(".*?");const O=',h,re.S);T=json.loads(m.group(1)).split(', ')
T+= [t for t in tags if t not in T];h=h[:m.start(1)]+js(', '.join(T))+h[m.end(1):]
open(ph,'w').write(h)
for f in os.listdir(md): shutil.copy(md+'/'+f,R+'/'+EX+'/media/'+f)
B=json.load(open(R+'/blogs.json'))
B.insert(0,{"name":NAME,"label":'Choco: '+TITLE.split(', ',1)[1],"match":"choco|finity|infinit|survivor|choclship|shippity|in-finite|shipchoco","pages":[FOLDER+'/index.html']})
json.dump(B,open(R+'/blogs.json','w'),ensure_ascii=False,indent=1)
I=json.load(open(R+'/index.json'));x=I[0];assert x['path']==EX+'/index.html'
m=re.search(r'(\d+) posts de después, (\d+) posts',x['title'])
if m:
    a1,b1=int(m.group(1)),int(m.group(2));assert b1==N0
    x['title']=x['title'].replace(m.group(0),f'{a1+1} posts de después, {N} posts')
else:
    m=re.search(r'\((\d+) posts, sin la morralla\)',x['title']);assert m
    x['title']=x['title'].replace(m.group(0),f'({int(m.group(1))+1} posts, sin la morralla)')
assert x['about'].endswith('Every post keeps its own tags.') or True
x['about']=x['about'].replace(' No post is repeated.',' '+EXPORT_ADD+' No post is repeated.',1) if ' No post is repeated.' in x['about'] else x['about']+' '+EXPORT_ADD
I.append({"path":FOLDER+'/index.html',"title":TITLE,"about":ABOUT});json.dump(I,open(R+'/index.json','w'),ensure_ascii=False,indent=1)
O=json.load(open(R+'/order.json'));O[FOLDER+'/index.html']=[pid];_ow=O.setdefault(EX+'/index.html',[]);_ow+=[None]*(N0-len(_ow));_ow.append(pid);open(R+'/order.json','w').write(json.dumps(O,ensure_ascii=False))
L=json.load(open(R+'/links.json'));L['k'][FOLDER+'/index.html#0']=[pid];L['k'][f'{EX}/index.html#{N0}']=[pid]
for bl,i2 in re.findall(r'href="https://www\.tumblr\.com/(the-infinity-choco|the-infinite-shipchoco)/(\d{15,})',H): L['t'].setdefault(i2,{"b":bl,"own":True,"wb":None})
_own=(p.get('blog') or {}).get('name') or p.get('blogName')
if _own: L['t'][pid]={"b":_own,"own":True,"wb":(L['t'].get(pid) or {}).get('wb')}
open(R+'/links.json','w').write(json.dumps(L,ensure_ascii=False))
print(N,btn,cnt);print(H[:3000])
