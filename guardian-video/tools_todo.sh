#!/bin/bash
# tools_todo.sh carpeta ancho muestras seleccion trabajos [planos...]: todos los planos en paralelo
PY=${PY:-python3}; d=$1; w=$2; m=$3; s=$4; j=$5; shift 5; Q=${*:-13 18 07 10 16 06 17 01 15 14 09 11 12 04 03 08 05 02}
mkdir -p $d; printf '%s\n' $Q | xargs -P $j -I{} sh -c "$PY src/render.py {} $d $w $m $s > $d/{}.log 2>&1; $PY src/post.py $d/{} >> $d/{}.log 2>&1"
