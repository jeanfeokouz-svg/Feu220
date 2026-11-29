import json, time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.float32)
REF="essai2_0.wav"; REFT="Dans ce train, personne n'est descendu depuis quarante ans. On y naît. On y grandit. On y vieillit."
T=json.load(open('../voix/timing_main.json',encoding='utf-8'))
FIX=[('23 h 12','vingt-trois heures douze'),('212','deux cent douze'),('3 000','trois mille'),('CRAC.','Crac !'),('« ',''),(' »','')]
for p in T:
    if not p['text']: continue
    t=p['text']
    for a,b in FIX: t=t.replace(a,b)
    t0=time.time()
    w,sr=m.generate_voice_clone(text=t,language="French",ref_audio=REF,ref_text=REFT)
    sf.write(f"l_{p['id']}.wav",w[0],sr); print(p['id'],round(time.time()-t0),'s',round(len(w[0])/sr,1),flush=True)
print('FINI')
