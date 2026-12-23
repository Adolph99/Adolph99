#!/bin/bash
# tools/render_todo.sh salida.mp4   (ESC=.6667 FPS=30 CRF=23 para la ligera; ESC=1 FPS=60 CRF=17 para la final)
# TROZOS partes, N a la vez. Si se corta, al repetirlo sigue con lo que falta (los trozos hechos se guardan en out/tr_ESC_FPS; bórralos si cambia la imagen).
set -e; cd "$(dirname "$0")/.."; export ESC=${ESC:-.6667} FPS=${FPS:-30}; N=${N:-4}; K=${TROZOS:-32}; export DT=out/tr_${ESC}_$FPS; mkdir -p $DT
T=$(python3 -c "import json;print(int(json.load(open('src/tiempos.json'))['duracion']*$FPS))")
for i in $(seq 0 $((K-1))); do echo "$(printf %03d $i) $((T*i/K)) $((T*(i+1)/K))"; done | xargs -P $N -L 1 bash -c '[ -f $DT/$0.mp4 ] || { CRF=12 python3 src/render.py tramo $DT/p$0.mp4 $1 $2 && mv $DT/p$0.mp4 $DT/$0.mp4; }'
for i in $(seq 0 $((K-1))); do echo "file '$(printf %03d $i).mp4'"; done > $DT/l.txt; ffmpeg -v error -y -f concat -safe 0 -i $DT/l.txt -c copy out/imagen.mp4
tools/une.sh "$1"
