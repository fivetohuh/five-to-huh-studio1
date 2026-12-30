"""De harde regels voor video.json. render.py en schrijver.py gebruiken allebei dit bestand, dus een regel verander je maar op 1 plek."""
import re,unicodedata,zlib
def slug(n):
    n=unicodedata.normalize('NFD',n.lower());return re.sub(r'^the-','',re.sub(r'[^a-z0-9]+','-',n).strip('-'))[:60] or 'x'
ABO=['Yuh like dis? Subscribe, man!','More crazy records? Subscribe, man!','Yuh want more records? Subscribe!','Like dis one? Subscribe, man!','Dis is crazy, man! Subscribe!']
SCHRIK=['Lawd have mercy!','Blouse and skirts!','What?!','No way!','Wait, what?!']# het allereerste woord, hard geroepen; allemaal goed verstaanbaar met deze stem en netjes ("Jeezum!" klonk als "Jesus")
# ---------- vaste keuze van de baas, 30 december: elke video is een Top 5 wereldrecords, en Fivo is Jamaicaans ----------
# Woorden die Fivo mag gebruiken. De uitspraak staat in JA in studio.html: een nieuw woord zet je op BEIDE plekken.
PATOIS=set('di dat dis dem mi yuh wah gwaan nah nuh pon inna cyaan likkle bredda bredren man ting tings ya lawd cho haffi mek tek yute irie waan deh bwoy wicked massive granny'.split())
JAMAICA=re.compile(r"\b(big up|yeah man|no man|blouse and skirts|have mercy)\b",re.I)
GEEN=re.compile(r"\b(mon|rasta\w*|jah|ganja|weed|spliff|blood\s?cla+t|bomb[ao]\s?cla+t|bumb[ao]\s?cla+t|ras\s?cla+t|puss\w*|batty\w*|gyal|rahtid|raatid|jeezum|jesus)\b",re.I)# grof, kwetsend of een cliche; "man" is echt Jamaicaans, "mon" is wat toeristen schrijven
FEITJA={'di','dis','dat','dem','man'}# in een feit, de vraag en de hook alleen woorden die iedereen meteen snapt
OPZET=re.compile(r"\b(choking|suicide|fasting|starv\w*|breath.?hold\w*|holding (?:his|her|their) breath|heaviest (?:man|woman|person|child)|alcohol|beer|vodka|drunk|drugs?)\b",re.I)# records waar een tiener zich mee kan bezeren als hij het nadoet
def jamaicaans(s):return bool({w for w in re.sub(r"[^a-z ]",' ',s.lower()).split()}&PATOIS or JAMAICA.search(s))
def abonneer(v):# wat Fivo na nummer 3 zegt: de eigen zin van de video, anders een vaste zin die per titel wisselt
    if v.get('oud') or not any((i.get('fivo') or {}).get('zegt') for i in v['items']):return ''
    return v.get('abonneer') or ABO[zlib.crc32(v['titel'].encode())%len(ABO)]
def gesproken(v):# de regels zoals ze klinken, in de volgorde van de video; zelfde opbouw als segments() in studio.html
    q=v.get('gok') or {};f0=(v.get('familie') or None) if q.get('uitleg') else None;N=['one','two','three','four','five'];o=[v.get('schrik') or SCHRIK[0],v.get('raad',''),(q.get('mee') or f"Mi say {q.get('a','')}!")+(' '+f0['inzet'] if f0 else ''),v['hook']] if q else [v.get('raad',''),v['hook']]
    for k,i in enumerate(v['items']):
        o.append(f'Number {N[4-k]}. '+i['zin']);f=i.get('fivo') or {}
        if f.get('zegt'):o.append(re.sub(r'([.!?])\s*(one|two|three|four|five)[.!]*\s*$',r'\1',f['zegt'],flags=re.I)+(' Dat is a full ' if k==4 else ' Dat is a ' if k%2 else ' Mi give it a ')+N[f['cijfer']-1]+'!')
        if k==2:o.append(abonneer(v))
    if f0:o+=[f"Di answer is {q[q['goed']]}! {q['uitleg']}",f0['vonnis']]+([f0['gil']] if f0['fout'] else [])+[f0['slot']]# met een inzet: antwoord, goed of fout, en bij fout het mes
    return [x for x in o if x]+([] if f0 else [v['slot'],'Big up! Like and subscribe!'])
TELEGRAM=re.compile(r"\b(a|an|the|di|is|was|are|were|it|he|she|they|his|her|its|one|this|dis|that|dat|has|had|can|you|yuh)\b",re.I)
def records(v,over,one,q):# de vaste vorm sinds 30 december. voor_records:true in video.json = een video van daarvoor
    e=[]
    if not re.search(r'world records$',over.strip(' ?!.'),re.I):e.append('titel moet eindigen op "| Top 5 <...> world records" (elke video gaat over wereldrecords)')
    if 'record' not in v['hook'].lower():e.append('hook zegt niet dat het om wereldrecords gaat: gebruik "records"')
    alles=[('hook',v['hook']),('raad',v.get('raad','')),('gok.mee',q.get('mee') or ''),('gok.uitleg',q.get('uitleg') or '')]
    for i in v['items']:
        z=(i.get('fivo') or {}).get('zegt','');k=i['zin'].split(':',1)[-1];w=re.sub(r"[^a-z ]",' ',i['zin'].lower()).split();alles+=[(i['naam'],i['zin']),(i['naam']+' reactie',z)]
        if not jamaicaans(z):e.append(i['naam']+': reactie van Fivo is niet Jamaicaans: gebruik minstens een woord uit PATOIS in regels.py (must contain a Jamaican word)')
        if '!' not in z:e.append(i['naam']+': reactie van Fivo klinkt niet geschokt: gebruik een uitroep met ! (must be a shocked shout with !)')
        if set(w)&(PATOIS-FEITJA):e.append(i['naam']+': feit moet gewoon Engels zijn, Jamaicaanse woorden horen in de reactie (keep the fact in plain English)')
        for d in [x for x in re.split(r'[.!?]+',k) if x.strip()]:
            if len(d.split())<3 or not TELEGRAM.search(d):e.append(f'{i["naam"]}: "{d.strip()}" is telegramstijl: schrijf een hele, gewone zin (write one full natural sentence)')
        c=i.get('record') or ''
        if i is not one and not c:e.append(i['naam']+': geen record (wat staat er op de gouden strook, bijvoorbeeld "83 HOT DOGS")')
        if len(c)>16:e.append(i['naam']+': record langer dan 16 tekens')
        if (i.get('fivo') or {}).get('cijfer') in(1,2):e.append(i['naam']+': cijfer moet 3, 4 of 5 zijn: Fivo is bij elk wereldrecord geschokt')
    g=T_(q.get(q.get('goed') or 'a',''))
    if one.get('record') and g and set(g)&set(T_(one['record'])):e.append('record van nummer 1 verklapt het goede antwoord: laat het leeg')
    if len({(T_((i.get('fivo') or {}).get('zegt',''))+[''])[0] for i in v['items']})<4:e.append('Fivo begint te vaak met hetzelfde woord: laat hem elke keer anders schrikken (start each reaction with a different word)')
    for w,z in alles+[('titel',v['titel']),('abonneer',v.get('abonneer') or '')]:
        if GEEN.search(z):e.append(f'{w}: "{GEEN.search(z)[0]}" mag niet (grof of een cliche)')
        if OPZET.search(z):e.append(f'{w}: "{OPZET.search(z)[0]}" is een record dat een tiener niet moet nadoen: kies een ander record')
    return e
def T_(s):return [w for w in re.sub(r'[^a-z0-9 ]','',s.lower()).split() if w not in('a','an','the','of','it','to','or')]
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
        elif not v.get('oud') and z and z[-1] in('one','two','three','four','five'):e.append(i['naam']+': zet het cijfer niet in zegt, de studio zegt het zelf achteraan ("Mi give it a four!")')
        elif len(z)>7:e.append(i['naam']+': reactie van Fivo langer dan 7 woorden')
        if not 2<=len(i.get('soort',''))<=24:e.append(i['naam']+': geen soort (wat is het, in simpele woorden, max 24 tekens)')
        if n(i['zin'])>14:e.append(i['naam']+': zin langer dan 14 woorden')
    if not v.get('finale') and not v.get('voor_records'):e+=records(v,over,one,q)
    tot=n(' '.join([v['hook'],v.get('raad',''),q.get('mee') or '',(q.get('uitleg') or '') if fam else v['slot']]+[i['zin']+' '+(i.get('fivo') or {}).get('zegt','') for i in v['items']]))
    mx=100 if fam else 110# was 88: dat was te krap en maakte telegramstijl van de feiten. Met een inzet zegt de studio er zelf nog ongeveer 25 woorden bij
    if tot>mx and not v.get('lang'):e.append(f'script te lang: {tot} woorden, maximaal {mx}')
    return e
