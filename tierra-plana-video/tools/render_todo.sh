#!/bin/bash
# tools/render_todo.sh salida.mp4   (ESC=.6667 FPS=30 CRF=23 para la ligera; ESC=1 FPS=60 CRF=17 para la final). N procesos en paralelo.
set -e; cd "$(dirname "$0")/.."; export ESC=${ESC:-.6667} FPS=${FPS:-30}; N=${N:-4}; T=$(python3 -c "import json;print(int(json.load(open('src/tiempos.json'))['duracion']*$FPS))"); rm -rf out/tr; mkdir -p out/tr
for i in $(seq 0 $((N-1))); do CRF=12 python3 src/render.py tramo out/tr/$i.mp4 $((T*i/N)) $((T*(i+1)/N)) & P="$P $!"; done; for p in $P; do wait $p; done
for i in $(seq 0 $((N-1))); do echo "file '$i.mp4'"; done > out/tr/l.txt; ffmpeg -v error -y -f concat -safe 0 -i out/tr/l.txt -c copy out/imagen.mp4
[ -f public/mezcla.wav ] && tools/une.sh "$1" || true
