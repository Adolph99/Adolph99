#!/bin/bash
# versión ligera: planos rápidos a 24 cuadros, lentos a 12 con intermedios. Se puede repetir: sigue donde iba
export PY=${PY:-python3} PELO=${PELO:-.55}; d=${1:-cache/lig2}; w=${2:-540}; m=${3:-7}
./tools_todo.sh $d $w $m ::1 2 06 14 03 09 13 11 12 08 04; ./tools_todo.sh $d $w $m ::2 2 18 17 10 01 15 07 16 05 02
$PY src/sonido.py out/mezcla.wav; $PY src/une.py $d out/guardian_ligera.mp4 23
