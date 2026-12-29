#!/bin/bash
# Versión ligera (720p) o final (1080p) a partir de los planos ya renderizados: exporta.sh ligera|final
cd "$(dirname "$0")/.."; case $1 in ligera) v="scale=1280:720:flags=lanczos"; o="-preset fast -crf 26"; a=112k;; final) v=null; o="-preset slow -crf 20"; a=192k;; esac
ffmpeg -y -v error -f concat -safe 0 -i build/seg/l.txt -i build/mezcla.wav -map 0:v -map 1:a -vf "$v" -c:v libx264 $o -pix_fmt yuv420p -c:a aac -b:a $a -shortest -movflags +faststart build/$1.t.mp4 && mv build/$1.t.mp4 build/cuba-eeuu-$1.mp4
