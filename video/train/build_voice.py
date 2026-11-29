# Recale la timeline sur la voix Qwen : accélère chaque phrase, mesure les mots avec Whisper.
import json, subprocess, os, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
TEMPO=float(os.environ.get('TEMPO','1.25'))
T=json.load(open('voix/timing_main.json',encoding='utf-8'))
m=WhisperModel('small',device='cpu',compute_type='int8')
GAP=0.08; t=0.1; out=[]
for p in T:
    if not p['text']:
        out.append({'id':p['id'],'start':round(t,3),'dur':4.5,'audio':0,'head':0,'file':None,'words':[]}); t+=4.5; continue
    src=f"voix_qwen/l_{p['id']}.wav"; dst=f"voix_qwen/v_{p['id']}.wav"
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',f'atempo={TEMPO}','-ar','44100','-ac','1',dst],check=True)
    a,sr=sf.read(dst); a16=librosa.resample(a.astype(np.float32),orig_sr=sr,target_sr=16000)
    segs,_=m.transcribe(a16,language='fr',word_timestamps=True)
    W=[w for s in segs for w in s.words]
    if not W: raise SystemExit('aucun mot '+p['id'])
    head=max(0,W[0].start-0.04); tail=min(len(a)/sr,W[-1].end+0.06)
    d=tail-head+GAP
    if p['id'] in ('9','14','19','22'): d+=0.2
    out.append({'id':p['id'],'start':round(t,3),'dur':round(d,3),'audio':round(len(a)/sr,3),'head':round(head,3),'file':dst,
                'words':[{'w':w.word.strip(),'t':round(w.start-head+t,3),'d':round(w.end-w.start,3)} for w in W]})
    print(p['id'],round(d,2),' '.join(w.word.strip() for w in W),flush=True)
    t+=d
json.dump({'total':round(t,3),'shots':out},open('timeline.json','w'),ensure_ascii=False)
nw=sum(len(s['words']) for s in out); print('TOTAL',round(t,1),'s débit',round(nw/(t-4.5),2),'mots/s')
