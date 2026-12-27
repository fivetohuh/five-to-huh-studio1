#!/usr/bin/env python3
"""Eigen koppeling met YouTube.
  python3 youtube.py kanaal                      welk kanaal is gekoppeld
  python3 youtube.py lijst                       laatste 50 uploads met status en cijfers
  python3 youtube.py cijfers                     cijfers.json met weergaven, likes en abonnees
  python3 youtube.py vraag "zoekwoord" ...       vraag.json: Shorts die nu opvallend goed lopen
  python3 youtube.py upload video.mp4 meta.json  upload; meteen openbaar, of met publiceer_op eerst prive
meta.json = {titel, omschrijving, tags[], categorie, publiceer_op (ISO, UTC, mag weg)}
Het refresh token staat NIET hier: de beveiligde proxy van Claude voegt het toe aan het tokenverzoek."""
import json,os,re,sys,datetime as D,urllib.request as U,urllib.parse as P,urllib.error
KANAAL='UCPM2JiZ0HLd5x4fxiS4dg-Q';API='https://www.googleapis.com/'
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
        uit.append({'titel':s['title'][:120],'weergaven':w,'abonnees':a,'keer_normaal':round(w/gem,1) if gem else None,'seconden':d,'dagen_oud':(D.datetime.now(D.timezone.utc)-D.datetime.fromisoformat(s['publishedAt'].replace('Z','+00:00'))).days,'reacties':int(x['statistics'].get('commentCount') or 0),'url':'https://youtube.com/shorts/'+x['id']})
    return sorted(uit,key=lambda q:-(q['keer_normaal'] or 0)*min(1,q['weergaven']/2e5))[:25]
def upload(k,f,m):
    kanaal(k)
    if len(m['titel'])>100:sys.exit('FOUT: titel te lang')
    op=m.get('publiceer_op')
    if op and D.datetime.fromisoformat(op.replace('Z','+00:00'))<D.datetime.now(D.timezone.utc)+D.timedelta(minutes=5):sys.exit('FOUT: publicatietijd ligt niet in de toekomst')
    oud=lijst(k)
    dag=D.datetime.now(D.timezone.utc).strftime('%Y-%m-%d');grens=5
    if sum(x['geupload'][:10]==dag for x in oud)>=grens:sys.exit('FOUT: vandaag al genoeg uploads')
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
    elif a[0]=='lijst':print(json.dumps(lijst(k),indent=1,ensure_ascii=False))
    elif a[0]=='cijfers':# eigen meting: weergaven, likes en abonnees, zonder Windsor
        c=kanaal(k)['statistics'];n=lambda x:int(x) if x is not None else None;v={x['id']:{q:n(x[p]) for q,p in(('views','views'),('likes','likes')) if x.get(p) is not None} for x in lijst(k)}
        json.dump({'op':D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'kanaal':{} if c.get('hiddenSubscriberCount') else {'abonnees':n(c.get('subscriberCount'))},'videos':v},open('cijfers.json','w'));print('cijfers.json',len(v),'video\'s')
    elif a[0]=='vraag':
        u=vraag(k,a[1:]);json.dump({'op':D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'zoek':a[1:4],'shorts':u},open('vraag.json','w'),ensure_ascii=False);print('vraag.json',len(u),'shorts')
    elif a[0]=='upload':print(json.dumps(upload(k,a[1],json.load(open(a[2])))))
