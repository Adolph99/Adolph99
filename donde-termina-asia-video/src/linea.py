"""Las tres líneas entre Europa y Asia que usa el vídeo, en lon/lat: la de hoy (Urales, río Ural, Caspio, cresta del Cáucaso, mar Negro, estrechos), la antigua (río Don) y la de Kuma-Mánich.
Los ríos son los de Natural Earth; las crestas se buscan en el relieve entre puntos conocidos. Sale datos/lineas.json"""
import os, json, numpy as np, cv2, geo
from skimage.graph import route_through_array
HERE = os.path.dirname(os.path.abspath(__file__)); F = HERE + "/../datos/lineas.json"
def suave(P, s=2.):
    P = np.array(P, float); n = int(s * 4); k = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2); k /= k.sum(); Q = np.vstack([2 * P[0] - P[n:0:-1], P, 2 * P[-1] - P[-2:-n - 2:-1]]); return np.c_[np.convolve(Q[:, 0], k, "valid"), np.convolve(Q[:, 1], k, "valid")]
def curva(P, n=14):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(r + [P[-1]])
def cresta(P, z=7, ancho=.45, radio=17):
    """camino por lo más alto del relieve que pasa cerca de los puntos dados"""
    N = 256 << z; X = np.array([[geo.mx(a) * N, geo.my(b) * N] for a, b in P]); m = 90; x0, y0 = (X.min(0) - m).astype(int); x1, y1 = (X.max(0) + m).astype(int); h = cv2.GaussianBlur(geo.mosaic("te", z, x0, y0, x1, y1), (0, 0), 1.2)
    k = np.ones((2 * radio + 1,) * 2, np.uint8); M, L = cv2.dilate(h, k), cv2.erode(h, k); c = .03 + ((M - h) / (M - L + 60)) ** 1.6; o = []
    q = np.zeros(h.shape, np.uint8); cv2.polylines(q, [np.round(X - [x0, y0]).astype(np.int32).reshape(-1, 1, 2)], False, 255, int(ancho * 2 * N / 360)); c = np.where(q > 0, c, 50.)
    for a, b in zip(X[:-1] - [x0, y0], X[1:] - [x0, y0]): r, _ = route_through_array(c, (int(a[1]), int(a[0])), (int(b[1]), int(b[0])), geometric=True); o += [(j + x0 + .5, i + y0 + .5) for i, j in r][:: 1][:-1]
    o = suave(o, 2.2); lo, la = geo.inv(o[:, 0] / N, o[:, 1] / N); return np.c_[lo, la]
def rio(nombre, *orden):
    S = []
    for f in geo.ne("ne_10m_rivers_lake_centerlines"):
        p = f["properties"]
        if (p.get("name_en") or p.get("name")) == nombre: c = f["geometry"]["coordinates"]; S += [np.array(x, float) for x in ([c] if f["geometry"]["type"] == "LineString" else c)]
    r = [np.array([orden[0]], float)]        # encadena los tramos desde el punto de partida
    while S:
        e = r[-1][-1]; d = [(min(np.hypot(*(s[0] - e)), np.hypot(*(s[-1] - e))), i) for i, s in enumerate(S)]; q, i = min(d); s = S.pop(i)
        if q > 1.2: continue
        r.append(s if np.hypot(*(s[0] - e)) <= np.hypot(*(s[-1] - e)) else s[::-1])
    return np.vstack(r[1:])
def todo():
    if os.path.exists(F): return {k: np.array(v) for k, v in json.load(open(F)).items()}
    ural = cresta([(65.0, 69.25), (66.2, 68.45), (65.9, 67.75), (64.4, 66.75), (62.3, 65.75), (60.1, 65.03), (59.25, 63.9), (59.4, 62.6), (59.3, 61.4), (59.0, 60.2), (58.95, 59.3), (59.5, 58.3), (59.85, 56.9), (59.9, 56.2), (59.6, 55.4), (59.42, 54.72)])
    ru = rio("Ural", (59.42, 54.72)); ru = suave(ru, 1.)
    cau = cresta([(37.35, 44.88), (37.9, 44.78), (38.35, 44.68), (38.8, 44.48), (39.2, 44.24), (39.65, 44.07), (39.95, 43.95), (41.0, 43.52), (41.87, 43.24), (42.45, 43.17), (43.11, 43.0), (43.8, 42.72), (44.47, 42.5), (45.3, 42.5), (45.85, 42.45), (46.5, 41.95), (47.2, 41.6), (47.86, 41.22), (48.3, 41.02), (49.05, 40.72), (49.7, 40.5)], z=8, ancho=.25, radio=20)[::-1]
    caspio = curva([ru[-1], (51.6, 46.3), (51.3, 44.6), (50.7, 42.6), (50.75, 41.0), (50.35, 40.36), cau[0]])
    bos = np.array([(29.135, 41.235), (29.10, 41.205), (29.075, 41.175), (29.053, 41.148), (29.066, 41.125), (29.060, 41.106), (29.057, 41.090), (29.052, 41.078), (29.043, 41.062), (29.032, 41.046), (29.012, 41.033), (28.993, 41.015)])
    negro = curva([cau[-1], (36.4, 44.3), (34.4, 43.35), (31.9, 42.35), (29.7, 41.55), (29.135, 41.235)]); mar = curva([(28.993, 41.015), (28.7, 40.85), (28.0, 40.72), (27.3, 40.63), (26.78, 40.42)]); dar = np.array([(26.78, 40.42), (26.62, 40.33), (26.46, 40.22), (26.40, 40.15), (26.33, 40.08), (26.20, 40.02), (25.9, 39.98)])
    don = rio("Don", (39.3, 47.12)); don = suave(don, 1.)       # de la boca a las fuentes
    r = dict(ural=ural, rio=ru, caspio=caspio, caucaso=cau, negro=negro, bosforo=bos, marmara=np.vstack([mar, dar]), don=don, azov=curva([(39.3, 47.12), (38.2, 46.8), (36.9, 45.95), (36.6, 45.35), (36.5, 44.8)]), norte=curva([don[-1], (38.6, 56.5), (39.4, 59.5), (40.2, 62.4), (40.4, 64.6)]),
             manych=suave(curva([(39.3, 47.12), (40.25, 47.27), (41.2, 46.88), (42.2, 46.58), (43.0, 46.22), (43.9, 45.95), (44.7, 45.5), (45.4, 44.98), (46.1, 44.85), (47.0, 44.75)]), 3.))
    os.makedirs(os.path.dirname(F), exist_ok=True); json.dump({k: np.round(v, 4).tolist() for k, v in r.items()}, open(F, "w")); return todo()
if __name__ == "__main__":
    import sys
    if os.path.exists(F): os.remove(F)
    for k, v in todo().items(): print(k, len(v), v[0], v[-1], "salto máx", round(float(np.hypot(*np.diff(v, axis=0).T).max()), 3))
