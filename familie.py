#!/usr/bin/env python3
"""Fivo zet elke video een vinger van een familielid in (vaste keuze van de baas). Raadt hij fout, dan is die vinger weg.
  python3 familie.py zet <map> <huisdata>    zet de inzet van deze video in <map>/video.json (en laat Fivo goed of fout raden)
  python3 familie.py stand <huisdata>        wie heeft nog hoeveel vingers
De stand wordt NERGENS los opgeschreven maar elke keer nageteld uit het veld `familie` van alle video's in logboek en klaar,
en uit de likes in cijfers: 10 likes binnen 48 uur en precies de vinger uit die video groeit terug. De volgende video vertelt het (een per video).
Zo klopt hij altijd, ook over een jaar, en telt een video die nooit online kwam niet mee."""
import sys,json
from onderwerp import lees,tijd
# id, zoals Fivo het zegt, in beeld, hij of zij, stem (v/m), toonhoogte, kleuren [licht,donker,blos], wat je eraan ziet
FAM=[('mom','my mom','MOM','her','v',1.0,['#ff9ec4','#d9487f'],['wimpers','lippen','oorbellen']),
('dad','my dad','DAD','his','m',.95,['#7db4ff','#2b62c9'],['snor','das']),
('sister','my sister','SISTER','her','v',1.14,['#c9a2ff','#7a43d6'],['wimpers','strik']),
('brother','my brother','BROTHER','his','m',1.12,['#ffb25e','#e0701c'],['koptelefoon']),
('grandma','my grandma','GRANDMA','her','v',.94,['#e6d3f5','#9d7fc0'],['bril','bloem','oorbellen']),
('grandpa','my grandpa','GRANDPA','his','m',.88,['#d7dde6','#8391a5'],['bril','baard']),
('uncle','my uncle','UNCLE','his','m',1.0,['#ff8a73','#c93f2b'],['zonnebril','snor']),
('aunt','my aunt','AUNT','her','v',1.05,['#ffe07a','#d99a12'],['wimpers','lippen','sjaal']),
('cousin','my cousin','COUSIN','his','m',1.18,['#a5e65f','#5a9e1f'],['sproeten','pleister']),
('niece','my niece','NIECE','her','v',1.2,['#ffc2dd','#e0679f'],['strik','sproeten']),
('greatgrandpa','my great grandpa','GREAT GRANDPA','his','m',.84,['#efe7d6','#a8997a'],['baard','monocle']),
('twin','my evil twin','EVIL TWIN','his','m',1.08,['#5b6478','#262c3c'],['boos','sik']),
# de familie is op: vrienden en andere bekenden
('bestfriend','my best friend','BEST FRIEND','his','m',1.1,['#5fd0ff','#1583b8'],['koptelefoon','sproeten']),
('neighbor','my neighbor','NEIGHBOR','his','m',.98,['#c7a07a','#83582f'],['snor','bril']),
('teacher','my teacher','TEACHER','her','v',.98,['#9fd8b4','#3c8a5c'],['bril','bloem']),
('pizzaguy','the pizza guy','PIZZA GUY','his','m',1.1,['#ff7468','#bd2430'],['snor','das']),
('barber','my barber','BARBER','his','m',1.0,['#9be0e6','#2f8f9c'],['krulsnor']),
('coach','my coach','COACH','his','m',.93,['#ffd05c','#c77f0a'],['zweetband','snor']),
('dentist','my dentist','DENTIST','her','v',1.02,['#dff3ff','#7fb3cf'],['mondkap','wimpers']),
('busdriver','the bus driver','BUS DRIVER','his','m',.92,['#8f9be8','#4450a8'],['zonnebril','das']),
('gamer','my gamer buddy','GAMER BUDDY','his','m',1.15,['#8dff9e','#1ea54b'],['koptelefoon','bril']),
('librarian','the librarian','LIBRARIAN','her','v',.96,['#d8b7a0','#93604a'],['bril','bloem','oorbellen']),
('rockstar','my rock star friend','ROCK STAR','his','m',1.0,['#b06cff','#5a1fa8'],['zonnebril','oorbellen','sik']),
('boss','my boss','BOSS','his','m',.9,['#b8c0c8','#59636e'],['monocle','das','snor'])]
WIE={f[0]:f for f in FAM}
FOUT=[1,0,1,1,0,1,1,1,0,1,0,1]# 8 van de 12 keer fout; vast, zodat hij niet te vaak wint en nooit te voorspellen lijkt
TEL=['no','one','two','three','four','five']
LIKES,UREN=10,48# zoveel likes binnen zoveel uur na het posten redt de vinger die in die video verloren ging
def verleden(d,niet=None):# elke video met een inzet, op volgorde van online komen; wat nog klaarstaat komt daarna
    L,K=lees(d,'logboek'),lees(d,'klaar');g=lambda x:(x.get('familie') or {}).get('id') in WIE
    on=sorted((x.get('geupload') or x.get('gemaakt_op') or '',i,x['familie']) for i,x in L.items() if x.get('youtube_id') and g(x) and i!=niet)
    st=sorted((x.get('gemaakt_op') or '',i,x['familie']) for i,x in K.items() if not L.get(i,{}).get('youtube_id') and g(x) and i!=niet)
    return on+st
def gehaald(d):# video's waarvan een meting BINNEN 48 uur na het posten 10 likes of meer laat zien. Geen of te late meting = niet bewezen, dus niet gered
    C=[(tijd(c.get('op')),c.get('videos') or {}) for c in lees(d,'cijfers').values()];R=set()
    for i,x in lees(d,'logboek').items():
        p=tijd(x.get('openbaar_om') or x.get('geupload'));y=x.get('youtube_id')
        if not p or not y:continue
        for t,V in C:
            n=(V.get(y) or {}).get('likes') if isinstance(V.get(y),dict) else None
            if t and isinstance(n,(int,float)) and n>=LIKES and 0<=(t-p).total_seconds()<=UREN*3600:R.add(i)
    return R
def kies(mist,gered=None):# de vinger die op het spel staat: de buitenste die er nog is, en liever niet de vinger die net gered is
    er=[i for i in range(5) if i not in mist];return max([i for i in er if i!=gered] or er)
def naspelen(d,niet=None):# speelt alle video's na. mist = per persoon {vinger: video waarin hij verloren ging}; wacht = gered door kijkers, maar nog niet verteld
    E=verleden(d,niet);mist={f[0]:{} for f in FAM};ronde=0;op=lambda:all(len(m)>4 for m in mist.values());waar={}
    def terug(v):# precies die ene vinger, en alleen als hij nog weg is
        k,i=waar.get(v,(None,None))
        if k and mist[k].get(i)==v:del mist[k][i];return i
    for _,v,f in E:
        g=terug(f['gered']) if f.get('gered') else None
        if op():mist={k:{} for k in mist};ronde+=1# iedereen op: alle vingers groeien terug en we beginnen opnieuw bij mama
        if f.get('fout') and len(mist[f['id']])<5:i=kies(mist[f['id']],g);mist[f['id']][i]=v;waar[v]=(f['id'],i)
    G=gehaald(d);wacht=[v for _,v,_ in E if v in G and v in waar and mist[waar[v][0]].get(waar[v][1])==v]
    if op() and not wacht:mist={k:{} for k in mist};ronde+=1
    return E,mist,ronde,wacht,waar
def stand(d,niet=None):# de echte stand: ook geredde vingers waar Fivo nog niets over zei zijn terug
    E,mist,ronde,wacht,waar=naspelen(d,niet)
    for v in wacht:del mist[waar[v][0]][waar[v][1]]
    over={k:5-len(m) for k,m in mist.items()};return E,over,next(k for k in over if over[k]),ronde,wacht
def inzet(d,niet=None):
    E,mist,ronde,wacht,waar=naspelen(d,niet);n=len(E);red=wacht[0] if wacht else None;glans=None
    if red:nu,glans=waar[red];del mist[nu][glans]# een redding per video, de oudste eerst; dat familielid staat dan ook in beeld
    over={k:5-len(m) for k,m in mist.items()}
    if not red:nu=next(k for k in over if over[k])
    i,zegt,beeld,hh,st,hoog,kl,acc=WIE[nu];o=over[nu];fout=bool(FOUT[n%len(FOUT)]);vorige=E[-1][2]['id'] if E else None;nieuw=vorige!=nu
    kort=zegt.split(' ',1)[1];kort=kort.capitalize() if i in('mom','dad','grandma','grandpa') else kort
    van='mi '+zegt[3:]+"'s" if zegt.startswith('my ') else zegt+"'s"
    if red:# hooguit 5 woorden voor de redding, en nooit een aantal likes
        wie=kort.lower() if i in('mom','dad','grandma','grandpa','greatgrandpa') else 'mi '+zegt[3:] if zegt.startswith('my ') else 'di '+zegt[4:]
        tekst=f"You saved {wie}'s finger!" if len(wie.split())<3 else f"You saved {hh} finger!"
        tekst+=' Mi bet it again!' if o==1 else ' Mi bet one more!'
    elif ronde and nieuw and i==FAM[0][0]:tekst='Dem grew back! Mi bet '+van+' finger!'
    elif nieuw and vorige and not over[vorige]:tekst=f"New hand! Mi bet {van} finger!"
    elif o==1:tekst=f"Mi bet {van} last finger!"
    else:tekst=[f"Mi bet {van} finger!",f"And mi bet {van} finger, man!",f"Mi bet {van} finger pon it!"][n%3]
    wint=['Mi was right! Di finger is safe!','Yeah man! Mi was right! Finger saved!','Big up! Mi was right again!'][n%3]
    mis=[f'Mi was wrong! Sorry, {kort}!',f'Lawd! Mi was wrong! Bye, finger!',f'Mi wrong again! Run, {kort}!' if n and E[-1][2].get('fout') else f'Mi was wrong! Run, {kort}!'][n%3]
    return {**({'gered':red,'glans':glans} if red else {}),'mist':sorted(mist[i]),'vinger':kies(mist[i],glans),'id':i,'beeld':beeld,'over':o,'fout':fout,'inzet':tekst,'vonnis':mis if fout else wint,'gil':['No, no, no, man!','Wait, wait, wait!','Not mi finger!'][n%3],'stem':'af_heart' if st=='v' else 'bm_george','hoog':hoog,'kleur':kl,'acc':acc,
        'slot':(['Like and subscribe to save a finger!','Like and subscribe! Save di fingers!','Like and subscribe, or more fingers go!'][n%3] if fout else 'Big up! Like and subscribe!')}
def raadt(q,fout):# Fivo's gok hoort bij de uitslag: fout = hij noemt het verkeerde antwoord
    k=('b' if q['goed']=='a' else 'a') if fout else q['goed'];ander=q['b' if k=='a' else 'a'];w=lambda s:''.join(c for c in s.lower() if c.isalnum() or c==' ').split()
    m=q.get('mee') or ''
    if not w(q[k])[-1:] or w(q[k])[-1] not in w(m) or w(ander)[-1:] and w(ander)[-1] in w(m) or len(w(m))>5:m=f'Mi say {q[k]}!'
    q['mee']=m
def pas_toe(v,f):
    v['familie']=f
    for q in [v.get('gok')]+[(v.get('arena') or {}).get(k,{}).get('gok') for k in 'ABC']:
        if q and q.get('goed') in('a','b'):raadt(q,f['fout'])
    return v
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['zet'] and len(a)==3:
        p=a[1].rstrip('/')+'/video.json';v=json.load(open(p));f=inzet(a[2],a[1].rstrip('/').split('/')[-1]);pas_toe(v,f);json.dump(v,open(p,'w'),ensure_ascii=False)
        print(f"INZET: {f['beeld']}, nog {f['over']} vinger(s). Fivo raadt {'FOUT' if f['fout'] else 'GOED'}: \"{v['gok']['mee']} {f['inzet']}\"");print('BEWAAR in klaar/<id>:',json.dumps({'familie':{k:f[k] for k in('id','over','fout','gered') if k in f}}))
    elif a[:1]==['stand'] and len(a)==2:
        E,over,nu,r,w=stand(a[1]);print(f'{len(E)} video\'s met een inzet, ronde {r+1}, nu aan de beurt: {nu}');print(', '.join(f'{k} {v}' for k,v in over.items()));print('gered door kijkers, Fivo vertelt het nog:',', '.join(w) or 'niets')
    else:sys.exit(__doc__)
