"""Datos reales: Blue Marble (NASA GIBS), Sentinel-2 (ESA WorldCover), relieve (Terrain Tiles de AWS) y fronteras (Natural Earth)."""
import os, io, json, math, hashlib, threading
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR"); os.environ.setdefault("GDAL_HTTP_TIMEOUT", "30"); os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "3")
if os.path.exists("/root/.ccr/ca-bundle.crt"): os.environ.setdefault("CURL_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
import numpy as np, cv2, urllib.request, urllib.error
CACHE = os.environ.get("CACHE", os.path.join(os.path.dirname(__file__), "..", "cache")); os.makedirs(CACHE, exist_ok=True)
GIBS = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg"
NG = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg"
MODIS = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_TrueColor/default/2026-09-05/GoogleMapsCompatible_Level9/{z}/{y}/{x}.jpg"      # el Aral de hoy: Blue Marble es de 2004 y aún tiene agua que ya no existe
TERR = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
S2 = "/vsicurl/https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{b}/ESA_WorldCover_10m_2021_v200_{t}_S2RGBNIR.tif"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{}.geojson"

def mx(lon): return (np.asarray(lon, float) + 180) / 360
def my(lat): return .5 - np.log(np.tan(np.pi / 4 + np.radians(np.asarray(lat, float)) / 2)) / (2 * np.pi)   # 0 = norte
def inv(x, y): return x * 360 - 180, np.degrees(2 * np.arctan(np.exp((.5 - y) * 2 * np.pi)) - np.pi / 2)

def get(url, path):
    if os.path.exists(path): return open(path, "rb").read() or None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(5):
        try: b = urllib.request.urlopen(url, timeout=30).read(); break
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): b = b""; break
        except Exception: pass
    else: raise RuntimeError("no baja " + url)
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}"; open(tmp, "wb").write(b); os.replace(tmp, path); return b or None

def mosaic(kind, z, x0, y0, x1, y1):
    """recorte [x0,x1)×[y0,y1) en píxeles globales del nivel z (256·2^z de lado)"""
    H, W = y1 - y0, x1 - x0; out = np.zeros((H, W, 3), np.uint8) if kind in ("bm", "ng", "mo") else np.zeros((H, W), np.float32); n = 1 << z
    def one(a):
        tx, ty = a
        if not 0 <= ty < n: return
        X = tx % n; b = get({"bm": GIBS, "ng": NG, "mo": MODIS, "te": TERR}[kind].format(z=z, x=X, y=ty), f"{CACHE}/{kind}/{z}/{X}_{ty}")
        if not b: return
        im = cv2.imdecode(np.frombuffer(b, np.uint8), 1)
        if kind in ("bm", "ng", "mo"): im = im[..., ::-1]
        else: f = im.astype(np.float32); im = f[..., 2] * 256 + f[..., 1] + f[..., 0] / 256 - 32768
        a0, b0 = tx * 256 - x0, ty * 256 - y0; u0, v0, u1, v1 = max(a0, 0), max(b0, 0), min(a0 + 256, W), min(b0 + 256, H); out[v0:v1, u0:u1] = im[v0 - b0:v1 - b0, u0 - a0:u1 - a0]
    with ThreadPoolExecutor(24) as ex: list(ex.map(one, [(i, j) for j in range(y0 // 256, (y1 - 1) // 256 + 1) for i in range(x0 // 256, (x1 - 1) // 256 + 1)]))
    return out

def s2(z, x0, y0, x1, y1):
    """Sentinel-2 sin nubes remuestreado a la rejilla mercator; devuelve RGBN en reflectancia y validez"""
    import rasterio
    N = 256 << z; lo0, la1 = inv(x0 / N, y0 / N); lo1, la0 = inv(x1 / N, y1 / N); q = 360 / N; f = min(16, max(1, 2 ** int(math.log2(q / (1 / 12000)) + .35))); n = 12000 // f
    L0, B0, L1, B1 = math.floor(lo0), math.floor(la0), math.floor(lo1) + 1, math.floor(la1) + 1
    big = np.zeros(((B1 - B0) * n, (L1 - L0) * n, 4), np.uint16)
    def one(a):
        lo, la = a; b = f"{'N' if la >= 0 else 'S'}{abs(la):02d}"; t = f"{b}{'E' if lo >= 0 else 'W'}{abs(lo):03d}"; p = f"{CACHE}/s2/{t}_{n}.npy"
        if os.path.exists(p): r = np.load(p, mmap_mode='r')
        else:
            os.makedirs(os.path.dirname(p), exist_ok=True); r = np.zeros((0,), np.uint16)
            for i in range(4):
                try:
                    with rasterio.open(S2.format(b=b, t=t)) as d: r = d.read(out_shape=(4, n, n)).transpose(1, 2, 0)
                    break
                except rasterio.errors.RasterioIOError as e:
                    if "404" in str(e) or "not recognized" in str(e) or "does not exist" in str(e): break
            np.save(p + f".{os.getpid()}.npy", r); os.replace(p + f".{os.getpid()}.npy", p)
        if r.size: big[(B1 - 1 - la) * n:(B1 - la) * n, (lo - L0) * n:(lo - L0 + 1) * n] = r
    with ThreadPoolExecutor(12 if n < 3000 else 1) as ex: list(ex.map(one, [(i, j) for j in range(B0, B1) for i in range(L0, L1)]))
    lon, _ = inv((np.arange(x0, x1) + .5) / N, .5); _, lat = inv(0, (np.arange(y0, y1) + .5) / N)
    mapx = np.broadcast_to(((lon - L0) * n - .5).astype(np.float32), (y1 - y0, x1 - x0)); mapy = np.broadcast_to(((B1 - lat) * n - .5).astype(np.float32)[:, None], mapx.shape)
    u0, v0 = max(0, int(mapx.min()) - 2), max(0, int(mapy.min()) - 2); big = big[v0:int(mapy.max()) + 4, u0:int(mapx.max()) + 4].astype(np.float32); mapx, mapy = mapx - np.float32(u0), mapy - np.float32(v0)      # solo el trozo que se ve: el resto llenaría la memoria
    r = cv2.remap(big, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return r, (r[..., :3].min(2) > 1).astype(np.float32)

def exag(wm):
    """exageración vertical según el ancho del encuadre (en unidades mercator)"""
    km = wm * 40075; return .95 * (max(km, 20) / 60) ** .70

def shade(h, z, lat, wm):
    px = 40075016 * math.cos(math.radians(lat)) / (256 << z); hh = np.maximum(h, 0) * exag(wm) * .62
    hh = cv2.GaussianBlur(hh, (0, 0), .7); gx = cv2.Sobel(hh, cv2.CV_32F, 1, 0, scale=1 / 8) / px; gy = cv2.Sobel(hh, cv2.CV_32F, 0, 1, scale=1 / 8) / px
    l = np.array([-.62, -.62, .72]); l /= np.linalg.norm(l); n = np.sqrt(gx * gx + gy * gy + 1); d = (-gx * l[0] - gy * l[1] + l[2]) / n
    s = np.clip(d, 0, 1.4) / l[2]; ao = 0
    for r in (4, 14, 40): ao = ao + np.clip((cv2.GaussianBlur(hh, (0, 0), r) - hh) / (px * r * 2.2), -.35, 1) / 3
    return np.clip((.30 + .70 * s) * (1 - .55 * ao), .12, 1.7)

def grade_sea(rgb, sea):
    """baja la saturación del azul de Blue Marble sin perder el relieve submarino"""
    f = rgb.astype(np.float32); l = f @ np.array([.25, .45, .30], np.float32); t = np.clip(l / 90, 0, 1.3)[..., None]
    c = np.array([5, 17, 32], np.float32) * (1 - t) + np.array([26, 78, 104], np.float32) * t; return f * (1 - sea[..., None]) + c * sea[..., None]

def lagos(z, x0, y0, x1, y1, c, h):
    """Blue Marble deja los lagos casi negros: se tiñen de azul solo donde hay lago y la imagen es oscura"""
    import shapely; from shapely.geometry import shape; global _LAG
    if _LAG is None: _LAG = [shapely.transform(shape(f["geometry"]), lambda a: np.c_[mx(a[:, 0]), my(np.clip(a[:, 1], -84, 84))]) for f in ne("ne_10m_lakes")]
    N = 256 << z; m = np.zeros(c.shape[:2], np.uint8); b = shapely.box(x0 / N, y0 / N, x1 / N, y1 / N)
    for g in _LAG:
        if g.intersects(b):
            for q in getattr(g, "geoms", [g]): cv2.fillPoly(m, [np.round((np.array(r.coords)[:, :2] * N - [x0, y0]) * 16).astype(np.int32) for r in (q.exterior, *q.interiors)], 255, cv2.LINE_AA, 4)
    if not m.any(): return c, h
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)).astype(np.float32) / 255; f = c.astype(np.float32); l = cv2.GaussianBlur(f[..., :3] @ np.array([.3, .55, .15], np.float32), (0, 0), .8); a = np.clip(m * (52 - l) / 22, 0, 1)[..., None]
    return np.concatenate([f[..., :3] * (1 - a) + np.array([15, 50, 74], np.float32) * a, f[..., 3:] * (1 - a) + 128 * a], 2).astype(np.uint8), h
_LAG = None
PROF = np.array([-9000, -6200, -4600, -3200, -1800, -700, -160, -30, 0], np.float32); MAR = np.array([[2, 7, 16], [4, 14, 28], [6, 22, 40], [8, 30, 51], [11, 39, 62], [16, 50, 74], [22, 61, 84], [28, 71, 92], [32, 77, 97]], np.float32)
def _bloque(z, k, x0, y0, x1, y1):
    """un trozo de textura calculado a k veces más detalle y reducido: sombreado fino, color real y fondo marino"""
    zs = z + int(math.log2(k)); m = 96; X0, Y0, X1, Y1 = x0 * k - m, y0 * k - m, x1 * k + m, y1 * k + m; N = 256 << zs
    f = mosaic("ng", zs, X0, Y0, X1, Y1).astype(np.float32); h = mosaic("te", zs, X0, Y0, X1, Y1); G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r)
    lo0, la0 = inv((np.arange(X0, X1) + .5) / N, .5)[0], inv(0, (np.arange(Y0, Y1) + .5) / N)[1]; ar_ = np.clip(np.minimum(lo0 - 57.7, 61.9 - lo0) / .6, 0, 1)[None] * np.clip(np.minimum(la0 - 43.35, 46.75 - la0) / .45, 0, 1)[:, None]
    if ar_.max() > 0:
        q = mosaic("mo", zs, X0, Y0, X1, Y1).astype(np.float32); ag = G(((q[..., 0] < 60) & (q[..., 2] > q[..., 0] + 14)).astype(np.float32), .7)[..., None]; q = np.clip(q - np.array([9, 10, 17], np.float32), 0, 225); q = q * (1 - ag) + np.array([20, 84, 104], np.float32) * ag; f = (f * (1 - ar_[..., None]) + q * ar_[..., None]).astype(np.float32)
    mar = G(cv2.dilate(np.clip((30 - np.abs(f - np.array([2, 5, 20], np.float32)).sum(2)) / 12, 0, 1), np.ones((3, 3))), .6)
    la_ = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(Y0, Y1) + .5) / N))))[:, None]; mar = np.maximum(mar, G(((la_ > 62) & (h < -12) & (f.max(2) - f.min(2) < 60) & (cv2.erode((f.min(2) > 150).astype(np.uint8), np.ones((41, 41))) == 0)).astype(np.float32), .8))
    lom = ((np.arange(X0, X1) + .5) / N * 360 - 180)[None]; osc = ((lom > 5) & (lom < 16.5) & (la_ > -31) & (la_ < -2)) | ((lom > 32) & (lom < 62) & (la_ > 10) & (la_ < 31)) | ((lom > 92) & (lom < 126) & (la_ > -12) & (la_ < 27)) | ((lom > 22) & (lom < 42.5) & (la_ > 38) & (la_ < 47.6))     # aguas oscuras de golfos y estrechos: la máscara de mar profundo de la NASA viene a bloques
    if osc.any(): mar = np.maximum(mar, G((np.clip((62 - G(f, 1.2).max(2)) / 26, 0, 1) * (h < 1) * osc).astype(np.float32), .8))
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(Y0, Y1) + .5) / N))))[:, None]; px = (40075016 / N * np.cos(np.radians(np.clip(lat, -82, 82)))).astype(np.float32); E = 1.75 * (40075016 / N / 300) ** .60
    def luz(a, e):
        gx, gy = cv2.Sobel(a, cv2.CV_32F, 1, 0, scale=e / 8) / px, cv2.Sobel(a, cv2.CV_32F, 0, 1, scale=e / 8) / px; n = np.sqrt(gx * gx + gy * gy + 1); s = 0
        for az, al, w in ((-45, 40, .62), (0, 45, .20), (-90, 45, .18)): a_, b_ = math.radians(az), math.radians(al); lx, ly, lz = math.sin(a_) * math.cos(b_), -math.cos(a_) * math.cos(b_), math.sin(b_); s = s + w * np.clip((-gx * lx - gy * ly + lz) / n / lz, 0, 1.9)
        return s
    polo = G(((np.abs(la_) > 60) & (f.min(2) > 190) & (h < 1200)).astype(np.float32), 9) * (1 - mar); H = np.maximum(np.maximum(h, 0), 1200 * polo); st = .74 * luz(H, E) + .26 * luz(G(H, 5), E * 1.7); st = np.clip(.16 + .84 * st, .10, 1.75); sm = np.clip(.30 + .70 * luz(G(np.minimum(h, 0), 1.1), E * 1.5), .45, 1.5)
    def oclusion(a, e):
        """luz ambiente: lo hundido respecto a su entorno (de 1 a 32 px) recibe menos cielo; las crestas, un poco más"""
        t = np.zeros_like(a); r = np.zeros_like(a)
        for q, w in ((1.5, .20), (4, .26), (11, .30), (30, .34)): u = (G(a, q) - a) / (q * px) * e; t += w * np.clip(u, 0, 1.2); r += w * np.clip(-u, 0, .6)
        return np.exp(-2.6 * t) * (1 + .38 * r)
    st = np.clip(st * oclusion(H, E * 1.5), .08, 1.85); sm = np.clip(sm * oclusion(np.minimum(h, 0), E * 1.1), .40, 1.6)
    l = f @ np.array([.3, .55, .15], np.float32); d = .60 * (l - G(l, 14)) + .55 * (l - G(l, 1.6)); hielo = np.clip((l - 185) / 40, 0, 1) * np.clip(1 - (f[..., 0] - f[..., 2] - 14) / 20, 0, 1); arena = np.clip((l - 105) / 45, 0, 1) * (1 - hielo); f = f * (1 + np.clip(d * (1 + .35 * arena) / (l + 26), -.5, .6) * (1 - .6 * hielo))[..., None]; f = 255 * np.clip(f / 255, 0, 1.2) ** (.86 + .22 * arena)[..., None]; f = f * (1 - .16 * hielo[..., None])
    lo_ = ((np.arange(X0, X1) + .5) / N * 360 - 180)[None]; cas = (lo_ > 46.2) & (lo_ < 55.2) & (la_ > 36.2) & (la_ < 47.6) & (h < 5)     # el fondo del Caspio viene a cuadros: se usa un perfil suave de norte a sur
    if cas.any(): h = np.where(cas, np.interp(la_ + .25 * np.sin(lo_ * 1.7), [36.4, 37.5, 41, 42.5, 43.6, 44.8, 46, 47.2], [-300, -800, -650, -720, -420, -60, -18, -6]).astype(np.float32), h); sm = np.where(cas, 1., sm).astype(np.float32)
    for a0, a1, b0, b1 in ((47.2, 60.5, 22.3, 30.8), (4., 16.5, -31., -2.)):     # el fondo del golfo Pérsico, el de Omán y el de la costa de Angola y Namibia también vienen a cuadros
        gol = (lo_ > a0) & (lo_ < a1) & (la_ > b0) & (la_ < b1)
        if gol.any():
            ag_ = (h < 0).astype(np.float32); r_ = max(1.5, 34 * 2. ** (zs - 8)); hs = np.where(ag_ > 0, G(np.minimum(h, 0) * ag_, r_) / np.maximum(G(ag_, r_), .02), h); w_ = np.clip((hs + 1300) / 900, 0, 1) * np.clip(np.minimum(np.minimum(lo_ - a0, a1 - lo_), np.minimum(la_ - b0, b1 - la_)) / .8, 0, 1) * ag_; h = (h * (1 - w_) + hs * w_).astype(np.float32); sm = (sm * (1 - w_) + w_).astype(np.float32)
    c = np.dstack([np.interp(np.minimum(h, 0), PROF, MAR[:, i]) for i in range(3)]).astype(np.float32); lago = (h > 60) & (lat > -58); c[lago] = (15, 47, 67); a = mar[..., None]; o = np.dstack([f * (1 - a) + c * a, 128 * (st * (1 - mar) + sm * mar), H * (1 - ((mar > .5) & (h < 60)))]).astype(np.float32)[m:-m, m:-m]
    return cv2.resize(o, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA) if k > 1 else o
def loseta(z, i, j):
    """loseta de 512 px del nivel z, guardada en cache/fino: (color + sombreado, altura)"""
    n = (256 << z) // 512; i %= n; p = f"{CACHE}/fino9/{z}_{i}_{j}.npz"
    if os.path.exists(p): d = np.load(p); return d["c"], d["h"]
    o = _bloque(z, 1 << min(2, 8 - z), i * 512, j * 512, i * 512 + 512, j * 512 + 512); c, h = np.clip(o[..., :4], 0, 255).astype(np.uint8), o[..., 4].astype(np.float16)
    os.makedirs(f"{CACHE}/fino9", exist_ok=True); q = p[:-4] + f".{os.getpid()}.npz"; np.savez(q, c=c, h=h); os.replace(q, p); return c, h
def losetas(z, x0, y0, x1, y1): return [(z, i, j) for j in range(y0 // 512, (y1 - 1) // 512 + 1) for i in range(x0 // 512, (x1 - 1) // 512 + 1)]
def _fino(z, x0, y0, x1, y1):
    W, H = x1 - x0, y1 - y0; c, h = np.zeros((H, W, 4), np.uint8), np.zeros((H, W), np.float32)
    for _, i, j in losetas(z, x0, y0, x1, y1):
        a, b = loseta(z, i, j); u, v = i * 512 - x0, j * 512 - y0; u0, v0, u1, v1 = max(u, 0), max(v, 0), min(u + 512, W), min(v + 512, H); c[v0:v1, u0:u1] = a[v0 - v:v1 - v, u0 - u:u1 - u]; h[v0:v1, u0:u1] = b[v0 - v:v1 - v, u0 - u:u1 - u]
    return c, cv2.resize(cv2.GaussianBlur(h, (0, 0), 1.), (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float16)
def level(z, x0, y0, x1, y1):
    if z <= 8: return _fino(z, x0, y0, x1, y1)
    return _level(z, x0, y0, x1, y1)
def mar_abierto(z, x0, y0, x1, y1):
    """1 en el mar y 0 en tierra, con la costa vectorial de OpenStreetMap"""
    import shapely; N = 256 << z; m = np.full((y1 - y0, x1 - x0), 255, np.uint8); c = shapely.box(x0 / N, y0 / N, x1 / N, y1 / N)
    for g in _paises():
        if g.intersects(c):
            for q in getattr(g, "geoms", [g]):
                if q.intersects(c): cv2.fillPoly(m, [np.round((np.array(r.coords)[:, :2] * N - [x0, y0]) * 16).astype(np.int32) for r in (q.exterior, *q.interiors)], 0, cv2.LINE_AA, 4)
    for lo, la, r in ((103.7015, 1.1256, 330), (103.7143, 1.1165, 380), (103.7180, 1.1055, 260), (103.7408, 1.1603, 260)):     # islotes del canal Phillips que no están en la costa vectorial
        x, y = float(mx(lo)) * N - x0, float(my(la)) * N - y0
        if z > 11 and 0 < x < x1 - x0 and 0 < y < y1 - y0: cv2.circle(m, (int(x), int(y)), int(r * N / 40075016), 0, -1, cv2.LINE_AA)
    if z > 8 and c.contains(shapely.Point(float(mx(50.1725)), float(my(27.9931)))):      # Farsi no está en la costa vectorial
        import capas; cv2.fillPoly(m, [np.round((np.array(capas.farsi().exterior.coords)[:, :2] * N - [x0, y0]) * 16).astype(np.int32)], 0, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255
def _paises(u=[]):
    if not u: u += [g[0] for g in countries().values()]
    return u
# ---------- color de cerca igual en todos los recortes ----------
# cada recorte de satélite igualaba su color con la media de lo que abarca: al cambiar de recorte, saltaba el tono. Ahora el ajuste depende del lugar.
SITIOS = ((59.606, 36.297, .35), (51.395, 35.700, .35), (50.996, 34.885, .35), (51.72, 33.71, .35), (-77.009, 38.890, .35), (56.35, 26.45, .9), (50.2, 28.0, 1.4))
def _tono_s2(r): v = 255 * np.clip(np.clip(r[..., :3] / 10000, 0, 1) * 2.9, 0, 1.6) ** .78; return 255 * (1 - np.exp(-v / 255 * 1.25)) / (1 - math.exp(-1.25))
def _ajustes(u=[]):
    """por sitio: pendiente y término de cada canal (color = a·satélite + c)"""
    p = f"{CACHE}/ajustes1.npy"
    if not u and os.path.exists(p): u.append(np.load(p))
    if not u:
        R = []
        for lo, la, d in SITIOS:
            z = 10 if d < .5 else 9; N = 256 << z; b = [int(float(mx(lo - d)) * N), int(float(my(la + d)) * N), int(float(mx(lo + d)) * N), int(float(my(la - d)) * N)]; r, ok = s2(z, *b); k = 1 << (z - 8); f = cv2.resize(mosaic("bm", 8, b[0] // k, b[1] // k, -(-b[2] // k), -(-b[3] // k)), (b[2] - b[0], b[3] - b[1]), interpolation=cv2.INTER_CUBIC).astype(np.float32); v = _tono_s2(r); g, n = r[..., 1], r[..., 3]; m = (ok > .9) & ((g - n) / (g + n + 1) < 0) & (f[..., 2] < 1.25 * f[..., 0] + 6)
            ma, mb = v[m].mean(0), f[m].mean(0); q = np.clip((mb * 1.08 + 6) / ma, .55, 1.6); a = np.clip(.65 + .35 * f[m].std(0).mean() / v[m].std(0).mean(), .8, 1.25) * q; R.append(np.r_[a, ma * (.25 + .75 * q) - ma * a])
        np.save(p, np.array(R)); u.append(np.array(R))
    return u[0]
def _muestras(z, x0, y0, x1, y1, c, n=150):
    """parejas satélite-color en ventanitas repartidas por el recorte"""
    N = 256 << z; q = 360 / N; f = min(16, max(1, 2 ** int(math.log2(q / (1 / 12000)) + .35))); n_ = 12000 // f; g = np.random.default_rng(5); A, B = [], []
    for _ in range(n * 3):
        if len(A) >= n: break
        x, y = int(g.integers(0, x1 - x0 - 48)), int(g.integers(0, y1 - y0 - 48)); o = c[y:y + 48, x:x + 48].astype(np.float32); lon = inv((np.arange(x, x + 48) + x0 + .5) / N, .5)[0]; lat = inv(0, (np.arange(y, y + 48) + y0 + .5) / N)[1]; L, M = math.floor(lon[0]), math.floor(lat[-1])
        if L != math.floor(lon[-1]) or M != math.floor(lat[0]): continue
        p = f"{CACHE}/s2/{'N' if M >= 0 else 'S'}{abs(M):02d}{'E' if L >= 0 else 'W'}{abs(L):03d}_{n_}.npy"
        if not os.path.exists(p): continue
        t = np.load(p, mmap_mode="r")
        if not t.size: continue
        X, Y = (lon - L) * n_ - .5, (M + 1 - lat) * n_ - .5; a0, b0 = max(0, int(X[0]) - 2), max(0, int(Y[0]) - 2); w = np.array(t[b0:int(Y[-1]) + 4, a0:int(X[-1]) + 4]).astype(np.float32); r = cv2.remap(w, np.broadcast_to((X - a0).astype(np.float32), (48, 48)), np.broadcast_to((Y - b0).astype(np.float32)[:, None], (48, 48)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = (r[..., :3].min(2) > 1) & ((r[..., 1] - r[..., 3]) / (r[..., 1] + r[..., 3] + 1) < -.03) & (o[..., 2] < o[..., 0] * 1.05) & (o[..., :3].max(2) < 250) & (o[..., :3].min(2) > 3)
        if k.sum() > 400: A.append(_tono_s2(r)[k][::7]); B.append(o[..., :3][k][::7])
    return (np.concatenate(A), np.concatenate(B)) if len(A) > 4 else (None, None)
_W = np.array([.3, .55, .15], np.float32)
def _iguala(z, x0, y0, x1, y1, c):
    A, B = _muestras(z, x0, y0, x1, y1, c)
    if A is None: return c
    LUT = (255 * (np.arange(256) / 255) ** (1 / 1.14)).astype(np.float32); u = LUT[B.astype(int)]; l = (u @ _W)[:, None]; u = l + (u - l) / 1.45; P = []
    for i in range(3):      # recta robusta: lo que hizo el recorte antiguo en cada canal
        a, b = np.polyfit(A[:, i], u[:, i], 1); e = np.abs(a * A[:, i] + b - u[:, i]); k = e < np.quantile(e, .8); a, b = np.polyfit(A[k, i], u[k, i], 1); P.append((a, b))
    P = np.array(P, np.float32); N = 256 << z; T = _ajustes(); H, W = c.shape[:2]; gx, gy = np.meshgrid((np.linspace(0, W, 33) + x0) / N, (np.linspace(0, H, 33) + y0) / N); w = np.stack([1 / (np.hypot(gx - float(mx(a)), gy - float(my(b))) + 2e-4) ** 3 for a, b, _ in SITIOS], -1); F = (w @ T / w.sum(-1, keepdims=True)).astype(np.float32); F[..., 3:] -= F[..., :3] / P[:, 0] * P[:, 1]; F[..., :3] /= P[:, 0]; out = c.copy()
    for y in range(0, H, 1024):      # por franjas, para no llenar la memoria
        s = c[y:y + 1024]; h = len(s); M = np.concatenate([cv2.remap(F[..., j:j + 3], np.ascontiguousarray(np.broadcast_to(np.linspace(0, 32, W, dtype=np.float32), (h, W))), np.ascontiguousarray(np.broadcast_to(((np.arange(y, y + h) / H) * 32).astype(np.float32)[:, None], (h, W))), cv2.INTER_LINEAR) for j in (0, 3)], -1)
        u = LUT[s[..., :3]]; l = (u @ _W)[..., None]; v = (l + (u - l) / 1.45) * M[..., :3] + M[..., 3:]; l = (v @ _W)[..., None]; v = 255 * np.clip((l + (v - l) * 1.45) / 255, 0, 1) ** 1.14; f = s[..., :3].astype(np.float32); t = np.clip((1.22 - (f[..., 2] + 2) / (f[..., 0] + 2)) / .14, 0, 1)[..., None]; out[y:y + h, :, :3] = np.clip(f * (1 - t) + v * t + .5, 0, 255).astype(np.uint8)
    return out
def _level(z, x0, y0, x1, y1):
    p = f"{CACHE}/lev/c1_{z}_{x0}_{y0}_{x1}_{y1}.npz"
    if os.path.exists(p): d = np.load(p); return d["c"], d["h"]
    W, H = x1 - x0, y1 - y0
    if W * H > 3.0e7 and z > 8:      # las piezas enormes, por trozos con margen: enteras no caben en la memoria
        nx, ny = math.ceil(W / 4600), math.ceil(H / 4600); X = [round(W * i / nx / 128) * 128 for i in range(nx)] + [W]; Y = [round(H * i / ny / 128) * 128 for i in range(ny)] + [H]; c = np.zeros((H, W, 4), np.uint8); h = np.zeros((H // 2, W // 2), np.float16); M = 192
        for ya, yb in zip(Y, Y[1:]):
            for xa, xb in zip(X, X[1:]):
                a, b, a1, b1 = max(0, xa - M), max(0, ya - M), min(W, xb + M), min(H, yb + M); B = (z, x0 + a, y0 + b, x0 + a1, y0 + b1); k, q = _level0(*B); k = _iguala(*B, k); c[ya:yb, xa:xb] = k[ya - b:yb - b, xa - a:xb - a]; h[ya // 2:yb // 2, xa // 2:xb // 2] = q[(ya - b) // 2:(yb - b) // 2, (xa - a) // 2:(xb - a) // 2]; f = f"{CACHE}/lev/" + hashlib.md5(f"v{23 if z > 11 else 22} {B[0]} {B[1]} {B[2]} {B[3]} {B[4]}".encode()).hexdigest()[:16] + ".npz"; os.path.exists(f) and os.remove(f); del k, q
    else: c, h = _level0(z, x0, y0, x1, y1); c = _iguala(z, x0, y0, x1, y1, c) if z > 8 else c
    q = p[:-4] + f".{os.getpid()}.npz"; np.savez(q, c=c, h=h); os.replace(q, p); return c, h
def _level0(z, x0, y0, x1, y1):
    """textura RGBA (color + sombreado) y alturas a media resolución del nivel z"""
    import costafina; key = hashlib.md5(f"v{(28 if costafina.toca(z, x0, y0, x1, y1) else 23 if z > 11 else 22) if z > 8 else 7} {z} {x0} {y0} {x1} {y1}".encode()).hexdigest()[:16]; p = f"{CACHE}/lev/{key}.npz"
    if os.path.exists(p): d = np.load(p); return d["c"], d["h"]
    N = 256 << z; W, H = x1 - x0, y1 - y0; hz = min(z, 13); k = 1 << (z - hz); wm = 1080 / N
    h = mosaic("te", hz, x0 // k, y0 // k, -(-x1 // k), -(-y1 // k))
    if k > 1: h = cv2.resize(h, (W, H), interpolation=cv2.INTER_CUBIC)
    lat = float(inv(0, (y0 + y1) / 2 / N)[1]); sh = shade(h, z, lat, wm); zb = min(z, 8); kb = 1 << (z - zb)
    bm = mosaic("bm", zb, x0 // kb, y0 // kb, -(-x1 // kb), -(-y1 // kb))
    if kb > 1: bm = cv2.resize(bm, (W, H), interpolation=cv2.INTER_CUBIC)
    f = bm.astype(np.float32); blue = np.clip((f[..., 2] - 1.25 * f[..., 0] - 6) / 14, 0, 1)
    if z <= 8: sea = blue; col = grade_sea(bm, sea)
    else:
        r, ok = s2(z, x0, y0, x1, y1)
        if costafina.toca(z, x0, y0, x1, y1) and ok.min() < .5:      # huecos sin dato junto a la orilla: se rellenan con lo de alrededor
            o_ = cv2.erode(ok, np.ones((5, 5))); q_ = np.clip(cv2.GaussianBlur(o_, (0, 0), 14), 1e-4, 1); f_ = cv2.GaussianBlur(r * o_[..., None], (0, 0), 14) / q_[..., None]; u_ = ((q_ > .03) & (mar_abierto(z, x0, y0, x1, y1) < .5)).astype(np.float32); r = np.where((o_ < .5)[..., None] & (u_ > 0)[..., None], f_, r); ok = np.maximum(ok, u_)
        ok = cv2.GaussianBlur(cv2.erode(ok, np.ones((5, 5))), (0, 0), 2.5); g, n = r[..., 1], r[..., 3]; ndwi = (g - n) / (g + n + 1); dark = np.clip((1900 - r[..., :3].max(2)) / 700, 0, 1) * np.clip((1300 - n) / 500, 0, 1); wat = np.clip((ndwi - .02) / .12, 0, 1) * ok * dark
        v = np.clip(r[..., :3] / 10000, 0, 1); v = 255 * np.clip(v * 2.9, 0, 1.6) ** .78; v = 255 * (1 - np.exp(-v / 255 * 1.25)) / (1 - math.exp(-1.25))
        m = (ok > .9) & (wat < .1) & (blue < .1)
        if m.sum() > 2000:     # iguala el color al de Blue Marble (solo la media y el contraste de la zona)
            ma, mb = v[m].mean(0), f[m].mean(0); sa, sb = v[m].std(0).mean(), f[m].std(0).mean(); g_ = np.clip((mb * 1.08 + 6) / ma, .55, 1.6); v = (v - ma) * np.clip(.65 + .35 * sb / sa, .8, 1.25) * g_ + ma * (.25 + .75 * g_)
        sb_ = cv2.GaussianBlur(np.maximum(blue, (h <= 0) * 1.), (0, 0), 3); deep = grade_sea(cv2.GaussianBlur(bm, (0, 0), 6), np.ones((H, W), np.float32)); lake = np.array([13, 44, 62], np.float32) + .35 * v
        lowland = np.clip(1 - h / 30, 0, 1); wc = deep * lowland[..., None] + lake * (1 - lowland[..., None]); lu = v @ np.array([.3, .55, .15], np.float32); v = 255 * np.clip((lu[..., None] + (v - lu[..., None]) * 1.45) / 255, 0, 1) ** 1.14; land = np.clip(v, 0, 255); inn = land * (1 - .85 * wat[..., None]) + wc * .85 * wat[..., None]
        out = grade_sea(cv2.GaussianBlur(bm, (0, 0), 1.5), np.maximum(sb_, (1 - ok) * (h <= 2))); col = inn * ok[..., None] + out * (1 - ok[..., None]); sea = np.maximum(wat, (1 - ok) * sb_)
    if z > 8:      # mar abierto de cerca: un azul continuo, sin las juntas ni las manchas de costa de las imágenes
        q = 16; mini = cv2.resize(bm, (W // q, H // q), interpolation=cv2.INTER_AREA).astype(np.float32); M_ = mar_abierto(z, x0, y0, x1, y1); ag = cv2.erode(cv2.resize(M_, (W // q, H // q), interpolation=cv2.INTER_AREA), np.ones((3, 3))) > .9; sg = max(6, W / q / 9)
        num, den = cv2.GaussianBlur(mini * ag[..., None], (0, 0), sg), cv2.GaussianBlur(ag.astype(np.float32), (0, 0), sg)[..., None]; liso_ = cv2.resize(np.where(den > .004, num / np.maximum(den, .004), (14., 40., 72.)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); liso_ = grade_sea(cv2.GaussianBlur(liso_, (0, 0), 24), np.ones((H, W), np.float32))
        lejos = cv2.GaussianBlur(cv2.erode(M_, np.ones((3, 3))), (0, 0), 1.6); cer = np.exp(-cv2.distanceTransform((M_ > .5).astype(np.uint8), cv2.DIST_L2, 5) / 26)[..., None]; liso_ = liso_ + cer * np.array([3, 17, 15], np.float32); w_ = np.maximum(np.maximum(wat, (1 - ok) * sb_) * np.clip(1 - h / 12, 0, 1), lejos); col = col * (1 - w_[..., None]) + liso_ * w_[..., None]; sea = np.maximum(sea, w_)
    sh = 1 + (sh - 1) * (1 - np.clip(sea, 0, 1)); c = np.dstack([np.clip(col, 0, 255), np.clip(sh * 128, 0, 255)]).astype(np.uint8)
    hh = cv2.resize(cv2.GaussianBlur(np.maximum(h, 0) * (1 - (sea > .5) * (h < 30)), (0, 0), 1.6), (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float16)
    os.makedirs(f"{CACHE}/lev", exist_ok=True); np.savez(p[:-4] + f".{os.getpid()}.npz", c=c, h=hh); os.replace(p[:-4] + f".{os.getpid()}.npz", p); return c, hh

# ---------- vectores ----------
SINMAR = "AFG AND ARM AUT AZE BLR BTN BOL BWA BFA BDI CAF TCD CZE SWZ ETH HUN KAZ KGZ LAO LSO LIE LUX MWI MLI MDA MNG NPL NER MKD PRY RWA SMR SRB SVK SDS CHE TJK TKM UGA UZB VAT ZMB ZWE".split()
def ne(name):
    return json.loads(get(NE.format(name), f"{CACHE}/ne/{name}"))["features"]
OSM = "https://registry.npmjs.org/@geo-maps/countries-coastline-100m/-/countries-coastline-100m-0.6.0.tgz"
NIVELES = (0, 250, 1200, 3500)            # tolerancia en m de cada versión de las fronteras
OSM_AGUA = OSM.replace("coastline", "land")      # la misma fuente con el agua interior descontada
def nivel(ancho): return 0 if ancho < 3 else 1 if ancho < 20 else 2 if ancho < 70 else 3   # siempre < 1 px en pantalla
def _afina(p, tol):
    """Douglas-Peucker de cada anillo con OpenCV"""
    import shapely
    def an(c):
        a = np.asarray(c.coords)[:-1, :2]; o = a.mean(0); q = cv2.approxPolyDP(((a - o) * 1e6).astype(np.float32).reshape(-1, 1, 2), tol * 1e6, True)[:, 0]; return q / 1e6 + o if len(q) > 2 else None
    e = an(p.exterior); return None if e is None else shapely.Polygon(e, [h for h in map(an, p.interiors) if h is not None])
def niveles(g, lat, rellena=True):
    """versiones simplificadas de una geometría mercator; las que se rellenan se dejan válidas"""
    import shapely; P = np.array([q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon"]); r = []; k = 40075016 * max(.2, math.cos(math.radians(lat)))
    for m in NIVELES:
        b = shapely.bounds(P); big = np.hypot(b[:, 2] - b[:, 0], b[:, 3] - b[:, 1]) * k > max(300, 2.5 * m); q = P[big] if big.any() else P[[int(np.argmax(shapely.area(P)))]]
        if m: q = np.array([y for y in (_afina(x, m / k) for x in q) if y is not None])
        if not len(q): r.append(r[-1]); continue
        if rellena: q = np.array([x for y in shapely.make_valid(q) for x in getattr(y, "geoms", [y]) if x.geom_type in ("Polygon", "MultiPolygon")]); r.append(shapely.union_all(q))
        else: r.append(shapely.MultiPolygon([x for y in q for x in getattr(y, "geoms", [y]) if x.geom_type == "Polygon"]))
    return tuple(r)
RELLENOS = {*SINMAR, *"CHL ARG ZAF DEU NLD ITA IND IRN".split()}
def _pais(f):
    import shapely; from shapely.geometry import shape
    g = shapely.transform(shape(f["geometry"]), lambda a: np.c_[mx(a[:, 0]), my(np.clip(a[:, 1], -84, 84))]); c = f["properties"]["A3"]; c = {"SSD": "SDS", "XKX": "KOS"}.get(c, c); n = niveles(g, float(inv(0, (g.bounds[1] + g.bounds[3]) / 2)[1]), c in RELLENOS)
    caja = float(mx(44)), float(my(49)), float(mx(57)), float(my(35)); caspio = [shapely.make_valid(shapely.clip_by_rect(q, caja[0], caja[1], caja[2], caja[3])) for q in getattr(n[1], "geoms", [n[1]]) if shapely.box(*caja).intersects(shapely.box(*q.bounds))] if c in ("KAZ", "RUS", "AZE", "IRN", "TKM") else []
    return c, n, caspio
def countries(u=[]):
    """las fronteras de siempre, con la costa a 10 m donde la cámara se acerca mucho"""
    if not u: import costafina; u.append(costafina.afina(_countries0()))
    return u[0]
def _countries0():
    """{código: fronteras de OpenStreetMap (±100 m) en mercator, con x hacia el este e y hacia el sur, en cuatro niveles de detalle}"""
    import shapely, pickle, tarfile; p = f"{CACHE}/ne/osmc_paises.pkl"; j = f"{CACHE}/ne/osmc100.geojson"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    if not os.path.exists(j): b = get(OSM, f"{CACHE}/ne/osmc100.tgz"); open(j, "wb").write(tarfile.open(fileobj=io.BytesIO(b)).extractfile("package/map.geo.json").read())
    from multiprocessing import get_context
    with get_context("spawn").Pool(4) as ex: q = ex.map(_pais, sorted(json.load(open(j))["features"], key=lambda f: -len(str(f["geometry"]["coordinates"]))), chunksize=1)
    r = {c: n for c, n, _ in q}; cr = shapely.box(float(mx(32.3)), float(my(46.3)), float(mx(36.75)), float(my(44.2)))      # Crimea figura en los dos países: queda en Ucrania
    r["RUS"] = tuple(shapely.MultiPolygon([y for y in getattr(x, "geoms", [x]) if not cr.contains(shapely.box(*y.bounds))]) for x in r["RUS"]); u = shapely.union_all([x.buffer(4e-6) for *_, l in q for x in l]); h = [shapely.Polygon(i) for y in getattr(u, "geoms", [u]) if y.geom_type == "Polygon" for i in y.interiors]; r["_CAS"] = niveles(max(h, key=lambda y: y.area), 42)
    # Río de la Plata: la línea de costa de OSM lo cierra por fuera; se abre hasta donde es agua de verdad
    l = f"{CACHE}/ne/osm100.geojson"
    if not os.path.exists(l): b = get(OSM_AGUA, f"{CACHE}/ne/osm100.tgz"); open(l, "wb").write(tarfile.open(fileobj=io.BytesIO(b)).extractfile("package/map.geo.json").read())
    x = [float(v) for v in (mx(-58.75), my(-33.8), mx(-54.7), my(-36.6))]; tierra = []
    for f in json.load(open(l))["features"]:
        if f["properties"]["A3"] in ("ARG", "URY"):
            for q in f["geometry"]["coordinates"]: a = np.array(q[0]); a = np.c_[mx(a[:, 0]), my(a[:, 1])]; q = shapely.make_valid(shapely.clip_by_rect(shapely.Polygon(a), *x)); tierra += [q] if not q.is_empty else []
    k = 1.2e-5 * 2; agua = shapely.box(*x).difference(shapely.union_all(tierra)).buffer(-k).buffer(k); agua = max(getattr(agua, "geoms", [agua]), key=lambda y: y.area)
    for c in ("ARG", "URY"): r[c] = tuple(shapely.make_valid(q).difference(agua) for q in r[c])
    pickle.dump(r, open(p + str(os.getpid()), "wb")); os.replace(p + str(os.getpid()), p); return r
