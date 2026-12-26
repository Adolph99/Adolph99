#!/bin/bash
# Solo renderiza el gancho y reutiliza los tramos ya hechos del cuerpo (out/tramos_1_60), que empiezan 309 cuadros más tarde.
cd "$(dirname "$0")/.."; export OSC=.3 RAMPA=1.6 ESC=1 FPS=60; T=out/tramos_gancho; V=out/tramos_1_60; N=1299; K=24; mkdir -p $T
for i in $(seq 0 $((K-1))); do printf '%s/%02d.mp4 %d %d\n' $T $i $((N*i/K)) $((N*(i+1)/K)); done > $T/lista; echo "$T/fin.mp4 10704 10788" >> $T/lista
xargs -P 4 -L 1 sh -c '[ -f $0.ok ] || { python3 src/render.py tramo $0 $1 $2 && touch $0.ok; }' < $T/lista
{ awk -v d="$PWD" '!/fin/{print "file \x27" d "/" $1 "\x27"}' $T/lista; for i in $(seq 6 62); do printf "file '%s/%s/%02d.mp4'\n" "$PWD" $V $i; done; echo "file '$PWD/$T/fin.mp4'"; } > $T/concat
E=(ffmpeg -v error -y -f concat -safe 0 -i $T/concat -i public/mezcla.wav -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart)
"${E[@]}" -c:v libx264 -preset veryslow -crf 21 out/final-v3.mp4 && echo FINAL
"${E[@]}" -c:v libx265 -preset medium -crf 25 -tag:v hvc1 -x265-params log-level=error out/final-v3-ligero.mp4 && echo LIGERO
