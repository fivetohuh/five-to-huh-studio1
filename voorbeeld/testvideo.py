# Maakt videos/t/video.json en huis.json: een nepvideo om te testen of een nieuwe omgeving kan renderen. Nooit uploaden.
# python3 voorbeeld/testvideo.py && python3 render.py videos/t opening   -> moet eindigen met "fouten: []"
import os
os.makedirs("videos/t",exist_ok=True)
import json,re
v=json.load(open('voorbeeld/video.json'))
for i,x in enumerate(v['items']):x['soort']='Strange place';x['fivo']={'cijfer':5 if i==4 else 2+i%3,'zegt':'That is so weird!'}
json.dump(v,open('videos/t/video.json','w'))
import unicodedata
sl=lambda n:re.sub(r'^the-','',re.sub(r'[^a-z0-9]+','-',re.sub(r'[\u0300-\u036f]','',unicodedata.normalize('NFD',n.lower()))).strip('-'))[:60]
f=list(v['films'].values())
for i,x in enumerate(v['items']):v['films'].setdefault(sl(x['naam']),f[i%len(f)]);x['zin']=x['naam']+' changes its shape every day.'
v['hook']='These five places can transform!';v['raad']='Number one folds away daily. Thailand, or Japan?'
v['gok']={'kop':'#1 does this','wat':'Folds away','a':'Thailand','b':'Japan','goed':'a','uitleg':'Trains pass right through it.','shot':1,'van':[.3,.95]};v['flits']=[5,4,3]
json.dump(v,open('videos/t/video.json','w'))
def st(o):
    if isinstance(o,dict):
        o.pop('bij',None);[st(x) for x in o.values()]
    elif isinstance(o,list):[st(x) for x in o]
v['films']={k:(json.loads(x) if isinstance(x,str) else json.loads(json.dumps(x))) for k,x in v['films'].items()}
st(v['films']);json.dump(v,open('videos/t/video.json','w'))
if not os.path.exists('huis.json'):open('huis.json','w').write('''{"k":{"fivo":true,"opening":"glas","stem":"fivo","seconden":30,"tempo":1.12,"letter":76,"muziek":0.6,"fx":0.5,"accent":"#ffe23d","kleuren":["#3a1c71,#d76d77"],"woorden":3,"ping":true,"effecten":true,"beweging":1},"n":[{"naam":"Dieren- en natuurfeiten"}],"a":[],"c":[],"l":[]}''')
