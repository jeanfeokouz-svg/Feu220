import time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.float32)
BASE=("Voix masculine française, jeune homme d'une vingtaine d'années, voix jeune et médium, timbre clair et chaleureux, aucun accent étranger. "
      "Il raconte SA propre histoire comme à un ami, de façon très vivante et naturelle, jamais monotone : ")
TXT="Crac ! J'ai respiré l'air du dehors. Une fois. Deux fois. J'ai attendu que ça brûle. Dix secondes. Une minute. Rien."
for i,jeu in enumerate(["le souffle court sur « Crac », puis il ralentit et baisse la voix, presque un murmure tendu sur « Dix secondes. Une minute. », et lâche « Rien » avec incrédulité.",
                        "énergie haute et haletante comme s'il revivait la scène, la voix qui monte sur l'action, puis un silence lourd et un « Rien » soufflé, stupéfait."]):
    t=time.time();w,sr=m.generate_voice_design(text=TXT,language="French",instruct=BASE+jeu)
    sf.write(f"expr_{i}.wav",w[0],sr);print(i,round(time.time()-t),'s',round(len(w[0])/sr,1),flush=True)
