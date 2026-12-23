#!/bin/bash
# versión ligera: ESC=.5 FPS=30 tools/render_todo.sh out/golems_ligera.mp4 | final: ESC=1 FPS=60 CRF=18 tools/render_todo.sh out/golems.mp4
cd "$(dirname "$0")/.."; export ESC=${ESC:-.5} FPS=${FPS:-30}; K=16; T=out/tramos_${ESC}_$FPS; rm -rf $T; mkdir -p $T; N=$(python3 -c "print(round(14.55*$FPS))")
# AUDIO=ruta.mp4 usa el sonido de ese archivo tal cual; sin AUDIO, la música propia
if [ -n "$AUDIO" ]; then S=(-i "$AUDIO"); A=(-c:a copy); else python3 tools/musica.py public/musica.wav; S=(-i public/musica.wav); A=(-af "volume=-4dB,alimiter=limit=0.70:level=false" -c:a aac -ar 48000 -b:a 192k); fi
for i in $(seq 0 $((K-1))); do echo "$T/$(printf %02d $i).mp4 $((N*i/K)) $((N*(i+1)/K))"; done > $T/lista
xargs -P 4 -L 1 python3 src/render.py tramo < $T/lista || exit 1
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $T/lista > $T/concat
ffmpeg -v error -y -f concat -safe 0 -i $T/concat "${S[@]}" -map 0:v -map 1:a -c:v libx264 -preset slow -crf ${CRF:-22} -pix_fmt yuv420p "${A[@]}" -shortest -movflags +faststart $1
