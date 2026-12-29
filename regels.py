"""De harde regels voor video.json. render.py en schrijver.py gebruiken allebei dit bestand, dus een regel verander je maar op 1 plek."""
import re,unicodedata,zlib
def slug(n):
    n=unicodedata.normalize('NFD',n.lower());return re.sub(r'^the-','',re.sub(r'[^a-z0-9]+','-',n).strip('-'))[:60] or 'x'
ABO=['Do you like these videos? Then subscribe!','Enjoying this? Subscribe for more!','Into weird stuff like this? Subscribe!','Want more like this? Just subscribe!','Want more weird stuff? Subscribe!','If you like this, subscribe!']
SCHRIK=['What?!','No way!','Wait, what?!']# het allereerste woord, hard geroepen; alle drie goed verstaanbaar met deze stem ("Huh?!" klonk als "Hi")
def abonneer(v):# wat Fivo na nummer 3 zegt: de eigen zin van de video, anders een vaste zin die per titel wisselt
    if v.get('oud') or not any((i.get('fivo') or {}).get('zegt') for i in v['items']):return ''
    return v.get('abonneer') or ABO[zlib.crc32(v['titel'].encode())%len(ABO)]
def gesproken(v):# de regels zoals ze klinken, in de volgorde van de video; zelfde opbouw als segments() in studio.html
    q=v.get('gok') or {};f0=(v.get('familie') or None) if q.get('uitleg') else None;N=['one','two','three','four','five'];o=[v.get('schrik') or SCHRIK[0],v.get('raad',''),(q.get('mee') or f"I say {q.get('a','')}!")+(' '+f0['inzet'] if f0 else ''),v['hook']] if q else [v.get('raad',''),v['hook']]
    for k,i in enumerate(v['items']):
        o.append(f'Number {N[4-k]}. '+i['zin']);f=i.get('fivo') or {}
        if f.get('zegt'):o.append(re.sub(r'([.!?])\s*(one|two|three|four|five)[.!]*\s*$',r'\1',f['zegt'],flags=re.I)+(" That's a full " if k==4 else " That's a " if k%2 else ' I give it a ')+N[f['cijfer']-1]+'!')
        if k==2:o.append(abonneer(v))
    if f0:o+=[f"The answer is {q[q['goed']]}! {q['uitleg']}",f0['vonnis']]+([f0['gil']] if f0['fout'] else [])+[f0['slot']]# met een inzet: antwoord, goed of fout, en bij fout het mes
    return [x for x in o if x]+([] if f0 else [v['slot'],'Huh? Like and subscribe!'])
def check(v,films=True):# films=False: alleen de tekst, voor er getekend is
    e=[];T=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower())
    if len(v['items'])!=5:e.append('niet precies 5 nummers')
    one=v['items'][-1];words={w for w in T(one['naam']).split() if len(w)>3}
    for k in('titel','hook'):
        for w in words:
            if w in T(v[k]).split():e.append(f'{k} verraadt nummer 1: "{w}"')
    for w in words:
        if w in T(' '.join(v.get('hookTitel') or [])).split():e.append(f'hookTitel verraadt nummer 1: "{w}"')
    if v.get('titelsoort') and v['titel'].lower().startswith('ranking ')!=(v['titelsoort']=='ranking'):e.append('titel moet '+('beginnen met "Ranking " (must start with "Ranking ")' if v['titelsoort']=='ranking' else 'juist niet beginnen met "Ranking" (must not start with "Ranking")')+': titeltest')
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
    if v.get('schrik') and v['schrik'] not in SCHRIK:e.append('schrik: kies uit '+', '.join(SCHRIK))
    if v.get('oud'):return e # video van voor Fivo, alleen om mee te testen
    if not v.get('feitencheck'):e.append('geen feitencheck ingevuld')
    # opening: snelle spoiler, gok met twee antwoorden, Fivo raadt mee, dan welke top 5 het is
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
        if q.get('mee'):# video's van voor 28 december hebben dit nog niet
            z=T(q['mee']).split();k=[x for x in 'ab' if T(q.get(x,'')).split()[-1:] and T(q[x]).split()[-1] in z]
            if len(z)>5 or len(k)!=1:e.append('gok.mee (Fivo raadt mee): hooguit 5 woorden, met precies een van de twee antwoorden erin')
            if 'five' not in T(v['hook']).split():e.append('hook zegt niet welke top 5 het is: gebruik "five" en het onderwerp')
        if q.get('goed') in('a','b') and T(v['raad']).split()[-1:]==[]:e.append('raad is leeg')
        for w in words:
            if w in T(v['raad']).split() and w.rstrip('s')[:5] not in stam(over) and w not in T((q.get('a') or '')+' '+(q.get('b') or '')).split():e.append(f'raad verraadt nummer 1: "{w}"')# als antwoord a of b mag de naam wel
    fam=v.get('familie')
    if fam:# de stelling: het antwoord komt pas aan het eind, dus nergens eerder
        u=T(q.get('uitleg') or '').split()
        if not 3<=len(u)<=9:e.append('gok.uitleg: 3 tot 9 woorden die bewijzen welk antwoord goed is')
        g=set(T(q.get(q.get('goed') or 'a','')).split())-{'a','an','the','of','it','to'}
        for w,z in(('hook',v['hook']),('titel',v['titel']),('naam van nummer 1',one['naam']),('zin van nummer 1',one['zin']),('soort van nummer 1',one.get('soort','')),('reactie bij nummer 1',(one.get('fivo') or {}).get('zegt',''))):
            if g&set(T(z).split()):e.append(f'{w} verklapt het goede antwoord "{q.get(q.get("goed"),"")}" al: dat mag pas aan het eind')
        z=T(q.get('mee','')).split();k='ab'.replace(q.get('goed') or 'a','') if fam['fout'] else q.get('goed')
        if k and T(q.get(k,'')).split()[-1:] and T(q[k]).split()[-1] not in z:e.append('gok.mee past niet bij de uitslag: draai familie.py zet opnieuw')
    a=abonneer(v)
    if a and (n(a)>8 or 'subscribe' not in T(a).split()):e.append('abonneer: hooguit 8 woorden, met het woord "subscribe"')
    for i in v['items']:
        f=i.get('fivo') or {};c=f.get('cijfer');z=T(f.get('zegt','')).split()
        if c not in(1,2,3,4,5):e.append(i['naam']+': geen cijfer van Fivo (1-5)')
        elif not v.get('oud') and z and z[-1] in('one','two','three','four','five'):e.append(i['naam']+': zet het cijfer niet in zegt, de studio zegt het zelf achteraan ("I give it a four!")')
        elif len(z)>7:e.append(i['naam']+': reactie van Fivo langer dan 6 woorden')
        if not 2<=len(i.get('soort',''))<=24:e.append(i['naam']+': geen soort (wat is het, in simpele woorden, max 24 tekens)')
        if n(i['zin'])>14:e.append(i['naam']+': zin langer dan 14 woorden')
    tot=n(' '.join([v['hook'],v.get('raad',''),q.get('mee') or '',(q.get('uitleg') or '') if fam else v['slot']]+[i['zin']+' '+(i.get('fivo') or {}).get('zegt','') for i in v['items']]))
    mx=88 if fam else 98# met een inzet zegt de studio er zelf nog ongeveer 25 woorden bij
    if tot>mx and not v.get('lang'):e.append(f'script te lang: {tot} woorden, maximaal {mx}')
    return e
