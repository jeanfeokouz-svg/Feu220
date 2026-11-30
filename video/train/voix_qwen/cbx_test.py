import time, torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(4)
t=time.time();m=ChatterboxMultilingualTTS.from_pretrained(device="cpu");print('charge',round(time.time()-t),flush=True)
TXT="Crac ! J'ai respiré l'air du dehors. Une fois. Deux fois. J'ai attendu que ça brûle. Dix secondes. Une minute. Rien."
for i,(ex,cfg) in enumerate([(0.7,0.4),(1.0,0.3)]):
    t=time.time();w=m.generate(TXT,language_id="fr",audio_prompt_path="essai2_0.wav",exaggeration=ex,cfg_weight=cfg)
    ta.save(f"cbx_{i}.wav",w,m.sr);print(i,round(time.time()-t),'s',round(w.shape[-1]/m.sr,1),flush=True)
