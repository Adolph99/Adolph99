#!/bin/bash
# Versión ligera para revisar (540×960, 30 fps). Uso: OUT=carpeta tools/previa.sh salida.mp4 [trozos seguidos, por defecto todos]
cd "$(dirname "$0")/.."; OUT=$(realpath "${OUT:-out}"); ls "$OUT"/f?????.mp4 | head -n "${2:-9999}" | sed "s/.*/file '&'/" > "$OUT/previa.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$OUT/previa.txt" -i public/mezcla.wav -map 0:v -map 1:a -vf "fps=30,scale=540:960:flags=lanczos,format=yuv420p" -c:v libx264 -preset fast -crf 25 -c:a aac -b:a 96k -shortest -movflags +faststart "$1"
