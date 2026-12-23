#!/bin/bash
# imagen + subtítulos + sonido → vídeo
set -e; cd "$(dirname "$0")/.."; ffmpeg -v error -y -i out/imagen.mp4 -i public/mezcla.wav -vf "ass=publicar/subtitulos.ass:fontsdir=public/fonts" -map 0:v -map 1:a -c:v libx264 -preset slow -crf ${CRF:-23} -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$1"
