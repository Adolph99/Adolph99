#!/bin/bash
# Render 3D final: fotogramas pares de las tres escenas y también los impares de la fragata.
# Los impares del tanque y del submarino los interpola montaje.py; en la fragata el mástil salía doble.
cd "$(dirname "$0")/.."; r() { python3 tools/modelos.py $1 810 16 material/render/$1 $2 $3 2 > build/$1_$2.log 2>&1; }
r tanque 0 205; r fragata 0 190; r fragata 1 189; r submarino 0 209; echo hecho; ls material/render/*/ | grep -c jpg
