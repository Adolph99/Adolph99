#!/bin/bash
# tools/tramos.sh salida.mp4 ancho fps ss sub crf n n …: rehace solo esos tramos (número de tramo) y vuelve a unir
cd "$(dirname "$0")/.."; o=$1; w=$2; f=$3; a="$2 $3 $4 $5"; crf=$6; shift 6; d=out/t_$w; export LP_NUM_THREADS=1; T=$((406*f/10)); p=$((f/2*5/2))
for n in "$@"; do i=$((n*p)); e=$((i+p)); [ $e -gt $T ] && e=$T; echo $(printf %05d $i) $i $e; done | xargs -P 4 -L1 bash -c 'python3 src/video.py tramo '$d'/$0.mp4 '"$a"' $1 $2 '$crf
ffmpeg -v error -y -f concat -i $d/l.txt -i out/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 40.6 -movflags +faststart $o
