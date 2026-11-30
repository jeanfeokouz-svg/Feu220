# Remontage de la partie 1 pour la rétention : ouverture choc, plans retirés, textes fixes, mots clés en jaune.
# Réutilise les images (frames/) et le son (mix_sans_musique.wav, musique_ref.wav) déjà rendus.
import json, os, re, wave, subprocess, numpy as np
from scipy import signal
FPS=24; SR=44100
TL=json.load(open('timeline.json',encoding='utf-8')); S={s['id']:s for s in TL['shots']}
# (id, décalage début, fin forcée ou None)
ORDRE=[('10',0,None),('12',0,None),('13',0,None),            # ouverture choc
       ('1',0,None),('4',0,None),('7',0,None),                 # le monde et la règle
       ('15',0,None),('16',0,None),('17',0,None),('18',0,None),('19',0,None),
       ('20',0,None),('21',0,None),('22',0,None),('23',0,None),('24',0,None),
       ('25',0,3.6)]                                           # vote raccourci
JAUNE={'crac','respiré','dehors','rien','brûle','train','quarante','poumons','masque','scellé','registre','trois','mille',
       'photo','visage','enfant','grand-mère','signe','poison','quai','porte','levier','saurait','vingt-trois','douze','tache','verte','ouvert'}
def rd(f):
    w=wave.open(f);a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768;return a
mix=rd('mix_sans_musique.wav')
raw=subprocess.run(['ffmpeg','-v','error','-i','musique_ref.wav','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
mus=np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768
os.makedirs('frames_r',exist_ok=True)
for f in os.listdir('frames_r'): os.remove(os.path.join('frames_r',f))
audio=[];words=[];t=0.0;k=0;segs=[]
for sid,off,fin in ORDRE:
    s=S[sid];a=s['start']+off;b=s['start']+(fin if fin else s['dur'])
    f0=round(a*FPS);f1=round(b*FPS)
    for f in range(f0,f1):
        src=max(f,f0+6) if sid=='10' else f   # fige l'image le temps que le flash blanc disparaisse
        os.symlink(os.path.abspath(f'frames/f{min(src,2139):05d}.jpg'),f'frames_r/f{k:05d}.jpg');k+=1
    seg=mix[int(f0/FPS*SR):int(f1/FPS*SR)].copy();n=int(.01*SR);seg[:n]*=np.linspace(0,1,n);seg[-n:]*=np.linspace(1,0,n);audio.append(seg)
    for w in s['words']:
        if a-.05<=w['t']<b: words.append({'w':w['w'],'t':w['t']-a+t})
    segs.append((sid,round(t,2)));t+=(f1-f0)/FPS
vo=np.concatenate(audio);N=len(vo);TOT=N/SR
m=np.zeros(N);m[:min(N,len(mus))]=mus[:N];m/=np.abs(m).max()+1e-9
e=np.abs(vo);b,aa=signal.butter(2,5/(SR/2));e=signal.lfilter(b,aa,e);e/=e.max()+1e-9;duck=1-0.55*np.clip(e*3,0,1)
fade=np.clip((TOT-np.arange(N)/SR)/0.8,0,1)
def save(name,x):
    x=x/np.abs(x).max()*.95;y=(x*32767).astype(np.int16)
    with wave.open(name,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes())
save('remix_musique.wav',vo+m*duck*fade*.38);save('remix_sans_musique.wav',vo)
# ---- sous-titres + textes fixes
def ts(x):h=int(x//3600);mi=int(x%3600//60);se=x%60;return f"{h}:{mi:02d}:{se:05.2f}"
key=lambda w:re.sub(r"[^a-zàâçéèêëîïôûùüÿœ'-]","",w.lower())
L=[]
for i,w in enumerate(words):
    end=min(words[i+1]['t'] if i+1<len(words) else w['t']+.6,w['t']+.8)
    col='{\\c&H0033D6FF&}' if key(w['w']) in JAUNE else ''
    L.append(f"Dialogue: 0,{ts(w['t'])},{ts(end)},Mot,,0,0,0,,{{\\pos(540,1215)\\fscx122\\fscy122\\t(0,80,\\fscx100\\fscy100)}}{col}{w['w']}")
vote=[x for x in segs if x[0]=='25'][0][1]
HAUT=[(0,3.2,"L'air du dehors\\Ndevait me tuer."),
      (3.4,9.0,"À la fin, c'est TOI\\Nqui choisis : A ou B"),
      (30,34.5,"Reste jusqu'au bout :\\Nc'est toi qui décides")]
for a,b,txt in HAUT:
    st='Accroche' if a==0 else 'Rappel'
    L.append(f"Dialogue: 1,{ts(a)},{ts(min(b,vote))},{st},,0,0,0,,{{\\fad(0,150)}}{txt}")
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Mot,Fredoka Light,128,&H00FFFFFF,&H00FFFFFF,&H00111111,&H64000000,-1,0,0,0,100,100,1,0,1,9,5,5,40,40,40,1
Style: Accroche,Fredoka Light,112,&H00FFFFFF,&H00FFFFFF,&H00111111,&H64000000,-1,0,0,0,100,100,0,0,1,8,4,8,60,60,250,1
Style: Rappel,Fredoka Light,70,&H0033D6FF,&H00FFFFFF,&H00111111,&H64000000,-1,0,0,0,100,100,0,0,1,6,3,8,70,70,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open('remix.ass','w',encoding='utf-8').write(H+"\n".join(L)+"\n")
print('durée',round(TOT,2),'s | images',k,'| mots',len(words),'| vote à',vote,'s');print(segs)
