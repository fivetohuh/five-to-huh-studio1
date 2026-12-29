#!/usr/bin/env python3
"""Eigen koppeling met YouTube.
  python3 youtube.py kanaal                      welk kanaal is gekoppeld
  python3 youtube.py lijst                       laatste 50 uploads met status en cijfers
  python3 youtube.py cijfers                     cijfers.json met weergaven, likes en abonnees, en met de extra toestemming ook hoeveel kijkers blijven hangen
  python3 youtube.py rechten                     wat de koppeling mag, zonder sleutels te tonen
  python3 youtube.py vraag "zoekwoord" ...       vraag.json: Shorts die nu opvallend goed lopen, en geteld welke woorden kijkers daar gebruiken
  python3 youtube.py upload video.mp4 meta.json [telling.json]  upload; meteen openbaar, of met publiceer_op eerst prive
  python3 youtube.py mag telling.json            mag deze video er vandaag nog bij? uploadt niets
meta.json = {titel, omschrijving, tags[], categorie, publiceer_op (ISO, UTC, mag weg)}
telling.json = {doel, deze:{opdracht,vorm}, vandaag:[{youtube_id,opdracht,vorm}]}, zie UPLOADER.md stap 4. Zonder dit bestand telt elke upload mee.
Het refresh token staat NIET hier: de beveiligde proxy van Claude voegt het toe aan het tokenverzoek."""
import json,os,re,sys,datetime as D,urllib.request as U,urllib.parse as P,urllib.error
KANAAL='UCPM2JiZ0HLd5x4fxiS4dg-Q';API='https://www.googleapis.com/';ANALYSE='https://youtubeanalytics.googleapis.com/v2/reports';RECHT=[]
def ga(url,data=None,kop={},methode=None):
    try:
        with U.urlopen(U.Request(url,data=data,headers=kop,method=methode),timeout=600) as r:return r.headers,json.loads(r.read() or '{}')
    except urllib.error.HTTPError as e:
        t=e.read().decode(errors='replace')
        try:j=json.loads(t);f=j['error'].get('message') if isinstance(j.get('error'),dict) else f"{j.get('error')} | {j.get('error_description')}"
        except Exception:f=t[:300]
        sys.exit(f'FOUT {e.code} bij {url.split("?")[0]}: {f}')
def sleutel():
    i,s=[(os.environ.get(n) or '').strip().strip('"\'').strip() for n in('YT_CLIENT_ID','YT_CLIENT_SECRET')]
    if not(i and s):sys.exit('FOUT: YT_CLIENT_ID of YT_CLIENT_SECRET ontbreekt in de omgeving')
    _,j=ga('https://oauth2.googleapis.com/token',P.urlencode({'grant_type':'refresh_token','client_id':i,'client_secret':s,'refresh_token':'via-proxy'}).encode(),{'Content-Type':'application/x-www-form-urlencoded'})
    RECHT[:]=[x.rsplit('/',1)[-1] for x in (j.get('scope') or '').split()]
    return {'Authorization':'Bearer '+j['access_token']}
def kanaal(k):
    _,j=ga(API+'youtube/v3/channels?part=snippet,contentDetails,statistics&mine=true',kop=k);c=(j.get('items') or [None])[0]
    if not c or c['id']!=KANAAL:sys.exit('FOUT: gekoppeld aan een ander kanaal: '+(c['snippet']['title'] if c else 'geen'))
    return c
def lijst(k):
    u=kanaal(k)['contentDetails']['relatedPlaylists']['uploads'];_,p=ga(API+'youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId='+u,kop=k);ids=','.join(x['contentDetails']['videoId'] for x in p.get('items',[]))
    if not ids:return []
    _,v=ga(API+'youtube/v3/videos?part=snippet,status,statistics&id='+ids,kop=k)
    return [{'id':x['id'],'titel':x['snippet']['title'],'geupload':x['snippet']['publishedAt'],'status':x['status']['privacyStatus'],'publiceer_op':x['status'].get('publishAt'),'views':x.get('statistics',{}).get('viewCount'),'likes':x.get('statistics',{}).get('likeCount')} for x in v.get('items',[])]
def kijkgedrag(k,oud):
    """Per video uit YouTube Analytics: blijven hangen, bekeken, delen, abonnees. Geeft (cijfers, reden als het niet kon) en stopt nooit het script.
    Weergaven van nu lopen 2 tot 3 dagen voor op deze cijfers. Daarom komt `blijft` alleen uit weergaven van dezelfde periode."""
    if not oud:return {},None
    if RECHT and 'yt-analytics.readonly' not in RECHT:return {},'de koppeling mist het recht yt-analytics.readonly'
    d=min(D.date.fromisoformat(x['geupload'][:10]) for x in oud)-D.timedelta(days=1)
    try:
        _,j=ga(ANALYSE+'?'+P.urlencode(dict(ids='channel==MINE',startDate=d,endDate=D.datetime.now(D.timezone.utc).date(),dimensions='video',metrics='views,engagedViews,averageViewPercentage,shares,subscribersGained',sort='-views',maxResults=200)),kop=k)
        kol=[x['name'] for x in j.get('columnHeaders',[])];uit={}
        for rij in j.get('rows') or []:
            q=dict(zip(kol,rij));w,e=q.get('views'),q.get('engagedViews');z={n:q[m] for n,m in(('shares','shares'),('abonnees','subscribersGained')) if q.get(m) is not None}
            if w and q.get('averageViewPercentage') is not None:z['afgekeken']=round(q['averageViewPercentage'],1)
            if w and e is not None:z['blijft']=round(100*e/w,1);z['analyse']={'views':w,'engaged_views':e}
            uit[q['video']]=z
        return uit,None if uit else 'nog geen cijfers verwerkt, YouTube loopt 2 tot 3 dagen achter'
    except (SystemExit,OSError,ValueError,KeyError,TypeError) as e:return {},str(e)[:200]
def duur(t):
    m=re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$',t or '');return sum(int(x or 0)*n for x,n in zip(m.groups(),(3600,60,1))) if m else 0
def vraag(k,zoek,dagen=30):
    """Echte vraag: recente Shorts die veel beter liepen dan je bij hun kanaal zou verwachten. Kost 100 punten per zoekopdracht."""
    na=(D.datetime.now(D.timezone.utc)-D.timedelta(days=dagen)).strftime('%Y-%m-%dT%H:%M:%SZ');ids=[]
    for z in zoek[:3]:
        _,j=ga(API+'youtube/v3/search?'+P.urlencode(dict(part='id',type='video',videoDuration='short',order='viewCount',maxResults=50,publishedAfter=na,relevanceLanguage='en',regionCode='US',q=z)),kop=k);ids+=[x['id']['videoId'] for x in j.get('items',[]) if x['id'].get('videoId')]
    ids=list(dict.fromkeys(ids));v=[];c={}
    for i in range(0,len(ids),50):v+=ga(API+'youtube/v3/videos?part=snippet,statistics,contentDetails&id='+','.join(ids[i:i+50]),kop=k)[1].get('items',[])
    kan=list({x['snippet']['channelId'] for x in v})
    for i in range(0,len(kan),50):c.update({x['id']:x['statistics'] for x in ga(API+'youtube/v3/channels?part=statistics&id='+','.join(kan[i:i+50]),kop=k)[1].get('items',[])})
    uit=[]
    for x in v:
        s=x['snippet'];w=int(x.get('statistics',{}).get('viewCount') or 0);st=c.get(s['channelId'],{});a=0 if st.get('hiddenSubscriberCount') else int(st.get('subscriberCount') or 0);n=int(st.get('videoCount') or 0);d=duur(x['contentDetails'].get('duration'))
        if d>90 or d<5 or w<20000 or (s.get('defaultAudioLanguage') or s.get('defaultLanguage') or 'en')[:2]!='en':continue
        gem=int(st.get('viewCount') or 0)/n if n else 0
        uit.append({'titel':s['title'][:120],'weergaven':w,'abonnees':a,'keer_normaal':round(w/gem,1) if gem else None,'seconden':d,'dagen_oud':(D.datetime.now(D.timezone.utc)-D.datetime.fromisoformat(s['publishedAt'].replace('Z','+00:00'))).days,'reacties':int(x['statistics'].get('commentCount') or 0),'url':'https://youtube.com/shorts/'+x['id'],'_k':s['channelId'],'_h':hash_(s['title']+' '+s.get('description',''))})
    return sorted(uit,key=lambda q:-(q['keer_normaal'] or 0)*min(1,q['weergaven']/2e5))[:25]
LEEG=set('shorts short youtubeshorts ytshorts shortsfeed shortsvideo shortvideo shortsviral viral viralvideo viralshorts trending trend fyp foryou foryoupage explore subscribe like new video youtube reels tiktok kids forkids cartoon cartoonsforkids'.split())
VAST={'15':['animals','animalfacts','wildlife'],'19':['travel','geography','earth'],'28':['nature','science','earth']}
hash_=lambda t:[h.lower() for h in re.findall(r'(?<![\w/&])#(\w+)',t or '')]
def hashtags(shorts):
    """Welke hashtags staan bij Shorts die het opvallend goed doen? Alleen als meerdere kanalen ze gebruiken; lege hashtags tellen niet."""
    b={}
    for x in shorts:
        for h in set(x.pop('_h')):
            if h not in LEEG and not h.isdigit():b.setdefault(h,{'kanalen':set(),'keer':[]});b[h]['kanalen'].add(x['_k']);b[h]['keer'].append(x['keer_normaal'] or 0)
        x.pop('_k')
    return [{'hashtag':'#'+h,'kanalen':len(q['kanalen']),'keer_normaal':sorted(q['keer'])[len(q['keer'])//2]} for h,q in sorted(b.items(),key=lambda i:-len(i[1]['kanalen'])) if len(q['kanalen'])>1][:20]
def zet_hashtags(oms,cat):
    """Precies 3 passende hashtags onderaan de omschrijving. Haalt lege en dubbele weg en vult aan met de niche."""
    h=[]
    for q in hash_(oms)+VAST.get(str(cat),[]):
        if q not in LEEG and q not in h:h.append(q)
    return re.sub(r'[ \t]*(?<![\w/&])#\w+','',oms).rstrip()+'\n\n'+' '.join('#'+q for q in h[:3])
STRAAT='aura|cooked|cook|lowkey|highkey|lowkenuinely|mid|cap|no cap|fr|ngl|bet|rizz|mog|mogged|mogging|maxxing|crash out|crashing out|unc|chopped|glazing|larp|larping|crine|delulu|ate|clock it|based|goat|slay|bussin|sigma|skibidi|ohio|gyatt|bruh|bro|lol|lmao|sus|w|l|6 7|67|peak|tuff'.split('|')
GEWOON=set("the a an and or but if so to of in on at for with from by is are was were be been am it its it's this that these those i you he she we they me him her us them my your his our their not no yes do does did don't doesn't didn't can can't could would will won't just like very too as at up out about what when where why how who which than then there here have has had i'm you're he's she's that's there's they're one two get got go going see know think really more most some any all only even also because into over after before now still never ever much many new video videos short shorts name please good love people make made time look looks say said want need right way back thing things first last day us im dont".split())
def taal(k,shorts):
    """Welke woorden staan er in echte reacties? Alleen tellingen: geen namen, geen hele reacties. Kost 1 punt per video."""
    from collections import Counter
    st=Counter();los=Counter();bij={};n=nv=0;fout=None
    for x in sorted(shorts,key=lambda q:-q['reacties'])[:12]:
        if not x['reacties']:continue
        try:_,j=ga(API+'youtube/v3/commentThreads?'+P.urlencode(dict(part='snippet',textFormat='plainText',order='relevance',maxResults=100,videoId=x['url'].rsplit('/',1)[1])),kop=k)
        except SystemExit as e:# reacties uit, of geen recht om ze te lezen
            fout=str(e)[:200];continue
        nv+=1
        for c in j.get('items',[]):
            t=c['snippet']['topLevelComment']['snippet'].get('textOriginal') or c['snippet']['topLevelComment']['snippet'].get('textDisplay') or '';t=' '+' '.join(re.findall(r"[a-z0-9']+",t.lower().replace('\u2019',"'")))+' ';n+=1
            for w in STRAAT:
                if f' {w} ' in t:st[w]+=1
            for w in {w for w in t.split() if len(w)>2 and w not in GEWOON and not w.isdigit()}:los[w]+=1;bij.setdefault(w,set()).add(x['url'])
    return {'reacties':n,'videos':nv,'straattaal':dict(st.most_common(25)),'woorden':{w:q for w,q in los.most_common(400) if len(bij[w])>=3 and q>=4 and w not in STRAAT} if n else {},**({'fout':fout} if fout and not nv else {})}
GRENS=5
def automatisch(v,doel):
    """Alleen een top 5 die het huis uit zichzelf maakte telt mee. Niet: een video van de baas zelf, of een andere vorm dan de top 5."""
    o,vorm=v.get('opdracht'),(v.get('vorm') or 'top5').lower().replace(' ','')
    return vorm=='top5' and (not o or o==doel)
def dag_nl(t=None):
    from zoneinfo import ZoneInfo
    return (D.datetime.fromisoformat(t.replace('Z','+00:00')) if t else D.datetime.now(D.timezone.utc)).astimezone(ZoneInfo('Europe/Amsterdam')).date()
def mag(oud,telling=None):
    """Reden om vandaag niet te uploaden, of None. Een upload die niet in de telling staat, telt gewoon mee."""
    t=telling or {};doel=t.get('doel')
    if not automatisch(t.get('deze') or {},doel):return None
    extra={v['youtube_id'] for v in t.get('vandaag') or [] if v.get('youtube_id') and not automatisch(v,doel)}
    n=sum(dag_nl(x['geupload'])==dag_nl() and x['id'] not in extra for x in oud)
    return f"FOUT: vandaag al genoeg uploads ({n} automatische top 5 video's, grens {GRENS})" if n>=GRENS else None
def upload(k,f,m,telling=None):
    kanaal(k)
    m['omschrijving']=zet_hashtags(m['omschrijving'],m['categorie'])
    if '#' in m['titel']:sys.exit('FOUT: geen hashtags in de titel')
    if len(m['titel'])>100:sys.exit('FOUT: titel te lang')
    op=m.get('publiceer_op')
    if op and D.datetime.fromisoformat(op.replace('Z','+00:00'))<D.datetime.now(D.timezone.utc)+D.timedelta(minutes=5):sys.exit('FOUT: publicatietijd ligt niet in de toekomst')
    oud=lijst(k)
    nee=mag(oud,telling)
    if nee:sys.exit(nee)
    if any(x['titel']==m['titel'] for x in oud):sys.exit('FOUT: deze titel staat al op het kanaal')
    b=json.dumps({'snippet':{'title':m['titel'],'description':m['omschrijving'],'tags':m.get('tags',[]),'categoryId':str(m['categorie']),'defaultLanguage':'en'},'status':{'selfDeclaredMadeForKids':False,**({'privacyStatus':'private','publishAt':op} if op else {'privacyStatus':'public'})}}).encode()
    h,_=ga(API+'upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',b,{**k,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(os.path.getsize(f))},'POST')
    _,r=ga(h['Location'],open(f,'rb').read(),{**k,'Content-Type':'video/mp4'},'PUT')
    return {'id':r['id'],'url':'https://youtube.com/shorts/'+r['id'],'status':r['status']['privacyStatus'],'publiceer_op':r['status'].get('publishAt')}
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='vorm':# controleert alleen de vorm, toont nooit de codes zelf
        i,s=[(os.environ.get(n) or '') for n in('YT_CLIENT_ID','YT_CLIENT_SECRET')];ja=lambda b:'ja' if b else 'NEE'
        print('Client ID eindigt op .apps.googleusercontent.com:',ja(i.strip().endswith('.apps.googleusercontent.com')));print('Client secret begint met GOCSPX-:',ja(s.strip().startswith('GOCSPX-')));print('Client secret is 35 tekens:',ja(len(s.strip())==35));print('Geen spaties of aanhalingstekens:',ja(not any(c in i+s for c in ' "\'')));sys.exit()
    k=sleutel()
    if a[0]=='kanaal':c=kanaal(k);print(c['snippet']['title'],c['statistics'])
    elif a[0]=='rechten':
        breed={'youtube','youtube.force-ssl'}
        for n,w,ook in(('youtube.upload','uploaden',breed),('youtube.readonly','eigen video\'s lezen',breed),('youtube.force-ssl','reacties lezen',set()),('yt-analytics.readonly','kijkgedrag lezen',set())):print(w+':',('ja' if ({n}|ook)&set(RECHT) else 'NEE') if RECHT else 'onbekend',f'({n})')
    elif a[0]=='lijst':print(json.dumps(lijst(k),indent=1,ensure_ascii=False))
    elif a[0]=='cijfers':# eigen meting: weergaven, likes en abonnees, zonder Windsor
        c=kanaal(k)['statistics'];oud=lijst(k);n=lambda x:int(x) if x is not None else None;v={x['id']:{q:n(x[p]) for q,p in(('views','views'),('likes','likes')) if x.get(p) is not None} for x in oud};g,f=kijkgedrag(k,oud)
        for i in v:v[i].update(g.get(i,{}))
        json.dump({'op':D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'kanaal':{} if c.get('hiddenSubscriberCount') else {'abonnees':n(c.get('subscriberCount'))},'videos':v,**({'analyse_fout':f} if f else {})},open('cijfers.json','w'));print('cijfers.json',len(v),'video\'s,',sum('blijft' in x for x in v.values()),'met kijkgedrag',f'({f})' if f else '')
    elif a[0]=='vraag':
        u=vraag(k,a[1:]);hs=hashtags(u);w=taal(k,u);w['woorden']=dict(list(w['woorden'].items())[:40]);json.dump({'op':D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'zoek':a[1:4],'shorts':u,'taal':w,'hashtags':hs},open('vraag.json','w'),ensure_ascii=False);print('vraag.json',len(u),'shorts,',w['reacties'],'reacties geteld',w.get('fout',''))
    elif a[0]=='upload':print(json.dumps(upload(k,a[1],json.load(open(a[2])),json.load(open(a[3])) if len(a)>3 else None)))
    elif a[0]=='mag':print(mag(lijst(k),json.load(open(a[1])) if len(a)>1 else None) or 'JA: deze video mag erbij')
