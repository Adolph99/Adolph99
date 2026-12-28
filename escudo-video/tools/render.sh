#!/bin/bash
# tools/render.sh salida.mp4 ancho fps ss sub crf : revela por tramos en 4 procesos y une con out/mezcla.wav (tools/mezcla.sh)
cd "$(dirname "$0")/.."; o=$1; w=$2; f=$3; ss=$4; sub=$5; crf=$6; d=out/t_$w; rm -rf $d; mkdir -p $d; export LP_NUM_THREADS=1; T=$((412*f/10)); p=$((f/2*5/2))
for ((i=0;i<T;i+=p)); do e=$((i+p)); [ $e -gt $T ] && e=$T; printf '%s %s %s\n' $(printf %05d $i) $i $e; done | xargs -P 4 -L1 bash -c 'python3 src/video.py tramo '$d'/$0.mp4 '"$w $f $ss $sub"' $1 $2 '$crf' && echo hecho $0'
ls $d/*.mp4 | sed "s|.*/|file '|;s|$|'|" > $d/l.txt
ffmpeg -v error -y -f concat -i $d/l.txt -i out/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 41.2 -movflags +faststart $o; ls -la $o
