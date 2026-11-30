import json, time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",device_map="cpu",dtype=torch.float32)
BASE=("Voix masculine française, jeune homme d'une vingtaine d'années, voix jeune et médium, timbre clair et chaleureux, aucun accent étranger. "
      "Il raconte SA propre histoire comme à un ami, de façon très vivante et naturelle, jamais monotone : ")
JEU={'1':"ton posé et intrigant, comme un secret qu'on confie.",
 '4':"voix plus basse, imitant la gravité des anciens sur « dehors, l'air brûle les poumons ».",
 '7':"suspense qui monte, appuie sur « vingt-trois heures douze », mystérieux.",
 '15':"chuchoté, inquiet, appuie sur « jamais été ouvert ».",
 '16':"décidé, un peu tendu, rythme rapide.",
 '17':"voix basse dans le noir, découverte.",
 '18':"lit à voix haute un vieux registre, lent puis choqué sur « plus de trois mille ».",
 '19':"troublé, émotion qui monte sur « exactement le même visage ».",
 '20':"souffle retenu, tendu.",
 '21':"stupéfait, la voix se brise légèrement sur « Et elle lui a répondu ».",
 '22':"révélation, d'abord lent puis de plus en plus fort et amer.",
 '23':"tension extrême, rapide, haletant.",
 '24':"presque un murmure, grave et lourd de sens."}
T={p['id']:p['text'] for p in json.load(open('../voix/timing_main.json',encoding='utf-8'))}
FIX=[('23 h 12','vingt-trois heures douze'),('212','deux cent douze'),('3 000','trois mille'),('« ',''),(' »','')]
import sys
ids=sys.argv[1:] or list(JEU)
for i in ids:
    seed=int(i.split(':')[1]) if ':' in i else 7; i=i.split(':')[0]
    t=T[i]
    for a,b in FIX:t=t.replace(a,b)
    torch.manual_seed(seed); t0=time.time()
    w,sr=m.generate_voice_design(text=t,language="French",instruct=BASE+JEU[i])
    sf.write(f"x_{i}.wav" if seed==7 else f"x_{i}_s{seed}.wav",w[0],sr);print(i,seed,round(time.time()-t0),'s',round(len(w[0])/sr,1),flush=True)
print('FINI')
