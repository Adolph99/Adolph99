#!/bin/bash
# rinde.sh ANCHO carpeta crf → todos los planos en 2 procesos (cada uno ocupa unos 4,5 GB) (o solo los de PLANO=a,b)
export ANCHO=$1 DIR=$2 CRF=$3; n=2; [ -n "$PLANO" ] && n=1
node tools/render.mjs 0/$n & sleep 4; for k in $(seq 1 $((n-1))); do node tools/render.mjs $k/$n & done; wait
