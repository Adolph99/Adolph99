#!/bin/bash
# tools/render.sh salida.mp4    ESC=.5 FPS=30 ligera (por defecto) | ESC=1 FPS=60 CRF=17 final. TRAMOS=carpeta retoma una tanda a medias.
cd "$(dirname "$0")/.." && export ESC=${ESC:-.5} FPS=${FPS:-30} LP_NUM_THREADS=1 OMP_NUM_THREADS=1; D=${TRAMOS:-out/r_$(date +%s)}; mkdir -p $D; echo "tramos en $D"; python3 tools/mezcla.py || exit 1
python3 -c "
F=round(139*60/140*$FPS); n=round(F/(3.1*$FPS)); c=[round(F*i/n) for i in range(n+1)]
for i,(a,b) in enumerate(zip(c,c[1:])): print(f'$D/{i:02d}.mp4',a,b)" > $D/lista
xargs -P ${P:-4} -L1 bash -c '[ -e $0 ] || { python3 src/video.py tramo ${0%.mp4}_t.mp4 $1 $2 && mv ${0%.mp4}_t.mp4 $0; }' < $D/lista || { echo "falló un tramo"; exit 1; }
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $D/lista > $D/concat
ffmpeg -v error -y -f concat -safe 0 -i $D/concat -i out/mezcla.wav -c:v libx264 -preset ${PRE:-slow} -crf ${CRF:-23} -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$1" && ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
