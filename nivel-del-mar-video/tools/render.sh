#!/bin/bash
# render final por trozos de 7 s; si se corta, al repetirlo sigue donde estaba
cd "$(dirname "$0")/.."; export ESC=${ESC:-2} FPS=${FPS:-60}; mkdir -p out/trozos publicar
for i in $(seq 0 12); do a=$((i*7)); f=$(printf out/trozos/%02d.mp4 $i); [ -s $f ] || { python3 src/video.py trozo $a $((a+7)) $f.tmp.mp4 && mv $f.tmp.mp4 $f; } || exit 1; echo "trozo $i listo"; done
ls out/trozos/??.mp4 | sed "s#out/trozos/#file '#; s#\$#'#" > out/trozos/lista.txt
ffmpeg -y -loglevel error -f concat -i out/trozos/lista.txt -i public/musica.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 -maxrate 8M -bufsize 16M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 91 -movflags +faststart publicar/nivel_del_mar.mp4
