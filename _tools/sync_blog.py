#!/usr/bin/env python3
"""sync_blog.py BLOG [--apply]
Reads BLOG from its public legacy endpoint (no login, no token), matches every post with the
Choco button entries (big export + dove-chain) and, with --apply, writes the new ids into
links.json (k: key -> ids, t: id -> {b,own,wb}) so the Renacer recognises them by id.
Prints: matched, blog posts with no archive entry, button entries missing from the blog."""
import json,re,html,sys,subprocess,time
import os
R=(os.environ.get('RENACER_REPO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/';os.makedirs('/tmp/cb',exist_ok=True);EXP='choco-export-27oct-plus/index.html';DOV='dove-chain/index.html'
def getP(path):
    h=open(path).read();i=h.index('const P=')+8 if 'const P=' in h else h.index('const D=')+8
    return json.JSONDecoder().raw_decode(h[i:])[0]
def norm(h):
    h=re.sub(r'<!--.*?-->','',h,flags=re.S);t=re.sub('[\u200b\u200c\u200d\ufeff]','',html.unescape(re.sub(r'<[^>]+>',' ',h)))
    return re.sub(r'[^a-z0-9]','',re.sub(r'https?://\S+',' ',t).lower())
def nimg(h): return len(re.findall(r'<img\b',h))
def yts(h): return frozenset(re.findall(r'(?:youtu\.be/|youtube\.com/(?:watch\?v=|embed/))([\w-]{11})',h))
def read_blog(blog):
    out=[];start=0
    while True:
        r=subprocess.run(['curl','-sSL','-m','40','-A','Mozilla/5.0',f'https://{blog}.tumblr.com/api/read/json?num=50&start={start}&filter=none&reblog_info=true'],capture_output=True,text=True)
        m=re.match(r'\s*var tumblr_api_read = (.*);\s*$',r.stdout,re.S)
        if not m: raise SystemExit('no pude leer el blog en start=%d: %s'%(start,r.stdout[:120]))
        d=json.loads(m.group(1));out+=d['posts'];start+=50
        if start>=int(d['posts-total']) or not d['posts']: break
        time.sleep(1)
    tot=int(d['posts-total']);seen={}
    for p in out: seen.setdefault(p['id'],p)
    for st in range(0,tot+25,25):
        if len(seen)>=tot: break
        r=subprocess.run(['curl','-sSL','-m','40','-A','Mozilla/5.0',f'https://{blog}.tumblr.com/api/read/json?num=50&start={st}&filter=none&reblog_info=true'],capture_output=True,text=True)
        m=re.match(r'\s*var tumblr_api_read = (.*);\s*$',r.stdout,re.S)
        if not m: break
        for p in json.loads(m.group(1))['posts']: seen.setdefault(p['id'],p)
        time.sleep(1)
    if len(seen)!=tot: print('WARNING: read',len(seen),'of',tot,'posts',file=sys.stderr)
    return sorted(seen.values(),key=lambda p:-int(p['id']))
def load_entries():
    L=json.load(open(R+'links.json'));E=[]
    for path in (EXP,DOV):
        for i,h in enumerate(getP(R+path)):
            E.append(dict(key=f'{path}#{i}',path=path,i=i,html=h,own=norm(h),n=nimg(h),yt=yts(h)))
    return L,E
def match(B,E):
    for p in B:
        body=(p.get('question') or '')+(p.get('answer') or '') if p['type']=='answer' else (p.get('regular-body') or '')
        p['_t']=norm((p.get('regular-title') or '')+' '+body);p['_n']=nimg(body);p['_yt']=yts(body);p['_ans']=p['type']=='answer';p['_re']=bool(p.get('reblogged-from-name'))
    def sc(e,p):
        o=e['own'];b=p['_t']
        if not o and not b:
            if e['n'] and e['n']==p['_n']: return 90
            return 88 if e['yt'] and e['yt']==p['_yt'] else 0
        if o==b: return 100
        if p['_ans'] and re.sub(r'^[a-z0-9]{1,40}?asked','',o,count=1)==b: return 94
        if len(o)>=20 and b.endswith(o): return 80
        if len(o)>=40 and o in b: return 60
        if len(o)>=60 and (o[:60]==b[:60] or o[-60:]==b[-60:]): return 40
        if p['_ans']:
            o2=re.sub(r'^[a-z0-9]{1,40}?asked','',o,count=1)
            if len(o2)>=40 and len(b)>=40 and (o2[:40]==b[:40] or o2[-40:]==b[-40:]): return 38
            if len(b)>=20 and o2.startswith(b): return 36
            import difflib
            if o2 and b and difflib.SequenceMatcher(None,o2[-400:],b[-400:],autojunk=False).ratio()>0.8: return 30
        return 0
    K=json.load(open(R+'links.json'))['k'];idk={}
    for k,v in K.items():
        for i in v: idk.setdefault(str(i),[]).append(k)
    def par_ok(e,p):
        m=re.search(r'/(\d{15,})',p.get('reblogged-from-url') or '')
        if not m: return False
        mk=re.match(r'\s*<!--reblog [\w-]+ (\d+)-->',e['html'])
        pk=idk.get(mk.group(1),[]) if mk else ([f"{DOV}#{e['i']-1}"] if e['path']==DOV and e['i']>0 else [])
        return any(m.group(1) in map(str,K.get(k,[])) for k in pk)
    def sc2(e,p):
        s0=sc(e,p)
        if not p['_re']: return s0
        mk=e['html'].lstrip().startswith('<!--reblog ') or e['path']==DOV
        if par_ok(e,p): return s0+25 if s0 else 45
        return s0 if mk else 0
    C=sorted(((sc2(e,p),-abs(len(e['own'])-len(p['_t'])),p['id'],e['key']) for p in B for e in E),reverse=True)
    mp={};me={}
    for s,_,pid,key in C:
        if s>0 and pid not in mp and key not in me: mp[pid]=key;me[key]=pid
    return mp,me
if __name__=='__main__':
    blog=sys.argv[1];B=read_blog(blog)
    try:
        cl=json.load(open(R+'limpiar.json'));skip={p['del'] for p in cl.get('pairs',[])} if cl.get('blog')==blog else set()
    except Exception: skip=set()
    seen=set();B=[p for p in B if p['id'] not in skip and not(p['id'] in seen or seen.add(p['id']))]
    L,E=load_entries();mp,me=match(B,E)
    fu=json.load(open(R+'fuera.json'));FU=set(fu[EXP]);bl=json.load(open(R+'blogs.json'))
    oth=set()
    for b in bl:
        if b.get('top') and b.get('only'): oth|=set(b['only'].get(EXP,[]))
    btn=[e for e in E if not(e['path']==EXP and (e['i'] in FU or e['i'] in oth))]
    print('blog',blog,len(B),'posts | matched',len(mp),'| no entry:',[p['id'] for p in B if p['id'] not in mp])
    print('button',len(btn),'| missing from blog:',[(e['i'] if e['path']==EXP else 'D%d'%e['i']) for e in btn if e['key'] not in me])
    print('matched but outside the button:',[k for k in me if k not in {e['key'] for e in btn}])
    json.dump({'blog':blog,'mp':mp,'me':me,'posts':{p['id']:{'re':p['_re'],'ans':p['_ans'],'rk':p.get('reblog-key'),'ts':p.get('unix-timestamp')} for p in B}},open('/tmp/cb/sync.json','w'))
    if '--apply' in sys.argv:
        K=L['k'];T=L['t'];add=0
        for key,pid in me.items():
            S=set(map(str,K.get(key,[])))-{i for i in map(str,K.get(key,[])) if T.get(i,{}).get('b')==blog}
            tg=[k2 for k2,v in K.items() if k2==key or (S and set(map(str,v))-{i for i in map(str,v) if T.get(i,{}).get('b')==blog}==S)]
            if key not in K: K[key]=[];tg.append(key)
            for k2 in set(tg):
                K[k2]=[i for i in K[k2] if not(T.get(str(i),{}).get('b')==blog and str(i)!=pid)]
                if pid not in map(str,K[k2]): K[k2].append(pid);add+=1
            T[pid]={'b':blog,'own':True,'wb':None}
        live=set(mp)|{str(p['id']) for p in B}
        for i in [i for i,v in T.items() if v.get('b')==blog and i not in live]: del T[i]
        json.dump(L,open(R+'links.json','w'),ensure_ascii=False)
        print('links.json: new ids written for',len(me),'entries;',add,'key links')
