"""De harde regels voor video.json. render.py en schrijver.py gebruiken allebei dit bestand, dus een regel verander je maar op 1 plek."""
import re,unicodedata
def slug(n):
    n=unicodedata.normalize('NFD',n.lower());return re.sub(r'^the-','',re.sub(r'[^a-z0-9]+','-',n).strip('-'))[:60] or 'x'
def check(v,films=True):# films=False: alleen de tekst, voor er getekend is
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
        f=(v.get('films') or {}).get(slug(i['naam']))
        if not i.get('bron','').startswith('https://'):e.append(i['naam']+': geen bron')
        if len(i['zin'].split())>17:e.append(i['naam']+': zin te lang')
        if not films:continue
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
