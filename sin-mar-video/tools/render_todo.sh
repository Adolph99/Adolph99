#!/bin/bash
# Renderiza las tomas en paralelo y monta el vídeo. Uso: tools/render_todo.sh [nº de toma …]   (PY=python CACHE=carpeta OUT=carpeta)
cd "$(dirname "$0")/.."; PY=${PY:-python3}; OUT=${OUT:-out}; mkdir -p $OUT; export LP_NUM_THREADS=2
$PY - "$@" <<'P' | xargs -P 4 -L 1 $PY src/render.py tramo
import sys, os; sys.path.insert(0, "src")
from scenes import TOMAS, DUR, FPS
from render import toma
q = {}
for n in range(round(DUR * FPS)): q.setdefault(toma(n / FPS), []).append(n)
sel = [int(a) - 1 for a in sys.argv[1:]] or sorted(q, key=lambda i: -len(q[i]))
for i in sel: print(f"{os.environ.get('OUT', 'out')}/t{i + 1:02d}.mp4", q[i][0], q[i][-1] + 1)
P
