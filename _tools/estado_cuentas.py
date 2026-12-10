"""estado_cuentas.py blog [blog…]: dice si un blog NO EXISTE (www=404 y avatar=404, "no-blog") o si sigue en pie aunque pida login (www=200, avatar=302).
Ojo: un 404 en blog.tumblr.com/api/read/json NO prueba nada; los blogs ocultos tras login tambien lo dan. Solo paginas publicas, sin login ni token."""
import subprocess,sys,time
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
def code(url,extra=[]):
    for i in range(3):
        r=subprocess.run(['curl','-sS','-m','25','-A',UA,'-o','/tmp/_o.html','-w','%{http_code}']+extra+[url],capture_output=True,text=True)
        c=r.stdout.strip()
        if c and c!='000' and c!='429': return c
        time.sleep(5)
    return c
for b in sys.argv[1:]:
    w=code(f'https://www.tumblr.com/{b}',['-L'])
    nb='no-blog' if 'API response returned no blog' in open('/tmp/_o.html',encoding='utf8',errors='replace').read() else ''
    a=code(f'https://api.tumblr.com/v2/blog/{b}.tumblr.com/avatar/64')
    print(f'{b:30} www={w} avatar={a} {nb}',flush=True); time.sleep(1)
