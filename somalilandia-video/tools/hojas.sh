#!/bin/bash
# hojas de fotogramas en paralelo: tools/hojas.sh prefijo t t t … (un proceso por cada seis tiempos)
cd "$(dirname "$0")/.."; p=$1; shift; export ESC=${ESC:-.334}; printf '%s\n' "$@" | xargs -n 6 | awk -v p="$p" '{print p NR ".jpg", $0}' | xargs -P 4 -L 1 python3 src/render.py hoja
