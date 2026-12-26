#!/bin/sh
# tools/render.sh salida.mp4      ESC=.5 ligera (por defecto) | ESC=1 FPS=60 CRF=17 final. Cuatro tramos a la vez.
cd "$(dirname "$0")/.." && mkdir -p out && FPS=${FPS:-30}; export FPS LP_NUM_THREADS=1 OMP_NUM_THREADS=1
F=$(python3 -c "import sys;sys.path.insert(0,'src');from tiempos import FIN;print(int(FIN*$FPS))"); : > out/l.txt; P=""
for i in 0 1 2 3; do echo "file t$i.mp4" >> out/l.txt; python3 src/video.py tramo out/t$i.mp4 $((F*i/4)) $((F*(i+1)/4)) & P="$P $!"; done
for p in $P; do wait $p || { echo "falló un tramo"; exit 1; }; done
ffmpeg -v error -y -f concat -i out/l.txt -i public/mezcla.wav -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart "$1" && ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
