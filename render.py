#!/usr/bin/env python3
"""Maakt een video zonder scherm.  python3 render.py <map> check|sheet|plaat|kijk|kijk mp4|oordeel|opening|einde|mp4|veeg|kaft
<map>/video.json = {titel,hookTitel[2],hook,items[5]{naam,zin,bron},slot,slotTitel[2],films{slug:film}}"""
import http.server,threading,functools,re,json,base64,sys,os,subprocess,unicodedata
try:from playwright.sync_api import sync_playwright
except ImportError:# niet elke omgeving heeft de python-versie; installeren duurt een paar seconden
    subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','playwright'],check=True);from playwright.sync_api import sync_playwright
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
    # opening: binnen een seconde duidelijk waar het over gaat, daarna een gok met twee antwoorden
    n=lambda s:len(s.split());stam=lambda s:{w.rstrip('s')[:5] for w in T(s).split() if len(w)>3 and w not in('most','that','with','these','from','this','have','ever')}
    over=re.split(r'top\s*(?:5|five)\s+',v['titel'],flags=re.I)[-1]
    if n(v['hook'])>10:e.append('hook langer dan 10 woorden')
    if not stam(over)&stam(v['hook']):e.append(f'hook zegt niet waar de video over gaat: gebruik een woord uit "{over}"')
    q=v.get('gok') or {}
    if not v.get('raad') or not q:e.append('geen gokvraag (raad en gok)')
    else:
        if n(v['raad'])>12:e.append('raad langer dan 12 woorden')
        if q.get('goed') not in('a','b'):e.append('gok.goed moet a of b zijn')
        if not 3<=len(q.get('wat',''))<=20:e.append('gok.wat moet 3 tot 20 tekens zijn')
        if len(q.get('kop',''))>15:e.append('gok.kop langer dan 15 tekens')
        for k in 'ab':
            if not 2<=len(q.get(k,''))<=12:e.append(f'gok.{k} moet 2 tot 12 tekens zijn')
            elif T(q[k]).split()[-1] not in T(v['raad']).split():e.append(f'Fivo noemt antwoord {k} niet in raad')
        if q.get('goed') in('a','b') and T(v['raad']).split()[-1:]==[]:e.append('raad is leeg')
        for w in words:
            if w in T(v['raad']).split() and w not in T((q.get('a') or '')+' '+(q.get('b') or '')).split():e.append(f'raad verraadt nummer 1: "{w}"')# als antwoord a of b mag de naam wel
    for i in v['items']:
        f=i.get('fivo') or {};c=f.get('cijfer');z=T(f.get('zegt','')).split()
        if c not in(1,2,3,4,5):e.append(i['naam']+': geen cijfer van Fivo (1-5)')
        elif not v.get('oud') and z and z[-1] in('one','two','three','four','five'):e.append(i['naam']+': Fivo zegt zijn cijfer hardop, dat verwart met het aftellen')
        elif len(z)>7:e.append(i['naam']+': reactie van Fivo langer dan 6 woorden')
        if not 2<=len(i.get('soort',''))<=24:e.append(i['naam']+': geen soort (wat is het, in simpele woorden, max 24 tekens)')
        if n(i['zin'])>14:e.append(i['naam']+': zin langer dan 14 woorden')
    tot=n(' '.join([v['hook'],v.get('raad',''),v['slot']]+[i['zin']+' '+(i.get('fivo') or {}).get('zegt','') for i in v['items']]))
    if tot>98 and not v.get('lang'):e.append(f'script te lang: {tot} woorden, maximaal 98')
    return e
def veeg():# meet de gemaakte video zoals een kijker die snel wegveegt
    import numpy as np
    f=D+'/video.mp4';F=10
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'fps={F},scale=54:96','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,96,54,3).astype(float)[:,12:60];L=len(a)/F
    # grove vlakken vergelijken: kleine beweging binnen hetzelfde plaatje telt niet als iets nieuws
    a=a.reshape(len(a),4,12,3,18,3).mean((2,4));anker=0;stil=[]
    for i in range(1,len(a)+1):
        if i==len(a) or np.abs(a[i]-a[anker]).mean()>18:
            if (i-anker)/F>2.2:stil.append((anker/F,i/F))
            anker=i
    s=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','highpass=f=250,lowpass=f=3800,silencedetect=n=-34dB:d=0.4','-f','null','-'],capture_output=True,text=True).stderr
    print(f'lengte {L:.1f} s');print('beeld blijft te lang hetzelfde:',', '.join(f'{x:.1f}-{y:.1f}' for x,y in stil) or 'nergens')
    print('stiltes:',', '.join(re.findall(r'silence_start: ([\d.]+)',s)) or 'geen')
    c=int(np.ceil(L*2/12));vf='fps=2,scale=192:-2,drawtext=text=%{pts}:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.8:x=4:y=h-26,'
    for x in(vf,vf.split('drawtext')[0]):
        if subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf',x+f'tile=12x{c}','-frames:v','1',D+'/veeg.jpg']).returncode==0:break
    print('veeg.jpg klaar: 2 beelden per seconde, met de tijd erbij')
def stroken_mp4():# kijkstroken uit een gemaakte video: 3 seconden per plaatje, 2 beelden per seconde
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',D+'/video.mp4'],capture_output=True,text=True,check=True).stdout);schoon()
    n=int(-(-d//3))
    for k in range(n):subprocess.run(['ffmpeg','-v','error','-y','-ss',str(k*3),'-t','3','-i',D+'/video.mp4','-vf','fps=2,scale=270:480,tile=6x1','-frames:v','1','-q:v','4',f'{D}/kijk/{k+1:02d}.jpg'],check=True)
    print(f'kijk/01.jpg tot {n:02d}.jpg klaar, video duurt {d:.1f} s')
def schoon():
    import shutil
    shutil.rmtree(D+'/kijk',ignore_errors=True);os.makedirs(D+'/kijk')
def oordeel():# rekent het cijfer uit wat de kijkers DEDEN; kijkers geven zelf nooit een cijfer
    K=json.load(open(sys.argv[3]));L=float(sys.argv[4]);u=[]
    for k in K:
        w=k.get('weg');b=1 if w is None else min(1,max(0,float(w)/L));s=1 if k.get('snapt_1s') else 0;v=k.get('onduidelijk') or [];o=max(0,1-len(v)/3);p=1 if k.get('doorsturen') else 0
        u.append({**k,'blijft':round(b*100),'cijfer':round(1+4.5*b+1.5*s+1.5*o+1.5*p,1)})
    c=round(sum(x['cijfer'] for x in u)/len(u),1);kr=[round(100*sum(x.get('weg') is None or float(x['weg'])>t for x in u)/len(u)) for t in range(0,int(L)+1,3)]
    j={'cijfer':c,'lengte':L,'kromme':kr,'kijkers':u};json.dump(j,open(D+'/oordeel.json','w'),ensure_ascii=False,indent=1);print(json.dumps({'cijfer':c,'kromme':kr,'per_kijker':[(x.get('wie'),x['cijfer'],x.get('weg')) for x in u]},ensure_ascii=False))
ARENA=('soort','hook','flits','raad','gok','slot','slotTitel')
def arena():# drie openingen naast elkaar, daarna kiest het testpubliek er een
    a=v.get('arena') or {}
    if sorted(a)!=['A','B','C']:sys.exit('FOUT: "arena" moet precies A, B en C hebben')
    if len({x.get('soort') for x in a.values()})<3 or len({x.get('hook') for x in a.values()})<3:sys.exit('FOUT: de drie openingen moeten echt verschillen (soort en hook)')
    if len(sys.argv)>4 and sys.argv[3]=='kies':
        w=sys.argv[4];c=json.loads(sys.argv[5]) if len(sys.argv)>5 else {}
        if w not in a:sys.exit('FOUT: kies A, B of C')
        if c and c.get(w,0)<max(c.values()):sys.exit('FOUT: de winnaar heeft niet het hoogste cijfer')
        v.update({k:x for k,x in a[w].items() if k in ARENA and k!='soort'});v['arenaUitslag']={'winnaar':w,'openingen':[{'letter':k,'soort':a[k]['soort'],'hook':a[k]['hook'],'cijfer':c.get(k)} for k in 'ABC']}
        json.dump(v,open(D+'/video.json','w'));print('GEKOZEN',w,a[w]['hook']);return
    fouten=0;delen=[]
    for k in 'ABC':
        T=f'{D}/arena_{k}';os.makedirs(T,exist_ok=True);x={**v,**{q:y for q,y in a[k].items() if q!='soort'}};x.pop('arena');json.dump(x,open(T+'/video.json','w'))
        q=subprocess.run([sys.executable,R+'/render.py',T,'opening'],capture_output=True,text=True);print(k,a[k]['soort']+':',q.stdout.strip().replace('\n',' | ')[:500]);fouten+=q.returncode!=0 or 'fouten: []' not in q.stdout;delen.append(T+'/opening.jpg')
    if fouten:sys.exit('FOUT: los eerst de meldingen hierboven op')
    f=''.join(f"[{i}]scale=1200:-2,pad=iw:ih+56:0:56:0x12211f,drawtext=text={k}:fontsize=44:fontcolor=white:x=14:y=8[{k}];" for i,k in enumerate('ABC'))
    for g in(f,re.sub(r',drawtext=[^\[]+','',f)):
        if subprocess.run(['ffmpeg','-v','error','-y',*sum((['-i',x] for x in delen),[]),'-filter_complex',g+'[A][B][C]vstack=3','-frames:v','1',D+'/arena.jpg']).returncode==0:break
    print('arena.jpg klaar: van boven naar onder A, B en C')
if MODE=='veeg':veeg();sys.exit()
if MODE=='arena':arena();sys.exit()
if MODE=='kijk' and 'mp4' in sys.argv:stroken_mp4();sys.exit()
if MODE=='oordeel':oordeel();sys.exit()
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
p0={k:x for k,x in v.items() if k in('titel','hookTitel','hook','flits','raad','gok','items','slot','slotTitel','niche')};p0.update(id='nu',ok=True,keuring='')
db={'huis/state':state,'videos/nu':p0};db.update({'films/'+k:{'naam':k,'json':json.dumps(f)} for k,f in v['films'].items()})
stub='<script>window.DB=%s;window.claude={use:async n=>n==="db"?{doc:p=>({get:async()=>({exists:!!DB[p],data:()=>DB[p]}),set:async()=>{}}),collection:c=>({limit:()=>({get:async()=>({docs:Object.keys(DB).filter(k=>k.startsWith(c+"/")).map(k=>({id:k.split("/")[1],data:()=>DB[k]}))})})})}:null}</script>'%esc(db)
html='<!doctype html><meta charset=utf8><style>@font-face{font-family:Poppins;font-weight:900;src:url(pop.woff2)}</style><body style="margin:0">'+stub+src
def cdn(r):
    m=re.match(r'https://cdn.jsdelivr.net/npm/(.+?)@([\d.]+)/(.*)',r.request.url);f=f'{R}/npm/{m[1]}-{m[2]}/package/{m[3]}'
    if not os.path.exists(f):print('ONTBREEKT',f)
    r.fulfill(path=f,content_type='text/javascript',headers={'access-control-allow-origin':'*'})
B64="let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)"
def browser(p):# past de versie van playwright niet bij de browser op deze computer, neem dan de browser die er wel staat
    import glob
    A=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'];fout=None
    for x in[None]+sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))+[os.environ.get('CHROME_BIN') or '/usr/bin/google-chrome']:
        if x and not os.path.exists(x):continue
        try:return p.chromium.launch(args=A,**({'executable_path':x} if x else {}))
        except Exception as e:fout=e
    raise fout
with sync_playwright() as p:
    b=browser(p);g=b.new_page(viewport={'width':1300,'height':1000});bad=[]
    g.on('pageerror',lambda e:bad.append(str(e)));g.route('https://cdn.jsdelivr.net/**',cdn);base=f'http://127.0.0.1:{srv.server_port}/'
    g.route(base+'h.html',lambda r:r.fulfill(body=html,content_type='text/html'));g.goto(base+'h.html');g.wait_for_timeout(9000)
    if not g.is_enabled('#v3'):sys.exit('Een film is ongeldig of ontbreekt. '+g.inner_text('#vs')+str(bad))
    if g.evaluate("()=>document.getElementById('vo').value")!='nu':print('LET OP: andere video geladen')
    if MODE=='sheet':
        d=g.evaluate("""async()=>{const L=Studio.len(),ts=[];for(let i=0;i<L.length-1;i++){if(typeof L[i][0]!=='number')continue;const a=L[i][1],z=L[i+1][1];for(let k=0;k<8;k++)ts.push(a+(z-a)*(.12+.86*k/7.2))}const o=document.createElement('canvas');o.width=2160;o.height=2400;const x=o.getContext('2d');await new Promise(r=>setTimeout(r,2500));ts.forEach((v,i)=>{Studio.still(v);x.drawImage(document.getElementById('vc'),(i%8)*270,Math.floor(i/8)*480,270,480)});return o.toDataURL('image/jpeg',.88)}""")
        open(D+'/sheet.jpg','wb').write(base64.b64decode(d.split(',')[1]));print('sheet.jpg klaar')
    elif MODE=='kijk':# kijkstroken VOOR het renderen, rechtstreeks uit de studio
        schoon();F=.92# zonder stem schat de studio de tijd te lang; met stem is een video 8% korter
        n,e=g.evaluate("f=>{const e=Studio.len().at(-1)[1]+3.2;return[Math.ceil(e*f/3),e]}",F)
        for k in range(n):
            d=g.evaluate("""async([k,e,f])=>{const o=document.createElement('canvas');o.width=1620;o.height=480;const x=o.getContext('2d');if(!k)await new Promise(r=>setTimeout(r,2500));for(let i=0;i<6;i++){const t=(k*3+i*.5)/f;if(t>=e)break;Studio.still(t+.02);x.drawImage(document.getElementById('vc'),i*270,0,270,480)}return o.toDataURL('image/jpeg',.86)}""",[k,e,F])
            open(f'{D}/kijk/{k+1:02d}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        print(f'kijk/01.jpg tot {n:02d}.jpg klaar, video duurt ongeveer {e*F:.1f} s')
    elif MODE=='plaat':# elk nummer als los plaatje zonder naam of tekst: herkent een vreemde het?
        schoon();ns=g.evaluate("()=>Studio.len().map((l,i,a)=>typeof l[0]==='number'?[l[0],l[1],a[i+1][1]]:null).filter(Boolean)")
        for i,(m,a,z) in enumerate(ns):
            d=g.evaluate("""async([a,z,i])=>{const o=document.createElement('canvas');o.width=1620;o.height=500;const x=o.getContext('2d');if(!i)await new Promise(r=>setTimeout(r,2500));[.3,.6,.9].forEach((q,k)=>{Studio.still(a+(z-a)*q);x.drawImage(document.getElementById('vc'),0,380,1080,1000,k*540,0,540,500)});return o.toDataURL('image/jpeg',.86)}""",[a,z,i])
            open(f'{D}/kijk/plaat{i+1}.jpg','wb').write(base64.b64decode(d.split(',')[1]))
        print('kijk/plaat1.jpg tot plaat5.jpg klaar (plaat1 = nummer 5)')
    elif MODE=='einde':
        d=g.evaluate("""async()=>{const L=Studio.len(),z=L.at(-1)[1],o=document.createElement('canvas');o.width=8*270;o.height=2*480;const x=o.getContext('2d');await new Promise(r=>setTimeout(r,2500));for(let i=0;i<16;i++){Studio.still(z+i*.19);x.drawImage(document.getElementById('vc'),i%8*270,Math.floor(i/8)*480,270,480)}return o.toDataURL('image/jpeg',.88)}""")
        open(D+'/einde.jpg','wb').write(base64.b64decode(d.split(',')[1]));print('einde.jpg klaar')
    elif MODE=='opening':
        d=g.evaluate("""async()=>{const L=Studio.len(),z=L[2][1],o=document.createElement('canvas');o.width=8*270;o.height=3*480;const x=o.getContext('2d');await new Promise(r=>setTimeout(r,2500));for(let i=0;i<24;i++){Studio.still(z*(i+.02)/24);x.drawImage(document.getElementById('vc'),i%8*270,Math.floor(i/8)*480,270,480)}return o.toDataURL('image/jpeg',.88)}""")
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
