#!/usr/bin/env python3
"""sweep.py [--apply]
Hourly housekeeping for the archive, read-only towards Tumblr (public pages only, no login, no token):
 1. checks that each blog in misblogs.json is up; remembers the last state in _tools/estado.json
 2. finds posts on those blogs that are not in the archive yet and, with --apply, archives the simple ones
    (text, asks, images, polls) exactly as published; reblogs and posts with video are only reported
 3. writes the new post ids into links.json
Prints one JSON summary on the last line."""
import json,re,os,sys,subprocess,time,html
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);sys.path.insert(0,T)
import sync_blog as sb
EX='choco-export-27oct-plus/index.html';APPLY='--apply' in sys.argv
MES=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];MON=['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']
MINE=re.compile('choco|finity|infinit|survivor|choclship|shippity|in-finite|shipchoco|iknowwhatahorseshit|isuggestkilling|psychlcreaper|inkkkful|chomorphine',re.I)  # an ask is 'his, with his name' only if the asker is one of his own blogs
def sh(*a,**k): return subprocess.run(list(a),capture_output=True,text=True,cwd=R,**k)
def status(blog):
    """'up' / 'down' (Tumblr says the blog does not exist) / 'unknown' (network trouble)"""
    seen=[]
    for i in range(3):
        r=subprocess.run(['curl','-sSL','-m','30','-A','Mozilla/5.0','-o','/tmp/sweep_st.txt','-w','%{http_code}',f'https://{blog}.tumblr.com/api/read/json?num=1'],capture_output=True,text=True)
        body=open('/tmp/sweep_st.txt',errors='replace').read() if os.path.exists('/tmp/sweep_st.txt') else ''
        if body.lstrip().startswith('var tumblr_api_read'): return 'up'
        seen.append(r.stdout.strip());time.sleep(4)
    if not all(c=='404' for c in seen): return 'unknown'
    a=subprocess.run(['curl','-sS','-m','30','-o','/dev/null','-w','%{http_code}',f'https://api.tumblr.com/v2/blog/{blog}.tumblr.com/avatar/64'],capture_output=True,text=True).stdout.strip()
    return 'down' if a=='404' else 'unknown'
TITLE={'choco':re.compile('syskid',re.I),'victims':re.compile(r'grooming\s+ri\w*|against\s+a\s+grooming|against\s+(choco.?s\s+)?abusers|hear\s+your\s+victims',re.I)}
NAMEOK={'choco':re.compile(r'^(?=.*choco)(?=.*(infini|finity|proshi|chocoli))(?!.*(clown|anti|chomo|shit))',re.I),'victims':re.compile(r'^(?=.*v[il]ct[il]m)(?=.*abu)(?!.*(clown|anti))',re.I)}
def adopt(MY,fam,nb):
    """notes a new blog of his in misblogs.json and nombres.json; False (and nothing changed) if either file would break"""
    try:
        a=open(R+'/misblogs.json').read();b=open(R+'/nombres.json').read()
        M=json.loads(a);M[fam]=nb;a2=json.dumps(M,ensure_ascii=False)
        Nn=json.loads(b);b2=b
        if nb not in Nn.get('usados',[]):
            k=b.rstrip().rfind(']');q=b.rfind('"',0,k)
            b2=b[:q+1]+',\n"'+nb+'"'+b[q+1:]
            if json.loads(b2).get('usados',[])[-1]!=nb: return False
        open(R+'/misblogs.json','w').write(a2);open(R+'/nombres.json','w').write(b2);MY[fam]=nb;return True
    except Exception: return False
_TAGC={}
def tag_blogs(tag):
    """names of the blogs with recent posts on a public tag page (no login)"""
    if tag in _TAGC: return _TAGC[tag]
    import urllib.parse
    out=[]
    for suf in ('?sort=recent',''):
        r=subprocess.run(['curl','-sSL','-m','40','-A','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36','https://www.tumblr.com/tagged/'+urllib.parse.quote(tag)+suf],capture_output=True,text=True)
        if 'Checking your browser' in r.stdout: break
        m=re.search(r'<script[^>]*id="___INITIAL_STATE___"[^>]*>(.*?)</script>',r.stdout,re.S)
        if m:
            def w(o):
                if isinstance(o,dict):
                    if o.get('objectType')=='post' and o.get('blogName'): out.append(str(o['blogName']).lower())
                    for v in o.values(): w(v)
                elif isinstance(o,list):
                    for v in o: w(v)
            try: w(json.loads(m.group(1)))
            except Exception: pass
        if out: break
    _TAGC[tag]=list(dict.fromkeys(out));return _TAGC[tag]
def discover(fam,skip):
    """a new blog of his for this family, found on his public tags: it must carry his title AND republish posts of the archive"""
    if fam not in TITLE: return None
    for tag in ('choco situation','choco evidence','antibraincells'):
        for b in tag_blogs(tag):
            if b in skip or re.search('clown|anti',b): continue
            r=subprocess.run(['curl','-sSL','-m','30','-A','Mozilla/5.0',f'https://{b}.tumblr.com/api/read/json?num=1'],capture_output=True,text=True)
            m=re.match(r'\s*var tumblr_api_read = (.*);\s*$',r.stdout,re.S)
            if not m: continue
            try: title=(json.loads(m.group(1)).get('tumblelog') or {}).get('title') or ''
            except Exception: continue
            skip.add(b)
            if not TITLE[fam].search(title): continue
            try: V=sb.read_blog(b)
            except SystemExit: continue
            L,E=sb.load_entries();mp,me=sb.match(V,E)
            if len(mp)>=3 and len(mp)*2>=len(V): return b
    return None
def stash(blog,p,why):
    """keeps the raw public data (and images) of a post the round could not archive by itself, so it is not lost if the blog falls"""
    try:
        d=R+'/_evidence/pendientes';os.makedirs(d+'/media',exist_ok=True);f=f'{d}/{blog}-{p["id"]}.json'
        if os.path.exists(f): return False
        q={k:v for k,v in p.items() if not str(k).startswith('_')};q['_blog']=blog;q['_why']=why;q['_saved']=int(time.time());urls=[]
        def w(o,k=''):
            if isinstance(o,dict):
                for a,b in o.items(): w(b,a)
            elif isinstance(o,list):
                for b in o: w(b,k)
            elif isinstance(o,str):
                if k=='photo-url-1280': urls.append(o)
                urls.extend(re.findall(r'<img[^>]+src="(https://[^"]+)"',o))
        w(p);urls=list(dict.fromkeys(urls))[:40];q['_media']={}
        for n,u in enumerate(urls):
            ext=(re.search(r'\.(jpe?g|png|gif|webp)(?:$|\?)',u,re.I) or [None,'jpg'])[1].lower();m=f'media/{blog}-{p["id"]}_{n}.{ext}'
            r=subprocess.run(['curl','-sSL','-m','60','-A','Mozilla/5.0','-H','Accept: image/*','-o',d+'/'+m,u],capture_output=True,text=True)
            if r.returncode==0 and os.path.exists(d+'/'+m) and os.path.getsize(d+'/'+m)>200: q['_media'][u]=m
        txt=json.dumps(q,ensure_ascii=False,indent=1,default=lambda o:sorted(o) if isinstance(o,(set,frozenset)) else str(o));open(f,'w',encoding='utf-8').write(txt);sh('git','add','--','_evidence/pendientes');return True
    except Exception:
        try:
            if os.path.exists(f) and os.path.getsize(f)==0: os.remove(f)
        except Exception: pass
        return False
def live(blog,pid):
    for a in range(4):
        r=subprocess.run(['curl','-sSL','-m','30','-A','Mozilla/5.0',f'https://www.tumblr.com/{blog}/{pid}?nc={a}'],capture_output=True,text=True)
        if 'Checking your browser' in r.stdout: return None
        m=re.search(r'<script[^>]*id="___INITIAL_STATE___"[^>]*>(.*?)</script>',r.stdout,re.S)
        if not m: continue
        f=[]
        def w(o):
            if isinstance(o,dict):
                if o.get('idString')==pid and 'content' in o: f.append(o)
                for v in o.values(): w(v)
            elif isinstance(o,list):
                for v in o: w(v)
        w(json.loads(m.group(1)))
        if f: return f[0]
    return None
def esc(x): return json.dumps(x,ensure_ascii=False)[1:-1].replace('</','<\\/')
def same_ask(p,E):
    """an ask of his that came back under another of his blog names: same question and answer as an entry of the archive, so it is a repeat and not a new post"""
    if p.get('type')!='answer': return None
    cut=lambda s: re.sub(r'^[a-z0-9]{1,45}?asked','',s,count=1)
    b=cut(p.get('_t') or '')
    if len(b)<40: return None
    for e in E:
        o=cut(e['own'])
        if o==b or (min(len(o),len(b))>=120 and o[:100]==b[:100] and o[-60:]==b[-60:] and abs(len(o)-len(b))<=.03*len(b)): return e['key']
    return None
def add(blog,fam,pid):
    P=live(blog,pid)
    if not P: return None,'no pude leer el post'
    if P.get('trail'): return None,'es un reblog'
    if any(b.get('type') in('video','audio') and b.get('provider')!='youtube' for b in P['content']): return None,'lleva vídeo o audio'
    if not any(b.get('type')=='text' and (b.get('text') or '').strip() for b in P['content']): return None,'no tiene texto'
    polls=[b for b in P['content'] if b.get('type')=='poll'];C=[]
    for b in P['content']:
        if b.get('type')=='poll':
            q='Poll: '+b['question'];C.append({'type':'text','text':q,'formatting':[{'type':'bold','start':0,'end':len(q)}]})
            for a in b['answers']: C.append({'type':'text','subtype':'unordered-list-item','text':a['answerText']})
        else: C.append(b)
    P['content']=C;P['trail']=[]
    lay=P.get('layout') or [];ask=next((l for l in lay if l.get('type')=='ask'),None);who=(((ask or {}).get('attribution') or {}).get('blog') or {}).get('name')
    first=' '.join(next(b['text'] for b in C if b.get('type')=='text' and b['text'].strip()).split())
    short=first if len(first)<=60 else first[:60].rstrip()+'…'
    desc=((who+"'s ask " if who else 'anon ask ') if ask else '')+'"'+short.replace('"',"'")+'"'
    ts=time.gmtime(int(P['timestamp'])+3600);dd=f'{ts.tm_mday}{MON[ts.tm_mon-1]}';dl=f'{ts.tm_mday} {MES[ts.tm_mon-1]}'
    slug='-'.join(re.sub(r'[^a-z0-9-]','',(P.get('slug') or '').lower()).split('-')[:6]).strip('-') or pid[-8:]
    base={'choco':'choco','victims':'victimsagainstabusers'}.get(fam,blog);folder=f'{base}-{slug}-{dd}'
    if os.path.exists(R+'/'+folder): folder+='-'+pid[-6:]
    src=f'/tmp/sweep_{pid}.json';json.dump({pid:P},open(src,'w'))
    name='Choco' if fam=='choco' else blog
    r=sh('python3',T+'/add_one.py',src,folder,folder,f'{name}, {desc} ({dl})',f'{name}, {dl} 2026: {desc}. Kept as evidence.',f'The {dl} post of the blog {name} {desc}.')
    if r.returncode or not r.stdout.strip(): return None,'add_one falló: '+r.stderr[-200:]
    N=int(r.stdout.split()[0])
    for path in (EX,folder+'/index.html'):
        h=open(R+'/'+path).read()
        if fam!='choco':
            m=re.search(r'(<button type="button" class="go" data-i="'+str(N-1 if path==EX else 0)+r'"><span class="n">\d+</span><span class="t">)Choco, ',h)
            if m: h=h[:m.end(1)]+blog+', '+h[m.end():]
        for b in polls:
            old='<p><b>Poll: '+html.escape(b['question'],quote=False)+'</b></p><ul>'+''.join('<li>'+html.escape(a['answerText'],quote=False)+'</li>' for a in b['answers'])+'</ul>'
            new='<div class="npf_poll" data-q="'+html.escape(b['question'])+'" data-a="'+html.escape(json.dumps([a['answerText'] for a in b['answers']],ensure_ascii=False))+'" data-exp="'+str((b.get('settings') or {}).get('expireAfter') or 604800)+'">'+old+'</div>'
            if h.count(esc(old))==1: h=h.replace(esc(old),esc(new))
        open(R+'/'+path,'w').write(h)
    B=json.load(open(R+'/blogs.json'))
    if fam!='choco':
        B[0]={'name':folder,'label':f'{blog}: {dl}, {desc}','match':{'victims':'victim','chomorphine':'chomorphine'}.get(fam,re.escape(blog)),'pages':[folder+'/index.html']}
        ent={'victims':'victims-against-abusers-entero','chomorphine':'chomorphine-dr1p-entero'}.get(fam)
        for b in B:
            if ent and b['name']==ent:
                b['only'][EX]=sorted(set(b['only'][EX])|{N-1})
                if who and MINE.search(who) and not re.search('clown|anti',who,re.I): b.setdefault('hold',{});b['hold'][EX]=sorted(set(b['hold'].get(EX,[]))|{N-1})
        F=json.load(open(R+'/fuera.json'));F[EX]=sorted(set(F[EX])|{N-1});g=F['grupos'][EX];k=[x for x in g if x.startswith('otros blogs')][0];g[k].append(N)
        open(R+'/fuera.json','w').write(json.dumps(F,ensure_ascii=False,indent=1))
    json.dump(B,open(R+'/blogs.json','w'),ensure_ascii=False,indent=1)
    for f in ('blogs.json','fuera.json','links.json','index.json'): json.load(open(R+'/'+f))
    return N,desc
def main():
    MY=json.load(open(R+'/misblogs.json'));est_p=T+'/estado.json';EST=json.load(open(est_p)) if os.path.exists(est_p) else {}
    EST.setdefault('_desde',int(time.time()))
    out={'blogs':{},'fell':[],'back':[],'added':[],'skipped':[],'apply':APPLY}
    for fam,blog in MY.items():
        if not blog or fam.startswith('_'): continue
        st=status(blog);prev=(EST.get(blog) or {}).get('st');out['blogs'][blog]=st
        if st=='down' and prev!='down': out['fell'].append({'blog':blog,'family':fam})
        if st=='up' and prev=='down': out['back'].append(blog)
        if st!='unknown':
            if prev!=st or (EST.get(blog) or {}).get('unk'): EST[blog]={'st':st,'t':int(time.time())}
        else:
            e=EST.setdefault(blog,{});e['unk']=e.get('unk',0)+1
            if e['unk']==3: out.setdefault('unreadable',[]).append(blog)
        if st!='up' and APPLY:  # also when it cannot be read: a freshly closed blog keeps answering 'unknown' for a while
            nb=None
            try: nb=discover(fam,{str(v).lower() for v in MY.values() if v})
            except Exception: nb=None
            if nb:
                V2=[];mp2={}
                try: V2=sb.read_blog(nb);L2,E2=sb.load_entries();mp2,me2=sb.match(V2,E2)
                except BaseException: V2=[];mp2={}
                if len(mp2)>=20 and len(mp2)*5>=len(V2)*4 and fam in NAMEOK and NAMEOK[fam].search(nb) and adopt(MY,fam,nb):
                    # his title, his name pattern and at least 20 posts of the archive making up 80% of the blog: it is his new blog, noted without waiting for him
                    out.setdefault('adopted',[]).append({'family':fam,'blog':nb,'matched':len(mp2),'posts':len(V2)})
                    out['back'].append(nb+' (tu blog nuevo de '+fam+': lo he reconocido solo y ya queda apuntado, no hace falta que me pases el nombre)')
                    EST[nb]={'st':'up','t':int(time.time())};blog=nb;st='up';out['blogs'][nb]='up'
                else:
                    # found by itself but not sure enough = NOT confirmed: nothing of it enters the buttons or the link table; its posts are only kept aside until he confirms the blog
                    out.setdefault('found',[]).append({'family':fam,'blog':nb});n0=0
                    try:
                        for p2 in V2:
                            if p2['id'] not in mp2 and stash(nb,p2,'blog encontrado solo, sin confirmar'): n0+=1
                    except BaseException: pass
                    out['skipped'].append({'blog':nb,'id':'blog:'+nb,'why':'parece tu blog nuevo (mismo título y posts del archivo) pero no está confirmado: no lo sigo ni meto nada suyo en los botones hasta que me pases su nombre o un enlace'+(f'; {n0} post(s) suyos guardados aparte' if n0 else '')})
        if st!='up': continue
        try: V=sb.read_blog(blog)
        except SystemExit: out['blogs'][blog]='unknown';continue
        out['blogs'][blog]=f'up, {len(V)} posts'
        L,E=sb.load_entries();mp,me=sb.match(V,E);known=set(L['t'])|{str(i) for v in L['k'].values() for i in v}|set(EST.get('_no',[]))
        new=[p for p in sorted(V,key=lambda p:p['unix-timestamp']) if p['id'] not in mp and p['id'] not in known]
        for p in new:
            if int(p['unix-timestamp'])<=EST['_desde']: out['skipped'].append({'blog':blog,'id':p['id'],'why':'es anterior a la ronda y no casa con nada del archivo: no lo toco'});continue
            if p.get('reblogged-from-name'):
                if APPLY: stash(blog,p,'es un reblog')
                out['skipped'].append({'blog':blog,'id':p['id'],'why':'es un reblog'});continue
            if len(re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',' '.join(str(p.get(k) or '') for k in ('regular-title','regular-body','photo-caption','question','answer','quote-text','link-description')))).strip())<40:
                if APPLY: stash(blog,p,'texto muy corto')
                out['skipped'].append({'blog':blog,'id':p['id'],'why':'texto muy corto para casarlo con el archivo: no lo guardo solo'});continue
            rk=same_ask(p,E)
            if rk: EST.setdefault('_no',[]).append(p['id']);out.setdefault('repeated',[]).append({'blog':blog,'id':p['id'],'key':rk});continue
            if not APPLY: out['skipped'].append({'blog':blog,'id':p['id'],'why':'sin --apply'});continue
            try: N,info=add(blog,fam,p['id'])
            except Exception as e: N,info=None,'error: '+str(e)[:160]
            if N: out['added'].append({'blog':blog,'id':p['id'],'n':N,'what':info})
            if N: sh('git','add','-A');sh('git','commit','-qm',f'Post {N}: {blog} {p["id"]} (guardado por la ronda de cada hora)')
            else:
                sh('git','checkout','--','.');sh('git','clean','-fdq','--','.',':!_tools')
                stash(blog,p,info)
                out['skipped'].append({'blog':blog,'id':p['id'],'why':info})
        if APPLY:
            r=sh('python3',T+'/sync_blog.py',blog,'--apply')
            try: json.load(open(R+'/links.json'))
            except Exception: sh('git','checkout','--','links.json')
    seen=set(EST.get('_avisados',[]));out['skipped_before']=len([x for x in out['skipped'] if x['id'] in seen]);out['skipped']=[x for x in out['skipped'] if x['id'] not in seen]
    EST['_avisados']=sorted(seen|{x['id'] for x in out['skipped']})[-400:]
    if APPLY: json.dump(EST,open(est_p,'w'),indent=1)
    if APPLY:
        try:
            if open(R+'/renacer.js','rb').read()!=open(R+'/renacer.min.js','rb').read(): open(R+'/renacer.min.js','wb').write(open(R+'/renacer.js','rb').read())
        except Exception: pass
        sh('git','add','-A')
        if sh('git','status','--porcelain').stdout.strip(): sh('git','commit','-qm','Ronda de cada hora: estado e ids al día');out['commit']=True
    print(json.dumps(out,ensure_ascii=False))
main()
