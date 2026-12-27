# Zo schrijf je een film. Kopieer naar videos/<id>/maak.py en draai vanuit de hoofdmap: python3 videos/<id>/maak.py
import sys;sys.path.insert(0,'.')
from teken import *
# (dit dier is expres simpel; dat van jou krijgt veel meer detail)
# het onderwerp teken je zelf, met verlopen, een lichte rand en een donkere onderkant; delen overlappen bij het gewricht
romp=D(L('r','#f6c86a','#d08a2c','#7c4a16'),"<path d='M-230 40C-240 -60 -120 -120 20 -112C150 -106 230 -60 236 20C230 90 120 120 -20 118C-140 116 -224 100 -230 40Z' fill='url(#r)'/><path d='M-190 -30C-120 -88 60 -96 180 -40' stroke='#fff3cf' stroke-width='12' stroke-linecap='round' fill='none' opacity='.6'/>")
kop=D(R('k','#ffdf9a','#e0a03c','#8a541a'),"<circle cx='250' cy='-60' r='92' fill='url(#k)'/><circle cx='282' cy='-78' r='20' fill='#fff'/><circle cx='288' cy='-76' r='11' fill='#1b1410'/><circle cx='292' cy='-81' r='4' fill='#fff'/><path d='M262 -14C288 2 318 -4 330 -22' stroke='#5b3410' stroke-width='8' stroke-linecap='round' fill='none'/>")
poot=lambda x:f"<path d='M{x-26} 60C{x-30} 140 {x-22} 200 {x-24} 250H{x+30}C{x+26} 190 {x+34} 130 {x+30} 60Z' fill='#b87426'/><path d='M{x-26} 250H{x+44}V232H{x-24}Z' fill='#4a2c10'/>"
staart="<path d='M-210 0C-300 -30 -330 -120 -300 -190' stroke='#c07c28' stroke-width='34' stroke-linecap='round' fill='none'/>"
delen=[deel('staart','romp',-210,0,staart,'zwaai',1.5),deel('p1','romp',-130,60,poot(-130),'stap',1,0),deel('p2','romp',150,60,poot(150),'stap',1,3.14),deel('romp','',0,40,romp,'adem',1),deel('kop','romp',190,-20,kop,'zweef',.5)]
f=film(['#8fd0f0','#e9f7fb'],'stof',[dec('ver',.3,berg(180,380,'#9db3c6','#6b86a0')),dec('lucht',.4,wolk(-420,-520,1.2)+wolk(380,-440)),dec('grond',1,gras(250,3)+boom(-560,262,1.5)+struik(480,262))],delen,[
 shot('',[[0,0,0,1],[1,0,0,1.15]],{'romp':[k(0,-90),k(1)]}),
 shot('woorden uit zin',[[0,120,-30,1.9],[1,150,-40,2.1]],{'kop':[k(0),k(.4,0,-10,-8),k(1,0,0,6)]},[fx('klap',.5,300,-60,1,.5,'#ffe23d')],kreet=(.5,'WOW!')),
 shot('andere woorden',[[0,0,0,1.3],[1,-30,0,1.5]],{'staart':[k(0),k(.5,g=25),k(1,g=-20)]},[fx('stof',.3,-100,250)])])
if __name__=='__main__':bewaar(sys.argv[1] if len(sys.argv)>1 else 'videos/<id>/video.json',**{'naam-met-streepje':f})
