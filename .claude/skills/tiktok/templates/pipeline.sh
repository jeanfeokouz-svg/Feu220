#!/bin/bash
set -e
cd /home/user/Feu220/video/train
export HF_HUB_DISABLE_XET=1 SSL_CERT_FILE=/root/.ccr/ca-bundle.crt REQUESTS_CA_BUNDLE=/root/.ccr/ca-bundle.crt
until grep -q FINI voix_qwen/clone.log; do sleep 10; pgrep -f clone.py >/dev/null || { grep -q FINI voix_qwen/clone.log || { echo "ECHEC voix"; tail -5 voix_qwen/clone.log; exit 1; }; }; done
echo "voix générée"
python3 -I build_voice.py 2>&1 | grep -E "TOTAL|aucun"
python3 subs.py
python3 audio.py
rm -rf frames
N=$(node -e "console.log(Math.ceil(require('./timeline.json').total*24))"); Q=$(( (N+3)/4 ))
for k in 0 1 2 3; do a=$((k*Q)); b=$(( (k+1)*Q < N ? (k+1)*Q : N )); node capture.js frames $a $b 2 24 frames > render_$k.log 2>&1 & done
wait
echo "images: $(ls frames | wc -l) / $N"
grep -h ERR render_*.log | head -3 || true
for v in musique sans_musique; do ffmpeg -v error -y -framerate 24 -i frames/f%05d.jpg -i mix_$v.wav -vf "subtitles=sous-titres.ass:fontsdir=fonts,format=yuv420p" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v libx264 -preset medium -crf 20 -r 30 -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart sortie/le-train_$v.mp4; done
echo "noir: $(ffmpeg -v info -i sortie/le-train_musique.mp4 -vf blackdetect=d=0.03:pix_th=0.06 -an -f null - 2>&1 | grep -c black_start || true)"
ffprobe -v error -show_entries format=duration -of csv=p=0 sortie/le-train_musique.mp4
ffmpeg -v error -y -i sortie/le-train_musique.mp4 -vf "fps=1/2,scale=150:267,tile=11x4" -frames:v 1 prev/revue.jpg
echo PIPELINE_OK
