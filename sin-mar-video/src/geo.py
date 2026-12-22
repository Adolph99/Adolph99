"""Datos reales: Blue Marble (NASA GIBS), Sentinel-2 (ESA WorldCover), relieve (Terrain Tiles de AWS) y fronteras (Natural Earth)."""
import os, io, json, math, hashlib, threading
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR"); os.environ.setdefault("GDAL_HTTP_TIMEOUT", "30"); os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "3")
if os.path.exists("/root/.ccr/ca-bundle.crt"): os.environ.setdefault("CURL_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
import numpy as np, cv2, urllib.request, urllib.error
CACHE = os.environ.get("CACHE", os.path.join(os.path.dirname(__file__), "..", "cache")); os.makedirs(CACHE, exist_ok=True)
GIBS = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg"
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
    H, W = y1 - y0, x1 - x0; out = np.zeros((H, W, 3), np.uint8) if kind == "bm" else np.zeros((H, W), np.float32); n = 1 << z
    def one(a):
        tx, ty = a
        if not 0 <= ty < n: return
        X = tx % n; b = get((GIBS if kind == "bm" else TERR).format(z=z, x=X, y=ty), f"{CACHE}/{kind}/{z}/{X}_{ty}")
        if not b: return
        im = cv2.imdecode(np.frombuffer(b, np.uint8), 1)
        if kind == "bm": im = im[..., ::-1]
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
        if os.path.exists(p): r = np.load(p)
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
    with ThreadPoolExecutor(12) as ex: list(ex.map(one, [(i, j) for j in range(B0, B1) for i in range(L0, L1)]))
    lon, _ = inv((np.arange(x0, x1) + .5) / N, .5); _, lat = inv(0, (np.arange(y0, y1) + .5) / N)
    mapx = np.broadcast_to(((lon - L0) * n - .5).astype(np.float32), (y1 - y0, x1 - x0)); mapy = np.broadcast_to(((B1 - lat) * n - .5).astype(np.float32)[:, None], mapx.shape)
    r = cv2.remap(big.astype(np.float32), mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return r, (r[..., :3].min(2) > 1).astype(np.float32)

def exag(wm):
    """exageración vertical según el ancho del encuadre (en unidades mercator)"""
    km = wm * 40075; return 2.1 * (max(km, 20) / 60) ** .70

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

def level(z, x0, y0, x1, y1):
    """textura RGBA (color + sombreado) y alturas a media resolución del nivel z"""
    key = hashlib.md5(f"v{8 if z > 8 else 7} {z} {x0} {y0} {x1} {y1}".encode()).hexdigest()[:16]; p = f"{CACHE}/lev/{key}.npz"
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
        r, ok = s2(z, x0, y0, x1, y1); ok = cv2.GaussianBlur(cv2.erode(ok, np.ones((5, 5))), (0, 0), 2.5); g, n = r[..., 1], r[..., 3]; ndwi = (g - n) / (g + n + 1); dark = np.clip((1900 - r[..., :3].max(2)) / 700, 0, 1) * np.clip((1300 - n) / 500, 0, 1); wat = np.clip((ndwi - .02) / .12, 0, 1) * ok * dark
        v = np.clip(r[..., :3] / 10000, 0, 1); v = 255 * np.clip(v * 2.9, 0, 1.6) ** .78; v = 255 * (1 - np.exp(-v / 255 * 1.25)) / (1 - math.exp(-1.25))
        m = (ok > .9) & (wat < .1) & (blue < .1)
        if m.sum() > 2000:     # iguala el color al de Blue Marble (solo la media y el contraste de la zona)
            ma, mb = v[m].mean(0), f[m].mean(0); sa, sb = v[m].std(0).mean(), f[m].std(0).mean(); g_ = np.clip((mb * 1.08 + 6) / ma, .55, 1.6); v = (v - ma) * np.clip(.65 + .35 * sb / sa, .8, 1.25) * g_ + ma * (.25 + .75 * g_)
        sb_ = cv2.GaussianBlur(np.maximum(blue, (h <= 0) * 1.), (0, 0), 3); deep = grade_sea(cv2.GaussianBlur(bm, (0, 0), 6), np.ones((H, W), np.float32)); lake = np.array([13, 44, 62], np.float32) + .35 * v
        lowland = np.clip(1 - h / 30, 0, 1); wc = deep * lowland[..., None] + lake * (1 - lowland[..., None]); land = np.clip(v, 0, 255); inn = land * (1 - .85 * wat[..., None]) + wc * .85 * wat[..., None]
        out = grade_sea(cv2.GaussianBlur(bm, (0, 0), 1.5), np.maximum(sb_, (1 - ok) * (h <= 2))); col = inn * ok[..., None] + out * (1 - ok[..., None]); sea = np.maximum(wat, (1 - ok) * sb_)
    sh = 1 + (sh - 1) * (1 - np.clip(sea, 0, 1)); c = np.dstack([np.clip(col, 0, 255), np.clip(sh * 128, 0, 255)]).astype(np.uint8)
    hh = cv2.resize(cv2.GaussianBlur(np.maximum(h, 0) * (1 - (sea > .5) * (h < 30)), (0, 0), 1.6), (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float16)
    os.makedirs(f"{CACHE}/lev", exist_ok=True); np.savez(p[:-4] + f".{os.getpid()}.npz", c=c, h=hh); os.replace(p[:-4] + f".{os.getpid()}.npz", p); return c, hh

# ---------- vectores ----------
SINMAR = "AFG AND ARM AUT AZE BLR BTN BOL BWA BFA BDI CAF TCD CZE SWZ ETH HUN KAZ KGZ LAO LSO LIE LUX MWI MLI MDA MNG NPL NER MKD PRY RWA SMR SRB SVK SDS CHE TJK TKM UGA UZB VAT ZMB ZWE".split()
def ne(name):
    return json.loads(get(NE.format(name), f"{CACHE}/ne/{name}"))["features"]
def countries():
    """{código: shapely en mercator (x, y norte = 0)} a escala 1:10M y versión simplificada"""
    import shapely, pickle; p = f"{CACHE}/ne/paises.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    from shapely.geometry import shape; out = {}
    for f in ne("ne_10m_admin_0_countries_esp"):
        g = shape(f["geometry"]); g = shapely.transform(g, lambda a: np.c_[mx(a[:, 0]), my(np.clip(a[:, 1], -84, 84))]); g = shapely.make_valid(g)
        parts = [q for q in getattr(g, "geoms", [g]) if q.geom_type in ("Polygon", "MultiPolygon")]; g = shapely.union_all(parts); c = f["properties"]["ADM0_A3"]; out[c] = g if c not in out else out[c].union(g)
    codes = list(out); simp = shapely.coverage_simplify([out[c] for c in codes], 1.6e-4); r = {c: (out[c], s if not s.is_empty else out[c]) for c, s in zip(codes, simp)}
    pickle.dump(r, open(p, "wb")); return r
