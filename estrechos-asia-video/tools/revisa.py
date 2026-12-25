"""Recorre el vídeo sin dibujarlo y avisa si dos rótulos se pisan, si alguno sale de la zona segura (x 86-918, y 346-1344) o entra en la franja de subtítulos."""
import sys, os; sys.path.insert(0, "src"); import numpy as np
import escenas as S
class Nada:
    def __getattr__(s, n): return lambda *a, **k: s
class E:
    def text(s, st, font="", px=150, track=0, shadow=0): return (None, (100, 100), 1.)
    def img(s, k, mk):
        s.m = getattr(s, "m", {})
        if k not in s.m: s.m[k] = (None, mk().size, 1)
        return s.m[k]
    def line_vao(s, k, mk): return None, 0, 1.
e = E(); av = {}
for t in np.arange(0, S.DUR, .1):
    v = S.CAM.at(t); f = S.Frame(e, v); S.pinta(f, float(t)); n = len(f.groups); assert n <= 12, (t, n); C = [c for c in S.CAJAS if c[5] > .35]
    for i, a in enumerate(C):
        if a[1] < 86 or a[3] > 918 or a[2] < 346 or a[4] > 1175: av.setdefault(("FUERA", a[0]), []).append(t)
        for b in C[i + 1:]:
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]: av.setdefault(("PISA", a[0], b[0]), []).append(t)
for k, q in av.items(): print(*k, f"{q[0]:.1f}-{q[-1]:.1f}")
print("avisos:", len(av))
