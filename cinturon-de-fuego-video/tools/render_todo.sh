#!/bin/bash
# ligera: tools/render_todo.sh out/ligera.mp4 | final: ANCHO=1080 SS=1 FPS=60 CRF=17 tools/render_todo.sh out/final.mp4
cd "$(dirname "$0")/.."; export ANCHO=${ANCHO:-540} FPS=${FPS:-30} SS=${SS:-1.25} LP_NUM_THREADS=1; P=${P:-4}; T=out/tramos_${ANCHO}_$FPS; mkdir -p $T; N=$((69*FPS)); K=24; [ -f public/mezcla.wav ] || python3 tools/mezcla.py
for i in $(seq 0 $((K-1))); do printf '%s/%02d.mp4 %d %d\n' $T $i $((N*i/K)) $((N*(i+1)/K)); done > $T/lista
xargs -P $P -L 1 sh -c '[ -f $0.ok ] || { python3 src/render.py tramo $0 $1 $2 && touch $0.ok; }' < $T/lista
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $T/lista > $T/concat
ffmpeg -v error -y -f concat -safe 0 -i $T/concat -i public/mezcla.wav -c:v libx264 -preset slow -crf ${CRF:-24} -pix_fmt yuv420p -c:a aac -b:a ${AB:-128k} -shortest -movflags +faststart "$1" && ls -la "$1"
