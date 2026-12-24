"""Datos reales: fondo marino y relieve GEBCO 2024 (15″, ~450 m), color Blue Marble NG (NASA GIBS) y costa de Natural Earth.
Todo en rejilla lon/lat. Se guarda en cache/."""
import os, json, math, urllib.request
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", AWS_NO_SIGN_REQUEST="YES", GDAL_HTTP_MULTIRANGE="YES", GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_TIMEOUT="60", GDAL_CACHEMAX="1024")
if os.path.exists("/root/.ccr/ca-bundle.crt"): os.environ.setdefault("CURL_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
import numpy as np, cv2
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); CACHE = os.path.join(RAIZ, "cache"); os.makedirs(CACHE, exist_ok=True)
GEBCO = "/vsicurl/https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/alexgleith/gebco-2024/GEBCO_2024.tif"
NG = "https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/BlueMarble_NextGeneration/default/500m/{z}/{y}/{x}.jpeg"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{}.geojson"

def baja(url, p):
    if os.path.exists(p): return open(p, "rb").read()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for i in range(6):
        try: b = urllib.request.urlopen(url, timeout=60).read(); break
        except Exception as e: err = e
    else: raise RuntimeError(f"no baja {url}: {err}")
    open(p + ".t", "wb").write(b); os.replace(p + ".t", p); return b

def alturas(lo0, la0, lo1, la1, W, H):
    """GEBCO remuestreado; lo1 puede pasar de 180"""
    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.enums import Resampling
    p = f"{CACHE}/h_{lo0}_{la0}_{lo1}_{la1}_{W}x{H}.npy"
    if os.path.exists(p): return np.load(p)
    def trozo(a, b, w):
        with rasterio.open(GEBCO) as d:
            filas = []; n = max(1, H // 1024)
            def f(i):
                with rasterio.open(GEBCO) as q:
                    y0, y1 = H * i // n, H * (i + 1) // n; s = lambda y: la1 - (la1 - la0) * y / H
                    return q.read(1, window=from_bounds(a, s(y1), b, s(y0), q.transform), out_shape=(y1 - y0, w), resampling=Resampling.average if (b - a) * 240 > w * 1.01 else Resampling.nearest)
            with ThreadPoolExecutor(6) as ex: filas = list(ex.map(f, range(n)))
            return np.vstack(filas)
    if lo0 >= 180: r = trozo(lo0 - 360, lo1 - 360, W)
    elif lo1 > 180: k = round(W * (180 - lo0) / (lo1 - lo0)); r = np.hstack([trozo(lo0, 180, k), trozo(-180, lo1 - 360, W - k)])
    else: r = trozo(lo0, lo1, W)
    np.save(p, r); return r

def color(lo0, la0, lo1, la1, W, H):
    p = f"{CACHE}/c_{lo0}_{la0}_{lo1}_{la1}_{W}x{H}.npy"
    if os.path.exists(p): return np.load(p)
    z = min(7, max(2, math.ceil(math.log2(.5625 * W / (lo1 - lo0)) - .1))); r = .5625 / 2 ** z; NX = math.ceil(360 / r / 512)
    X0, X1, Y0, Y1 = (lo0 + 180) / r, (lo1 + 180) / r, (90 - la1) / r, (90 - la0) / r; x0, y0, x1, y1 = (math.floor(X0 / 512), math.floor(Y0 / 512), math.ceil(X1 / 512), math.ceil(Y1 / 512))
    ancho = round(360 / r); out = np.zeros(((y1 - y0) * 512, math.ceil(X1) - x0 * 512 + 2, 3), np.uint8)
    def one(a):
        i, j, off = a; b = baja(NG.format(z=z, x=i, y=j), f"{CACHE}/ng/{z}/{i}_{j}.jpg"); im = cv2.imdecode(np.frombuffer(b, np.uint8), 1)[..., ::-1]; u = i * 512 + off - x0 * 512; im = im[:, :min(512, ancho - i * 512)]
        u1 = min(u + im.shape[1], out.shape[1])
        if u1 > max(u, 0): out[(j - y0) * 512:(j - y0 + 1) * 512, max(u, 0):u1] = im[:, max(0, -u):u1 - u]
    ny = math.ceil(180 / r / 512); L = [(i, j, 0) for j in range(y0, min(y1, ny)) for i in range(x0, min(x1, NX))]
    if lo1 > 180: L += [(i, j, ancho) for j in range(y0, min(y1, ny)) for i in range(0, math.ceil((X1 - ancho) / 512))]
    with ThreadPoolExecutor(16) as ex: list(ex.map(one, L))
    m = np.array([[(X1 - X0) / W, 0, X0 - x0 * 512], [0, (Y1 - Y0) / H, Y0 - y0 * 512]], np.float32)
    k = (X1 - X0) / W; src = cv2.GaussianBlur(out, (0, 0), .45 * k) if k > 1.15 else out
    mx = np.broadcast_to(((np.arange(W) + .5) * (X1 - X0) / W + X0 - x0 * 512 - .5).astype(np.float32), (H, W)); my = np.broadcast_to(((np.arange(H) + .5) * (Y1 - Y0) / H + Y0 - y0 * 512 - .5).astype(np.float32)[:, None], (H, W))
    q = np.vstack([cv2.remap(src, mx[a:a + 4096].copy(), my[a:a + 4096].copy(), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for a in range(0, H, 4096)]) if W < 32000 else None
    np.save(p, q); return q

def mascara(nombre, lo0, la0, lo1, la1, W, H, solo=None):
    fs = json.loads(baja(NE.format(nombre), f"{CACHE}/ne/{nombre}"))["features"]; m = np.zeros((H, W), np.uint8)
    for f in fs:
        g = f["geometry"]
        for P in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            a = np.array(P[0])[:, :2]
            for off in ((0, 360) if lo1 > 180 else (0,)):
                if a[:, 0].max() + off < lo0 or a[:, 0].min() + off > lo1 or a[:, 1].max() < la0 or a[:, 1].min() > la1: continue
                t = np.zeros_like(m) if len(P) > 1 else m
                R = [np.round(np.c_[(np.array(r)[:, 0] + off - lo0) / (lo1 - lo0) * W, (la1 - np.array(r)[:, 1]) / (la1 - la0) * H] * 16).astype(np.int32) for r in P]
                cv2.fillPoly(t, R, 255, cv2.LINE_8, 4)
                if len(P) > 1: m |= t
    return m
