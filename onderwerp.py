#!/usr/bin/env python3
"""Waar gaat de volgende video over? Vaste keuze van de baas: kijk wat bij ons goed liep, en maak iets wat daarop lijkt.
  python3 onderwerp.py kies <huisdata>   de winnaar waar de volgende video een broertje van wordt
  python3 onderwerp.py lijst <huisdata>          alle video's: goed, gewoon, zwak of te vers
  python3 onderwerp.py titels <huisdata>         titeltest: titels met en zonder Ranking naast elkaar
Rekent elke keer opnieuw uit logboek, videos en cijfers, dus een nieuwe upload of nieuwe cijfers tellen vanzelf mee."""
import sys,json,glob,os,datetime,statistics
RIJP=24      # uren online voordat de weergaven iets zeggen
VENSTER=20   # vergeleken wordt met onze laatste 20 rijpe video's, dus de lat groeit mee met het kanaal
GOED,ZWAK=1.0,.6
def lees(d,m):
    o={}
    for f in glob.glob(f'{d}/**/{m}/*.json',recursive=True):
        j=json.load(open(f))
        for i,x in ([(os.path.basename(f)[:-5],j)] if isinstance(j,dict) else [(str(q.get('id','')).split('/')[-1],q) for q in j if isinstance(q,dict)]):
            o[i]=x['data'] if isinstance(x.get('data'),dict) else x
    return o
def tijd(s):
    try:t=datetime.datetime.fromisoformat(str(s).replace('Z','+00:00'))
    except ValueError:return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)
def naam(t):return t.split('| Top 5')[-1].strip() if '| Top 5' in t else t
def meten(d,nu=None):
    V,L,C,K=(lees(d,m) for m in('videos','logboek','cijfers','klaar'));nu=nu or datetime.datetime.now(datetime.timezone.utc);kijk={};extra={}
    for c in sorted(C.values(),key=lambda c:str(c.get('op'))):
        for y,x in(c.get('videos') or {}).items():
            if not isinstance(x,dict):continue
            if isinstance(x.get('views'),(int,float)):kijk[y]=max(kijk.get(y,0),x['views'])# weergaven gaan alleen omhoog
            for k in('blijft','afgekeken'):
                if isinstance(x.get(k),(int,float)):extra.setdefault(y,{})[k]=x[k]
    R=[]
    for i,x in {**{k:q for k,q in K.items() if k not in L},**L}.items():
        its=V.get(i,{}).get('items') or []
        if not x.get('titel') or x.get('finale') or x.get('vorm','top5')!='top5':continue
        if not any((q.get('fivo') or {}).get('cijfer') for q in its):continue# het verlaten eerste concept, zonder Fivo, telt niet mee
        y=x.get('youtube_id');op=tijd(x.get('openbaar_om') or x.get('geupload') or x.get('gemaakt_op'))
        if op is None or not y and (x.get('soort') or i not in K):continue
        R.append({'id':i,'titel':x['titel'],'over':naam(x['titel']),'op':op,'uren':(nu-op).total_seconds()/3600,'views':kijk.get(y),'items':[q['naam'] for q in its],'vervolg_op':x.get('vervolg_op'),**extra.get(y,{})})
    R.sort(key=lambda r:r['op']);rijp=[r for r in R if r['views'] is not None and r['uren']>=RIJP]
    lat=statistics.median([r['views'] for r in rijp[-VENSTER:]]) if rijp else 0
    hou=[r['blijft'] for r in rijp[-VENSTER:] if r.get('blijft')];houd=statistics.median(hou) if len(hou)>=6 else 0
    for r in R:
        r['keer']=r['oordeel']=None
        if lat and (r in rijp or (r['views'] or 0)>=lat*GOED):# weergaven gaan alleen omhoog: wie nu al boven normaal zit, is al een winnaar# weergaven tellen het zwaarst; blijft hangen telt mee zodra YouTube dat geeft
            k=r['views']/lat;r['keer']=round(k*.7+(r['blijft']/houd)*.3 if houd and r.get('blijft') else k,2)
            r['oordeel']='goed' if r['keer']>=GOED else 'zwak' if r['keer']<ZWAK else 'gewoon'
        else:r['oordeel']='te vers'
    return R,lat
def reeksen(R):# een vervolg hoort bij dezelfde reeks als zijn voorbeeld
    ouder={r['id']:r['vervolg_op'] for r in R}
    def wortel(i,n=0):return wortel(ouder[i],n+1) if ouder.get(i) and ouder[i] in ouder and n<99 else i
    S={}
    for r in R:S.setdefault(wortel(r['id']),[]).append(r)
    return S
def dagvan(t):# de Nederlandse dag
    from zoneinfo import ZoneInfo
    return t.astimezone(ZoneInfo('Europe/Amsterdam')).date()
def rangorde(d,nu=None):# alle reeksen van het hele kanaal, beste eerst
    nu=nu or datetime.datetime.now(datetime.timezone.utc);R,lat=meten(d,nu);S=[];laatste=[r['id'] for r in R][-4:]
    for w,rij in reeksen(R).items():
        m=[r for r in rij if r['keer'] is not None]
        if not m:continue
        cijfer=m[-1]['keer'] if len(m)==1 else .6*m[-1]['keer']+.4*sum(r['keer'] for r in m[:-1])/(len(m)-1)# de nieuwste video zegt het meest
        op=len(m)>1 and m[-1]['oordeel']==m[-2]['oordeel']=='zwak'# twee keer zwak achter elkaar: deze reeks is uitgewerkt
        rust=.8**sum(r['id'] in laatste for r in rij if r['id']!=w)# niet steeds hetzelfde achter elkaar
        beste=max(m,key=lambda r:r['keer'])
        S.append({'reeks':w,'cijfer':round(cijfer,3),'telt':0 if op else round(cijfer*rust,3),'vandaag':any(r['vervolg_op'] and dagvan(r['op'])==dagvan(nu) for r in rij),'voorbeeld':beste,'gedaan':[r['over'] for r in rij]})
    S.sort(key=lambda s:(s['vandaag'],-s['telt']));return S,R,lat
def kies(d,nu=None):# de beste reeks die vandaag nog niet aan de beurt was, zodat de rondes van een dag elk een andere winnaar pakken
    S,R,lat=rangorde(d,nu);S=[s for s in S if s['telt']>0];goed=[s for s in S if s['cijfer']>=GOED and not s['vandaag']] or [s for s in S if s['cijfer']>=.85 and not s['vandaag']] or [s for s in S if s['cijfer']>=GOED]# liever iets wat bijna goed liep dan twee keer op een dag hetzelfde
    return {'keuze':(goed or S or [None])[0],'zwak':[r['over'] for r in R if r['oordeel']=='zwak'][-8:],'goed':[r['over'] for r in sorted(R,key=lambda r:-(r['keer'] or 0)) if r['oordeel']=='goed'][:5],'lat':lat}
def wens(k):# de opdracht voor de denker; geen aantallen erin
    p=k['keuze']
    if not p:return ''
    v=p['voorbeeld']
    return f"""OUR WINNER: "Top 5 {v['over']}" ({v['titel']}), with {', '.join(v['items'])}. Viewers liked this one more than our normal video.
FORMAT, fixed choice of the boss: every video is now a Top 5 of WORLD RECORDS, and the topic always ends with "world records".
Every topic must be a close brother or sister of this winner: same world and same feeling, now as world records. Examples: "weirdest roads" did well, so next is "craziest road world records"; "craziest eating world records" did well, so next is "biggest food world records". A viewer who liked the winner must see at once that this is more of the same.
Already made in this family, do not repeat: {' / '.join(p['gedaan'])}.
These did badly, stay away from this kind of topic: {' / '.join(k['zwak']) or 'none yet'}.
Never use an item from the winner again: all five must be new."""
def waarom(k):
    p=k['keuze'];v=p and p['voorbeeld']
    return f"Lijkt op '{v['over']}', want die liep goed ({v['views']:.0f} weergaven, {str(v['keer']).replace('.',',')} keer onze normale video)." if p else 'Nog geen eigen video met genoeg cijfers.'
# ---------- titeltest: om en om een titel met en zonder Ranking. Loopt zolang de afspraak met id titeltest1 in huis/state.a staat ----------
PER=4        # video's per soort
def titelrij(d):# alleen automatische video's in de vorm van nu (wereldrecords), anders vergelijk je twee dingen tegelijk; wat de baas zelf vroeg telt niet mee
    doel=lees(d,'huis').get('doel',{}).get('opdracht');return {i:x for i,x in {**lees(d,'klaar'),**lees(d,'logboek')}.items() if x.get('titelsoort') in('ranking','gewoon') and 'world record' in x.get('titel','').lower() and x.get('opdracht') in(None,doel) and x.get('vorm','top5')=='top5' and not x.get('finale')}
def titelsoort(d):# welke soort titel is nu aan de beurt; None = geen test (meer)
    if not any(q.get('id')=='titeltest1' for q in lees(d,'huis').get('state',{}).get('a',[])):return None
    n=[x['titelsoort'] for x in titelrij(d).values()];r,w=n.count('ranking'),n.count('gewoon')
    return None if min(r,w)>=PER else 'ranking' if r<=w else 'gewoon'
def titels(d):# per video de eerste meting na minstens 48 uur, dan heeft elke video even lang gehad
    C=sorted(lees(d,'cijfers').values(),key=lambda c:str(c.get('op')));T=titelrij(d)
    for s in('ranking','gewoon'):
        G=[];H=[];print(s.upper())
        for i,x in sorted(T.items()):
            if x['titelsoort']!=s:continue
            t=tijd(x.get('openbaar_om') or x.get('geupload'));m=[(c['videos'][x['youtube_id']],(tijd(c.get('op'))-t).total_seconds()/3600) for c in C if t and tijd(c.get('op')) and isinstance((c.get('videos') or {}).get(x.get('youtube_id')),dict)]
            w=next(((q['views'],u) for q,u in m if u>=48 and isinstance(q.get('views'),(int,float))),None);b=next((q['blijft'] for q,_ in reversed(m) if isinstance(q.get('blijft'),(int,float))),None)
            if w:G.append(w[0])
            if b is not None:H.append(b)
            print(f"  {x['titel']}: "+(f"{w[0]:.0f} weergaven na {w[1]:.0f} uur" if w else 'nog geen meting na 48 uur')+(f', blijft hangen {b}%' if b is not None else ''))
        print(f"  samen: {len(G)} van {PER} gemeten"+(f", midden {statistics.median(G):.0f} weergaven" if G else '')+(f", blijft hangen midden {statistics.median(H)}% ({len(H)} video's)" if H else ''))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['kies'] and len(a) in(2,3):# een derde woord (het rondenummer) mag, maar doet niets
        k=kies(a[1]);print(waarom(k));print(wens(k));print('VERVOLG_OP:',k['keuze']['voorbeeld']['id'] if k['keuze'] else None);print('TITELSOORT:',titelsoort(a[1]))
    elif a[:1]==['titels'] and len(a)==2:titels(a[1])
    elif a[:1]==['lijst'] and len(a)==2:
        R,lat=meten(a[1]);print('normaal:',lat)
        for r in sorted(R,key=lambda r:-(r['keer'] or 0)):print(f"{r['oordeel']:8} {r['keer'] or '-':>5} {r['views'] or 0:>7} {r['over']}"+(f" (vervolg op {r['vervolg_op']})" if r['vervolg_op'] else ''))
    else:sys.exit(__doc__)
