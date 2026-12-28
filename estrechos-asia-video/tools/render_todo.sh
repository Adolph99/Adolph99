#!/bin/bash
# versión ligera: ESC=.5 FPS=30 tools/render_todo.sh out/estrechos_ligera.mp4 | final: ESC=1 FPS=60 tools/render_todo.sh out/estrechos.mp4
cd "$(dirname "$0")/.."; export LP_NUM_THREADS=1 MALLA=${MALLA:-150,270}; export ESC=${ESC:-.5} FPS=${FPS:-30}; P=${P:-4}; T=out/tramos_${ESC}_$FPS; mkdir -p $T; N=$(python3 -c "import sys; sys.path.insert(0,'src'); import escenas; print(int(${FIN:-escenas.DUR}*$FPS))"); K=${K:-60}; [ -n "$LISTO" ] || python3 src/precarga.py ${PP:-2}; [ -f public/mezcla.wav ] || python3 tools/mezcla.py
# el inicio va en tramos i*; el cuerpo, en tramos contados desde «Fue aquí» + 2 s: si cambia el inicio, basta borrar los i* y la lista
[ -f $T/lista ] || python3 -c "
import sys; sys.path.insert(0, 'src'); import escenas as E; F = $FPS; j = round((E.S + 13.8) * F); n = max(2, round($K * j / $N)); m = $K - n
for i in range(n): print(f'$T/i{i:02d}.mp4', j * i // n, j * (i + 1) // n)
for i in range(m): print(f'$T/k{i:03d}.mp4', j + ($N - j) * i // m, j + ($N - j) * (i + 1) // m)" > $T/lista
xargs -P $P -L 1 sh -c '[ -f $0.ok ] || { python3 src/render.py tramo $0 $1 $2 && touch $0.ok; }' < $T/lista
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $T/lista > $T/concat; CRF=${CRF:-21}
ffmpeg -v error -y -f concat -safe 0 -i $T/concat -i public/mezcla.wav -vf ass=publicar/subtitulos.ass:fontsdir=public/fonts -c:v libx264 -preset slow -crf $CRF -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart $1
