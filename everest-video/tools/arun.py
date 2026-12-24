"""Cauce del Arun sobre el relieve real: camino que siempre busca lo más bajo, de la meseta del Tíbet a la llanura de Nepal → datos/arun.json; y sus afluentes vecinos → datos/rios.json"""
import sys, os, json, heapq; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")); import numpy as np, geo, cv2
z = 10; N = 256 << z; lo0, lo1, la0, la1 = 85.75, 88.2, 26.6, 28.9; x0, x1 = int(geo.mx(lo0) * N), int(geo.mx(lo1) * N); y0, y1 = int(geo.my(la1) * N), int(geo.my(la0) * N)
h = geo.mosaic("te", z, x0, y0, x1, y1); H, W = h.shape; P = lambda lo, la: (int(geo.my(la) * N) - y0, int(geo.mx(lo) * N) - x0)
def cuenca(b):
    """inundación por prioridad desde la salida: a cada punto llega el camino de menor altura máxima"""
    pre = {b: None}; q = [(h[b], 0, b)]; n = 0
    while q:
        e, _, p = heapq.heappop(q)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                r = (p[0] + dy, p[1] + dx)
                if 0 <= r[0] < H and 0 <= r[1] < W and r not in pre: pre[r] = p; n += 1; heapq.heappush(q, (max(e, h[r]), n, r))
    return pre
def suave(R): a = np.array(R, float); k = np.ones(9) / 9; a = np.stack([np.convolve(np.pad(a[:, i], 4, "edge"), k, "valid") for i in (0, 1)], 1)[::4]; lo, la = geo.inv((a[:, 1] + x0 + .5) / N, (a[:, 0] + y0 + .5) / N); return [[round(float(u), 4), round(float(v), 4)] for u, v in zip(lo, la)]
def bajo(p, r=12): y, x = p; w = h[y - r:y + r + 1, x - r:x + r + 1]; i = np.unravel_index(w.argmin(), w.shape); return y - r + int(i[0]), x - r + int(i[1])
pre = cuenca(bajo(P(87.155, 26.915))); os.makedirs("datos", exist_ok=True)
def baja(lo, la):
    r = [bajo(P(lo, la))]
    while pre[r[-1]] is not None: r.append(pre[r[-1]])
    return r
R = baja(87.42, 28.42); json.dump(suave(R), open("datos/arun.json", "w")); print("Arun", len(R), int(h[R[0]]), "->", int(h[R[-1]])); usados = set(R); O = {}
for n, q in dict(dudh_koshi=(86.72, 27.86), tamur=(87.86, 27.62), tama_koshi=(86.22, 27.95), khumbu=(86.83, 27.92), barun=(87.05, 27.83), likhu=(86.43, 27.72)).items():
    R = baja(*q); c = next(i for i, p in enumerate(R) if p in usados); usados |= set(R); O[n] = suave(R[:c + 1]); print(n, c, int(h[R[0]]), "->", int(h[R[c]]))
json.dump(O, open("datos/rios.json", "w"))
