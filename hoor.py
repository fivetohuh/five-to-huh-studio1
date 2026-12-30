#!/usr/bin/env python3
"""Luistertest: een spraakherkenner luistert naar de gemaakte video. python3 hoor.py videos/<id>
Print alleen het percentage en de woorden die misgingen. Haalt de eerste keer 200 MB op (GitHub)."""
import sys,os,re,json,subprocess,urllib.request,tarfile,difflib
D=sys.argv[1];C='/tmp/hoor/sherpa-onnx-whisper-base.en/'
try:
    try:import sherpa_onnx,numpy as np
    except ImportError:subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','sherpa-onnx','numpy'],check=True,capture_output=True);import sherpa_onnx,numpy as np
    if not os.path.exists(C):
        os.makedirs('/tmp/hoor',exist_ok=True);f,_=urllib.request.urlretrieve('https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2','/tmp/hoor/m.tar.bz2');tarfile.open(f).extractall('/tmp/hoor',filter='data')
    H=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=C+'base.en-encoder.int8.onnx',decoder=C+'base.en-decoder.int8.onnx',tokens=C+'base.en-tokens.txt',num_threads=2)
except Exception as e:print('LUISTERTEST NIET BESCHIKBAAR:',str(e)[:200]);sys.exit(3)
N=dict(zip('1 2 3 4 5 6 7 8 9 10 12 15 20 30 40 50 60 70 80 90 100 1000'.split(),'one,two,three,four,five,six,seven,eight,nine,ten,twelve,fifteen,twenty,thirty,forty,fifty,sixty,seventy,eighty,ninety,one hundred,one thousand'.split(',')));T=[*'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()];TT=dict(zip(range(2,10),'twenty thirty forty fifty sixty seventy eighty ninety'.split()))
def getal(x):
    if x in N or not x.isdigit() or len(x)>5:return N.get(x,x)
    n=int(x)
    if 1900<n<2000:return 'nineteen '+getal(str(n%100))
    if n>=1000:return getal(str(n//1000))+' thousand'+(' '+getal(str(n%1000)) if n%1000 else '')
    if n>=100:return getal(str(n//100))+' hundred'+(' '+getal(str(n%100)) if n%100 else '')
    return T[n] if n<20 else TT[n//10]+(' '+T[n%10] if n%10 else '')
JA=dict(di='the',dat='that',dis='this',dem='them',mi='me',my='me',yuh='you',cyaan='cant',pon='on',upon='on',inna='in',lawd='lord',ting='thing',tings='things',nuh='no',nah='no',bredda='brother',mon='man',waan='want',dad='that')# de herkenner schrijft gewoon Engels op; "mi" horen als "me" is dus goed verstaan
def W(t):
    t=re.sub(r'(\d),(\d{3})',r'\1\2',t.lower().replace('-',' ').replace("'",'').replace('’',''));return [JA.get(w,w) for w in ' '.join(getal(x) for x in re.sub(r'[^a-z0-9 ]',' ',t).split()).split()]
v=json.load(open(D+'/video.json'));sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from regels import gesproken
ref=W(' '.join(gesproken(v)));namen={w for i in v['items'] for w in W(i['naam'])}
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'/video.mp4','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32);a=0;uit=[]
while a<len(x):
    e=min(len(x),a+144000)
    if e<len(x):q=[np.abs(x[i:i+800]).mean() for i in range(e-32000,e,400)];e=e-32000+400*int(np.argmin(q))+400
    s=H.create_stream();s.accept_waveform(16000,x[a:e]);H.decode_stream(s);uit.append(s.result.text);a=e
hyp=W(' '.join(uit));mis=[]
for o,i1,i2,j1,j2 in difflib.SequenceMatcher(None,ref,hyp,autojunk=False).get_opcodes():
    if o!='equal' and ''.join(ref[i1:i2])!=''.join(hyp[j1:j2]):
        w=[q for q in ref[i1:i2] if q not in namen]
        if w or not ref[i1:i2]:mis.append((' '.join(ref[max(0,i1-2):i2+1]),' '.join(hyp[j1:j2]) or '(niets)',len(w)))
p=round(100*sum(m[2] for m in mis)/len(ref));print(f'VERSTAANBAAR: {100-p}% goed');[print(f'  "{r}" klonk als "{h}"') for r,h,n in mis[:10] if n]
