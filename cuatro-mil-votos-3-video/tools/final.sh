#!/bin/bash
# Versión final 1080x1920 a 60 fps: tramos de 5 s en 4 procesos (reanudable), acabado de papel y audio.
# Uso: tools/final.sh salida.mp4   (antes: npx remotion bundle src/index.tsx --out-dir out/bundle  y  python3 tools/mezcla.py)
set -e; cd "$(dirname "$0")/.."; mkdir -p out/tramos
export BASE=1 CRF=12 C=1 BUNDLE=${BUNDLE:-$PWD/out/bundle}
DUR=$(python3 -c "import json;print(json.load(open('src/palabras.json'))['dur']+3.1)")
tramo() { f=out/tramos/$(printf %03d $1).mp4; [ -s $f ] || { node tools/render.mjs 1 $f.tmp.mp4 $1 $(($1+5)) >/dev/null 2>&1 && mv $f.tmp.mp4 $f; }; }; export -f tramo
seq 0 5 ${DUR%.*} | xargs -P 4 -I{} bash -c 'tramo {} || tramo {}'
gcc -O3 -march=native -ffast-math -fopenmp tools/acabado.c -o out/acabado -lm
for t in acuarela grano; do python3 -c "from PIL import Image;open('out/$t.gray','wb').write(Image.open('public/$t.png').convert('L').tobytes())"; done
ls out/tramos/???.mp4 | sed "s#.*/#file '#; s#\$#'#" > out/tramos/lista.txt
ffmpeg -v error -f concat -i out/tramos/lista.txt -f rawvideo -pix_fmt rgb24 - | out/acabado out/acuarela.gray out/grano.gray 60 0 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 60 -i - -i public/mezcla.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf ${CRF_FINAL:-19} -preset medium -c:a aac -b:a 256k -movflags +faststart -shortest "$1"
