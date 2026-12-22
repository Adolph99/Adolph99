#!/bin/bash
# Une las tomas de OUT con public/mezcla.wav en publicar/sin_mar.mp4
cd "$(dirname "$0")/.."; OUT=$(realpath "${OUT:-out}"); for f in "$OUT"/t??.mp4; do echo "file '$f'"; done > "$OUT/lista.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$OUT/lista.txt" -i public/mezcla.wav -map 0:v -map 1:a -vf format=yuv420p -c:v libx264 -preset ${PRESET:-medium} -crf ${CRF:-20} -maxrate 14M -bufsize 28M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart publicar/sin_mar.mp4
