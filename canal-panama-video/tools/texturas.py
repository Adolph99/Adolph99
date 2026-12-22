# Convierte las fotos Sentinel-2 y el relieve (.npy de sat.py y ele.py) en las texturas de public/tex: color + (normal, máscara de agua) + altura.
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
D, OUT, BM = sys.argv[1], sys.argv[2], sys.argv[3]
Image.MAX_IMAGE_PIXELS = None
rs = lambda a, w, h: np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), Image.BICUBIC))
ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def limpia(m, n):
    l, c = nd.label(m); s = np.bincount(l.ravel()); return (s >= n)[l] & m
def normal(e, km, kx, ky):  # e en m, km por píxel
    gx = np.gradient(e, axis=1) / (km[0] * 1000); gy = np.gradient(e, axis=0) / (km[1] * 1000); return np.clip(0.5 + kx * gx * 0.5, 0, 1), np.clip(0.5 + ky * gy * 0.5, 0, 1)
def guarda(n, c, q=90): Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{n}', quality=q)
def patch(n, w, s, e, no, exag, minw, eg):
    a = np.load(f'{D}/{n}.npy').astype(np.float32); _, H, W = a.shape
    lon = np.linspace(eg[0], eg[2], 1); ev = np.load(f'{D}/{eg[4]}.npy')
    eh, ew = ev.shape; x0, x1 = (w - eg[0]) / (eg[2] - eg[0]) * ew, (e - eg[0]) / (eg[2] - eg[0]) * ew; y0, y1 = (eg[3] - no) / (eg[3] - eg[1]) * eh, (eg[3] - s) / (eg[3] - eg[1]) * eh
    el = nd.map_coordinates(ev, np.meshgrid(np.linspace(y0, y1, H) - .5, np.linspace(x0, x1, W) - .5, indexing='ij'), order=1, mode='nearest')
    hay = a.sum(0) > 0; r, g, b, nir = a
    ndwi = (g - nir) / (g + nir + 1)
    ag = (ndwi > 0.02) & (nir < 1500) & (el < 140); ag = limpia(nd.binary_opening(ag, iterations=1), minw) | ~hay
    ag = ~limpia(~ag, minw)
    mar = ag & (el < 8) & (nd.binary_dilation(limpia(ag & (~hay | (el <= 1)), minw * 20), iterations=3))
    c = np.stack([(r - 170) / 1750, (g - 300) / 1480, (b - 270) / 1330], -1).clip(0, 1) ** 0.72
    lum = c.mean(-1)
    # nubes residuales en la sierra → color de alrededor
    nube = ss(lum, 0.42, 0.58) * ss(el, 60, 200) * (~ag); bajo = np.stack([nd.uniform_filter(np.minimum(c[..., i], 0.42), 61) for i in range(3)], -1); c = c * (1 - nube[..., None]) + bajo * nube[..., None]
    l = c.mean(-1, keepdims=True); c = l + (c - l) * 1.18; c = c * np.array([1.0, 0.97, 0.80]); 
    d = nd.distance_transform_edt(ag) * (e - w) / W * 111
    prof = np.array([0.0035, 0.036, 0.135]); som = np.array([0.035, 0.24, 0.32]); lago = np.array([0.018, 0.115, 0.165])
    k = ss(d, 0, 9)[..., None]; oc = som * (1 - k) + prof * k; la = lago * np.ones_like(c)
    real = np.stack([nd.gaussian_filter(c[..., i] * hay, 6) for i in range(3)], -1); ml = nd.gaussian_filter(mar.astype(np.float32), 3)[..., None]
    turb = ss(real[..., 1] - real[..., 2] * 0.9, 0.05, 0.2)[..., None] * hay[..., None]
    w_ = oc * ml + la * (1 - ml); w_ = w_ * (1 - turb * 0.55) + real * 0.62 * turb * 0.55
    m = nd.gaussian_filter(ag.astype(np.float32), 0.7)[..., None]
    out = c * 0.92 * (1 - m) + np.sqrt(w_) * 0.9 * m
    nm = 2 if W > 2100 else 1; km = ((e - w) / W * 111.0 * np.cos(np.radians((s + no) / 2)), (no - s) / H * 111.0)
    nx, ny = normal(nd.gaussian_filter(np.maximum(el, 0), 1.2), km, exag, exag)
    wx = m[..., 0]; prf = nd.gaussian_filter(k[..., 0] * ml[..., 0], 4 if W > 2100 else 2); nx = nx * (1 - wx) + prf * wx;  # sobre el agua, el rojo guarda la profundidad
    ny = ny * (1 - wx) + .5 * wx
    guarda(f'{n}.jpg', out, 91); guarda(f'{n}_n.webp', np.stack([nx, ny, m[..., 0]], -1)[::nm, ::nm], 92)
    hh = rs(np.maximum(el * (1 - m[..., 0]) + (26.0 * m[..., 0] * (1 - ml[..., 0])), 0), W // 8, H // 8).clip(0); np.save(f'{D}/{n}_h.npy', hh); mx = float(hh.max())
    hq = (hh / 4000 * 65535).astype(np.uint16); Image.fromarray(np.stack([hq >> 8, hq & 255, hq * 0], -1).astype(np.uint8)).save(f'{OUT}/{n}_h.png'); print(n, W, H, 'max', mx, 'agua', ag.mean())
    Image.fromarray((out.clip(0, 1) * 255).astype(np.uint8)).resize((1000, 1000 * H // W), Image.LANCZOS).save(f'{D}/{n}_r.jpg')
SOLO = sys.argv[4].split(',') if len(sys.argv) > 4 else ['canal', 'gatun', 'miraflores', 'centro', 'mundo']
_p = patch
def patch(n, *a): n in SOLO and _p(n, *a)
patch('miraflores', -79.65, 8.93, -79.55, 9.04, 1.0, 150, (-80.2, 8.8, -79.4, 9.5, 'canal_e'))
patch('canal', -80.2, 8.8, -79.4, 9.5, 1.6, 500, (-80.2, 8.8, -79.4, 9.5, 'canal_e'))
patch('gatun', -79.96, 9.235, -79.88, 9.305, 1.0, 150, (-80.2, 8.8, -79.4, 9.5, 'canal_e'))
patch('centro', -84, 6, -76, 11, 3.0, 300, (-84, 6, -76, 11, 'centro_e'))
if 'mundo' not in SOLO: sys.exit()
# mundo: tierra de la Blue Marble (NASA) + océano pintado con la batimetría
bm = np.asarray(Image.open(BM).convert('RGB')).astype(np.float32) / 255; e = np.load(f'{D}/mundo_e.npy'); H, W = e.shape
hs = (lambda gx, gy: np.clip(1 + (gx * -0.8 + gy * -0.6) / 900, 0.72, 1.28))(np.gradient(nd.gaussian_filter(e, 1), axis=1), np.gradient(nd.gaussian_filter(e, 1), axis=0))
ag = limpia((e < 0) & (bm[..., 2] > bm[..., 0] * 1.15), 12); m = nd.gaussian_filter(ag.astype(np.float32), 0.6)[..., None]
k = ss(-e, 0, 250)[..., None]; k2 = ss(-e, 200, 5200)[..., None]
oc = (np.array([0.10, 0.40, 0.50]) * (1 - k) + np.array([0.055, 0.215, 0.40]) * k) * (1 - k2) + np.array([0.022, 0.095, 0.235]) * k2
land = bm ** 0.88; l = land.mean(-1, keepdims=True); land = (l + (land - l) * 1.12)
guarda('mundo.jpg', land * (1 - m) + oc * hs[..., None] * m, 92)
nx, ny = normal(nd.gaussian_filter(np.maximum(e, 0), 0.8), (9.8, 9.8), 14, 14); guarda('mundo_n.webp', np.stack([nx, ny, m[..., 0]], -1), 90)
