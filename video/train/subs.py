import json,re
JAUNE={'crac','respiré','dehors','rien','brûle','train','quarante','poumons','masque','scellé','registre','trois','mille','photo','visage','enfant','grand-mère','signe','poison','quai','porte','levier','saurait','vingt-trois','douze','tache','verte','ouvert'}
key=lambda w:re.sub(r"[^a-zàâçéèêëîïôûùüÿœ'-]","",w.lower())
TL=json.load(open('timeline.json',encoding='utf-8'))
def ts(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h}:{m:02d}:{s:05.2f}"
words=[(w['t'],w['w'],s['id']) for s in TL['shots'] for w in s['words']]
L=[]
for k,(t,w,sid) in enumerate(words):
    nxt=words[k+1][0] if k+1<len(words) else t+0.6
    end=min(nxt,t+0.8)
    txt=w.strip().replace('{','').replace('}','')
    L.append(f"Dialogue: 0,{ts(t)},{ts(end)},Mot,,0,0,0,,{{\\pos(540,1215)\\fscx122\\fscy122\\t(0,80,\\fscx100\\fscy100)}}{'{\\c&H0033D6FF&}' if key(txt) in JAUNE else ''}{txt}")
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Mot,Fredoka Light,128,&H00FFFFFF,&H00FFFFFF,&H00111111,&H64000000,-1,0,0,0,100,100,1,0,1,9,5,5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open('sous-titres.ass','w',encoding='utf-8').write(H+"\n".join(L)+"\n")
# coupes (même règle que la scène)
NOCUT={"2","3","10","21","25","18","20","23"};CUT=1.6;c=[]
for s in TL['shots']:
    c.append(s['start'])
    if s['id'] not in NOCUT and s['dur']>CUT*1.35:
        x=CUT
        while x<s['dur']-.3: c.append(s['start']+x); x+=CUT
json.dump(c,open('coupes.json','w'))
print(len(L),'mots',len(c),'coupes')
