#!/bin/bash
# Versión en 2D. plano/render.sh nombre ancho fps submuestras crf  (540 30 3 20 = ligera; 1080 60 3 16 = final) — revela en 4 partes a la vez, une y pone la música
cd "$(dirname "$0")/.."; n=$1; for p in 0 1 2 3; do node plano/tramo.js out/$n-$p.mp4 $2 $3 $4 $p 4 $5 > out/$n-$p.log 2>&1 & done; wait
for p in 0 1 2 3; do echo "file '$n-$p.mp4'"; done > out/$n.txt; ffmpeg -v error -y -f concat -safe 0 -i out/$n.txt -i audio/musica.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/$n.mp4 && ls -la out/$n.mp4
