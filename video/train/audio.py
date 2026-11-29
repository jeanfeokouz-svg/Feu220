import json, numpy as np, subprocess, wave
from scipy import signal
SR=44100; rng=np.random.default_rng(3)
TL=json.load(open('timeline.json',encoding='utf-8')); TOT=TL['total']+0.5; N=int(TOT*SR)
S={s['id']:s for s in TL['shots']}
def st(i):return S[i]['start']
def en(i):return S[i]['start']+S[i]['dur']
def lp(x,f,o=2):b,a=signal.butter(o,f/(SR/2));return signal.lfilter(b,a,x)
def hp(x,f,o=2):b,a=signal.butter(o,f/(SR/2),'high');return signal.lfilter(b,a,x)
def bp(x,f1,f2,o=2):b,a=signal.butter(o,[f1/(SR/2),f2/(SR/2)],'band');return signal.lfilter(b,a,x)
def env_lin(points):
    t=np.arange(N)/SR; xs=[p[0] for p in points]; ys=[p[1] for p in points]; return np.interp(t,xs,ys)
def add(buf,x,t0,g=1.0):
    i=int(t0*SR); j=min(N,i+len(x)); 
    if i<N: buf[i:j]+=x[:j-i]*g
sfx=np.zeros(N)
# ---- roulement du train
brown=np.cumsum(rng.standard_normal(N));brown=hp(brown,20);brown/=np.abs(brown).max()
rumble=lp(brown,180)*0.9+lp(bp(rng.standard_normal(N),300,900),900)*0.05
# vitesse (relative) dans le temps -> cadence des claquements
night_slow=[st('7'),en('7'),st('20'),en('20')]
speed=env_lin([(0,1),(st('6'),1),(st('6')+.1,1.7),(en('6'),1.7),(en('6')+.05,1),(st('7'),1),(en('7')-.3,.15),(st('8'),.12),(en('8'),.12),(st('9'),1),(st('15'),.6),(st('20'),.6),(en('20')-.4,.12),(en('22'),.12),(st('23'),.4),(TOT,.4)])
lvl=env_lin([(0,0),(0.8,1),(st('10'),1),(st('15'),.55),(st('16'),.35),(en('19'),.35),(st('20'),.55),(st('25'),.45),(en('25'),0),(TOT,0)])
sfx+=rumble*lvl*0.35
# claquements (double clac) selon la vitesse
phase=np.cumsum(speed/0.85)/SR; ticks=np.where(np.diff(np.floor(phase))>0)[0]
clk=np.exp(-np.arange(int(.06*SR))/(.012*SR))*bp(rng.standard_normal(int(.06*SR)),150,1600)
clk/=np.abs(clk).max()
for i in ticks:
    t=i/SR; g=lvl[i]*0.35
    add(sfx,clk,t,g); add(sfx,clk,t+0.13,g*0.8)
# ---- vent / sable (plans 9 à 14)
wind=bp(rng.standard_normal(N),400,2400); wmod=1+0.5*np.sin(np.arange(N)/SR*2*np.pi*0.3)+0.3*np.sin(np.arange(N)/SR*2*np.pi*1.7)
wenv=env_lin([(0,0),(st('9'),0),(en('9'),.8),(st('10'),1.2),(en('11'),1),(st('12'),.55),(en('13'),.35),(en('14'),.1),(st('15'),0),(TOT,0)])
sfx+=wind*wmod*wenv*0.18
# ---- verre qui éclate (plan 10)
L=int(1.4*SR); tt=np.arange(L)/SR
crash=hp(rng.standard_normal(L),2500)*np.exp(-tt/0.25)
for k in range(40):
    t0=rng.uniform(0,.9); f=rng.uniform(3000,9000); seg=np.sin(2*np.pi*f*tt)*np.exp(-np.clip(tt-t0,0,None)/0.02)*(tt>=t0); crash+=seg*0.25
thump=np.sin(2*np.pi*60*tt)*np.exp(-tt/0.12)
add(sfx,crash/np.abs(crash).max()*0.9+thump*0.6,st('10')+0.02)
# ---- respiration (plans 12-13)
def breath(d,inh=True):
    L=int(d*SR);x=bp(rng.standard_normal(L),500,3000);e=np.sin(np.linspace(0,np.pi,L))**2;return x*e
for i,t0 in enumerate(np.arange(st('12')+.2,en('13')-.5,1.5)):
    add(sfx,breath(.7),t0,0.10 if i<4 else 0.06)
# ---- livre, pages, plume
def rustle(d):
    L=int(d*SR);x=bp(rng.standard_normal(L),1500,6000);e=np.abs(signal.lfilter([1],[1,-.995],rng.standard_normal(L)));e=e/e.max()*np.sin(np.linspace(0,np.pi,L));return x*e
L=int(.4*SR);tt=np.arange(L)/SR;bookthud=lp(rng.standard_normal(L),300)*np.exp(-tt/0.06)
add(sfx,bookthud/np.abs(bookthud).max(),st('17')+.6,0.5); add(sfx,rustle(1.2),st('17')+.9,0.25)
add(sfx,rustle(.8),st('18')+.1,0.18)
def scratch(d):
    L=int(d*SR);x=bp(rng.standard_normal(L),2000,7000)*(0.6+0.4*np.sin(np.arange(L)/SR*2*np.pi*14));return x*np.hanning(L)
add(sfx,scratch(1.6),st('18')+.6,0.12); add(sfx,scratch(1.8),st('18')+2.4,0.12)
add(sfx,rustle(.9),st('19')+.1,0.15)
# ---- grincement métallique (plan 23) et levier (plan 24)
L=int(1.6*SR);tt=np.arange(L)/SR;f=np.interp(tt,[0,1.6],[180,140]);cre=signal.sawtooth(2*np.pi*np.cumsum(f)/SR)*(0.5+0.5*np.sin(2*np.pi*7*tt));cre=bp(cre,300,2500)*np.hanning(L)
add(sfx,cre/np.abs(cre).max(),st('23')+.8,0.12)
L=int(.5*SR);tt=np.arange(L)/SR;clank=(np.sin(2*np.pi*420*tt)+.6*np.sin(2*np.pi*1130*tt)+.3*np.sin(2*np.pi*2210*tt))*np.exp(-tt/0.09)
add(sfx,clank/np.abs(clank).max(),st('24')+1.75,0.35)
# ---- battements de cœur (vote)
L=int(.35*SR);tt=np.arange(L)/SR;hb=np.sin(2*np.pi*55*tt)*np.exp(-tt/0.07)
for t0 in np.arange(st('25')+.1,en('25'),0.85):add(sfx,hb,t0,0.9);add(sfx,hb,t0+.22,0.6)
# ---- whoosh au plan 6 (vitesse)
add(sfx,bp(rng.standard_normal(int(1.2*SR)),300,3000)*np.hanning(int(1.2*SR)),st('6'),0.2)
# ---- musique : nappe douce (accords) en code
mus=np.zeros(N); chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]] # Am F C G
bar=4.8; t=np.arange(N)/SR
def mtof(m):return 440*2**((m-69)/12)
for k in range(int(TOT/bar)+1):
    c=chords[k%4]; i0=int(k*bar*SR); L=int((bar+1.5)*SR); tt=np.arange(L)/SR
    e=np.minimum(1,tt/1.2)*np.exp(-np.clip(tt-bar,0,None)/0.6)
    x=sum(np.sin(2*np.pi*mtof(m)*tt)+.35*np.sin(2*np.pi*mtof(m)*2*tt+.3) for m in c)+.6*np.sin(2*np.pi*mtof(c[0]-12)*tt)
    # petite mélodie de piano toutes les 2 mesures
    j=min(N,i0+L); mus[i0:j]+=(x*e)[:j-i0]
    if k%2==0:
        for q,m in enumerate([c[2]+12,c[1]+12,c[0]+12]):
            p0=i0+int(q*1.2*SR);LL=int(1.6*SR);tq=np.arange(LL)/SR;n=np.sin(2*np.pi*mtof(m)*tq)*np.exp(-tq/0.5)
            jj=min(N,p0+LL);mus[p0:jj]+=(n*0.8)[:jj-p0]
# écho simple
d=int(.37*SR);
for g in [.35,.2,.1]:mus[d:]+=mus[:-d]*g; d+=int(.37*SR)
mus=lp(mus,3500);mus/=np.abs(mus).max()
menv=env_lin([(0,0),(1.5,.55),(st('9'),.5),(st('10'),0),(en('14'),0),(st('15'),.35),(st('16'),.55),(st('20'),.7),(en('24'),.8),(st('25')+.05,0),(TOT,0)])
music=mus*menv*0.16
# ---- voix
voice=np.zeros(N)
for s in TL['shots']:
    if not s['audio']: continue
    raw=subprocess.run(['ffmpeg','-v','error','-i',f"voix/{s['id']}.mp3",'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768; add(voice,x,s['start'],1.0)
# ducking : baisser sfx/musique sous la voix
venv=np.abs(voice);venv=lp(venv,4);venv=venv/ (venv.max()+1e-9); duck=1-0.45*np.clip(venv*3,0,1)
def save(name,x):
    x=x/np.abs(x).max()*0.95; y=(x*32767).astype(np.int16)
    with wave.open(name,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes())
save('mix_musique.wav',voice*1.0+sfx*duck*0.6+music*duck)
save('mix_sans_musique.wav',voice*1.0+sfx*duck*0.6)
print('ok',round(TOT,2))
