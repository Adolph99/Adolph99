#!/bin/bash
# TRABAJO=… ESC=.5 FPS=30 CRF=24 tools/render_todo.sh salida.mp4   (4 partes a la vez; mezcla con voz si existe public/voz.wav)
set -e; cd "$(dirname "$0")/.."; T=$(mktemp -d); N=${PARTES:-4}
for i in $(seq 0 $((N-1))); do LP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 src/render.py $TRABAJO video $T/p$i.mp4 ${ESC:-.5} ${FPS:-30} ${CRF:-24} $i $N & P[$i]=$!; done
for p in "${P[@]}"; do wait $p; done
for i in $(seq 0 $((N-1))); do echo "file $T/p$i.mp4"; done > $T/l.txt; ffmpeg -y -v error -f concat -safe 0 -i $T/l.txt -c copy $T/v.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $T/v.mp4); F=$(python3 -c "print($D-3)")
if [ -f public/voz.wav ]; then A="[1]volume=0.16,afade=t=out:st=$F:d=3[m];[2]loudnorm=I=-15:TP=-1.5,apad[v];[v][m]amix=2:duration=longest:normalize=0,atrim=0:$D,alimiter=limit=0.82:level=0[a]"; V="-i public/voz.wav"
else A="[1]atrim=0:$D,loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.4,afade=t=out:st=$F:d=3[a]"; V=""; fi
ffmpeg -y -v error -i $T/v.mp4 -i public/musica.mp3 $V -filter_complex "$A" -map 0:v -map "[a]" -c:v copy -c:a aac -ar 48000 -b:a 160k -t $D -movflags +faststart "$1"; rm -r $T
