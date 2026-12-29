#!/bin/bash
# tira de un plano: tools_tira.sh carpeta/plano salida.jpg cada
ffmpeg -v error -y -framerate 24 -pattern_type glob -i "$1/*.png" -vf "select='not(mod(n,$3))',scale=200:-1,tile=8x2:padding=3" -frames:v 1 -q:v 3 $2
