#!/bin/bash
# tools/hojas.sh nombre "t t t" "t t t" …   una hoja de fotogramas por grupo, a la vez (cuatro como mucho)
cd "$(dirname "$0")/.."; mkdir -p out; export ESC=${ESC:-.5} LP_NUM_THREADS=1 OMP_NUM_THREADS=1; n=$1; shift; i=0
for g in "$@"; do i=$((i+1)); echo "out/${n}_$i.jpg $g"; done | xargs -P4 -L1 python3 src/render.py hoja
