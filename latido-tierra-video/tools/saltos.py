"""Cambio medio de imagen entre fotogramas (sin textos), para cazar parpadeos. Uso: saltos.py t0 t1"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")); a, b = map(float, sys.argv[1:3]); os.environ["ESC"] = ".25"; sys.argv = ["x"]
import numpy as np, video as v
G = v.Globo(v.W, v.H); p = None; d = []
for f in range(int(a * 30), int(b * 30)):
    q = v.cuadro(G, f / 30)[:260].mean(2) * 255; d += [] if p is None else [(float(abs(q - p).mean()), float(q.mean() - p.mean()), f / 30)]; p = q
print("mayores:", [(round(t, 2), round(x, 1)) for x, _, t in sorted(d)[::-1][:6]], "luz media:", [(round(t, 2), round(y, 1)) for _, y, t in sorted(d, key=lambda z: -abs(z[1]))[:4]])
