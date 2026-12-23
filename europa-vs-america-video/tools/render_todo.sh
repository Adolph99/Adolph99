#!/bin/bash
# versión ligera: ESC=.5 FPS=30 tools/render_todo.sh out/ligera.mp4 | final: ESC=1 FPS=60 tools/render_todo.sh out/final.mp4
cd "$(dirname "$0")/.."; export ESC=${ESC:-.5} FPS=${FPS:-30}; PR=${PR:-4}; T=out/tramos_${ESC}_$FPS; [ -n "$SIGUE" ] || rm -rf $T; mkdir -p $T
[ -f public/musica.wav ] || python3 tools/musica.py public/musica.wav
python3 - $T $FPS <<'P' > $T/lista
import sys; T, F = sys.argv[1], int(sys.argv[2]); P = 60 / 99.384; c = [0, 4, 8.5, 12, 16, 20, 22, 24, 28, 33]     # los cortes de toma
q = [round(x * P * F) for x in c]
for i, (a, b) in enumerate(zip(q, q[1:])):
    n = max(1, round((b - a) / (F * 1.5)))
    for k in range(n): print(f"{T}/{i}{k}.mp4 {a + (b - a) * k // n} {a + (b - a) * (k + 1) // n}")
P
xargs -P $PR -L 1 sh -c '[ -f $0.ok ] || { python3 src/render.py tramo $0 $1 $2 && touch $0.ok; }' < $T/lista
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $T/lista > $T/concat
ffmpeg -v error -y -f concat -safe 0 -i $T/concat -i public/musica.wav -af "loudnorm=I=-12:TP=-1.2:LRA=20:linear=false,aresample=48000" -c:v libx264 -preset slow -crf ${CRF:-23} -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart $1
