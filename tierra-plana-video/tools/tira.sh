#!/bin/bash
# tools/tira.sh salida.jpg t0 t1 n  → n fotogramas entre t0 y t1
cd "$(dirname "$0")/.."; ESC=.18 COL=$4 python3 src/render.py hoja $1 $(python3 -c "print(*[round($2+($3-$2)*i/($4-1),3) for i in range($4)])")
