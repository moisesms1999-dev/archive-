"""upd_one.py SRC.json FOLDER  -> rewrites, in place, the archived copy of a post that is already in the archive
(its own page FOLDER/index.html and its entry in the big export page), from the post as it is now."""
import json,re,os,shutil,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from npf2html import post_html
R=os.environ.get('RENACER_REPO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src,FOLDER=sys.argv[1:3];EX='choco-export-27oct-plus'
P=json.load(open(src));pid=list(P)[0];p=P[pid]
L=json.load(open(R+'/links.json'));O=json.load(open(R+'/order.json'))
idx=[int(k.split('#')[1]) for k,v in L['k'].items() if k.startswith(EX+'/index.html#') and pid in map(str,v)]
if not idx: idx=[i for i,x in enumerate(O.get(EX+'/index.html',[])) if x==pid]
assert len(set(idx))==1,idx;i=idx[0]
md=R+'/'+FOLDER+'/media';os.makedirs(md,exist_ok=True)
for f in os.listdir(md):
    if f.startswith(pid+'_'): os.remove(md+'/'+f)
H,ni,isask=post_html(p,md)
if p.get('trail'):
    t=p['trail'][0];tb=t['blog']['name'];tid=t['post']['id']
    TH,tn,task=post_html({'idString':tid,'content':t['content'],'layout':t.get('layout') or []},md)
    H=f'<!--reblog {tb} {tid}--><p><a href="https://www.tumblr.com/{tb}/{tid}">{tb}</a>:</p><blockquote>'+TH+'</blockquote>'+H
js=lambda s:json.dumps(s,ensure_ascii=False).replace('</','<\\/')
def page_H(folder): return H.replace('VIDBASE/','https://raw.githubusercontent.com/moisesms1999-dev/archive-/main/'+folder+'/media/')
nimg=len(re.findall(r'<img ',H));nv=len(re.findall(r'<video ',H));cnt=f'{nimg} img'+(f' · {nv} vídeo' if nv else '')
tags=[t.replace('\\','') for t in p.get('tags') or []]
def patch(path,k,folder):
    h=open(path).read();m=re.search(r'<script>const P=(\[.*?\]);\n',h,re.S);A=json.loads(m.group(1).replace('<\\/','</'))
    old=A[k];A[k]=page_H(folder);h2=h[:m.start(1)]+'['+', '.join(js(x) for x in A)+']'+h[m.end(1):]
    A2=json.loads(m.group(1).replace('<\\/','</'));A2[k]=A[k]
    m2=re.search(r'<script>const TG=(\[.*?\]);</script>',h2,re.S)
    if m2:
        T=json.loads(m2.group(1))
        if k<len(T): T[k]=tags;h2=h2[:m2.start(1)]+'['+', '.join(json.dumps(x,ensure_ascii=False) for x in T)+']'+h2[m2.end(1):]
    h2=re.sub(r'(data-i="'+str(k)+r'"><span class="n">\d+</span><span class="t">.*?</span><span class="h">)[^<]*(</span>)',lambda q:q.group(1)+cnt+q.group(2),h2,count=1,flags=re.S)
    open(path,'w').write(h2);return old!=A[k]
c1=patch(R+'/'+FOLDER+'/index.html',0,FOLDER);c2=patch(R+'/'+EX+'/index.html',i,EX)
for f in os.listdir(R+'/'+EX+'/media'):
    if f.startswith(pid+'_'): os.remove(R+'/'+EX+'/media/'+f)
for f in os.listdir(md):
    if f.startswith(pid+'_'): shutil.copy(md+'/'+f,R+'/'+EX+'/media/'+f)
print(i+1,cnt,c1,c2)
