import asyncio, json, re, os, subprocess, sys, certifi
certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import edge_tts
PROXY=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
src=open('/home/user/Feu220/histoires/le-train.md',encoding='utf-8').read()
part=sys.argv[1] if len(sys.argv)>1 else 'main'
sec={'main':src.split('## PARTIE PRINCIPALE')[1].split('## FIN A')[0],
     'A':src.split('## FIN A')[1].split('## FIN B')[0],
     'B':src.split('## FIN B')[1].split('## Notes')[0]}[part]
rows=re.findall(r'^\| ([A-Z]?\d+) \| (.+?) \| (.+?) \|$',sec,re.M)
VOICE='fr-FR-HenriNeural'
FIX=[('23 h 12','vingt-trois heures douze'),('212','deux cent douze'),('3 000','trois mille'),('CRAC.','Crac !'),('« ',''),(' »','')]
async def one(pid,text):
    words=[]
    c=edge_tts.Communicate(text,VOICE,rate='+50%',pitch='+8Hz',boundary='WordBoundary',proxy=PROXY)
    with open(f'{pid}.mp3','wb') as f:
        async for ch in c.stream():
            if ch['type']=='audio': f.write(ch['data'])
            elif ch['type']=='WordBoundary': words.append({'w':ch['text'],'t':ch['offset']/1e7,'d':ch['duration']/1e7})
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{pid}.mp3']))
    return {'id':pid,'text':text,'dur':dur,'words':words}
async def main():
    out=[]
    for pid,vo,vis in rows:
        if 'pas de voix' in vo: out.append({'id':pid,'text':'','dur':0,'words':[]}); continue
        t=vo.replace('*','').strip()
        for a,b in FIX: t=t.replace(a,b)
        out.append(await one(pid,t)); print(pid, round(out[-1]['dur'],2), len(out[-1]['words']))
    json.dump(out,open(f'timing_{part}.json','w'),ensure_ascii=False,indent=1)
asyncio.run(main())
