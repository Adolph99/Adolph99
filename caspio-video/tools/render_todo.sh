#!/bin/bash
# versión ligera: ESC=.5 FPS=30 tools/render_todo.sh out/darien_ligera.mp4 | final: ESC=1 FPS=60 tools/render_todo.sh out/darien.mp4
export MESA_SHADER_CACHE_DIR=${CACHE:-/tmp}/mesa_$(grep -m1 flags /proc/cpuinfo | md5sum | cut -c1-8)      # Mesa guarda código compilado para un procesador concreto: en otro da «Illegal instruction»
cd "$(dirname "$0")/.."; export LP_NUM_THREADS=1 MALLA=${MALLA:-150,270}; export ESC=${ESC:-.5} FPS=${FPS:-30}; P=${P:-4}; T=out/tramos_${ESC}_$FPS; mkdir -p $T; N=$(python3 -c "import json;print(int(json.load(open('publicar/dur.json'))*$FPS))"); K=${K:-48}; [ -n "$LISTO" ] || python3 src/precarga.py ${PP:-4}; [ -f public/mezcla.wav ] || python3 tools/mezcla.py
[ -f $T/lista ] || for i in $(seq 0 $((K-1))); do a=$((N*i/K)); b=$((N*(i+1)/K)); printf '%s/%02d.mp4 %d %d\n' $T $i $a $b; done > $T/lista
xargs -P $P -L 1 sh -c '[ -f $0.ok ] || { python3 src/render.py tramo $0 $1 $2 && touch $0.ok; }' < $T/lista
[ "$(ls $T/*.ok | wc -l)" = "$(wc -l < $T/lista)" ] || { echo "faltan tramos: no se une"; exit 1; }
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $T/lista > $T/concat; CRF=${CRF:-21}
ffmpeg -v error -y -f concat -safe 0 -i $T/concat -i public/mezcla.wav -vf ass=publicar/subtitulos.ass:fontsdir=public/fonts -c:v libx264 -preset slow -crf $CRF -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart $1
