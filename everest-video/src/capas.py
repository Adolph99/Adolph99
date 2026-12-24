"""Capas propias: la India suelta (para que viaje) y Asia antes del choque, con mar donde hoy está la India y sin Himalaya ni Tíbet."""
import os, math, numpy as np, cv2, shapely
import geo
REC = (60., 47., 108., -3.)      # oeste, norte, este, sur de la capa antigua
FRENTE = [(66.6, 23.2), (67.2, 25.5), (68.2, 28), (70.4, 30.6), (71.6, 32.9), (74.2, 32.9), (76.2, 31.8), (77.9, 30.4), (80.2, 29.0), (82.0, 28.0), (84.2, 27.5), (86.0, 26.95), (88.3, 26.85), (90.5, 26.85), (92.6, 26.95), (94.4, 27.5), (95.4, 27.3), (93.6, 26.2), (92.3, 25.2), (92.0, 23.6), (91.9, 21.5), (88, 5), (78, 5), (66, 20)]
C0 = (79.5, 22.0)     # centro de giro
def destino(u): return 79.5 - 15.5 * u, 22 - 57.6 * u, math.radians(-32) * u, None     # u: 0 = hoy, 1 = hace 80 millones de años, 57,6° de latitud = 6.400 km al sur
def lleva(lon, lat, u):
    """dónde estaba en el instante u un punto de la India de hoy"""
    lo, la, g, _ = destino(u); k = math.cos(math.radians(C0[1])) / math.cos(math.radians(la)); x, y = float(geo.mx(lon) - geo.mx(C0[0])) * k, float(geo.my(lat) - geo.my(C0[1])) * k
    c, s = math.cos(-g), math.sin(-g); q = geo.inv(float(geo.mx(lo)) + x * c - y * s, float(geo.my(la)) + x * s + y * c); return float(q[0]), float(q[1])
def fbm(h, w, s, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.
    while s >= 2: q = r.random((int(h / s) + 3, int(w / s) + 3), np.float32); o += a * (cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC) - .5); a *= .55; s /= 2
    return o
def todo():
    p = f"{geo.CACHE}/everest_capas7.npz"
    if os.path.exists(p): d = np.load(p); return d["pc"], d["ph"], d["ic"], d["ih"], tuple(d["b"])
    z = 6; N = 256 << z; X = [int(geo.mx(REC[0]) * N) // 2 * 2, int(geo.my(REC[1]) * N) // 2 * 2, int(geo.mx(REC[2]) * N) // 2 * 2, int(geo.my(REC[3]) * N) // 2 * 2]; c, h = geo.level(z, *X); H, W = c.shape[:2]; c = c.astype(np.float32); h = cv2.resize(h.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
    P = geo.countries(); tierra = np.zeros((H, W), np.uint8); pol = np.zeros((H, W), np.uint8); sea = np.zeros((H, W), np.uint8); px = lambda a: np.round((np.asarray(a)[:, :2] * N - X[:2]) * 16).astype(np.int32)
    for n in "IND LKA BGD PAK NPL BTN".split():
        for q in getattr(P[n][1], "geoms", [P[n][1]]): q.geom_type == "Polygon" and cv2.fillPoly(tierra, [px(q.exterior.coords)], 255, cv2.LINE_AA, 4)
    for n, g in P.items():
        for q in getattr(g[2], "geoms", [g[2]]): q.geom_type == "Polygon" and cv2.fillPoly(sea, [px(q.exterior.coords)], 255, cv2.LINE_AA, 4)
    f = np.array(FRENTE); cv2.fillPoly(pol, [px(np.c_[geo.mx(f[:, 0]), geo.my(f[:, 1])])], 255, cv2.LINE_AA, 4); km = 40075 / N * math.cos(math.radians(24)); dist = lambda m: cv2.distanceTransform((m < 128).astype(np.uint8), cv2.DIST_L2, 5) * km; n1 = fbm(H, W, 90, 3)
    n2 = fbm(H, W, 46, 17); d = dist(pol) - dist(255 - pol) + (n1 * 150 + n2 * 60) * (np.mgrid[0:H, 0:W][0] < (float(geo.my(24.5)) * N - X[1])); borde = 1 - ss(-9, 9, d); ind = np.minimum(tierra / 255., borde)           # la India sin su cordillera
    di = dist((ind > .5).astype(np.uint8) * 255); alfa = (1 - ss(70, 240, di + n1 * 60)) * (1 - ss(2, 16, di) * (sea > 127))                             # con su plataforma marina
    otra = np.where(ind > .5, 0, sea); otra = np.where((d < 45) & (otra > 0) & (d > -400) & (tierra > 0), 0, otra).astype(np.uint8); do = dist(cv2.morphologyEx(otra, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)))
    # texturas reales para rellenar: fondo del Índico sur y, donde hoy se alza el Tíbet, sabana y estepa llanas de África
    trozo = lambda lon, lat: geo.level(z, *(q := (int(geo.mx(lon) * N), int(geo.my(lat) * N))), q[0] + W, q[1] + H)[0].astype(np.float32); m = trozo(60, 6); q = m - cv2.GaussianBlur(m, (0, 0), 70, borderType=cv2.BORDER_REFLECT)
    q = q * (m[..., 2:3] > m[..., :1] * 1.3)
    def mar(dd): t = np.exp(-np.maximum(dd + n1 * 50, 0) / 85)[..., None]; return np.concatenate([np.array([7, 26, 46], np.float32) * (1 - t) + np.array([24, 66, 88], np.float32) * t + q[..., :3] * .8, 128 + q[..., 3:] * .8], 2)
    # Asia sin cordillera: tierras bajas en la zona que hoy pasa de ~900 m al norte del frente
    Yy, Xx = np.mgrid[0:H, 0:W]; lo, la = geo.inv((Xx + X[0]) / N, (Yy + X[1]) / N); alto = cv2.GaussianBlur(h, (0, 0), 26); w = ss(500, 1500, alto) * ss(65, 70, lo) * ss(107.5, 101, lo) * ss(44, 38, la); w = np.maximum(w, ss(0, 60, 120 - np.abs(d)) * (lo > 69) * (la > 24) * (sea > 0)) * (1 - ind); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 6)
    af = trozo(-10, 33)[:, ::-1]; llano = af * np.array([.92, .96, .92, 1.], np.float32)
    a = c * (1 - w[..., None]) + llano * w[..., None]; ph = h * (1 - w) + (160 + 260 * (n1 + .5)) * w
    agua = ss(0, 14, do); hueco = np.maximum(ind, 1 - ss(70, 260, di)) ; hueco = np.maximum(hueco, (d < 60) * (d > -900) * 1.) * agua; hueco = cv2.GaussianBlur(hueco.astype(np.float32), (0, 0), 1.2)[..., None]
    pc = a * (1 - hueco) + mar(do) * hueco; ph = ph * (1 - hueco[..., 0]); m_ = np.minimum(np.minimum(Xx, W - 1 - Xx), np.minimum(Yy, H - 1 - Yy)) / 160
    b = (X[0] / N, X[1] / N, N / (X[2] - X[0]), N / (X[3] - X[1])); u8 = lambda v: np.clip(v, 0, 255).astype(np.uint8)
    pc, ic = u8(pc), u8(np.dstack([c[..., :3], c[..., 3]])); np.savez(p, pc=pc, ph=np.dstack([ph, ss(0, 1, m_)]).astype(np.float16), ic=ic, ih=np.dstack([np.maximum(h, 0) * ind, alfa, cv2.GaussianBlur(ind.astype(np.float32), (0, 0), 1.5)]).astype(np.float16), b=np.array(b)); return todo()
_B = None
def paredes(u):
    """contorno de la placa en el instante u (mercator) y su normal, para levantar las paredes de roca"""
    global _B
    if _B is None:
        ih, b = todo()[3], todo()[4]; m = ih[..., 2].astype(np.float32); C, _ = cv2.findContours((cv2.GaussianBlur(m, (0, 0), 2) > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); _B = []
        for q in C:
            if cv2.contourArea(q) < 900: continue
            q = q[:, 0].astype(float); k = np.hanning(9)[1:-1]; k /= k.sum(); q = np.stack([np.convolve(np.r_[q[-3:, i], q[:, i], q[:3, i]], k, "valid") for i in (0, 1)], 1)[::2]; q = np.r_[q, q[:1]]; _B.append((q + .5) / [m.shape[1], m.shape[0]] / [b[2], b[3]] + [b[0], b[1]])
    lo, la, g, _ = destino(u); k = math.cos(math.radians(C0[1])) / math.cos(math.radians(la)); c, s = math.cos(-g), math.sin(-g); r = []
    for q in _B:
        d = (q - [float(geo.mx(C0[0])), float(geo.my(C0[1]))]) * k; p = np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c], 1) + [float(geo.mx(lo)), float(geo.my(la))]; t = np.gradient(p, axis=0); n = np.stack([t[:, 1], -t[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        if (p[:-1, 0] * p[1:, 1] - p[:-1, 1] * p[1:, 0]).sum() < 0: n = -n
        r.append((p, n))
    return r
def zonas(): return {}
if __name__ == "__main__":
    pc, ph, ic, ih, b = todo(); print(pc.shape, ph.min(), ph.max(), b); s = lambda c: c[..., :3] * (c[..., 3:] / 128.); o = np.hstack([s(pc.astype(float)), s(ic.astype(float)) * ih[..., 1:2].astype(float)]); cv2.imwrite(os.environ.get("SAL", "/tmp/capas.jpg"), cv2.resize(np.clip(o, 0, 255).astype(np.uint8)[..., ::-1], None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA))
