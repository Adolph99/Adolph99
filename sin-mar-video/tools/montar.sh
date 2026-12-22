#!/bin/bash
# Une las tomas de OUT con public/mezcla.wav e incrusta publicar/subtitulos.ass. Uso: tools/montar.sh [h265|h264]  → publicar/sin_mar_<códec>.mp4
cd "$(dirname "$0")/.."; OUT=$(realpath "${OUT:-out}"); C=${1:-h265}; for f in "$OUT"/f?????.mp4; do echo "file '$f'"; done > "$OUT/lista.txt"
COL="-color_primaries bt709 -color_trc bt709 -colorspace bt709"
if [ "$C" = h265 ]; then V="-c:v libx265 -preset ${PRESET:-medium} -crf ${CRF:-23} -tag:v hvc1 -x265-params log-level=error:keyint=120:aq-mode=3:colorprim=bt709:transfer=bt709:colormatrix=bt709"
else V="-c:v libx264 -preset ${PRESET:-medium} -profile:v high -crf ${CRF:-21} -maxrate 18M -bufsize 36M -g 120"; fi
ffmpeg -v error -y -f concat -safe 0 -i "$OUT/lista.txt" -i public/mezcla.wav -map 0:v -map 1:a -vf "ass=publicar/subtitulos.ass:fontsdir=public/fonts,format=yuv420p" $V $COL -c:a aac -b:a 256k -shortest -movflags +faststart "${SALIDA:-publicar/sin_mar_$C.mp4}"
