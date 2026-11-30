#!/bin/bash
set -e
cd /home/user/Feu220/video/train
export HF_HUB_DISABLE_XET=1 SSL_CERT_FILE=/root/.ccr/ca-bundle.crt REQUESTS_CA_BUNDLE=/root/.ccr/ca-bundle.crt
until grep -q FINI voix_qwen/voix3.log; do sleep 10; pgrep -f voix3.py >/dev/null || grep -q FINI voix_qwen/voix3.log || { echo ECHEC; tail -5 voix_qwen/voix3.log; exit 1; }; done
python3 -I -c "
import soundfile as sf,numpy as np,librosa
for i in ['10','12','13','1','4','7','15','16','17','18','19','20','21','22','23','24']:
    a,sr=sf.read(f'voix_qwen/x_{i}.wav');a=librosa.resample(a.astype(np.float32),orig_sr=sr,target_sr=16000)
    f0,v,_=librosa.pyin(a,fmin=60,fmax=400,sr=16000,frame_length=1024);print("F0",i,round(float(np.nanmedian(f0[v]))) if v.any() else "-")
" 2>/dev/null
python3 -I build_voice3.py 2>&1 | grep -vi warn
python3 subs.py && python3 audio_r.py
rm -rf frames3 && N=$(node -e "console.log(Math.ceil(require('./timeline.json').total*24))") && Q=$(( (N+3)/4 ))
for k in 0 1 2 3; do a=$((k*Q)); b=$(( (k+1)*Q < N ? (k+1)*Q : N )); node capture.js frames $a $b 2 24 frames3 > render_$k.log 2>&1 & done; wait
echo "images $(ls frames3 | wc -l)/$N"; grep -h ERR render_*.log | head -3 || true
for v in musique sans_musique; do ffmpeg -v error -y -framerate 24 -i frames3/f%05d.jpg -i mix_$v.wav -vf "subtitles=sous-titres.ass:fontsdir=fonts,format=yuv420p" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v libx264 -preset medium -crf 20 -r 30 -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart sortie/le-train-v3_$v.mp4; done
echo "noir $(ffmpeg -v info -i sortie/le-train-v3_musique.mp4 -vf blackdetect=d=0.03:pix_th=0.06 -an -f null - 2>&1 | grep -c black_start || true)"
ffprobe -v error -show_entries format=duration -of csv=p=0 sortie/le-train-v3_musique.mp4
ffmpeg -v error -y -i sortie/le-train-v3_musique.mp4 -vf "fps=1/2,scale=150:267,tile=11x3" -frames:v 1 prev/revue3.jpg
echo PIPELINE_OK
