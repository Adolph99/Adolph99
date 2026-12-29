#!/bin/bash
# hoja de contactos rápida: tools_pre.sh salida.jpg plano:cuadros ...
PY=${PY:-python3}; out=$1; shift
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c 'q=$(echo {}|cut -d: -f1); f=$(echo {}|cut -d: -f2); rm -rf cache/pre/$q; OMP_NUM_THREADS=2 timeout 150 '$PY' src/render.py $q cache/pre 270 5 $f > cache/pre_$q.log 2>&1; '$PY' src/post.py cache/pre/$q >> cache/pre_$q.log 2>&1; grep -hE "Error|line [0-9]" cache/pre_$q.log'
i=(); for a in "$@"; do q=${a%%:*}; i+=($(ls cache/pre/$q/*.png)); done
ffmpeg -v error -y $(for f in "${i[@]}"; do echo -i $f; done) -filter_complex "$(n=${#i[@]}; for ((k=0;k<n;k++)); do echo -n "[$k]pad=iw+4:ih+4[a$k];"; done; for ((k=0;k<n;k++)); do echo -n "[a$k]"; done; echo -n "xstack=inputs=$n:fill=black:layout="; for ((k=0;k<n;k++)); do [ $k -gt 0 ] && echo -n "|"; echo -n "$((k%6*274))_$((k/6*484))"; done)" -q:v 3 $out
