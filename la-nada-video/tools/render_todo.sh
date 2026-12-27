#!/bin/bash
# tools/render_todo.sh python salida alto fps muestras  -> cuadros de todas las escenas (se puede cortar y seguir)
cd "$(dirname "$0")/.."; N=$(nproc)
for i in $(seq 0 $((N-1))); do (for e in borde negro vacio cabeza caja quiebra canica final; do $1 src/render.py $e $2/$e --alto $3 --fps $4 --muestras $5 --parte $i/$N 2>&1 | grep --line-buffered '>>\|rror' >> $2/log_$i.txt; done) & done; wait; echo LISTO
