"""Tekendoos: kant-en-klare onderdelen voor films. Gebruik dit eerst, teken zelf alleen het onderwerp van het nummer.
from teken import *   (vanuit videos/<id>: import sys;sys.path.insert(0,'.'))
Alle voorwerpen staan met hun voet op x,y. m = maat (1 = gewoon). Kleuren als '#rrggbb'."""
import json,math,random
def L(i,*c,h=0):
    n=len(c)-1
    return f"<linearGradient id='{i}' "+("x1='0' y1='0' x2='1' y2='0'" if h else "x2='0' y2='1'")+">"+''.join(f"<stop offset='{k/n:.2f}' stop-color='{x}'/>" for k,x in enumerate(c))+"</linearGradient>"
def R(i,*c,cx=.38,cy=.3,r=.8):
    n=len(c)-1
    return f"<radialGradient id='{i}' cx='{cx}' cy='{cy}' r='{r}'>"+''.join(f"<stop offset='{k/n:.2f}' stop-color='{x}'/>" for k,x in enumerate(c))+"</radialGradient>"
def D(g,b):return "<defs>"+g+"</defs>"+b
def dec(i,d,svg,shots=None):return {"id":i,"diepte":d,"shots":shots,"svg":svg}
def deel(i,o,x,y,svg,leven="stil",kracht=0,fase=0):return {"id":i,"ouder":o,"x":x,"y":y,"leven":leven,"kracht":kracht,"fase":fase,"svg":svg}
def fx(s,t,x,y,maat=1,duur=.5,kleur="#ffffff",x2=0,y2=0,volg=""):return {"soort":s,"t":t,"x":x,"y":y,"x2":x2,"y2":y2,"maat":maat,"duur":duur,"kleur":kleur,"volg":volg}
def shot(bij,cam,anim,f=(),kracht=None,kreet=None):
    return {"bij":bij,"camera":cam,"anim":anim,"kracht":kracht or {},"fx":list(f),"kreet":{"t":kreet[0],"tekst":kreet[1]} if kreet else None}
def k(t,dx=0,dy=0,g=0,sx=1,sy=1,z=1):return [t,dx,dy,g,sx,sy,z]
def film(lucht,deel_,decor,delen,shots):return {"lucht":lucht,"deeltjes":deel_,"decor":decor,"delen":delen,"shots":shots}
def heuvel(y,a,seed,stap=200):
    r=random.Random(seed);p=f"M-1000 {y}";x=-1000
    while x<1000:p+=f"C{x+stap*.3:.0f} {y-r.random()*a:.0f} {x+stap*.7:.0f} {y-r.random()*a:.0f} {x+stap} {y-(r.random()*a*.4 if x+stap<1000 else 0):.0f}";x+=stap
    return p
def pijn(x,y,h,c):
    return ''.join(f"<path d='M{x-h*(.13+.06*n):.0f} {y-h*(.75-.25*n):.0f}L{x} {y-h*(1-.2*n):.0f}L{x+h*(.13+.06*n):.0f} {y-h*(.75-.25*n):.0f}Z' fill='{c}'/>" for n in range(4))

P=lambda x,y,m,b,sp=1:f"<g transform='translate({x} {y}) scale({m*sp:.3f} {m:.3f})'>{b}</g>"
def mens(i,x,y,kl='#2f7ab8',br='#33404a',h=150,ouder='',huid='#c99a78',haar='#33261f'):
    """lopend mens als 3 delen (benen stappen vanzelf)"""
    s=h/150;g=lambda b:P(x,y,s,b)
    return [deel(i+'b1',i,x,y-70*s,g(f"<path d='M-14 -74H2L4 -6H16V0H-12Z' fill='{br}'/>"),'stap',1.5,0),deel(i+'b2',i,x,y-70*s,g("<path d='M-2 -74H14L16 -6H28V0H2Z' fill='#1e2830'/>"),'stap',1.5,3.14),
     deel(i,ouder,x,y,g(f"<path d='M-20 -128C-18 -136 18 -136 20 -128L18 -66H-18Z' fill='{kl}'/><path d='M-20 -128C-30 -110 -30 -88 -24 -70L-16 -72C-18 -92 -16 -106 -12 -118ZM18 -126C30 -108 32 -90 28 -70L20 -70C20 -90 16 -104 12 -116Z' fill='{kl}'/><circle cy='-150' r='16' fill='{huid}'/><path d='M-17 -150C-18 -172 18 -172 17 -152C8 -160 -6 -160 -17 -150Z' fill='{haar}'/>"))]
def auto(x,y,kl='#d8392f',m=1,links=0):
    """auto van opzij, 220 breed, neus rechts (links=1: neus links)"""
    return P(x,y,m,D(L('au','#ffffff',kl,kl,'#2a1c1c')+L('ar','#d9f1fb','#5f8fa6'),f"<ellipse cx='0' cy='2' rx='112' ry='9' fill='#000' opacity='.22'/><path d='M-108 -18C-112 -44 -100 -52 -66 -56C-44 -84 -30 -92 6 -92C40 -92 54 -78 72 -56C98 -52 110 -44 110 -18Z' fill='{kl}'/><path d='M-108 -18C-112 -44 -100 -52 -66 -56H72C98 -52 110 -44 110 -18Z' fill='#000' opacity='.12'/><path d='M-56 -58C-40 -78 -28 -84 -4 -84V-58ZM6 -84C34 -84 46 -74 60 -58H6Z' fill='url(#ar)'/><path d='M-98 -44C-60 -52 60 -52 100 -44' stroke='#fff' stroke-width='4' opacity='.55' fill='none'/><rect x='98' y='-42' width='12' height='10' rx='4' fill='#ffe9a3'/><rect x='-110' y='-42' width='9' height='10' rx='3' fill='#ff6b5b'/>")+''.join(f"<circle cx='{c}' cy='-16' r='20' fill='#1f2429'/><circle cx='{c}' cy='-16' r='9' fill='#b9c3cb'/>" for c in(-62,62)),-1 if links else 1)
def boot(x,y,kl='#e4572e',m=1):
    """zeilboot, waterlijn op y"""
    return P(x,y,m,f"<path d='M-6 -40V-270' stroke='#7a4f2c' stroke-width='9'/><path d='M2 -262C70 -190 92 -110 96 -56H2Z' fill='#fff'/><path d='M-14 -240C-60 -180 -78 -110 -84 -56H-14Z' fill='{kl}'/><path d='M-130 -44H140C128 -8 108 10 80 14H-80C-106 8 -122 -14 -130 -44Z' fill='#fbfbf7'/><path d='M-122 -22H132' stroke='{kl}' stroke-width='9'/><path d='M-96 0C-60 16 60 16 100 0L80 14H-80Z' fill='#000' opacity='.18'/>")
def wolk(x,y,m=1,c='#ffffff',o=.88):return P(x,y,m,f"<path d='M-150 40C-190 40 -190 -20 -140 -20C-130 -80 -40 -90 -20 -40C20 -80 100 -50 90 0C140 0 140 40 100 40Z' fill='{c}' opacity='{o}'/>")
def wolkrand(y,n,r0,r1,c1,c2,c3,seed):
    """dikke wolkenbank over de hele breedte, licht van boven"""
    u=random.Random(seed);p=[(int(-1000+2000*i/n)+u.randint(-20,20),y+u.randint(-30,30),u.randint(r0,r1)) for i in range(n+1)]
    return ''.join(f"<circle cx='{x+a*r:.0f}' cy='{Y+b*r:.0f}' r='{r*q:.0f}' fill='{c}'/>" for a,b,q,c in((0,.1,1,c2),(-.12,-.08,.84,c1),(-.3,-.3,.42,c3)) for x,Y,r in p)
def boom(x,y,m=1,c='#3f8f4f',c2='#2b6b3c',c3='#6cc070'):return P(x,y,m,f"<path d='M-12 0L-8 -120H10L16 0Z' fill='#7a4f2c'/><circle cx='-44' cy='-140' r='58' fill='{c2}'/><circle cx='46' cy='-146' r='60' fill='{c2}'/><circle cx='0' cy='-190' r='74' fill='{c}'/><circle cx='-24' cy='-212' r='34' fill='{c3}' opacity='.8'/>")
def den(x,y,h=300,c='#2f6b4a'):return pijn(x,y,h,c)
def struik(x,y,m=1,c='#3f8f4f',c3='#6cc070'):return P(x,y,m,f"<circle cx='-46' cy='-30' r='40' fill='{c}'/><circle cx='44' cy='-32' r='42' fill='{c}'/><circle cx='0' cy='-52' r='52' fill='{c}'/><circle cx='-14' cy='-68' r='22' fill='{c3}' opacity='.8'/>")
def rots(x,y,m=1,c='#8d8f98',c2='#5e606b',c3='#b9bbc4'):return P(x,y,m,f"<path d='M-120 0L-96 -70L-30 -112L50 -96L104 -44L122 0Z' fill='{c}'/><path d='M-30 -112L50 -96L26 -50L-44 -58Z' fill='{c3}'/><path d='M26 -50L50 -96L104 -44L122 0H40Z' fill='{c2}'/>")
def gras(y,seed=1,c='#4c9a4a',c2='#2f6f38',n=120):
    """grasgrond over de hele breedte met sprieten"""
    u=random.Random(seed);return D(L('gr',c,c2),f"<path d='{heuvel(y,26,seed)}V1400H-1000Z' fill='url(#gr)'/>")+''.join(f"<path d='M{x} {y+6}q{u.randint(-8,8)} -{u.randint(18,40)} {u.randint(-12,12)} -{u.randint(30,60)}' stroke='{c}' stroke-width='6' fill='none' stroke-linecap='round'/>" for x in (u.randint(-1000,1000) for _ in range(n)))
def water(y,c='#2fa7c9',c2='#0b3f66',seed=1):
    """water vanaf y tot onderaan, met lichtstrepen"""
    u=random.Random(seed);return D(L('wa',c,c2),f"<rect x='-1000' y='{y}' width='2000' height='{1400-y}' fill='url(#wa)'/><rect x='-1000' y='{y}' width='2000' height='7' fill='#fff' opacity='.6'/>")+''.join(f"<path d='M{u.randint(-980,900)} {y+u.randint(30,700)}h{u.randint(40,150)}' stroke='#fff' stroke-width='6' stroke-linecap='round' opacity='.18'/>" for _ in range(40))
def berg(y,a,c1,c2,seed=1,sneeuw=1):
    q=random.Random(seed);p=[(-1000+i*125,int(y-(a*(.6+.4*q.random()) if i%2 else a*.15*q.random()))) for i in range(17)]
    return D(L('be',c1,c2),"<path d='M"+'L'.join(f'{x} {v}' for x,v in p)+"L1000 1400H-1000Z' fill='url(#be)'/>")+(''.join(f"<path d='M{x} {v}L{x-46} {v+80}L{x-20} {v+62}L{x} {v+96}L{x+22} {v+58}L{x+50} {v+86}Z' fill='#fff' opacity='.9'/>" for j,(x,v) in enumerate(p) if j%2) if sneeuw else '')
def huis(x,y,b=230,h=250,c='#c98d5b',c2='#ffffff'):
    k=max(1,h//130);return P(x,y,1,f"<path d='M0 0V{-h}h20v-40h30v-40h30v-34h{b-160}v34h30v40h30v40h20V0Z' fill='{c}'/><path d='M0 {-h}h{b}' stroke='{c2}' stroke-width='6' opacity='.5'/>"+''.join(f"<rect x='{34+i*((b-40)//3)}' y='{20-h+j*96}' width='42' height='60' fill='#dcecf4' stroke='{c2}' stroke-width='6'/>" for i in range(3) for j in range(k)))
def weg(y,h=150,c='#555c66'):
    """weg van links naar rechts, bovenrand op y"""
    return D(L('we',c,'#363c44'),f"<rect x='-1000' y='{y}' width='2000' height='{h}' fill='url(#we)'/><path d='M-1000 {y+h/2:.0f}H1000' stroke='#fff' stroke-width='8' stroke-dasharray='70 46' opacity='.85'/><path d='M-1000 {y+4}H1000' stroke='#e9edf1' stroke-width='7'/>")
def vulkaan(x,y,b=900,h=620,c='#7a5a4a',c2='#3a2a28'):return P(x,y,1,D(L('vu',c,c2),f"<path d='M{-b/2:.0f} 0C{-b*.24:.0f} {-h*.2:.0f} {-b*.14:.0f} {-h*.8:.0f} {-b*.1:.0f} {-h}H{b*.1:.0f}C{b*.14:.0f} {-h*.8:.0f} {b*.24:.0f} {-h*.2:.0f} {b/2:.0f} 0Z' fill='url(#vu)'/><ellipse cx='0' cy='{-h}' rx='{b*.1:.0f}' ry='16' fill='#ff7a2f'/>"))
def bewaar(pad,**films):
    """bewaar('videos/<id>/video.json', **{'naam-met-streepje': film(...)}) zet de films in video.json"""
    v=json.load(open(pad));v.setdefault('films',{}).update(films);json.dump(v,open(pad,'w'),ensure_ascii=False);print('films:',{n:f"{len(json.dumps(f))//1000} kB" for n,f in films.items()})
