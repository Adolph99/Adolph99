#!/bin/bash
# tools/render.sh salida.mp4 ancho fps ss sub crf : revela por tramos en 4 procesos y une con la música (public/musica.m4a, no va en git)
cd "$(dirname "$0")/.."; o=$1; w=$2; f=$3; ss=$4; sub=$5; crf=$6; d=out/t_$w; rm -rf $d; mkdir -p $d; export LP_NUM_THREADS=1; T=$((35*f)); p=$((f/2*5/2))
for ((i=0;i<T;i+=p)); do e=$((i+p)); [ $e -gt $T ] && e=$T; printf '%s %s %s\n' $(printf %05d $i) $i $e; done | xargs -P 4 -L1 bash -c 'python3 src/video.py tramo '$d'/$0.mp4 '"$w $f $ss $sub"' $1 $2 '$crf' && echo hecho $0'
ls $d/*.mp4 | sed "s|.*/|file '|;s|$|'|" > $d/l.txt
if [ -f public/musica.m4a ]; then ffmpeg -v error -y -f concat -i $d/l.txt -i public/musica.m4a -map 0:v -map 1:a -c:v copy -af "afade=t=in:d=0.02,afade=t=out:st=34.93:d=0.07" -c:a aac -b:a 192k -t 35 -movflags +faststart $o; else ffmpeg -v error -y -f concat -i $d/l.txt -c copy -movflags +faststart $o; fi
ls -la $o
