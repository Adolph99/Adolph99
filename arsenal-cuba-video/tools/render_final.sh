#!/bin/bash
# Render 3D final: primero los fotogramas pares, luego los impares de la fragata mientras caen las piezas y después el resto
cd "$(dirname "$0")/.."; r() { python3 tools/modelos.py $1 810 16 material/render/$1 $2 $3 2 > build/$1.log 2>&1; }
r tanque 0 205; r fragata 0 190; r submarino 0 209; r fragata 75 171; r tanque 1 204; r submarino 1 208; r fragata 1 189; echo hecho
