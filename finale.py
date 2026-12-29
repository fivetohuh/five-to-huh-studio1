#!/usr/bin/env python3
"""Fivo's finale: de gekste vijf van de week tegen elkaar (WERKWIJZE.md, "Fivo's finale").
  python3 finale.py kies <huisdata>   wie doen er mee? hoogste huh-score, 1 per video; bij gelijke score wint de meeste weergaven
<huisdata> heeft de mappen videos, logboek en cijfers, 1 json per document (zie WERKWIJZE.md stap 1).
In maak.py: from finale import anders
  anders(film,[2,0,1],['','three floors','of offices']) = dezelfde tekeningen, andere volgorde van de shots en een omgekeerde camera"""
import sys,json,glob,os,copy,datetime
def lees(d,m):
    o={}
    for f in glob.glob(f'{d}/{m}/*.json'):
        j=json.load(open(f));o[os.path.basename(f)[:-5]]=j['data'] if isinstance(j.get('data'),dict) else j
    return o
def kies(d,vandaag=None,dagen=7):
    V,L,C=(lees(d,m) for m in('videos','logboek','cijfers'));nu=vandaag or datetime.date.today();van=str(nu-datetime.timedelta(days=dagen-1));kijk={};uit=[]
    for c in C.values():
        for y,x in(c.get('videos') or {}).items():
            if x.get('views') is not None:kijk[y]=max(kijk.get(y,0),x['views'])# weergaven gaan alleen omhoog
    oud={x.get('bron') for i,l in L.items() if l.get('finale') for x in V.get(i,{}).get('items',[])}# deed al mee in een finale
    for i,l in L.items():
        if not l.get('youtube_id') or not van<=l.get('dag','')<=str(nu) or l.get('finale') or i not in V:continue
        g=[(x['fivo']['cijfer'],n,x) for n,x in enumerate(V[i].get('items',[])) if (x.get('fivo') or {}).get('cijfer') and x.get('bron') not in oud]
        if g:c,_,x=max(g,key=lambda q:q[:2]);uit.append({'huh':c,'views':kijk.get(l['youtube_id'],0),'video':i,'naam':x['naam'],'soort':x.get('soort'),'oude_zin':x['zin'],'oude_reactie':x['fivo'].get('zegt'),'bron':x.get('bron')})
    return sorted(uit,key=lambda q:(-q['huh'],-q['views']))
def anders(film,volgorde,bij,camera=None):
    """volgorde = nummers van de oude shots (0 = eerste), bij = woorden waarop elk nieuw shot begint, camera = {nieuw shot: eigen camera}"""
    f=copy.deepcopy(film);S=f['shots'];ids={k for s in S for k in s['anim']};nieuw=[]
    for n,(o,b) in enumerate(zip(volgorde,bij)):
        s=copy.deepcopy(S[o]);s['bij']=b
        for k in ids-set(s['anim']):# een deel houdt zijn laatste stand; leg die vast, want de volgorde is nu anders
            v=next((S[p]['anim'][k][-1] for p in range(o-1,-1,-1) if k in S[p]['anim']),[0,0,0,0,1,1,1]);s['anim'][k]=[[0,*v[1:]]]
        s['camera']=(camera or {}).get(n) or sorted([1-c[0],*c[1:]] for c in s['camera']);nieuw.append(s)
    for d in f['decor']:
        if d.get('shots') is not None:d['shots']=[n for n,o in enumerate(volgorde) if o in d['shots']]
    f['shots']=nieuw;return f
if __name__=='__main__':
    if len(sys.argv)!=3 or sys.argv[1]!='kies':sys.exit(__doc__)
    R=kies(sys.argv[2])
    for n,r in enumerate(R):print(('DOET MEE als nummer '+str(n+1) if n<5 else 'reserve'),json.dumps(r,ensure_ascii=False))
    if len(R)<5:sys.exit(f'TE WEINIG: maar {len(R)} video\'s met een huh-score deze week. Maak een gewone video.')
