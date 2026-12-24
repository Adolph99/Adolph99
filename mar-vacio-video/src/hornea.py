"""Texturas del planeta seco: (color + luz) y altura. hornea.py [zona …]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import *
from multiprocessing import get_context
# zona: lon0, lat0, lon1, lat1, ancho, alto
ZONAS = dict(mundo=(-180, -90, 180, 90, 16384, 8192), mancha=(-12, 42, 16, 62, 4480, 4800), bering=(174, 55, 212, 74, 3800, 4560), malvinas=(-76, -61, -50, -41, 4160, 4800), gib=(-13, 29, 3, 43, 3840, 3360), fosa=(134, 4, 151, 20, 4080, 3840))
PROF = np.array([-10800, -8000, -6000, -4800, -3800, -2600, -1200, -300, -120, -30, 0], np.float32)
LECHO = np.array([[80, 67, 61], [82, 67, 59], [88, 71, 60], [100, 84, 71], [117, 102, 86], [130, 115, 97], [122, 105, 84], [128, 110, 84], [137, 119, 90], [142, 126, 96], [146, 131, 101]], np.float32)

def franja(a):
    z, y0, y1 = a; lo0, la0, lo1, la1, W, H = ZONAS[z]; h = np.load(f"{CACHE}/h_{lo0}_{la0}_{lo1}_{la1}_{W}x{H}.npy", mmap_mode="r"); c = np.load(f"{CACHE}/c_{lo0}_{la0}_{lo1}_{la1}_{W}x{H}.npy", mmap_mode="r"); M = np.load(f"{CACHE}/m_{z}.npy", mmap_mode="r")
    m = 130; a0, b0 = max(0, y0 - m), min(H, y1 + m); wrap = z == "mundo"; pad = lambda q: np.concatenate([q[:, -m:], q, q[:, :m]], 1) if wrap else np.asarray(q)
    h = pad(h[a0:b0]).astype(np.float32); f = pad(c[a0:b0]).astype(np.float32); T, LG = (pad(M[k, a0:b0]) > 127 for k in (0, 1))
    lat = la1 - (np.arange(a0, b0) + .5) * (la1 - la0) / H; py = 111195 * (la1 - la0) / H; px = (111195 * (lo1 - lo0) / W * np.cos(np.radians(np.clip(lat, -86, 86)))).astype(np.float32)[:, None]; rx = float(py / px.mean())
    G = lambda q, r: cv2.GaussianBlur(q, (0, 0), min(r * rx, 60), sigmaY=r)
    tierra = cv2.erode(T.astype(np.uint8), np.ones((5, 5))) > 0; lago = LG
    lon = lo0 + (np.arange(h.shape[1]) + .5 - (m if wrap else 0)) * (lo1 - lo0) / W; lago = lago | ((h < -28) & (lon > 46) & (lon < 55.2) & (lat[:, None] > 36) & (lat[:, None] < 47.6))      # el Caspio no está unido al océano: no se vacía
    h = np.where(tierra & ~lago & (h < 1), 1, h); h = np.where(lago & (h < 2), 2, h)          # pólderes y depresiones siguen siendo tierra
    hs = G(h, .8); mar = np.clip(-hs / 2 + .5, 0, 1); E = 1.75 * (max(py, 300) / 300) ** .60
    def luz(q, e):
        gx, gy = cv2.Sobel(q, cv2.CV_32F, 1, 0, scale=1 / 8) * e / px, cv2.Sobel(q, cv2.CV_32F, 0, 1, scale=1 / 8) * e / py; n = np.sqrt(gx * gx + gy * gy + 1); s = 0
        for az, al, w in ((-45, 40, .62), (0, 45, .20), (-90, 45, .18)): u, v = math.radians(az), math.radians(al); lx, ly, lz = math.sin(u) * math.cos(v), -math.cos(u) * math.cos(v), math.sin(v); s = s + w * np.clip((-gx * lx - gy * ly + lz) / n / lz, 0, 1.9)
        return s
    def oclu(q, e):
        t = np.zeros_like(q); r = np.zeros_like(q)
        for s, w in ((1.5, .20), (4, .26), (11, .30), (30, .34)): u = (G(q, s) - q) / (s * py) * e; t += w * np.clip(u, 0, 1.2); r += w * np.clip(-u, 0, .6)
        return np.exp(-2.6 * t) * (1 + .38 * r)
    H1 = np.maximum(h, 0); st = .74 * luz(H1, E) + .26 * luz(G(H1, 5), E * 1.7); st = np.clip((.16 + .84 * st) * oclu(H1, E * 1.5), .08, 1.85)
    # el lecho: mismo sol, algo más marcado en lo llano para que se lean dorsales y cañones
    g_ = lambda q: -(np.abs(q) + 600 * (1 - np.exp(-np.abs(q) / 200))); hc = np.where(hs < 0, g_(np.minimum(hs, 0)), hs); hr = np.where(h < 0, g_(np.minimum(h, 0)), h)   # ×4 de pendiente en aguas someras
    e2 = E * (1.25 if py > 1500 else .62 if z == "fosa" else 1.5); sm = .55 * luz(hc, e2) + .45 * luz(G(hr, 5), e2 * 1.5); sm = np.clip((.12 + .88 * sm) * oclu(hc, e2 * 1.3), .10, 1.85)
    # color de tierra: Blue Marble con contraste local; lo que allí sale como agua y no lo es se rellena con lo de al lado
    ag = np.clip((34 - np.abs(f - np.array([2, 5, 20], np.float32)).sum(2)) / 12, 0, 1); ag = cv2.dilate(ag, np.ones((3, 3))); k = (1 - ag) * (1 - mar) + 1e-4
    q = f * k[..., None]; n1, n2 = G(q, 3) / G(k, 3)[..., None], G(q, 24) / G(k, 24)[..., None]; w = np.clip(G(k, 3) * 6, 0, 1)[..., None]; rel = n1 * w + n2 * (1 - w); f = f * (1 - ag[..., None]) + rel * ag[..., None]
    l = f @ np.array([.3, .55, .15], np.float32); d = .60 * (l - G(l, 14)) + .55 * (l - G(l, 1.6)); hielo = np.clip((l - 185) / 40, 0, 1) * np.clip(1 - (f[..., 0] - f[..., 2] - 14) / 20, 0, 1); arena = np.clip((l - 105) / 45, 0, 1) * (1 - hielo)
    f = f * (1 + np.clip(d * (1 + .35 * arena) / (l + 26), -.5, .6) * (1 - .6 * hielo))[..., None]; f = 255 * np.clip(f / 255, 0, 1.2) ** (.86 + .22 * arena)[..., None]; f = f * (1 - .16 * hielo[..., None])
    al = G(lago.astype(np.float32), .7)[..., None]; f = f * (1 - al) + np.array([15, 47, 67], np.float32) * al; st = st * (1 - al[..., 0]) + al[..., 0]
    # color del lecho: arena de plataforma, talud, lodos claros de la dorsal y arcilla oscura del fondo; la pendiente deja ver roca
    L = np.dstack([np.interp(hs, PROF, LECHO[:, i]) for i in range(3)]).astype(np.float32); gx, gy = cv2.Sobel(hs, cv2.CV_32F, 1, 0, scale=1 / 8) / px, cv2.Sobel(hs, cv2.CV_32F, 0, 1, scale=1 / 8) / py; pen = np.clip(np.hypot(gx, gy) * E * .55, 0, 1)[..., None]; L = L * (1 - .45 * pen) + np.array([70, 62, 56], np.float32) * .45 * pen
    r = np.clip((hs - G(h, 14)) / (abs(E) * 22 + 60), -1, 1)[..., None]; L = L * (1 + .16 * r)
    a_ = mar[..., None]; C = f * (1 - a_) + L * a_; S = st * (1 - mar) + sm * mar; o = np.dstack([C, 128 * S]); s = slice(m, -m) if wrap else slice(None)
    return y0, np.clip(o, 0, 255).astype(np.uint8)[y0 - a0:y1 - a0, s], (np.where(np.abs(h) < 40, hs, h)).astype(np.float32)[y0 - a0:y1 - a0, s]

def prepara(z):
    b = ZONAS[z]; alturas(*b); color(*b); p = f"{CACHE}/m_{z}.npy"
    if not os.path.exists(p): np.save(p, np.stack([mascara("ne_10m_land", *b), mascara("ne_10m_lakes", *b)]))
def lista(z): return all(os.path.exists(f"{CACHE}/{z}_{k}.npy") for k in "ch")
if __name__ == "__main__":
    zs = [z for z in (sys.argv[1:] or ZONAS)]
    with get_context("fork").Pool(4) as ex:
        ex.map(prepara, zs, chunksize=1)
        for z in zs:
            W, H = ZONAS[z][4:]; C, A = np.lib.format.open_memmap(f"{CACHE}/{z}_c.npy.t", "w+", np.uint8, (H, W, 4)), np.lib.format.open_memmap(f"{CACHE}/{z}_h.npy.t", "w+", np.float16, (H, W))
            for y, c, h in ex.imap_unordered(franja, [(z, y, min(y + 512, H)) for y in range(0, H, 512)]): C[y:y + len(c)] = c; A[y:y + len(h)] = h
            del C, A; [os.replace(f"{CACHE}/{z}_{k}.npy.t", f"{CACHE}/{z}_{k}.npy") for k in "ch"]; print(z, "lista", flush=True)
