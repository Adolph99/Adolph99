"""Recorre el vídeo sin dibujarlo y avisa si dos rótulos se pisan, si alguno sale de la zona segura (x 86-918, y 346-1344) o entra en la franja de subtítulos."""
import sys; sys.path.insert(0, "src"); import numpy as np
import escenas as S; DET = len(sys.argv) > 1; from render import mira
class E:
    extra = S.Z; paises = S.geo.countries()
    def geom(s, n, q): return (s.paises[n] if n in s.paises else s.extra[n])[q]
    rings = S.Engine.rings
    def text(s, st, font="", px=150, track=0, shadow=0): return (None, (100, 100), 1.)
    def img(s, k, mk): return (None, (100, 100), 1)
    def line_vao(s, k, mk): return None, 0, 1.
e = E(); av = {}; mx = 0
for t in np.arange(0, S.DUR, .1):
    f = S.Frame(e, mira(float(t))); S.pinta(f, float(t)); mx = max(mx, len(f.groups)); C = [c for c in S.CAJAS if c[5] > .35]
    if len(f.groups) > 12: av.setdefault(("GRUPOS", len(f.groups)), []).append(t)
    for i, a in enumerate(C):
        if a[1] < 86 or a[3] > 918 or a[2] < 346 or a[4] > 1175: av.setdefault(("FUERA", a[0], *[round(q) for q in a[1:5]]) if DET else ("FUERA", a[0]), []).append(t)
        for b in C[i + 1:]:
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]: av.setdefault(("PISA", a[0], b[0]), []).append(t)
ant = None; LZ = []      # saltos bruscos: ningún país cambia de golpe entre dos fotogramas
for t in np.arange(0, S.DUR, 1 / 30):
    f = S.Frame(e, S.CAM.at(float(t))); S.pinta(f, float(t)); LZ.append((f.dim, f.desat)); mx = max(mx, len(f.groups)); st = {c: np.r_[np.array(g["col"]) * min(1, g["k"]), g["edge"] * .5, g["lift"] * 40] for g in f.groups for c in g["who"]}
    if ant is not None:
        for c in {*st, *ant}:
            d = np.abs(st.get(c, np.zeros(5)) - ant.get(c, np.zeros(5))).max()
            if d > .17: av.setdefault(("SALTO", c), []).append(t)
    ant = st
for k, q in av.items(): print(*k, f"{q[0]:.1f}-{q[-1]:.1f}")
print("avisos:", len(av), "· grupos como mucho:", mx)
k = np.hanning(23); k /= k.sum(); LZ = np.array(LZ); S.json.dump([np.convolve(np.pad(LZ[:, i], 11, "edge"), k, "valid").round(4).tolist() for i in (0, 1)], open("src/luz.json", "w"))      # brillo general suavizado a 30 por segundo: ninguna escena entra de golpe
