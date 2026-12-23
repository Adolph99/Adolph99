#!/bin/sh
# Une out/tramos/* con public/mezcla.wav → out/doss.mp4
set -e; cd "$(dirname "$0")/.."; L=out/tramos/lista.txt; : > $L
for i in $(seq -w 1 27); do [ "$i" = 01 ] || echo "file 'D${i}h.mp4'" >> $L; echo "file 'D$i.mp4'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -i public/mezcla.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -movflags +faststart out/doss.mp4
