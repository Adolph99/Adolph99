#!/bin/bash
# copia H.265 de la final, misma resolución y fps, menos peso: tools/peso_menor.sh out/estrechos_hevc.mp4
set -e; cd "$(dirname "$0")/.."; T=out/tramos_1_60; CRF=${CRF:-21}; mapfile -t L < $T/concat; Q=$(( (${#L[@]}+3)/4 )); H=$T/hevc; mkdir -p $H; rm -f $H/*
for k in 0 1 2 3; do
  printf '%s\n' "${L[@]:$((k*Q)):Q}" > $H/c$k; o=$(awk -v n=$((k*Q+1)) 'NR==n{print $2/60}' $T/lista)
  ffmpeg -v error -y -f concat -safe 0 -i $H/c$k -vf "setpts=PTS+$o/TB,ass=publicar/subtitulos.ass:fontsdir=public/fonts,setpts=PTS-STARTPTS" -c:v libx265 -preset medium -crf $CRF -pix_fmt yuv420p -tag:v hvc1 -x265-params log-level=error:pools=2:frame-threads=2 $H/$k.mp4 &
  P[$k]=$!
done
for p in "${P[@]}"; do wait $p; done
for k in 0 1 2 3; do echo "file '$PWD/$H/$k.mp4'"; done > $H/lista
ffmpeg -v error -y -f concat -safe 0 -i $H/lista -i out/estrechos.mp4 -map 0:v -map 1:a -c copy -tag:v hvc1 -movflags +faststart $1
