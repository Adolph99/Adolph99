#!/bin/bash
# imagen + símbolos de quien habla + subtítulos + sonido → vídeo
set -e; cd "$(dirname "$0")/.."; A=$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 out/imagen.mp4); F=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 out/imagen.mp4); F=${F%/*}; H=$(python3 -c "print(2*round(360*$A/1080/2))")
set -o pipefail; python3 tools/simbolos.py pista $A $F | ffmpeg -v error -y -i out/imagen.mp4 -f rawvideo -pix_fmt rgba -s ${A}x$H -r $F -i - -i public/mezcla.wav -filter_complex "[0:v][1:v]overlay=0:0:format=auto,ass=publicar/subtitulos.ass:fontsdir=public/fonts[v]" -map "[v]" -map 2:a -c:v libx264 -preset ${PRE:-slow} -crf ${CRF:-23} -pix_fmt yuv420p -c:a aac -b:a ${AUD:-192k} -movflags +faststart "$1"
