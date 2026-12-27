#!/usr/bin/env python3
"""Maakt een video zonder scherm.  python3 render.py <map> check|sheet|opening|einde|mp4|kaft
<map>/video.json = {titel,hookTitel[2],hook,items[5]{naam,zin,bron},slot,slotTitel[2],films{slug:film}}"""
import http.server,threading,functools,re,json,base64,sys,os,subprocess,unicodedata
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.abspath(__file__));D=os.path.abspath(sys.argv[1]);MODE=sys.argv[2]
v=json.load(open(D+'/video.json'));state=json.load(open(R+'/huis.json'))
def slug(n):
    n=unicodedata.normalize('NFD',n.lower());return re.sub(r'^the-','',re.sub(r'[^a-z0-9]+','-',n).strip('-'))[:60] or 'x'
def check():
    e=[];T=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower())
    if len(v['items'])!=5:e.append('niet precies 5 nummers')
    one=v['items'][-1];words={w for w in T(one['naam']).split() if len(w)>3}
    for k in('titel','hook'):
        for w in words:
            if w in T(v[k]).split():e.append(f'{k} verraadt nummer 1: "{w}"')
    for w in words:
        if w in T(' '.join(v.get('hookTitel') or [])).split():e.append(f'hookTitel verraadt nummer 1: "{w}"')
    if len(v['titel'])>90:e.append('titel langer dan 90 tekens')
    said=T(' '.join([v['hook'],v['slot']]+[i['zin'] for i in v['items']]))
    for i in v['items']:
        f=v['films'].get(slug(i['naam']))
        if not i.get('bron','').startswith('https://'):e.append(i['naam']+': geen bron')
        if len(i['zin'].split())>17:e.append(i['naam']+': zin te lang')
        if not f:e.append(i['naam']+': geen film');continue
        for n,s in enumerate(f['shots']):
            if n and s.get('bij') and s['bij'].lower() not in i['zin'].lower():e.append(f"{i['naam']}: shot {n+1} wacht op '{s['bij']}' maar dat zegt de stem niet")
            k=(s.get('kreet') or {}).get('tekst')
            if k:
                ok=v.get('kreten',{}).get(k)
                if not ok:e.append(f"{i['naam']}: tekst in beeld '{k}' heeft geen bron in \"kreten\"")
    if v.get('oud'):return e # video van voor Fivo, alleen om mee te testen
    if not v.get('feitencheck'):e.append('geen feitencheck ingevuld')
    if not v.get('raad'):e.append('geen raadsel (raad) voor Fivo')
    else:
        if len(v['raad'].split())>16:e.append('raad te lang')
        for w in words:
            if w in T(v['raad']).split():e.append(f'raad verraadt nummer 1: "{w}"')
    for i in v['items']:
        f=i.get('fivo') or {};c=f.get('cijfer');z=T(f.get('zegt','')).split()
        if c not in(1,2,3,4,5):e.append(i['naam']+': geen cijfer van Fivo (1-5)')
        elif ['one','two','three','four','five'][c-1] not in z:e.append(i['naam']+': Fivo zegt zijn cijfer niet')
        elif len(z)>11:e.append(i['naam']+': reactie van Fivo te lang')
    return e
if MODE=='kaft':# klein plaatje van de video voor in het huis
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',D+'/video.mp4'],capture_output=True,text=True,check=True).stdout)
    b=subprocess.run(['ffmpeg','-v','error','-ss',str(d*.72),'-i',D+'/video.mp4','-frames:v','1','-vf','scale=216:-2','-q:v','6','-f','mjpeg','-'],capture_output=True,check=True).stdout
    json.dump({'src':'data:image/jpeg;base64,'+base64.b64encode(b).decode()},open(D+'/beeld.json','w'));print('beeld.json',len(b));sys.exit()
err=check();print('CONTROLE:','goed' if not err else '');[print(' -',x) for x in err]
if MODE=='check' or err:sys.exit(bool(err))
H=type('H',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None})
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=R+'/site'));threading.Thread(target=srv.serve_forever,daemon=True).start()
src=open(R+'/studio.html').read();src=re.sub(r'<script src="https://cdnjs[^>]*></script>',lambda m:'<script>'+open(R+'/npm/three.min.js').read()+'</script>',src)
esc=lambda o:json.dumps(o).replace('</','<\\/')
p0={k:x for k,x in v.items() if k in('titel','hookTitel','hook','raad','items','slot','slotTitel','niche')};p0.update(id='nu',ok=True,keuring='')
db={'huis/state':state,'videos/nu':p0};db.update({'films/'+k:{'naam':k,'json':json.dumps(f)} for k,f in v['films'].items()})
stub='<script>window.DB=%s;window.claude={use:async n=>n==="db"?{doc:p=>({get:async()=>({exists:!!DB[p],data:()=>DB[p]}),set:async()=>{}}),collection:c=>({limit:()=>({get:async()=>({docs:Object.keys(DB).filter(k=>k.startsWith(c+"/")).map(k=>({id:k.split("/")[1],data:()=>DB[k]}))})})})}:null}</script>'%esc(db)
html='<!doctype html><meta charset=utf8><style>@font-face{font-family:Poppins;font-weight:900;src:url(pop.woff2)}</style><body style="margin:0">'+stub+src
def cdn(r):
    m=re.match(r'https://cdn.jsdelivr.net/npm/(.+?)@([\d.]+)/(.*)',r.request.url);f=f'{R}/npm/{m[1]}-{m[2]}/package/{m[3]}'
    if not os.path.exists(f):print('ONTBREEKT',f)
    r.fulfill(path=f,content_type='text/javascript',headers={'access-control-allow-origin':'*'})
B64="let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1300,'height':1000});bad=[]
    g.on('pageerror',lambda e:bad.append(str(e)));g.route('https://cdn.jsdelivr.net/**',cdn);base=f'http://127.0.0.1:{srv.server_port}/'
    g.route(base+'h.html',lambda r:r.fulfill(body=html,content_type='text/html'));g.goto(base+'h.html');g.wait_for_timeout(9000)
    if not g.is_enabled('#v3'):sys.exit('Een film is ongeldig of ontbreekt. '+g.inner_text('#vs')+str(bad))
    if g.evaluate("()=>document.getElementById('vo').value")!='nu':print('LET OP: andere video geladen')
    if MODE=='sheet':
        d=g.evaluate("""async()=>{const L=Studio.len(),ts=[];for(let i=1;i<6;i++){const a=L[i][1],z=L[i+1][1];for(let k=0;k<8;k++)ts.push(a+(z-a)*(.12+.86*k/7.2))}const o=document.createElement('canvas');o.width=2160;o.height=2400;const x=o.getContext('2d');await new Promise(r=>setTimeout(r,2500));ts.forEach((v,i)=>{Studio.still(v);x.drawImage(document.getElementById('vc'),(i%8)*270,Math.floor(i/8)*480,270,480)});return o.toDataURL('image/jpeg',.88)}""")
        open(D+'/sheet.jpg','wb').write(base64.b64decode(d.split(',')[1]));print('sheet.jpg klaar')
    elif MODE=='einde':
        d=g.evaluate("""async()=>{const L=Studio.len(),z=L.at(-1)[1],o=document.createElement('canvas');o.width=8*270;o.height=2*480;const x=o.getContext('2d');await new Promise(r=>setTimeout(r,2500));for(let i=0;i<16;i++){Studio.still(z+i*.19);x.drawImage(document.getElementById('vc'),i%8*270,Math.floor(i/8)*480,270,480)}return o.toDataURL('image/jpeg',.88)}""")
        open(D+'/einde.jpg','wb').write(base64.b64decode(d.split(',')[1]));print('einde.jpg klaar')
    elif MODE=='opening':
        d=g.evaluate("""async()=>{const L=Studio.len(),z=L[1][1],o=document.createElement('canvas');o.width=8*270;o.height=3*480;const x=o.getContext('2d');await new Promise(r=>setTimeout(r,2500));for(let i=0;i<24;i++){Studio.still(z*(i+.02)/24);x.drawImage(document.getElementById('vc'),i%8*270,Math.floor(i/8)*480,270,480)}return o.toDataURL('image/jpeg',.88)}""")
        open(D+'/opening.jpg','wb').write(base64.b64decode(d.split(',')[1]));print('opening.jpg klaar')
    else:
        g.click('#v3');g.wait_for_timeout(2000)
        for _ in range(1500):
            g.wait_for_timeout(1000)
            if g.is_enabled('#v3'):break
        print(g.inner_text('#vs'));raw=g.evaluate("async()=>{const u=new Uint8Array(await(await fetch(document.getElementById('vv').src)).arrayBuffer());"+B64+"}")
        open(D+'/raw.mp4','wb').write(base64.b64decode(raw))
        subprocess.run(['ffmpeg','-v','error','-y','-i',D+'/raw.mp4','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',D+'/video.mp4'],check=True);os.remove(D+'/raw.mp4')
        print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,nb_frames','-of','compact',D+'/video.mp4'],capture_output=True,text=True).stdout)
    print('fouten:',bad);b.close()
