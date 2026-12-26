"""Capas del mapa: noche (relieve + luz que baña el terreno), día y luces de la NASA, en pirámide de zoom y con parches de detalle.
python3 src/capas.py base | piramide | parche <nombre>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, json, geo
D = geo.CACHE + "/capas3"; os.makedirs(D, exist_ok=True)
BM = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png"
_get = geo.mosaic
def pix(lon, lat, z): N = 256 << z; return float(geo.mx(lon)) * N, float(geo.my(lat)) * N
def caja(lo0, la1, lo1, la0, z, m=512):
    x0, y0 = pix(lo0, la1, z); x1, y1 = pix(lo1, la0, z); return int(x0 // m * m), int(y0 // m * m), int(-(-x1 // m) * m), int(-(-y1 // m) * m)
R8 = caja(-100, 31, -58, -46, 8)      # del golfo de México y La Española hasta Atacama
PARCHES = dict(escondida=(11, -70.1, -22.9, -68.1, -25.7), panama=(11, -80.25, 9.65, -79.1, 8.65), costarica=(11, -84.75, 10.45, -83.5, 9.55), ometepe=(10, -86.7, 12.6, -84.6, 10.8), guatemala=(11, -91.8, 15.2, -90.1, 14.2), peten=(10, -90.8, 18., -88.9, 16.5), belice=(11, -89.2, 17.75, -87.9, 16.9), sanpedro=(11, -88.35, 15.95, -87.6, 15.15), tegucigalpa=(11, -87.5, 14.35, -86.9, 13.8))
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
def noche(c, h, L, z):
    """c = color de día + sombreado, h = altura (misma medida), L = luces 0..1 -> (noche, día) uint8"""
    d = c[..., :3].astype(np.float32) / 255; s = c[..., 3:4].astype(np.float32) / 128; l = (d @ np.array([.3, .55, .15], np.float32))[..., None]
    mar = np.clip((d[..., 2:3] - 1.18 * d[..., :1] - .01) / .05, 0, 1) * (l < .33) * (h[..., None] < 40); mar = G(mar[..., 0].astype(np.float32), .8)[..., None]
    a = np.clip(h[..., None] / 4200, 0, 1) ** .7; bajo, alto = np.array([.060, .068, .150], np.float32), np.array([.128, .138, .262], np.float32)
    t = (bajo * (1 - a) + alto * a) * (.72 + 1.15 * np.clip(l, 0, .9)); n = t * (.16 + .84 * np.clip(s, 0, 1.9) ** (1.35 if z <= 8 else 1.9))
    k = 2. ** (z - 8); hal = .62 * G(L, 3.2 * k) + .55 * G(L, 9 * k) + .35 * G(L, 24 * k); n = n + (d * .9 + .05) * np.clip(s, .2, 1.8) * hal[..., None] * np.array([1.35, .92, .50], np.float32) * 1.1
    m = np.array([.008, .013, .040], np.float32) * (.6 + .5 * s) + hal[..., None] * np.array([.10, .07, .035], np.float32); n = n * (1 - mar) + m * mar
    dd = d * (np.clip(s, 0, 1.7) * .92 + .06) * np.array([1.04, 1.02, .98], np.float32); dd = np.clip(dd, 0, 1) ** .86 * 1.08
    return (np.clip(n, 0, 1) ** .5 * 255).astype(np.uint8), np.clip(dd * 255, 0, 255).astype(np.uint8)
def _los(a): return a, geo.loseta(*a)
def base():
    from multiprocessing import get_context
    x0, y0, x1, y1 = R8; l = geo.losetas(8, *R8)
    with get_context("fork").Pool(4) as p:
        for k, _ in enumerate(p.imap_unordered(geo_los, l, 4)):
            if k % 60 == 0: print(k, len(l), flush=True)
def geo_los(a): cv2.setNumThreads(1); geo.loseta(*a); return 1
LAGO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "trazos.json")))["lago"]
def cocibolca(c, z, x0, y0):
    """el lago de Nicaragua sale verdoso en la foto: se pinta de azul por su orilla real (OpenStreetMap), con las islas intactas"""
    N = 256 << z; m = np.zeros(c.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.c_[np.asarray(geo.mx([p[0] for p in r])) * N - x0, np.asarray(geo.my([p[1] for p in r])) * N - y0] * 16).astype(np.int32) for r in LAGO], 255, cv2.LINE_AA, 4)
    if not m.any(): return c
    a = G(m.astype(np.float32) / 255, .7 if z < 9 else .9)[..., None]; return np.dstack([c[..., :3] * (1 - a) + np.array([24, 72, 92], np.float32) * a, c[..., 3:] * (1 - a) + 128 * a]).astype(np.uint8)
def piramide():
    x0, y0, x1, y1 = R8; W, H = x1 - x0, y1 - y0; M = lambda n, c: np.lib.format.open_memmap(f"{D}/{n}_8.npy", "w+", np.uint8, (H, W, c)); N, Q = M("n", 4), M("d", 3)
    L = luces(bm(8, *R8)); P = 1536
    for v in range(0, H, P):
        a, b = max(0, v - 128), min(H, v + P + 128); c = np.zeros((b - a, W, 4), np.uint8); h = np.zeros((b - a, W), np.float32)
        for _, i, j in geo.losetas(8, x0, y0 + a, x1, y0 + b):
            cc, hh = geo.loseta(8, i, j); u, w = i * 512 - x0, j * 512 - y0 - a; w0, w1 = max(w, 0), min(w + 512, b - a); c[w0:w1, u:u + 512] = cc[w0 - w:w1 - w]; h[w0:w1, u:u + 512] = hh[w0 - w:w1 - w]
        c = cocibolca(c, 8, x0, y0 + a); n, d = noche(c, h, L[a:b], 8); e = min(H, v + P); N[v:e, :, :3] = n[v - a:e - a]; N[v:e, :, 3] = np.sqrt(L[v:e]) * 255; Q[v:e] = d[v - a:e - a]; print(v, flush=True)
    for z in range(7, 2, -1):
        for n in "nd":
            A = np.load(f"{D}/{n}_{z + 1}.npy", mmap_mode="r"); B = cv2.resize(np.asarray(A), (A.shape[1] // 2, A.shape[0] // 2), interpolation=cv2.INTER_AREA)
            if n == "n": l = (np.asarray(A[..., 3]).astype(np.float32) / 255) ** 2; l = l[:B.shape[0] * 2, :B.shape[1] * 2].reshape(B.shape[0], 2, B.shape[1], 2); B[..., 3] = np.sqrt(np.clip(.45 * l.max((1, 3)) + .60 * l.mean((1, 3)), 0, 1)) * 255   # al alejarse, los pueblos no se apagan
            np.save(f"{D}/{n}_{z}.npy", B)
def parche(k):
    z, *q = PARCHES[k]; x0, y0, x1, y1 = b = caja(*q, z, 128); c, h = geo._level(z, *b); h = cv2.resize(h.astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR); f = 1 << (z - 8); m = 4
    a = (x0 // f - m, y0 // f - m, -(-x1 // f) + m, -(-y1 // f) + m); l = luces(bm(8, *a)); L = cv2.resize(l, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)[y0 - a[1] * f:, x0 - a[0] * f:][:y1 - y0, :x1 - x0]; L = np.clip(L, 0, 1)
    if z >= 10:      # la trama de la ciudad sale de la textura de Sentinel-2
        g = c[..., :3].astype(np.float32).mean(2); t = np.sqrt(np.maximum(G(g * g, 1.2) - G(g, 1.2) ** 2, 0)); t = t / (G(t, 22) + 1.5); hp = (g - G(g, 5)) / (G(np.abs(g - G(g, 5)), 20) + 2); w = min(1, (z - 9) / 2); L = np.clip(L * (1 - w + w * np.clip(.05 + .42 * t ** 1.4 + .20 * hp, .05, 1.25)), 0, 1)
    if k == "rivera":      # junta entre dos hojas de Sentinel-2 
        g = c[..., :3].astype(np.float32).mean((1, 2)); r = int(np.argmax(np.abs(g[1:-1] - (g[:-2] + g[2:]) / 2))) + 1; q = np.linspace(0, 1, 31)[:, None, None]; c[r - 15:r + 16] = G(c[r - 40:r - 16].astype(np.float32).mean(0)[None], 3) * (1 - q) + G(c[r + 17:r + 40].astype(np.float32).mean(0)[None], 3) * q
    tierra = None
    if k in ("escondida", "panama", "belice", "sanpedro", "costarica", "guatemala", "ometepe"):      # el mar, liso: Sentinel-2 llega a saltos mar adentro
        N = 256 << z; t = np.zeros(c.shape[:2], np.uint8); P = geo.countries()
        for q in ("CHL", "PAN", "CRI", "GTM", "BLZ", "MEX", "HND", "SLV", "NIC"):
            for g in getattr(P[q][0], "geoms", [P[q][0]]):
                e = g.bounds
                if e[0] * N < x1 and e[2] * N > x0 and e[1] * N < y1 and e[3] * N > y0: cv2.fillPoly(t, [np.round((np.array(r.coords)[:, :2] * N - [x0, y0]) * 16).astype(np.int32) for r in (g.exterior, *g.interiors)], 255, cv2.LINE_AA, 4)
        a = G(t.astype(np.float32) / 255, 1.2)[..., None]; q = np.clip(G(t.astype(np.float32) / 255, 26) * 1.7, 0, 1)[..., None]; mar = np.array([9, 34, 55], np.float32) * (1 - q) + np.array([24, 72, 92], np.float32) * q; c = np.dstack([c[..., :3] * a + mar * (1 - a), c[..., 3:] * a + 128 * (1 - a)]).astype(np.uint8); h = h * a[..., 0]; L = L * (.25 + .75 * a[..., 0]); tierra = a[..., 0]
    if k == "ometepe": c = cocibolca(c, z, x0, y0)
    n, d = noche(c, h, L, z)
    if k != "escondida":      # tono de Blue Marble (el del mapa general, sin salto en el borde) sobre el detalle nítido de Sentinel-2
        B = np.load(f"{D}/d_8.npy", mmap_mode="r"); X, Y = x0 // f - R8[0], y0 // f - R8[1]; B = np.ascontiguousarray(B[Y - 2:Y + (y1 - y0) // f + 2, X - 2:X + (x1 - x0) // f + 2]).astype(np.float32); B = cv2.resize(B, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)[2 * f:2 * f + y1 - y0, 2 * f:2 * f + x1 - x0]
        o = d.astype(np.float32); u = np.clip(cocibolca(np.zeros_like(c), z, x0, y0)[..., 2].astype(np.float32) / 92, 0, 1); u = np.maximum(u, 1 - tierra) if tierra is not None else u; w = 1 - u[..., None] + 1e-3; S = 6 * f
        r = np.dstack([G(B[..., i] * w[..., 0], S) / (G(o[..., i] * w[..., 0], S) + .5) for i in range(3)]); d = np.clip(o * (np.clip(r, .35, 2.2) * (1 - u[..., None]) + u[..., None]), 0, 255).astype(np.uint8)
    np.save(f"{D}/p_{k}_n.npy", np.dstack([n, (np.sqrt(L) * 255).astype(np.uint8)])); np.save(f"{D}/p_{k}_d.npy", d); json.dump([z, *b], open(f"{D}/p_{k}.json", "w")); print(k, d.shape)
if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
