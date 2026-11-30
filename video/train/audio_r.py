# Son du remontage : voix 3 + bruitages + musique de la référence (abaissée sous la voix).
import json, numpy as np, subprocess, wave
from scipy import signal
SR=44100; rng=np.random.default_rng(5)
TL=json.load(open('timeline.json',encoding='utf-8')); TOT=TL['total']+0.2; N=int(TOT*SR); S={s['id']:s for s in TL['shots']}
CUTS=json.load(open('coupes.json'))
st=lambda i:S[i]['start']; en=lambda i:S[i]['start']+S[i]['dur']; T=np.arange(N)/SR
def lp(x,f):b,a=signal.butter(2,f/(SR/2));return signal.lfilter(b,a,x)
def hp(x,f):b,a=signal.butter(2,f/(SR/2),'high');return signal.lfilter(b,a,x)
def bp(x,f1,f2):b,a=signal.butter(2,[f1/(SR/2),f2/(SR/2)],'band');return signal.lfilter(b,a,x)
def env(p):return np.interp(T,[x[0] for x in p],[x[1] for x in p])
def add(buf,x,t0,g=1.):
    i=int(t0*SR);j=min(N,i+len(x))
    if 0<=i<N:buf[i:j]+=x[:j-i]*g
tt=lambda d:np.arange(int(d*SR))/SR; noise=lambda d:rng.standard_normal(int(d*SR))
sfx=np.zeros(N)
br=np.cumsum(rng.standard_normal(N));br=hp(br,20);br/=np.abs(br).max()
lvl=env([(0,1),(st('15'),.5),(st('16'),.35),(en('19'),.35),(st('20'),.55),(st('25'),.4),(TOT,0)])
sfx+=lp(br,180)*lvl*.3
speed=env([(0,1),(st('7'),1),(en('7')-.3,.2),(st('15'),.5),(st('20'),.5),(en('20'),.12),(en('22'),.12),(st('23'),.4),(TOT,.4)])
ph=np.cumsum(speed/.8)/SR;ticks=np.where(np.diff(np.floor(ph))>0)[0]
clk=np.exp(-tt(.06)/.012)*bp(noise(.06),150,1600);clk/=np.abs(clk).max()
for i in ticks:add(sfx,clk,i/SR,lvl[i]*.3);add(sfx,clk,i/SR+.13,lvl[i]*.24)
wind=bp(rng.standard_normal(N),400,2400)*(1+.5*np.sin(T*2*np.pi*.3))
sfx+=wind*env([(0,1.2),(en('12'),.6),(en('13'),.2),(st('1'),0),(TOT,0)])*.16
x=tt(1.4);cr=hp(noise(1.4),2500)*np.exp(-x/.25)
for k in range(40):
    t0=rng.uniform(0,.9);f=rng.uniform(3000,9000);cr+=np.sin(2*np.pi*f*x)*np.exp(-np.clip(x-t0,0,None)/.02)*(x>=t0)*.25
add(sfx,cr/np.abs(cr).max()*.9+np.sin(2*np.pi*55*x)*np.exp(-x/.2)*.8,0.0)
def breath(d):L=int(d*SR);return bp(rng.standard_normal(L),500,3000)*np.sin(np.linspace(0,np.pi,L))**2
for t0 in np.arange(st('12')+.1,en('13')-.4,1.3):add(sfx,breath(.6),t0,.08)
def rustle(d):L=int(d*SR);e=np.abs(signal.lfilter([1],[1,-.995],rng.standard_normal(L)));e=e/e.max()*np.sin(np.linspace(0,np.pi,L));return bp(rng.standard_normal(L),1500,6000)*e
x=tt(.4);bt=lp(noise(.4),300)*np.exp(-x/.06);add(sfx,bt/np.abs(bt).max(),st('17')+.5,.5);add(sfx,rustle(1),st('17')+.7,.25);add(sfx,rustle(.8),st('19')+.05,.15)
x=tt(1.4);f=np.interp(x,[0,1.4],[180,140]);cre=bp(signal.sawtooth(2*np.pi*np.cumsum(f)/SR)*(.5+.5*np.sin(2*np.pi*7*x)),300,2500)*np.hanning(len(x));add(sfx,cre/np.abs(cre).max(),st('23')+.4,.12)
x=tt(.5);cl=(np.sin(2*np.pi*420*x)+.6*np.sin(2*np.pi*1130*x))*np.exp(-x/.09);add(sfx,cl/np.abs(cl).max(),st('24')+.9,.35)
x=tt(.35);hb=np.sin(2*np.pi*55*x)*np.exp(-x/.07)
for t0 in np.arange(st('25')+.05,en('25'),.75):add(sfx,hb,t0,1.);add(sfx,hb,t0+.2,.65)
for c in CUTS[1:]:
    L=int(.3*SR);w=bp(rng.standard_normal(L),600,5000)*np.linspace(0,1,L)**2*np.hanning(L);add(sfx,w/np.abs(w).max(),c-.2,.06)
voice=np.zeros(N)
for s in TL['shots']:
    if not s['file']:continue
    raw=subprocess.run(['ffmpeg','-v','error','-i',s['file'],'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768;add(voice,x[int(s['head']*SR):],s['start'])
raw=subprocess.run(['ffmpeg','-v','error','-i','musique_ref.wav','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
mu=np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768;mus=np.zeros(N);n=min(N,len(mu));mus[:n]=mu[:n];mus/=np.abs(mus).max()+1e-9
mus*=np.clip((TOT-T)/.8,0,1)
ve=lp(np.abs(voice),5);ve/=ve.max()+1e-9;duck=1-.55*np.clip(ve*3,0,1)
def save(nm,x):
    x=x/np.abs(x).max()*.95;y=(x*32767).astype(np.int16)
    with wave.open(nm,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes())
save('mix_musique.wav',voice+sfx*duck*.55+mus*duck*.38);save('mix_sans_musique.wav',voice+sfx*duck*.55)
print('ok',round(TOT,2))
