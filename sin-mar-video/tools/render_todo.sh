#!/bin/bash
# Renderiza las tomas en paralelo, en trozos. Uso: tools/render_todo.sh [nº de toma …]   (PY=python CACHE=carpeta OUT=carpeta)
cd "$(dirname "$0")/.."; PY=${PY:-python3}; export OUT=${OUT:-out}; mkdir -p "$OUT"; export LP_NUM_THREADS=2
$PY - "$@" <<'P' | xargs -P 4 -L 1 $PY src/render.py tramo
import sys, os; sys.path.insert(0, "src")
from engine import FPS
from render import toma, a_guion, DUR
q = {}
for n in range(round(DUR * FPS)): q.setdefault(toma(a_guion(n / FPS)), []).append(n)
for i in [int(a) - 1 for a in sys.argv[1:]] or q:
    a, b = q[i][0], q[i][-1] + 1; k = max(1, round((b - a) / 200)); e = [a + (b - a) * j // k for j in range(k + 1)]
    for x, y in zip(e, e[1:]): print(f"{os.environ['OUT']}/f{x:05d}.mp4", x, y)
P
