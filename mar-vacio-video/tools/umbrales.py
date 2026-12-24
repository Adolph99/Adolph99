"""A qué nivel del mar queda unido cada par de lugares (camino con el punto más hondo lo menos hondo posible) y por dónde se camina."""
import sys, os, json, heapq; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np, cv2; from datos import *; from scipy import ndimage as nd
P = {"londres-paris": ((-3, 48, 5, 53), (-.12, 51.5), (2.35, 48.86)), "bering": ((185, 62, 200, 68.5), (187.6, 65.5), (196.5, 64.9)),
     "malvinas": ((-70, -54.5, -56, -46), (-67.8, -49.4), (-59.2, -51.75)), "gibraltar": ((-7, 34, -4, 38), (-5.6, 35.4), (-5.6, 36.5)), "bangkok-bali": ((98, -10, 118, 15), (100.5, 13.8), (115.2, -8.4))}
R = {}
for n, (b, p, q) in P.items():
    k = 60 if n == "bangkok-bali" else 240; W, H = round((b[2] - b[0]) * k), round((b[3] - b[1]) * k); h = alturas(*b, W, H).astype(np.float32); f = lambda a: (int((b[3] - a[1]) * k), int((a[0] - b[0]) * k)); A, B = f(p), f(q)
    lo, hi = -2000, 5
    while hi - lo > 1:
        m = (lo + hi) // 2; l, _ = nd.label(h >= m, np.ones((3, 3))); a = l[A] and l[A] == l[B]; lo, hi = (m, hi) if a else (lo, m)
    print(n, "se une a", lo, "m", flush=True)
    # ruta: camino más corto a pie con el mar un poco por debajo del umbral, evitando bajar
    s = 2; L = lo - (6 if n == "gibraltar" else max(4, abs(lo) * .04)); hs = cv2.resize(h, (W // s, H // s), interpolation=cv2.INTER_AREA) if n != "gibraltar" else h; s = 1 if n == "gibraltar" else 2
    ok = hs >= L; d = nd.distance_transform_edt(ok); lat = np.radians(b[3] - (np.arange(hs.shape[0]) + .5) * s / k); cx = np.cos(lat); a, z = tuple(v // s for v in A), tuple(v // s for v in B)
    D = np.full(hs.shape, np.inf); pre = {}; D[a] = 0; Q = [(0, a)]
    while Q:
        e, u = heapq.heappop(Q)
        if u == z: break
        if e > D[u]: continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                v = u[0] + i, u[1] + j
                if (i or j) and 0 <= v[0] < hs.shape[0] and 0 <= v[1] < hs.shape[1] and ok[v]:
                    c = e + np.hypot(i, j * cx[v[0]]) * (1 + 5 / (1 + d[v]))
                    if c < D[v]: D[v] = c; pre[v] = u; heapq.heappush(Q, (c, v))
    if z not in pre: print("sin ruta"); continue
    c = [z]
    while c[-1] != a: c.append(pre[c[-1]])
    c = np.array(c[::-1], float)
    for k_ in (8, 11, 15, 22, 32, 50, 90, 200):          # la curva más suave que sigue en seco
        e = nd.gaussian_filter1d(c, max(1, len(c) / k_), axis=0, mode="nearest"); w = np.minimum(1, np.minimum(np.arange(len(c)), np.arange(len(c))[::-1]) / (len(c) * .12))[:, None]; e = e * w + (c[0] + (np.arange(len(c)) > len(c) / 2)[:, None] * (c[-1] - c[0])) * (1 - w); e = nd.gaussian_filter1d(e, 3, axis=0, mode="nearest"); mojado = (nd.map_coordinates(hs, e.T, order=1) < L).mean()
        if mojado < .004: break
    print("  suavizado", k_, "mojado", round(float(mojado), 4)); c = e[np.linspace(0, len(e) - 1, 160).astype(int)]
    R[n] = dict(nivel=int(lo), ruta=[[round(b[0] + (x + .5) * s / k, 4), round(b[3] - (y + .5) * s / k, 4), round(float(z_))] for (y, x), z_ in zip(c, nd.gaussian_filter1d(nd.map_coordinates(hs, c.T, order=1), 3))])
# cuánta agua queda a cada nivel
W, H = 10800, 5400; h = alturas(-180, -90, 180, 90, W, H).astype(np.float32); w = np.cos(np.radians(90 - (np.arange(H) + .5) / 30))[:, None]; g = cv2.resize(mascara("ne_10m_land", -180, -90, 180, 90, W, H), (W, H)) == 0; w = np.broadcast_to(w, h.shape)[g & (h < 0)]; d = h[g & (h < 0)]
N = [0, -25, -50, -100, -200, -300, -500, -1000, -1500, -2000, -2500, -3000, -3500, -4000, -4500, -5000, -5500, -6000, -7000, -8000, -9000, -10000, -11000]; V = [float((w * np.maximum(n - d, 0)).sum()) for n in N]; R["agua"] = [[n, round(v / V[0], 5)] for n, v in zip(N, V)]; print(R["agua"])
m = alturas(142, 10.5, 143, 12, 240, 360); print("fosa", m.min(), [(q, int((m < q).sum())) for q in (-10900, -10800, -10700, -10500, -10000)])
os.makedirs(os.path.join(RAIZ, "datos"), exist_ok=True); json.dump(R, open(os.path.join(RAIZ, "datos", "umbrales.json"), "w"))
