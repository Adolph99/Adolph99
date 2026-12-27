#!/bin/sh
# Hojas de fotogramas en paralelo: sh tools/mira.sh salida.jpg columnas ancho t1 t2 … (una fila por proceso)
cd "$(dirname "$0")/.."; O=$1 N=$2 A=$3; shift 3; i=0; L=; rm -f out/_f*.jpg
while [ $# -gt 0 ]; do F=; k=0; while [ $k -lt $N ] && [ $# -gt 0 ]; do F="$F $1"; shift; k=$((k+1)); done; node tools/hoja.js out/_f$i.jpg $N $A $F 2>&1 | grep -E "Error|escenas|reparto|nucleo" | head -4 & L="$L -i out/_f$i.jpg"; i=$((i+1)); done; wait
[ $i -gt 1 ] && ffmpeg -v error -y $L -filter_complex vstack=$i -update 1 $O || mv out/_f0.jpg $O; rm -f out/_f*.jpg
