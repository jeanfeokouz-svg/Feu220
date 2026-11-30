# Voix 3 (Qwen VoiceDesign expressive) : silences plafonnés, légère accélération, minutage Whisper aligné sur le script, timeline du remontage.
import json, re, difflib, subprocess, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
ORDRE=['10','12','13','1','4','7','15','16','17','18','19','20','21','22','23','24','25']
TEMPO=1.1; MAXGAP=0.3; GAP=0.08
T={p['id']:p['text'] for p in json.load(open('voix/timing_main.json',encoding='utf-8'))}
FIX=[('23 h 12','vingt-trois heures douze'),('212','deux cent douze'),('3 000','trois mille'),('CRAC.','Crac !'),('« ',''),(' »','')]
wm=WhisperModel('small',device='cpu',compute_type='int8')
def words(a,sr):
    a16=librosa.resample(a.astype(np.float32),orig_sr=sr,target_sr=16000)
    return [w for s in wm.transcribe(a16,language='fr',word_timestamps=True)[0] for w in s.words if re.search(r'\w',w.word)]
key=lambda s:re.sub(r"[^a-zàâçéèêëîïôûùüÿœ0-9]","",s.lower())
out=[];t=0.0
for i in ORDRE:
    if i=='25': out.append({'id':'25','start':round(t,3),'dur':3.6,'audio':0,'head':0,'file':None,'words':[]}); t+=3.6; continue
    a,sr=sf.read(f'voix_qwen/x_{i}.wav'); a=a if a.ndim==1 else a.mean(1)
    W=words(a,sr)
    # plafonner les silences entre les mots
    parts=[];prev=0.0;fade=int(.01*sr)
    for k,w in enumerate(W):
        s0=w.start
        if k==0: prev=max(0,s0-0.05)
        else:
            gap=s0-W[k-1].end
            if gap>MAXGAP: parts.append(a[int(prev*sr):int((W[k-1].end+MAXGAP/2)*sr)]); prev=s0-MAXGAP/2
    parts.append(a[int(prev*sr):int(min(len(a)/sr,W[-1].end+0.08)*sr)])
    for p in parts:
        if len(p)>2*fade: p[:fade]*=np.linspace(0,1,fade); p[-fade:]*=np.linspace(1,0,fade)
    b=np.concatenate(parts); sf.write(f'voix_qwen/c_{i}.wav',b,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'voix_qwen/c_{i}.wav','-af',f'atempo={TEMPO}','-ar','44100','-ac','1',f'voix_qwen/v3_{i}.wav'],check=True)
    c,sr2=sf.read(f'voix_qwen/v3_{i}.wav'); W=words(c,sr2)
    head=max(0,W[0].start-0.04); tail=min(len(c)/sr2,W[-1].end+0.06); d=tail-head+GAP
    if i in('13','22'): d+=0.2
    txt=T[i]
    for x,y in FIX: txt=txt.replace(x,y)
    sw=[w for w in re.sub(r"[.,:;!?…]","",txt).split() if w]
    m=[]
    for w in W:
        ww=w.word.strip()
        if m and (ww.startswith("'") or ww.startswith('-')): m[-1]['w']+=ww; m[-1]['e']=w.end
        else: m.append({'w':ww,'s':w.start,'e':w.end})
    A=[key(x) for x in sw];B=[key(x['w']) for x in m];new=[None]*len(sw)
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B).get_opcodes():
        if op=='equal':
            for q in range(i2-i1): new[i1+q]=(m[j1+q]['s'],m[j1+q]['e'])
        elif op in('replace','delete'):
            t0=m[j1]['s'] if j2>j1 else (m[j1-1]['e'] if j1>0 else head); t1=m[j2-1]['e'] if j2>j1 else (m[j1]['s'] if j1<len(m) else t0+.3*(i2-i1))
            L=[len(x) for x in sw[i1:i2]];S=sum(L);acc=t0
            for q in range(i2-i1): dd=(t1-t0)*L[q]/S; new[i1+q]=(acc,acc+dd); acc+=dd
    out.append({'id':i,'start':round(t,3),'dur':round(d,3),'audio':round(len(c)/sr2,3),'head':round(head,3),'file':f'voix_qwen/v3_{i}.wav',
                'words':[{'w':sw[q],'t':round(new[q][0]-head+t,3),'d':round(new[q][1]-new[q][0],3)} for q in range(len(sw))]})
    print(i,round(d,2),' '.join(x['w'] for x in m),flush=True); t+=d
json.dump({'total':round(t,3),'shots':out},open('timeline.json','w'),ensure_ascii=False)
nw=sum(len(s['words']) for s in out);print('TOTAL',round(t,1),'s | débit',round(nw/(t-3.6),2),'mots/s')
