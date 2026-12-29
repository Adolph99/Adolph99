#!/bin/bash
# tools/render.sh salida.mp4 ancho fps ss sub crf : 16 tramos, cuatro a la vez, y une con out/mezcla.wav. SEGUIR=1 retoma los que falten; TRAMOS=32 lo parte en más trozos.
cd "$(dirname "$0")/.."; o=$1; a="$2 $3 $4 $5"; crf=$6; d=out/t_$2_$3; mkdir -p $d; [ -n "$SEGUIR" ] || rm -f $d/*; export LP_NUM_THREADS=1 OMP_NUM_THREADS=1; n=${TRAMOS:-16}
T=$(python3 -c "import sys;sys.path.insert(0,'src');from tiempos import FIN;print(int(FIN*$3))"); for i in $(seq 0 $((n-1))); do echo "file '$i.mp4'"; done > $d/l.txt
for i in $(seq 0 $((n-1))); do [ -e $d/$i.mp4 ] || echo $i $((T*i/n)) $((T*(i+1)/n)); done | xargs -r -P 4 -L1 bash -c 'python3 src/video.py tramo '$d'/x$0.mp4 '"$a"' $1 $2 '$crf' && mv '$d'/x$0.mp4 '$d'/$0.mp4' || { echo "falló un tramo"; exit 1; }
ffmpeg -v error -y -f concat -i $d/l.txt -i out/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$o" && ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$o"
