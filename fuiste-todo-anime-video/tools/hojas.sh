#!/bin/bash
# Dos hojas de contacto a la vez: hojas.sh "s1 s2 …" "s1 s2 …"  (ANCHO, COL)
i=1; for L in "$@"; do timeout 118 node tools/muestra.mjs out/h$i.png $L 2>&1 | grep -v " ms" & i=$((i+1)); done; wait
