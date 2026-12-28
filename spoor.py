#!/usr/bin/env python3
"""Het spoor: wat er achter de schermen gebeurt, zodat de baas kan meekijken.
  python3 spoor.py begin <niche> <id> [ronde|voorbeeld|proef]   nieuw spoor (het oude gaat weg)
  python3 spoor.py stap "<wat Claude deed>" ["<uitkomst>"]        een regel van Claude zelf
Gemini-regels komen vanzelf uit gemini.py, bij elke echte aanvraag. Schrijf ze nooit met de hand.
Na elke regel staat het hele spoor in spoor.json: zet dat bestand met file_path in live/spoor-<NICHE>."""
import sys,os,json,re,io,threading,contextlib,datetime
R=os.path.dirname(os.path.abspath(__file__));RUW=R+'/spoor.jsonl';UIT=R+'/spoor.json';slot=threading.Lock()
nu=lambda:datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def log(wie,wat,uitkomst='',**meer):
    try:
        with slot:
            open(RUW,'a').write(json.dumps({'op':nu(),'wie':wie,'wat':str(wat)[:140],'uitkomst':str(uitkomst)[:2500],**meer},ensure_ascii=False)+'\n');maak()
    except Exception as e:print('spoor lukte niet:',str(e)[:100])# meekijken mag het werk nooit stoppen
def maak():
    r=[json.loads(l) for l in open(RUW)];kop=r[0] if r and r[0].get('begin') else {};s=[x for x in r if not x.get('begin')];g=[x for x in s if x['wie']=='Gemini']
    json.dump({'begon':kop.get('op') or (s[0]['op'] if s else nu()),'op':nu(),'video':kop.get('id',''),'soort':kop.get('soort','ronde'),'gemini':{'beurten':len(g),'gelukt':sum(bool(x.get('ok')) for x in g),'tokens_in':sum(x.get('in',0) for x in g),'tokens_uit':sum(x.get('uit',0) for x in g)},'stappen':s[-80:]},open(UIT,'w'),ensure_ascii=False)
def net(t):# json-regels leesbaar maken
    def plat(o,d=0):
        if isinstance(o,dict):return '\n'.join('  '*d+f'{k}: '+(('\n' if isinstance(v,(dict,list)) else '')+plat(v,d+1)) for k,v in o.items() if v not in(None,'',[]))
        if isinstance(o,list):return '\n'.join(('  '*d+'- '+plat(x,d+1).strip()) for x in o)
        return str(o)
    try:return plat(json.loads(t))
    except ValueError:return t
@contextlib.contextmanager
def meeschrijven(wat):# alles wat een script print, komt ook in het spoor
    b=io.StringIO();echt=sys.stdout
    class T:
        def write(s,x):echt.write(x);b.write(x)
        def flush(s):echt.flush()
    sys.stdout=T();ok=True;t=''
    try:yield
    except SystemExit as e:
        ok=not e.code;t='' if e.code in(None,0) or isinstance(e.code,int) else str(e.code);raise
    except Exception as e:ok=False;t=f'{type(e).__name__}: {str(e)[:300]}';raise
    finally:sys.stdout=echt;log('Uitslag',wat,(net(b.getvalue().strip())+'\n'+t).strip(),ok=ok)
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a) in(3,4) and a[0]=='begin':
        open(RUW,'w').write(json.dumps({'begin':True,'op':nu(),'niche':a[1],'id':a[2],'soort':a[3] if len(a)>3 else 'ronde'})+'\n');maak();print('spoor.json klaar')
    elif len(a) in(2,3) and a[0]=='stap':log('Claude',a[1],a[2] if len(a)>2 else '',ok=True)
    else:sys.exit(__doc__)
