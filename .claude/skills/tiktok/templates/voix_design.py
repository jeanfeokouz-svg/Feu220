import time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
t=time.time()
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.float32)
print('charge',round(time.time()-t),'s',flush=True)
INS=("Voix masculine française, jeune homme d'une vingtaine d'années, narrateur d'une histoire mystérieuse sur TikTok. "
     "Voix jeune et médium, pas grave, timbre clair et chaleureux, diction naturelle et fluide, débit rapide et captivant, ton intrigué qui fait monter le suspense, aucun accent étranger.")
for i,txt in enumerate(["Dans ce train, personne n'est descendu depuis quarante ans. On y naît. On y grandit. On y vieillit.",
                        "J'ai attendu que ça brûle. Dix secondes. Une minute. Rien."]):
    t=time.time()
    w,sr=m.generate_voice_design(text=txt,language="French",instruct=INS)
    sf.write(f"essai2_{i}.wav",w[0],sr); print('phrase',i,round(time.time()-t),'s pour',round(len(w[0])/sr,1),'s audio',flush=True)
