#!/bin/bash
# tools/render.sh carpeta ancho fps ss crf [planos…]: revela en paralelo (N procesos) los planos que se pidan, o todos
cd "$(dirname "$0")/.."; d=$1; w=$2; f=$3; s=$4; c=$5; shift 5; mkdir -p "$d"
p=("$@"); [ ${#p[@]} = 0 ] && p=($(cat tools/planos.txt)); printf '%s\n' "${p[@]}" | xargs -P "${N:-4}" -I{} node tools/plano.js "$d" "$w" "$f" "$s" "$c" {}
