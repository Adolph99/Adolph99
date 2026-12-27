#!/bin/bash
# tools/render.sh salida.mp4      ESC=.5 FPS=30 ligera (por defecto) | ESC=1 FPS=60 CRF=17 final. SEGUIR=1 retoma los tramos que falten.
cd "$(dirname "$0")/.." && export ESC=${ESC:-.5} FPS=${FPS:-30} LP_NUM_THREADS=1 OMP_NUM_THREADS=1; D=out/r_${ESC}_$FPS; mkdir -p $D; [ -n "$SEGUIR" ] || rm -f $D/*; python3 src/precarga.py ${P:-4} && python3 src/empalme.py 3 && python3 tools/mezcla.py || exit 1
python3 - $D > $D/lista <<'PY'
import sys, os; sys.path.insert(0, "src"); from escenas import CORTES, FIN; from engine import FPS      # los tramos acaban donde se cambian las texturas; los largos se parten
F = int(FIN * FPS); c = [0]
for a, b in zip(CORTES, CORTES[1:]): n = max(1, round((b - a) / float(os.environ.get('TRAMO', 3)))); c += [min(F, round((a + (b - a) * (i + 1) / n) * FPS)) for i in range(n)]
c = sorted(set(c)); g = [0]
for x in c[1:]:
    if x - g[-1] >= 1.4 * FPS or x == F: g.append(x)
for i, (a, b) in enumerate(zip(g, g[1:])): print(f"{sys.argv[1]}/{i:02d}.mp4", a, b)
PY
xargs -P ${P:-4} -L1 bash -c '[ -e $0 ] || { python3 src/render.py tramo ${0%.mp4}_t.mp4 $1 $2 && mv ${0%.mp4}_t.mp4 $0; }' < $D/lista || { echo "falló un tramo"; exit 1; }
awk -v d="$PWD" '{print "file \x27" d "/" $1 "\x27"}' $D/lista > $D/concat
# los tramos salen en bt601 sin etiqueta: se pasan a bt709 etiquetado, que es lo que un teléfono supone en 1080p
ffmpeg -v error -y -f concat -safe 0 -i $D/concat -i public/mezcla.wav -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709" -c:v libx264 -preset ${PRE:-slow} -crf ${CRF:-23} -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -shortest -movflags +faststart "$1" && ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
