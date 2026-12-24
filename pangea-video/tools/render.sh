#!/bin/bash
# Render final por tramos en paralelo. Uso: tools/render.sh CARPETA
S=$1; cd "$(dirname "$0")/.."; mkdir -p $S/tr; export LP_NUM_THREADS=2
C=(0 400 800 1180 1440)
for i in 0 1 2 3; do python3 src/video.py $S --tramo ${C[$i]} ${C[$((i+1))]} $S/tr/$i.mp4 & done; wait
ls -la $S/tr
