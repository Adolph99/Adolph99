#!/bin/bash
# versión con el otro gancho: solo se genera el principio y se une a los tramos ya hechos del vídeo completo
# ligera: ESC=.5 FPS=30 CRF=24 tools/gancho.sh out/somalilandia_gancho_ligera.mp4 | final: ESC=1 FPS=60 CRF=20 tools/gancho.sh out/somalilandia_gancho.mp4
set -e; cd "$(dirname "$0")/.."; export GANCHO=1 LP_NUM_THREADS=1 MALLA=${MALLA:-150,270} ESC=${ESC:-.5} FPS=${FPS:-30}; V=out/tramos_${ESC}_$FPS; T=out/gancho_${ESC}_$FPS; mkdir -p "$T"
read -r J F < <(awk -v f="$FPS" '$2/f>6.5{print NR, $2; exit}' "$V/lista"); N=$((F + FPS*4/3)); K=${K:-8}      # primer tramo aprovechable y su fotograma
for i in $(seq 0 $((K-1))); do echo "$T/$i.mp4 $((N*i/K)) $((N*(i+1)/K))"; done > "$T/lista"
[ -n "$LISTO" ] || xargs -P ${P:-4} -L 1 python3 src/render.py tramo < "$T/lista"
{ cat "$T/lista"; tail -n +"$J" "$V/lista"; } | awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' > "$T/concat"
ffmpeg -v error -y -f concat -safe 0 -i "$T/concat" -i public/mezcla_gancho.wav -vf ass=publicar/subtitulos_gancho.ass:fontsdir=public/fonts -c:v libx264 -preset slow -crf ${CRF:-21} -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$1"
