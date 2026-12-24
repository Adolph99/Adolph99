#!/bin/sh
# sh tools/unir.sh carpeta salida.mp4 [crf]
ls "$1"/*.mp4 | grep -v tmp | sed "s|.*/|file '|; s|$|'|" > "$1/lista.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$1/lista.txt" -i public/mezcla.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf "${3:-18}" -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart -shortest "$2"
