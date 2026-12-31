"""Capas del mapa: noche (relieve + luz que baña el terreno), día y luces de la NASA, en pirámide de zoom y con parches de detalle.
python3 src/capas.py base | piramide | parche <nombre>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, json, functools, geo, foto
D = geo.CACHE + "/capas4"; os.makedirs(D, exist_ok=True)
BM = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png"
_get = geo.mosaic
def pix(lon, lat, z): N = 256 << z; return float(geo.mx(lon)) * N, float(geo.my(lat)) * N
def caja(lo0, la1, lo1, la0, z, m=512):
    x0, y0 = pix(lo0, la1, z); x1, y1 = pix(lo1, la0, z); return int(x0 // m * m), int(y0 // m * m), int(-(-x1 // m) * m), int(-(-y1 // m) * m)
R8 = caja(-97.5, 33.5, -57.5, 3, 8)      # el Caribe: del golfo de México (Campeche) y Florida a Trinidad
PARCHES = dict(escondida=(11, -70.1, -22.9, -68.1, -25.7), panama=(11, -80.25, 9.65, -79.1, 8.65), costarica=(11, -84.75, 10.45, -83.5, 9.55), ometepe=(10, -87.3, 13.5, -82.9, 8.8), guatemala=(11, -91.8, 15.2, -90.1, 14.2), peten=(10, -91.6, 19.4, -87.9, 14.7), belice=(11, -89.2, 17.75, -87.9, 16.9), sanpedro=(11, -88.35, 15.95, -87.6, 15.15), tegucigalpa=(11, -87.5, 14.35, -86.9, 13.8))
def bm(z, x0, y0, x1, y1):
    from concurrent.futures import ThreadPoolExecutor
    o = np.zeros((y1 - y0, x1 - x0, 3), np.uint8)
    def one(a):
        i, j = a; b = geo.get(BM.format(z=z, x=i, y=j), f"{geo.CACHE}/vbm/{z}/{i}_{j}")
        if b:
            im = cv2.imdecode(np.frombuffer(b, np.uint8), 1)[..., ::-1]; u, v = i * 256 - x0, j * 256 - y0; u0, v0, u1, v1 = max(u, 0), max(v, 0), min(u + 256, x1 - x0), min(v + 256, y1 - y0); o[v0:v1, u0:u1] = im[v0 - v:v1 - v, u0 - u:u1 - u]
    with ThreadPoolExecutor(32) as ex: list(ex.map(one, [(i, j) for j in range(y0 // 256, (y1 - 1) // 256 + 1) for i in range(x0 // 256, (x1 - 1) // 256 + 1)]))
    return o
def luces(rgb):
    """solo la luz artificial: el terreno de la imagen es azulado y nunca pasa de cierto rojo"""
    f = rgb.astype(np.float32); r, b = f[..., 0], f[..., 2]; terr = np.minimum(b, 95) * .85; return np.clip((r - np.maximum(terr, 26)) / (255 - 60), 0, 1)
def G(a, s):
    if s <= 12: return cv2.GaussianBlur(a, (0, 0), s)
    k = int(s // 5); q = cv2.resize(a, (max(8, a.shape[1] // k), max(8, a.shape[0] // k)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
def noche(c, h, L, z, lat):
    """c = color de día + sombreado, h = altura (misma medida), L = luces 0..1 -> (noche, día) uint8"""
    d = c[..., :3].astype(np.float32) / 255; s = c[..., 3:4].astype(np.float32) / 128 * (1 - .5 * foto.sombra(h, z, lat))[..., None]; l = (d @ np.array([.3, .55, .15], np.float32))[..., None]
    mar = np.clip((d[..., 2:3] - 1.18 * d[..., :1] - .01) / .05, 0, 1) * (l < .33) * (h[..., None] < 40); mar = G(mar[..., 0].astype(np.float32), .8)[..., None]
    a = np.clip(h[..., None] / 4200, 0, 1) ** .7; bajo, alto = np.array([.060, .068, .150], np.float32), np.array([.128, .138, .262], np.float32)
    t = (bajo * (1 - a) + alto * a) * (.72 + 1.15 * np.clip(l, 0, .9)); n = t * (.16 + .84 * np.clip(s, 0, 1.9) ** (1.35 if z <= 8 else 1.9))
    k = 2. ** (z - 8); hal = .62 * G(L, 3.2 * k) + .55 * G(L, 9 * k) + .35 * G(L, 24 * k); n = n + (d * .9 + .05) * np.clip(s, .2, 1.8) * hal[..., None] * np.array([1.35, .92, .50], np.float32) * 1.1
    m = np.array([.008, .013, .040], np.float32) * (.6 + .5 * s) + hal[..., None] * np.array([.10, .07, .035], np.float32); n = n * (1 - mar) + m * mar
    return (np.clip(n, 0, 1) ** .5 * 255).astype(np.uint8), (foto.color(c, h, z, lat) * 255 + .5).astype(np.uint8)
def _los(a): return a, geo.loseta(*a)
def base():
    from multiprocessing import get_context
    x0, y0, x1, y1 = R8; l = geo.losetas(8, *R8)
    with get_context("spawn").Pool(4) as p:
        for k, _ in enumerate(p.imap_unordered(geo_los, l, 4)):
            if k % 60 == 0: print(k, len(l), flush=True)
def geo_los(a): cv2.setNumThreads(1); geo.loseta(*a); return 1
LAGO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "trazos.json")))["lago"]
def cocibolca(c, z, x0, y0):
    """el lago de Nicaragua sale verdoso en la foto: se pinta de azul por su orilla real (OpenStreetMap), con las islas intactas"""
    N = 256 << z; m = np.zeros(c.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.c_[np.asarray(geo.mx([p[0] for p in r])) * N - x0, np.asarray(geo.my([p[1] for p in r])) * N - y0] * 16).astype(np.int32) for r in LAGO], 255, cv2.LINE_AA, 4)
    if not m.any(): return c
    m = m.astype(np.float32) / 255; a = G(m, .7 if z < 9 else .9)[..., None]; q = np.clip((np.minimum(G(m, 9 * 2. ** (z - 8)), G(m, 26 * 2. ** (z - 8))) - .42) / .55, 0, 1)[..., None]; col = np.array([25, 68, 88], np.float32) * (1 - q) + np.array([12, 43, 66], np.float32) * q + np.random.default_rng(2).normal(0, .8, (*m.shape, 1)).astype(np.float32)
    return np.dstack([c[..., :3] * (1 - a) + col * a, c[..., 3:] * (1 - a) + 128 * a]).astype(np.uint8)
TODOS = "MEX GTM BLZ SLV HND NIC CRI PAN COL CUB JAM HTI DOM VEN ECU PER BOL CHL ARG BRA USA BHS PRI TTO GUY CAN GRL SUR GUF".split()
@functools.lru_cache(None)
def _anillos(n): P = geo.countries(); return [np.array(r.coords)[:, :2] for q in TODOS if q in P for g in getattr(P[q][n], "geoms", [P[q][n]]) if g.geom_type == "Polygon" for r in (g.exterior, *g.interiors)]
def tierra(z, x0, y0, w, h):
    """0..1: tierra firme según las fronteras de OpenStreetMap"""
    N = 256 << z; m = np.zeros((h, w), np.uint8); q = [np.round((a * N - [x0, y0]) * 16).astype(np.int32) for a in _anillos(0 if z > 7 else 1) if a[:, 0].min() * N < x0 + w and a[:, 0].max() * N > x0 and a[:, 1].min() * N < y0 + h and a[:, 1].max() * N > y0]
    if q: cv2.fillPoly(m, q, 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255
def limpia_lagos(c, z, x0, y0):
    """agua dentro de tierra firme: un solo azul, sin los cuadros de compresión de la foto"""
    f = c[..., :3].astype(np.float32); t = tierra(z, x0, y0, c.shape[1], c.shape[0]); m = ((t > .5) & ((f[..., 2] > f[..., 1] + 3) & (f[..., 2] > f[..., 0] + 12) | (f.max(2) < 17))).astype(np.uint8); k = 1 + 2 * max(1, 3 * (1 << max(0, z - 8)) >> max(0, 8 - z)); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, e), cv2.MORPH_OPEN, e)
    if not m.any(): return c
    a = G(m.astype(np.float32), .9)[..., None]; return np.dstack([f * (1 - a) + np.array([15, 47, 67], np.float32) * a, c[..., 3:] * (1 - a) + 128 * a]).astype(np.uint8)
def limpia_mar(c, z, x0, y0):
    """la foto trae manchas y cuadros en aguas poco profundas: el mar se pinta por su profundidad real y se respetan los bajos turquesa"""
    f = c[..., :3].astype(np.float32); H, W = c.shape[:2]; t = tierra(z, x0, y0, W, H); u = ((f[..., 2] >= f[..., 1]) & (f[..., 1] < 84)) | (f.max(2) < 34); a = G(((t < .5) & u).astype(np.float32), .9) * (1 - t)
    if a.max() < .02: return c
    h = np.minimum(geo.mosaic("te", z, x0, y0, x0 + W, y0 + H), 0); h = G(h, 1.6); m = np.dstack([np.interp(h, geo.PROF, geo.MAR[:, i]) for i in range(3)]).astype(np.float32); a = a[..., None]
    return np.dstack([f * (1 - a) + m * a + np.random.default_rng(1).normal(0, .5, (H, W, 1)), c[..., 3:]]).clip(0, 255).astype(np.uint8)
def _zona(a):
    """un bloque de un nivel de zoom, con margen para que las sombras y los desenfoques casen"""
    z, v, u = a; cv2.setNumThreads(1); f = 1 << (8 - z); X0, Y0, X1, Y1 = (q // f for q in R8); W, H, P, m = X1 - X0, Y1 - Y0, 1024, 192; a0, a1, b0, b1 = max(0, v - m), min(H, v + P + m), max(0, u - m), min(W, u + P + m); c = np.zeros((a1 - a0, b1 - b0, 4), np.uint8); h = np.zeros(c.shape[:2], np.float32)
    for _, i, j in geo.losetas(z, X0 + b0, Y0 + a0, X0 + b1, Y0 + a1):
        cc, hh = geo.loseta(z, i, j); x, y = i * 512 - X0 - b0, j * 512 - Y0 - a0; x_, y_, x1, y1 = max(x, 0), max(y, 0), min(x + 512, b1 - b0), min(y + 512, a1 - a0); c[y_:y1, x_:x1] = cc[y_ - y:y1 - y, x_ - x:x1 - x]; h[y_:y1, x_:x1] = hh[y_ - y:y1 - y, x_ - x:x1 - x]
    c = cocibolca(limpia_lagos(limpia_mar(c, z, X0 + b0, Y0 + a0), z, X0 + b0, Y0 + a0), z, X0 + b0, Y0 + a0); L = (np.load(f"{D}/L_{z}.npy", mmap_mode="r")[a0:a1, b0:b1].astype(np.float32) / 65535); lat = float(geo.inv(0, (Y0 + (a0 + a1) / 2) / (256 << z))[1]); n, d = noche(c, h, L, z, lat)
    N, Q = np.load(f"{D}/n_{z}.npy", mmap_mode="r+"), np.load(f"{D}/d_{z}.npy", mmap_mode="r+"); e, g = min(H, v + P), min(W, u + P); N[v:e, u:g, :3] = n[v - a0:e - a0, u - b0:g - b0]; Q[v:e, u:g] = d[v - a0:e - a0, u - b0:g - b0]; return 1
def piramide():
    from multiprocessing import get_context
    x0, y0, x1, y1 = R8; L = luces(bm(8, *R8)).astype(np.float32); _anillos(0); _anillos(1); tr = []
    for z in range(8, 2, -1):
        if z < 8: H, W = L.shape[0] // 2, L.shape[1] // 2; l = L[:H * 2, :W * 2].reshape(H, 2, W, 2); L = np.clip(.45 * l.max((1, 3)) + .60 * l.mean((1, 3)), 0, 1)   # al alejarse, los pueblos no se apagan
        if z == 8: l8 = L
        l8 = L if z == 8 else cv2.resize(l8, (L.shape[1], L.shape[0]), interpolation=cv2.INTER_AREA); np.save(f"{D}/L_{z}.npy", (l8 * 65535).astype(np.uint16))
        for n, k in (("n", 4), ("d", 3)):
            M = np.lib.format.open_memmap(f"{D}/{n}_{z}.npy", "w+", np.uint8, (*L.shape, k))
            if n == "n": M[..., 3] = np.sqrt(L) * 255
            M.flush(); del M
        tr += [(z, v, u) for v in range(0, L.shape[0], 1024) for u in range(0, L.shape[1], 1024)]
    with get_context("spawn").Pool(4) as p:
        for k, _ in enumerate(p.imap_unordered(_zona, tr)):
            if k % 20 == 0: print(k, len(tr), flush=True)
def parche(k):
    z, *q = PARCHES[k]; x0, y0, x1, y1 = b = caja(*q, z, 128); c, h = geo._level(z, *b); h = cv2.resize(h.astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR); f = 1 << (z - 8); m = 4
    a = (x0 // f - m, y0 // f - m, -(-x1 // f) + m, -(-y1 // f) + m); l = luces(bm(8, *a)); L = cv2.resize(l, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)[y0 - a[1] * f:, x0 - a[0] * f:][:y1 - y0, :x1 - x0]; L = np.clip(L, 0, 1)
    if z >= 10:      # la trama de la ciudad sale de la textura de Sentinel-2
        g = c[..., :3].astype(np.float32).mean(2); t = np.sqrt(np.maximum(G(g * g, 1.2) - G(g, 1.2) ** 2, 0)); t = t / (G(t, 22) + 1.5); hp = (g - G(g, 5)) / (G(np.abs(g - G(g, 5)), 20) + 2); w = min(1, (z - 9) / 2); L = np.clip(L * (1 - w + w * np.clip(.05 + .42 * t ** 1.4 + .20 * hp, .05, 1.25)), 0, 1)
    B = np.load(f"{D}/d_8.npy", mmap_mode="r"); X, Y = x0 // f - R8[0], y0 // f - R8[1]; B = np.ascontiguousarray(B[Y - 2:Y + (y1 - y0) // f + 2, X - 2:X + (x1 - x0) // f + 2]).astype(np.float32); t8 = tierra(8, x0 // f - 2, y0 // f - 2, B.shape[1], B.shape[0]); g8 = (t8 < .02).astype(np.float32); M = B * g8[..., None]; w = g8.copy()
    for r in (1.2, 4, 14): u = G(g8, r); q = np.dstack([G(B[..., i] * g8, r) for i in range(3)]) / (u[..., None] + 1e-4); y = np.clip(u * 5, 0, 1) * (1 - w); M += q * y[..., None]; w += y
    M = (M + np.array([24, 78, 104], np.float32) * .02) / (w[..., None] + .02)      # mar del mapa general, prolongado hasta la orilla
    sube = lambda A: cv2.resize(A, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)[2 * f:2 * f + y1 - y0, 2 * f:2 * f + x1 - x0]; B, M = sube(B), sube(M); t = G(tierra(z, x0, y0, x1 - x0, y1 - y0), 1.1); lat = float(geo.inv(0, (y0 + y1) / 2 / (256 << z))[1])
    if k != "escondida": c = limpia_lagos(c, z, x0, y0)
    c = c.astype(np.float32); c[..., 3] = c[..., 3] * t + 128 * (1 - t); c = c.astype(np.uint8); h = h * t; L = L * (.25 + .75 * t); lago = np.zeros_like(t)
    if k == "ometepe": lago = np.clip(cocibolca(np.zeros_like(c), z, x0, y0)[..., 3].astype(np.float32) / 128, 0, 1); c = cocibolca(c, z, x0, y0); h = h * (1 - lago)
    q = c.copy(); q[..., :3] = (c[..., :3] * t[..., None] + np.array([9, 34, 55], np.float32) * (1 - t[..., None])).astype(np.uint8); n, d = noche(q, h, L, z, lat); o = d.astype(np.float32); u = np.maximum(1 - t, lago)
    if 1:      # tono del mapa general (sin salto en el borde) sobre el detalle nítido de Sentinel-2
        w = 1 - u + 1e-3; S = 6 * f; r = np.dstack([G(B[..., i] * w, S) / (G(o[..., i] * w, S) + .5) for i in range(3)]); r = r ** .6 if k == "escondida" else r; o = o * (np.clip(r, .35, 2.2) * (1 - u[..., None]) + u[..., None])
    d = np.clip(o * t[..., None] + M * (1 - t[..., None]), 0, 255).astype(np.uint8)
    np.save(f"{D}/p_{k}_n.npy", np.dstack([n, (np.sqrt(L) * 255).astype(np.uint8)])); np.save(f"{D}/p_{k}_d.npy", d); json.dump([z, *b], open(f"{D}/p_{k}.json", "w")); print(k, d.shape)
if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
