"""Relieve y luces para iluminar de verdad → cache/relieve3d.npy (pendiente este, pendiente norte, altura, oclusión; 8192×4096) y cache/ciudades.npy
Alturas: Terrain Tiles (terrarium, zoom 5; AWS Open Data). Luces: VIIRS Black Marble 2016, NASA GIBS."""
import os, sys, numpy as np, cv2, requests
from concurrent.futures import ThreadPoolExecutor as T
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache"); D = C + "/dem"; os.makedirs(D, exist_ok=True); Z = 5; N = 1 << Z; S = requests.Session()
def baja(a):
    u, p, q = a
    if os.path.exists(p): return 0
    for _ in range(4):
        try:
            r = S.get(u, params=q, timeout=30)
            if r.ok and r.headers["content-type"].startswith("image"): open(p + ".t", "wb").write(r.content); os.replace(p + ".t", p); return 0
        except requests.RequestException: pass
    print("falla", u, flush=True); return 1
def datos():
    L = [(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png", f"{D}/{x}_{y}.png", None) for x in range(N) for y in range(N)]
    L += [("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi", f"{D}/luz_{j}_{i}.jpeg", dict(SERVICE="WMS", REQUEST="GetMap", VERSION="1.1.1", SRS="EPSG:4326", BBOX=f"{-180 + i * 90},{-j * 90},{-90 + i * 90},{90 - j * 90}", WIDTH=2048, HEIGHT=2048, FORMAT="image/jpeg", LAYERS="VIIRS_Black_Marble", TIME="2016-01-01")) for j in (0, 1) for i in range(4)]
    with T(32) as p: print("fallos:", sum(p.map(baja, L)), "de", len(L), flush=True)
def hornea():
    def f(x): return np.vstack([(lambda a: a[..., 2] * 256. + a[..., 1] + a[..., 0] / 256. - 32768)(cv2.imread(f"{D}/{x}_{y}.png").astype(np.float32)) for y in range(N)])
    with T(4) as p: M = np.hstack(list(p.map(f, range(N)))).astype(np.float32)
    W, H = 8192, 4096; la = np.radians(90 - (np.arange(H) + .5) * 180 / H); y = (1 - np.arcsinh(np.tan(np.clip(la, -1.4844, 1.4844))) / np.pi) / 2 * M.shape[0] - .5
    A = np.vstack([cv2.remap(M, np.tile(np.arange(W, dtype=np.float32), (512, 1)), np.tile(y[k:k + 512, None].astype(np.float32), (1, W)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in range(0, H, 512)])
    A = np.where(A < 0, A * .22, A)      # el fondo del mar, suave
    g = lambda q, s: cv2.GaussianBlur(q, (0, 0), s); dy = np.pi * 6371e3 / H; dx = (dy * np.maximum(np.cos(la), .08))[:, None].astype(np.float32); B = A + .6 * (A - g(A, 1.2))
    pe = (np.roll(B, -1, 1) - np.roll(B, 1, 1)) / (2 * dx); pn = (np.roll(B, 1, 0) - np.roll(B, -1, 0)) / (2 * dy); pe *= 14; pn *= 14
    q = lambda v: 127.5 + 127.5 * np.sign(v) * np.sqrt(np.clip(abs(v) / 2.5, 0, 1)); oc = np.clip(.5 + (.5 * (A - g(A, 5)) + .5 * (A - g(A, 16))) / 1500, 0, 1)
    np.save(C + "/relieve3d.npy", np.dstack([q(pe), q(pn), 255 * np.sqrt(np.clip(A, 0, 6500) / 6500), 255 * oc]).round().astype(np.uint8))
    l = np.vstack([np.hstack([cv2.imread(f"{D}/luz_{j}_{i}.jpeg").astype(np.float32) for i in range(4)]) for j in (0, 1)]); v = np.clip(l[..., 2] - .72 * l[..., 0] - 14, 0, None) / 150; np.save(C + "/ciudades.npy", (255 * np.sqrt(np.clip(v, 0, 1))).astype(np.uint8)); print("listo", float(pe.std()), float((v > .1).mean()))
if __name__ == "__main__": datos(); hornea()
