#!/bin/bash
# tools/render.sh salida.mp4      ESC=.5 ligera (por defecto) | ESC=1 FPS=60 CRF=17 final. 12 tramos, cuatro a la vez; si se corta, retoma los que falten (SEGUIR=1).
cd "$(dirname "$0")/.." && export FPS=${FPS:-30} ESC=${ESC:-.5} CRF=${CRF:-20} LP_NUM_THREADS=1 OMP_NUM_THREADS=1; D=out/r_${ESC}_${FPS}; mkdir -p $D; [ -n "$SEGUIR" ] || rm -f $D/*; N=12
F=$(python3 -c "import sys;sys.path.insert(0,'src');from tiempos import FIN;print(int(FIN*$FPS))"); for i in $(seq 0 $((N-1))); do echo "file $i.mp4"; done > $D/l.txt
for i in $(seq 0 $((N-1))); do [ -e $D/$i.mp4 ] || echo $i $((F*i/N)) $((F*(i+1)/N)); done | xargs -P4 -L1 bash -c 'python3 src/video.py tramo '$D'/x$0.mp4 $1 $2 && mv '$D'/x$0.mp4 '$D'/$0.mp4' || { echo "falló un tramo"; exit 1; }
ffmpeg -v error -y -f concat -i $D/l.txt -i public/mezcla.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$1" && ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
