#!/bin/bash
# copia H.265 de la versión con el otro gancho: tools/peso_menor_gancho.sh out/somalilandia_gancho_hevc.mp4 (después de la final)
set -e; cd "$(dirname "$0")/.."; T=out/gancho_1_60; CRF=${CRF:-21}; mapfile -t L < "$T/concat"; H=$T/hevc; mkdir -p "$H"; n=${#L[@]}; q=$(( (n + 3) / 4 )); P=()
{ awk '{print $2}' "$T/lista"; awk '$2/60>6.5{print $2+80}' out/tramos_1_60/lista; } > "$H/inicio"      # fotograma en que empieza cada tramo
for k in 0 1 2 3; do
  printf '%s\n' "${L[@]:$((k*q)):$q}" > "$H/c$k"; o=$(awk -v n=$((k*q+1)) 'NR==n{print $1/60}' "$H/inicio")
  ffmpeg -v error -y -f concat -safe 0 -i "$H/c$k" -vf "setpts=PTS+$o/TB,ass=publicar/subtitulos_gancho.ass:fontsdir=public/fonts,setpts=PTS-STARTPTS" -c:v libx265 -preset medium -crf "$CRF" -pix_fmt yuv420p -tag:v hvc1 -x265-params log-level=error:pools=2:frame-threads=2 "$H/$k.mp4" &
  P[$k]=$!
done
for p in "${P[@]}"; do wait "$p"; done
for k in 0 1 2 3; do echo "file '$PWD/$H/$k.mp4'"; done > "$H/lista"
ffmpeg -v error -y -f concat -safe 0 -i "$H/lista" -i out/somalilandia_gancho.mp4 -map 0:v -map 1:a -c copy -tag:v hvc1 -movflags +faststart "$1"
