"""Descarga y encaja en rejilla lat/lon los datos reales: relieve GEBCO 2024 y satélite Blue Marble (NASA)."""
import os, sys, math, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR"); os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "6"); os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "1")
if os.path.exists("/root/.ccr/ca-bundle.crt"): os.environ.setdefault("CURL_CA_BUNDLE", "/root/.ccr/ca-bundle.crt")
import numpy as np, cv2, rasterio
from rasterio.windows import Window
AQUI = os.path.dirname(os.path.abspath(__file__)); CACHE = os.environ.get("CACHE", os.path.join(AQUI, "..", "cache")); os.makedirs(CACHE, exist_ok=True)
GEBCO = "/vsicurl/https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/alexgleith/gebco-2024/GEBCO_2024.tif"
BM = "https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/BlueMarble_NextGeneration/default/500m/{z}/{y}/{x}.jpeg"
# nombre: (lon0, lat0, lon1, lat1, ancho, alto); lon puede pasar de 180
ZONAS = {
    "mundo": (-180, -90, 180, 90, 16384, 8192),
    "bering": (158, 51, 212, 75, 6480, 5760),
    "europa": (-23, 43, 23, 63.5, 6900, 4920),
    "florida": (-93, 19, -71, 35, 5280, 3840),
}
def satelite(n):
    p = f"{CACHE}/{n}_sat.npy"
    if os.path.exists(p): return np.load(p, mmap_mode="r")
    lo0, la0, lo1, la1, W, H = ZONAS[n]; z = 5 if n == "mundo" else 7; r = .5625 / 2 ** z; NX = round(360 / r)
    x0, x1 = math.floor((lo0 + 180) / r / 512), math.ceil((lo1 + 180) / r / 512); y0, y1 = math.floor((90 - la1) / r / 512), math.ceil((90 - la0) / r / 512)
    big = np.zeros(((y1 - y0) * 512, (x1 - x0) * 512, 3), np.uint8); fallos = []
    def uno(a):
        x, y = a; X = x % (NX // 512)
        for i in range(6):
            try: b = urllib.request.urlopen(BM.format(z=z, y=y, x=X), timeout=30).read(); break
            except urllib.error.HTTPError as e:
                if e.code in (400, 404): fallos.append((x, y, e.code)); return
            except Exception: pass
        else: fallos.append((x, y, "red")); return
        im = cv2.imdecode(np.frombuffer(b, np.uint8), 1)[..., ::-1]; big[(y - y0) * 512:(y - y0) * 512 + im.shape[0], (x - x0) * 512:(x - x0) * 512 + im.shape[1]] = im
    with ThreadPoolExecutor(32) as ex: list(ex.map(uno, [(x, y) for y in range(y0, min(y1, round(180 / r / 512 + .499))) for x in range(x0, x1)]))
    print(n, "satélite", big.shape, "fallos:", fallos[:5], len(fallos), flush=True); assert not any(f[2] == "red" for f in fallos)
    c = big[round((90 - la1) / r) - y0 * 512:, round((lo0 + 180) / r) - x0 * 512:][:round((la1 - la0) / r), :round((lo1 - lo0) / r)]
    out = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA if c.shape[1] > W else cv2.INTER_CUBIC); np.save(p, out); return out
def relieve(n):
    p = f"{CACHE}/{n}_h.npy"
    if os.path.exists(p): return np.load(p, mmap_mode="r")
    lo0, la0, lo1, la1, W, H = ZONAS[n]; k = 2 if n == "mundo" else 1; q = 240 // k; loc = threading.local()
    w, h = round((lo1 - lo0) * q), round((la1 - la0) * q); big = np.zeros((h, w), np.int16); Y0 = round((90 - la1) * q); X0 = round((lo0 + 180) * q); N = 360 * q; B = 1024
    def uno(a):
        x, y = a
        if not hasattr(loc, "d"): loc.d = rasterio.open(GEBCO, **({"overview_level": 0} if k == 2 else {}))
        x2, y2 = min(x + B, w), min(y + B, h); X = (X0 + x) % N; m = min(x2 - x, N - X)
        for i in range(5):
            try:
                big[y:y2, x:x + m] = loc.d.read(1, window=Window(X, Y0 + y, m, y2 - y))
                if m < x2 - x: big[y:y2, x + m:x2] = loc.d.read(1, window=Window(0, Y0 + y, x2 - x - m, y2 - y))
                return
            except rasterio.errors.RasterioIOError: loc.d = rasterio.open(GEBCO, **({"overview_level": 0} if k == 2 else {}))
        raise RuntimeError("relieve")
    with ThreadPoolExecutor(24) as ex: list(ex.map(uno, [(x, y) for y in range(0, h, B) for x in range(0, w, B)]))
    out = cv2.resize(big.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA if w > W else cv2.INTER_CUBIC); np.save(p, out); print(n, "relieve", out.shape, out.min(), out.max(), flush=True); return out
if __name__ == "__main__":
    {"sat": satelite, "h": relieve}[sys.argv[2]](sys.argv[1])
