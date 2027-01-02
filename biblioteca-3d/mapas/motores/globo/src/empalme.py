"""Diferencia de color entre un recorte de mapa y el siguiente, medida en la tierra que comparten: empalme.py [procesos] → cache/empalme_<ESC>.json
El motor arranca cada tramo con el color del anterior y lo lleva al suyo poco a poco: sin salto de brillo al cambiar de recorte."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, geo; from engine import plan, ESC; from escenas import CAM, CORTES
from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
SALE = f"{geo.CACHE}/empalme_{ESC}.json"
def mide(q):
    a, b = q; x0, y0, x1, y1 = max(a[1], b[1]), max(a[2], b[2]), min(a[3], b[3]), min(a[4], b[4])
    if x1 - x0 < 64 or y1 - y0 < 64: return None
    k = max(1, int(((x1 - x0) * (y1 - y0) / 4e5) ** .5)); z = lambda r: geo.level(*r)[0][y0 - r[2]:y1 - r[2]:k, x0 - r[1]:x1 - r[1]:k, :3].reshape(-1, 3).astype(np.float64) / 255
    u, v = z(a), z(b); m = (u[:, 2] - u[:, 0] < .03) & (v[:, 2] - v[:, 0] < .03) & (v.min(1) > .02) & (v.max(1) < .97)
    if m.sum() < 500: return None
    r = []
    for i in range(3):
        g, o = np.polyfit(v[m, i], u[m, i], 1); e = np.abs(v[m, i] * g + o - u[m, i]); w = e < max(.004, 3 * np.median(e)); r.append(np.polyfit(v[m, i][w], u[m, i][w], 1).tolist())
    return [[p[0] for p in r], [p[1] for p in r]]
if __name__ == "__main__":
    P = [plan(CAM, a, b) for a, b in zip(CORTES, CORTES[1:])]; T = [(CORTES[i], a[0], (a, b)) for i in range(1, len(P)) for a in P[i - 1] for b in P[i] if a[0] == b[0] > 8 and a != b]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3, mp_context=mp.get_context("spawn")) as p: R = list(p.map(mide, [t[2] for t in T]))
    o = {}
    for (c, z, _), r in zip(T, R):
        if r: o.setdefault(f"{c:.3f}", {})[str(z)] = r
    json.dump(o, open(SALE + ".tmp", "w")); os.replace(SALE + ".tmp", SALE); print(len(T), "empalmes;", "mayor cambio de brillo", round(max((max(abs(g * .35 + b - .35) for g, b in zip(*r)) for r in R if r), default=0) * 255, 1), "niveles")
