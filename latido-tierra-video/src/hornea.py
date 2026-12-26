"""cache/ → base.npy (color natural con relieve, alfa = tierra; 16384×8192), brillo.npy (46 semanas × 2048 × 4096, fotosíntesis real) y datos/pulso.json"""
import os, re, json, sys, numpy as np, cv2, requests
from concurrent.futures import ThreadPoolExecutor as T
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); C = R + "/cache"
def base():
    out = np.lib.format.open_memmap(C + "/base.npy", "w+", np.uint8, (8192, 16384, 4))
    def f(a):
        j, i = a; c = cv2.imread(f"{C}/foto_{j}_{i}.jpeg")[..., ::-1].astype(np.float32); h = cv2.imread(f"{C}/relieve_{j}_{i}.jpeg", 0).astype(np.float32); t = cv2.imread(f"{C}/costa_{j}_{i}.png", -1)[..., 3].astype(np.float32) / 255
        # solo el detalle fino: la luz grande la pone el sol del motor (relieve3d.npy)
        tt = np.where((t > .5) & (h > 100), h, 146.); d = tt - 146; G = lambda q, s: cv2.GaussianBlur(q, (0, 0), s, borderType=cv2.BORDER_REFLECT)
        s = np.clip(1 + (.40 * d + .55 * G(d, 1.6) + .35 * G(d, 4.5)) / 62, .45, 1.55); l = c.mean(2); s *= np.clip(1 + .5 * (l - G(l, 3)) / (l + 24), .7, 1.4)
        c = c * (s * t + 1 - t)[..., None]; out[j * 2048:(j + 1) * 2048, i * 2048:(i + 1) * 2048] = np.dstack([np.clip(c, 0, 255), t * 255]).astype(np.uint8)
    with T(4) as p: list(p.map(f, [(j, i) for j in range(4) for i in range(8)]))
def brillo():
    x = requests.get("https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_Gross_Primary_Productivity.xml", timeout=30).text; L = {}
    for m in re.finditer(r'<ColorMapEntry rgb="(\d+),(\d+),(\d+)"([^>]*)', x):
        v = re.search(r'value="[\[\(]([-\d.]+)(?:,([-\d.]+))?', m[4])
        if v and 'transparent="true"' not in m[4]: a = float(v[1]); L[int(m[1]) << 16 | int(m[2]) << 8 | int(m[3])] = (a + float(v[2] or a)) / 2 if float(v[2] or a) < 1 else a
    ks = np.array(sorted(L)); vs = np.array([L[k] for k in ks], np.float32)
    def f(k):
        a = np.hstack([cv2.imread(f"{C}/gpp_{k:02d}_{i}.png", -1) for i in (0, 1)]).astype(np.int32); c = a[..., 2] << 16 | a[..., 1] << 8 | a[..., 0]; i = np.searchsorted(ks, c).clip(0, len(ks) - 1)
        return np.where((ks[i] == c) & (a[..., 3] > 0), vs[i], 0).astype(np.float32) * (8 / 5 if k == 45 else 1)      # el último compuesto del año solo suma 5 días
    with T(4) as p: G = np.stack(list(p.map(f, range(46))))
    w = np.cos(np.radians(90 - (np.arange(2048) + .5) * 180 / 2048)).astype(np.float32)[None, :, None]; s = (G * w).sum(2); q = lambda a: np.convolve(np.r_[a[-2:], a, a[:2]], [.1, .2, .4, .2, .1], "valid"); n, z = q(s[:, :1024].sum(1)), q(s[:, 1024:].sum(1)); t = n + z
    json.dump(dict(total=[round(float(v / t.max()), 4) for v in t], norte=[round(float(v / t.max()), 4) for v in n], sur=[round(float(v / t.max()), 4) for v in z]), open(R + "/datos/pulso.json", "w")); print("julio/enero", round(float(t.max() / t[:4].mean()), 2))
    out = np.lib.format.open_memmap(C + "/brillo.npy", "w+", np.uint8, G.shape)
    def g(k): a = sum(c * cv2.medianBlur(G[(k + o) % 46], 3) for o, c in ((-2, .1), (-1, .22), (0, .36), (1, .22), (2, .1))); out[k] = np.clip(255 * np.sqrt(a / .12), 0, 255).astype(np.uint8)      # menos nubes y grano
    with T(4) as p: list(p.map(g, range(46)))
if __name__ == "__main__": [dict(base=base, brillo=brillo)[k]() for k in sys.argv[1:] or ("base", "brillo")]
