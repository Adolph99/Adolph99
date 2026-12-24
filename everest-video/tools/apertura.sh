#!/bin/bash
# apertura (0–5,4 s): 1) el mapa y su cámara con el motor; 2) el título de vidrio con Blender. BPY = python con bpy, numpy y opencv
cd "$(dirname "$0")/.."; export ESC=${ESC:-.5} FPS=${FPS:-30}; D=$(python3 -c "print('out/apertura_%g_%d' % ($ESC, $FPS))"); P=${P:-4}; mkdir -p $D/base
seq 0 $((P-1)) | LP_NUM_THREADS=1 xargs -P $P -I{} python3 src/render.py base $D/base {} $P
seq 0 1 | HILOS=2 xargs -P 2 -I{} ${BPY:-python3} apertura/titulo.py $D/base $D {} 2 > $D/log
