import json, numpy as np, subprocess, wave
from scipy import signal
SR=44100; rng=np.random.default_rng(3)
TL=json.load(open('timeline.json',encoding='utf-8')); TOT=TL['total']+0.3; N=int(TOT*SR)
S={s['id']:s for s in TL['shots']}; CUTS=json.load(open('coupes.json'))
st=lambda i:S[i]['start']; en=lambda i:S[i]['start']+S[i]['dur']
def lp(x,f,o=2):b,a=signal.butter(o,f/(SR/2));return signal.lfilter(b,a,x)
def hp(x,f,o=2):b,a=signal.butter(o,f/(SR/2),'high');return signal.lfilter(b,a,x)
def bp(x,f1,f2,o=2):b,a=signal.butter(o,[f1/(SR/2),f2/(SR/2)],'band');return signal.lfilter(b,a,x)
T=np.arange(N)/SR
def env(points):return np.interp(T,[p[0] for p in points],[p[1] for p in points])
def add(buf,x,t0,g=1.0):
    i=int(t0*SR)
    if i<0: x=x[-i:]; i=0
    j=min(N,i+len(x))
    if i<N: buf[i:j]+=x[:j-i]*g
def noise(d):return rng.standard_normal(int(d*SR))
def tt(d):return np.arange(int(d*SR))/SR
mtof=lambda m:440*2**((m-69)/12)
# ================= BRUITAGES =================
sfx=np.zeros(N)
brown=np.cumsum(rng.standard_normal(N));brown=hp(brown,20);brown/=np.abs(brown).max()
rumble=lp(brown,180)
speed=env([(0,1),(st('6'),1),(st('6')+.1,1.8),(en('6'),1.8),(en('6')+.05,1),(st('7'),1),(en('7')-.3,.15),(st('8'),.12),(en('8'),.12),(st('9'),1),(st('15'),.6),(st('20'),.6),(en('20')-.4,.12),(en('22'),.12),(st('23'),.4),(TOT,.4)])
lvl=env([(0,0),(0.4,1),(st('15'),.55),(st('16'),.35),(en('19'),.35),(st('20'),.55),(st('25'),.4),(en('25'),0),(TOT,0)])
sfx+=rumble*lvl*0.3
phase=np.cumsum(speed/0.8)/SR; ticks=np.where(np.diff(np.floor(phase))>0)[0]
clk=np.exp(-tt(.06)/.012)*bp(noise(.06),150,1600);clk/=np.abs(clk).max()
for i in ticks: add(sfx,clk,i/SR,lvl[i]*.3); add(sfx,clk,i/SR+.13,lvl[i]*.24)
wind=bp(rng.standard_normal(N),400,2400)*(1+.5*np.sin(T*2*np.pi*.3)+.3*np.sin(T*2*np.pi*1.7))
sfx+=wind*env([(0,0),(st('9'),0),(en('9'),.8),(st('10'),1.2),(en('11'),1),(st('12'),.55),(en('13'),.35),(en('14'),.1),(st('15'),0),(TOT,0)])*0.16
x=tt(1.4);crash=hp(noise(1.4),2500)*np.exp(-x/.25)
for k in range(40):
    t0=rng.uniform(0,.9);f=rng.uniform(3000,9000);crash+=np.sin(2*np.pi*f*x)*np.exp(-np.clip(x-t0,0,None)/.02)*(x>=t0)*.25
add(sfx,crash/np.abs(crash).max()*.9+np.sin(2*np.pi*55*x)*np.exp(-x/.2)*.8,st('10')+.02)
def breath(d):L=int(d*SR);return bp(rng.standard_normal(L),500,3000)*np.sin(np.linspace(0,np.pi,L))**2
for i,t0 in enumerate(np.arange(st('12')+.15,en('13')-.4,1.2)):add(sfx,breath(.6),t0,.1 if i<3 else .06)
def rustle(d):L=int(d*SR);e=np.abs(signal.lfilter([1],[1,-.995],rng.standard_normal(L)));e=e/e.max()*np.sin(np.linspace(0,np.pi,L));return bp(rng.standard_normal(L),1500,6000)*e
x=tt(.4);bt=lp(noise(.4),300)*np.exp(-x/.06);add(sfx,bt/np.abs(bt).max(),st('17')+.5,.5);add(sfx,rustle(1),st('17')+.7,.25)
def scratch(d):L=int(d*SR);return bp(rng.standard_normal(L),2000,7000)*(.6+.4*np.sin(np.arange(L)/SR*2*np.pi*14))*np.hanning(L)
add(sfx,scratch(1.3),st('18')+.5,.12);add(sfx,scratch(1.3),st('18')+2.0,.12);add(sfx,rustle(.8),st('19')+.05,.15)
x=tt(1.4);f=np.interp(x,[0,1.4],[180,140]);cre=bp(signal.sawtooth(2*np.pi*np.cumsum(f)/SR)*(.5+.5*np.sin(2*np.pi*7*x)),300,2500)*np.hanning(len(x));add(sfx,cre/np.abs(cre).max(),st('23')+.5,.12)
x=tt(.5);clank=(np.sin(2*np.pi*420*x)+.6*np.sin(2*np.pi*1130*x)+.3*np.sin(2*np.pi*2210*x))*np.exp(-x/.09);add(sfx,clank/np.abs(clank).max(),st('24')+1.6,.35)
x=tt(.35);hb=np.sin(2*np.pi*55*x)*np.exp(-x/.07)
for t0 in np.arange(st('25')+.05,en('25'),0.75):add(sfx,hb,t0,1.0);add(sfx,hb,t0+.2,.65)
# whoosh à chaque coupe
for c in CUTS[1:]:
    L=int(.32*SR);w=bp(rng.standard_normal(L),600,5000)*np.linspace(0,1,L)**2*np.exp(-np.linspace(0,1,L)*0)
    w=w*np.hanning(L);add(sfx,w/np.abs(w).max(),c-.22,.07)
# ================= MUSIQUE (104 bpm) =================
BPM=104;B=60/BPM;bar=4*B
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]];roots=[45,41,36,43]
def kick():x=tt(.35);f=45+110*np.exp(-x/.03);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x/.18)
def snare():x=tt(.25);return bp(noise(.25),900,6000)*np.exp(-x/.07)+np.sin(2*np.pi*190*x)*np.exp(-x/.05)*.5
def hat(d=.04):x=tt(d);return hp(noise(d),7000)*np.exp(-x/(d/3))
def pluck(m,d=.3):x=tt(d);return (np.sin(2*np.pi*mtof(m)*x)+.4*np.sin(4*np.pi*mtof(m)*x)+.15*signal.sawtooth(2*np.pi*mtof(m)*x))*np.exp(-x/.11)
def bassn(m,d):x=tt(d);b=signal.sawtooth(2*np.pi*mtof(m)*x)*.6+np.sin(2*np.pi*mtof(m)*x);return lp(b,500)*np.minimum(1,x/.01)*np.exp(-x/(d*.8))
K,SN,HH,BS,AR,PD=[np.zeros(N) for _ in range(6)]
def sec(t):
    if t<st('4'):return 'intro'
    if t<st('9'):return 'groove'
    if t<st('10'):return 'pre'
    if t<st('10')+.5:return 'stop'
    if t<en('14'):return 'drop'
    if t<st('20'):return 'myst'
    if t<st('25'):return 'build'
    return 'off'
nb=int(TOT/B)+1
for b in range(nb):
    t=b*B; s=sec(t); bi=b%4; ch=chords[(b//4)%4]; r=roots[(b//4)%4]
    if s=='off' or s=='stop':continue
    # grosse caisse
    if s=='intro' and bi==0:add(K,kick(),t,.8)
    if s in('groove','build') and bi in(0,2):add(K,kick(),t,1)
    if s=='drop' or (s=='build' and t>st('25')-bar*2):add(K,kick(),t,1)
    # caisse claire
    if s in('groove','drop','build') and bi in(1,3):add(SN,snare(),t,.7 if s!='groove' else .45)
    # charleston
    if s in('intro','groove','pre','myst','build'):
        for h in range(2):add(HH,hat(),t+h*B/2,.35 if h else .25)
    if s=='drop':
        for h in range(4):add(HH,hat(),t+h*B/4,.3)
    # basse
    if s in('groove','drop','build'):
        for h in range(2):add(BS,bassn(r,B/2*.9),t+h*B/2,1 if h==0 else .7)
    if s=='myst' and bi==0:add(BS,bassn(r-12+12,bar*.9),t,.8)
    # arpège
    if s in('intro','groove','pre','drop','build','myst'):
        step=4 if s!='myst' else 2
        for h in range(step):
            if s=='myst' and (b+h)%2:continue
            m=ch[(bi*step+h)%3]+12+(12 if s in('drop','build') and h%2 else 0)
            add(AR,pluck(m),t+h*B/step,.35)
# nappe
for k in range(int(TOT/bar)+1):
    t0=k*bar;s=sec(t0+.01)
    if s in('off',):continue
    ch=chords[k%4];x=tt(bar+.8);e=np.minimum(1,x/.6)*np.exp(-np.clip(x-bar,0,None)/.3)
    add(PD,sum(np.sin(2*np.pi*mtof(m)*x)+.3*np.sin(4*np.pi*mtof(m)*x) for m in ch)*e,t0,.25)
# roulement de caisse claire avant le vote, montées
t0=st('25')-2.4
for i in range(24):tr=t0+2.4*(1-(1-i/24)**1.6);add(SN,snare(),tr,.25+.5*i/24)
def riser(d):x=tt(d);f=300+3000*(x/d)**2;return bp(noise(d),200,6000)*(x/d)**2
add(PD,riser(st('10')-st('9')),st('9'),.25);add(PD,riser(st('25')-st('20')),st('20'),.15)
# boum au CRAC et au vote
x=tt(1.5);boom=np.sin(2*np.pi*40*x)*np.exp(-x/.5);add(K,boom,st('10'),1.2);add(K,boom,st('25'),1.0)
music=lp(K,4000)*.9+SN*.5+HH*.35+BS*.6+AR*.35+lp(PD,2500)*.22
import os
if os.path.exists('musique_ref.wav') and os.environ.get('MUSIQUE','ref')=='ref':
    raw=subprocess.run(['ffmpeg','-v','error','-i','musique_ref.wav','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    r=np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768; music=np.zeros(N); n=min(N,len(r)); music[:n]=r[:n]
    music*=np.clip((TOT-T)/1.0,0,1)
music=music/np.abs(music).max()
mlev=1 if os.environ.get('MUSIQUE','ref')=='ref' else env([(0,.0),(.3,.85),(st('9'),.85),(st('15'),.9),(st('15')+.3,.7),(st('20'),.75),(st('25'),1),(TOT,1)])
music*=mlev
# ================= VOIX =================
voice=np.zeros(N)
for s in TL['shots']:
    if not s['audio']:continue
    raw=subprocess.run(['ffmpeg','-v','error','-i',s.get('file') or f"voix/{s['id']}.mp3",'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768;add(voice,x[int(s['head']*SR):],s['start'])
ve=lp(np.abs(voice),5);ve/=ve.max()+1e-9;duck=1-0.55*np.clip(ve*3,0,1)
def save(name,x):
    x=x/np.abs(x).max()*0.95;y=(x*32767).astype(np.int16)
    with wave.open(name,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes())
save('mix_musique.wav',voice*1.0+sfx*duck*.55+music*duck*.38)
save('mix_sans_musique.wav',voice*1.0+sfx*duck*.55)
save('musique_seule.wav',music)
print('ok',round(TOT,2))
