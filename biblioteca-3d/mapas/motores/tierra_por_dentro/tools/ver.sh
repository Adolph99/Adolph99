#!/bin/bash
# tools/ver.sh prefijo ancho t t t …  : hojas de 4 cuadros, en 4 procesos (t = segundos o nombre de un instante de A)
cd "$(dirname "$0")/.."; p=$1; w=$2; shift 2; export LP_NUM_THREADS=1; i=0
printf '%s\n' "$@" | xargs -n "${N:-4}" | while read l; do echo "$((i++)) $l"; done | xargs -P 4 -L1 bash -c 'n=$0; python3 src/video.py hoja '"$p"'_$n.jpg '"$w"' $@ 2>&1 | tail -6'
