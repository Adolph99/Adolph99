#!/bin/bash
# revisa.sh carpeta salida.png plano… → tira de fotogramas (4 por segundo) de cada plano ya renderizado
d=$1; o=$2; shift 2; t=$(mktemp -d); i=10; for p in "$@"; do ffmpeg -v error -y -i $d/*_$p.mp4 -vf "fps=${FPS:-4},scale=${AN:-200}:-1,tile=${COL:-16}x1" -frames:v 1 $t/$i.png; i=$((i+1)); done; ffmpeg -v error -y -pattern_type glob -i "$t/*.png" -vf "tile=1x$#" -frames:v 1 $o; rm -r $t
