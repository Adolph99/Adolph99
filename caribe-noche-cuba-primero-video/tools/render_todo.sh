#!/bin/bash
# ligera: ESC=.5 FPS=30 CRF=25 tools/render_todo.sh out/ligera.mp4 | final: ESC=1 FPS=60 CRF=21 PRE=veryslow tools/render_todo.sh out/final.mp4
cd "$(dirname "$0")/.."; export OSC=${OSC:-.3} RAMPA=${RAMPA:-1.6} ESC=${ESC:-.5} FPS=${FPS:-30}; P=${P:-4}; K=${K:-32}; T=out/tramos_${ESC}_$FPS; mkdir -p $T; [ -f public/mezcla.wav ] || python3 tools/mezcla.py public/interruptor.wav
N=$(python3 -c "import json;print(int((.7+json.load(open('datos/montaje.json'))['fin']+2.6)*$FPS))")
for i in $(seq 0 $((K-1))); do printf '%s/%02d.mp4 %d %d\n' $T $i $((N*i/K)) $((N*(i+1)/K)); done > $T/lista
xargs -P $P -L 1 sh -c '[ -f $0.ok ] || { python3 src/render.py tramo $0 $1 $2 && touch $0.ok; }' < $T/lista
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $T/lista > $T/concat
ffmpeg -v error -y -f concat -safe 0 -i $T/concat -i public/mezcla.wav -c:v libx264 -preset ${PRE:-slow} -crf ${CRF:-25} -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart $1
