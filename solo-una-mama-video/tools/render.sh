#!/bin/sh
# Render en paralelo: sh tools/render.sh salida.mp4 ancho nivel crf   (1080 1 16 = final; 540 .5 24 = prueba)
cd "$(dirname "$0")/.." && mkdir -p out && OUT=$1 A=${2:-1080} NV=${3:-1} CRF=${4:-16}; P=$(nproc)
for i in $(seq 0 $((P-1))); do node tools/tramo.js $i $P $NV $A out/t$i & L="$L $!"; done; for p in $L; do wait $p || exit 1; done
ls out/t*_*.mkv | sed 's/.*_\([0-9]*\)\.mkv/\1 &/' | sort -n | sed "s/^[0-9]* out\/\(.*\)/file '\1'/" > out/lista.txt
ffmpeg -v error -y -f concat -i out/lista.txt -i audio/musica.wav -c:v libx264 -preset slow -crf $CRF -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"; rm -f out/t*_*.mkv
