#!/bin/bash
# Prueba rápida de los modelos: prueba.sh carpeta_nueva "f0 f1 paso" [escenas...]
D=$1; read a b c <<< "$2"; shift 2; mkdir -p "$D"; cd "$(dirname "$0")/.."
for e in "$@"; do ( s=$(date +%s); timeout 110 python3 tools/modelos.py $e 324 20 "$D/$e" $a $b $c > "$D/$e.log" 2>&1; echo "$e $(( $(date +%s)-s ))s"; grep -E "Error|line " "$D/$e.log" | tail -5 ) & done; wait
ffmpeg -v error -y -pattern_type glob -i "$D/*/*.jpg" -vf tile=6x2 -frames:v 1 "$D/hoja.jpg"
