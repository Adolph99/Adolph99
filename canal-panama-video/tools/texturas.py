# Convierte las fotos Sentinel-2 y el relieve (.npy de sat.py y ele.py) en las texturas de public/tex: color + (normal, máscara de agua) + altura.
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
D, OUT, BM = sys.argv[1], sys.argv[2], sys.argv[3]
Image.MAX_IMAGE_PIXELS = None; BW, BH = Image.open(BM).size
rs = lambda a, w, h: np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), Image.BICUBIC))
ss = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
def limpia(m, n):
    l, c = nd.label(m); s = np.bincount(l.ravel()); return (s >= n)[l] & m
def normal(e, km, kx, ky):  # e en m, km por píxel
    gx = np.gradient(e, axis=1) / (km[0] * 1000); gy = np.gradient(e, axis=0) / (km[1] * 1000); return np.clip(0.5 + kx * gx * 0.5, 0, 1), np.clip(0.5 + ky * gy * 0.5, 0, 1)
def lf(a, w, s, k=8):  # media local (con pesos) barata: se calcula a 1/k
    h, W = a.shape; a, w = a[:h // k * k, :W // k * k], w[:h // k * k, :W // k * k]; f = lambda x: nd.gaussian_filter(x.reshape(h // k, k, W // k, k).mean((1, 3)), s / k)
    return rs(f(a * w) / (f(w) + 1e-3), W, h)
def compone(n, W, H):  # tomas nítidas de fecha única (sat2.py) sobre el mosaico anual: se quitan nubes y sombras y se igualan los tonos
    b0 = np.load(f'{D}/{n}.npy', mmap_mode='r'); b = np.stack([rs(np.asarray(q), W, H) for q in b0]); uno = np.ones((H, W), np.float32); bl = [lf(q, uno, 90) for q in b]
    out = np.zeros_like(b); queda = uno.copy(); L = b[:3].mean(0)
    for a in np.load(f'{D}/{n}_s.npy', mmap_mode='r'):
        a = np.asarray(a).astype(np.float32); v = nd.binary_erosion((a > 0).all(0), iterations=6, border_value=1); Ls = nd.uniform_filter(a[:3].mean(0), 3); ok = v & (Ls < 1800)
        if ok.sum() < 5000: continue
        tie = ok & (b[3] > 1500); g = np.median((Ls / (L + 1))[tie]) if tie.sum() > 5000 else 1; gn = np.median((a[3] / (b[3] + 1))[tie]) if tie.sum() > 5000 else 1; q = nd.uniform_filter(Ls, 5) / (g * nd.uniform_filter(L, 5) + 1); az = nd.uniform_filter(a[2], 5)
        nube = (q > 1.75) & (az > 900); som = (nd.uniform_filter(a[3], 7) < .60 * gn * nd.uniform_filter(b[3], 7)) & (b[3] > 1500); mal = limpia(nube | som, 60); mal = nd.binary_dilation(mal, iterations=14 if W < 3000 else 8) | ~v
        w = np.clip(nd.gaussian_filter((~nd.binary_dilation(mal, iterations=5)).astype(np.float32), 4) * 1.02, 0, 1) * (~mal); pw = np.where(mal, 0, uno); w = w * queda
        for i in range(4): out[i] += w * np.clip(a[i], 0, 9000) * np.clip(bl[i] / (lf(a[i], pw, 90) + 1), .3, 3)
        queda = queda - w; print('  toma', round(float(w.mean()), 3), flush=True)
    return out + queda * b
def guarda(n, c, q=90): Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{n}', quality=q)
def patch(n, w, s, e, no, exag, minw, eg):
    fino = os.path.exists(f'{D}/{n}_s.npy'); a = compone(n, *np.load(f'{D}/{n}_s.npy', mmap_mode='r').shape[:1:-1]) if fino else np.load(f'{D}/{n}.npy').astype(np.float32); _, H, W = a.shape; minw = int(minw * (W * H / np.prod(np.load(f'{D}/{n}.npy', mmap_mode='r').shape[1:]) if fino else 1) * (3 if n in ('gatun', 'miraflores') else 1))
    lon = np.linspace(eg[0], eg[2], 1); ev = np.load(f'{D}/{eg[4]}.npy')
    eh, ew = ev.shape; x0, x1 = (w - eg[0]) / (eg[2] - eg[0]) * ew, (e - eg[0]) / (eg[2] - eg[0]) * ew; y0, y1 = (eg[3] - no) / (eg[3] - eg[1]) * eh, (eg[3] - s) / (eg[3] - eg[1]) * eh
    el = nd.map_coordinates(ev, np.meshgrid(np.linspace(y0, y1, H) - .5, np.linspace(x0, x1, W) - .5, indexing='ij'), order=1, mode='nearest')
    hay = a.sum(0) > 0
    if n == 'region':  # las franjas entre pasadas del satélite se igualan con la Blue Marble
        B = np.asarray(Image.open(BM).convert('RGB').crop(tuple(int(round(v)) for v in ((w + 180) / 360 * BW, (90 - no) / 180 * BH, (e + 180) / 360 * BW, (90 - s) / 180 * BH))).resize((W, H), Image.BICUBIC)).astype(np.float32).mean(-1) ** 1.6; hv = (hay & (el > 0)).astype(np.float32); f = lf(B, hv, 26) / (lf(a[:3].mean(0), hv, 26) + 1); f = f / np.median(f[hv > 0]); a[:3] *= np.clip(f, .55, 1.6) ** .8
    r, g, b, nir = a
    ndwi = (g - nir) / (g + nir + 1)
    if fino: b0 = np.load(f'{D}/{n}.npy', mmap_mode='r'); g0, n0 = rs(np.asarray(b0[1]), W, H), rs(np.asarray(b0[3]), W, H); nw0 = (g0 - n0) / (g0 + n0 + 1); ndwi = np.where((nw0 > .02) & (n0 < 1300) & (nir < 1300) & (ndwi < .12), .12, ndwi)
    ag = (ndwi > 0.02) & (nir < 1500) & (el < 140); ag = limpia(nd.binary_opening(ag, iterations=1), minw // (3 if fino else 1)) | ~hay
    ag = ~limpia(~ag, minw)
    if fino:  # nubecillas y sombras sueltas sobre el lago: islotes sin vegetación → agua
        l, k = nd.label(~ag); t = np.bincount(l.ravel(), minlength=k + 1); vd = np.bincount(l.ravel(), ((nir - r) / (nir + r + 1)).ravel(), minlength=k + 1) / np.maximum(t, 1); som_ = np.bincount(l.ravel(), nir.ravel(), minlength=k + 1) / np.maximum(t, 1); quita = (t < 9000 * W / 1760) & ((vd < .42) | (som_ < 1300)); quita[0] = False; ag |= quita[l]
    mar = ag & (el < 8) & (nd.binary_dilation(limpia(ag & (~hay | (el <= 1)), minw * 20), iterations=3))
    c = np.stack([(r - 170) / 1750, (g - 300) / 1480, (b - 270) / 1330], -1).clip(0, 1) ** 0.72
    lum = c.mean(-1)
    # nubes residuales en la sierra → color de alrededor
    nube = (ss(lum, 0.34, 0.5) * (1 - ss((c.max(-1) - c.min(-1)) / (lum + .01), .16, .32)) if n == 'region' else ss(lum, 0.42, 0.58) * ss(el, 60, 200)) * (~ag); bajo = np.stack([nd.uniform_filter(np.minimum(c[..., i], 0.42), 61) for i in range(3)], -1); c = c * (1 - nube[..., None]) + bajo * nube[..., None]
    if fino:  # charcos de sombra y agua sucia → verde de alrededor
        su = (~ag).astype(np.float32); md = np.stack([lf(c[..., i], su, 24) for i in range(3)], -1); f = ss(lum / (md.mean(-1) + 1e-3), .38, .62)[..., None]; c = c * f + md * .72 * (1 - f); ref = np.median(lum[~ag]); q = c.mean(-1, keepdims=True); c = c * np.maximum(1, ref * .72 / (q + .01)) ** .75
    l = c.mean(-1, keepdims=True); c = l + (c - l) * 1.18; c = c * np.array([1.0, 0.97, 0.80]); 
    d = nd.distance_transform_edt(ag) * (e - w) / W * 111
    prof = np.array([0.0035, 0.036, 0.135]); som = np.array([0.018, 0.12, 0.21]); lago = np.array([0.018, 0.115, 0.165])
    k = ss(d, 0, 9)[..., None]; oc = som * (1 - k) + prof * k; la = lago * np.ones_like(c)
    mar = mar if n not in ('gatun', 'miraflores') else mar & False; real = np.stack([nd.gaussian_filter(c[..., i] * hay, 6) for i in range(3)], -1); ml = nd.gaussian_filter(mar.astype(np.float32), 3)[..., None]
    turb = .22 * ss(real[..., 1] - real[..., 2] * 0.9, 0.05, 0.2)[..., None] * hay[..., None]
    w_ = oc * ml + la * (1 - ml); w_ = w_ * (1 - turb * 0.55) + real * 0.62 * turb * 0.55
    m = nd.gaussian_filter(ag.astype(np.float32), 0.7)
    if fino: m = np.where(hay, ss(nd.gaussian_filter(ndwi, 1.1), -.10, .10) * nd.gaussian_filter(nd.binary_dilation(ag, iterations=3).astype(np.float32), 1) * (1 - 0) , m); m = np.maximum(m, nd.gaussian_filter(nd.binary_erosion(ag, iterations=3).astype(np.float32), 1))  # orilla suave
    m = m[..., None]
    out = c * 0.92 * (1 - m) + np.sqrt(w_) * 0.9 * m
    nm = 2 if W > 2100 else 1; km = ((e - w) / W * 111.0 * np.cos(np.radians((s + no) / 2)), (no - s) / H * 111.0)
    nx, ny = normal(nd.gaussian_filter(np.maximum(el, 0), 1.2), km, exag, exag)
    wx = m[..., 0]; prf = nd.gaussian_filter(k[..., 0] * ml[..., 0], 4 if W > 2100 else 2); nx = nx * (1 - wx) + prf * wx;  # sobre el agua, el rojo guarda la profundidad
    lg = np.zeros_like(wx)  # … y el verde, el lago Gatún
    if n in ('canal', 'gatun'):
        la = np.linspace(no, s, H)[:, None]; lo = np.linspace(w, e, W)[None]; q = ag & (el > 14) & ~((la > 9.2675) & (lo > -79.9275) & (lo < -79.919)) & ~((la > 9.262) & (lo > -79.914) & (lo < -79.907)) & ((la > 9.022) | (lo < -79.75)) & ((la < 9.275) | (lo > -79.90)); l, _ = nd.label(q); c0 = [l[int((no - y) / (no - s) * H), int((x - w) / (e - w) * W)] for y, x in ((9.2, -79.87), (9.245, -79.915), (9.25, -79.93)) if s < y < no and w < x < e]; c0 = [v for v in c0 if v]; print('  lago', c0); lg = nd.gaussian_filter(np.isin(l, c0).astype(np.float32), 1.5) if c0 else lg
    ny = ny * (1 - wx) + (.5 + .5 * lg) * wx
    guarda(f'{n}.jpg', out, 91); guarda(f'{n}_n.webp', np.stack([nx, ny, m[..., 0]], -1)[::nm, ::nm], 92)
    hh = rs(np.maximum(el * (1 - m[..., 0]) + (26.0 * m[..., 0] * (1 - ml[..., 0])), 0), W // 8, H // 8).clip(0); np.save(f'{D}/{n}_h.npy', hh); mx = float(hh.max())
    hq = (hh / 4000 * 65535).astype(np.uint16); Image.fromarray(np.stack([hq >> 8, hq & 255, hq * 0], -1).astype(np.uint8)).save(f'{OUT}/{n}_h.png'); print(n, W, H, 'max', mx, 'agua', ag.mean())
    Image.fromarray((out.clip(0, 1) * 255).astype(np.uint8)).resize((1000, 1000 * H // W), Image.LANCZOS).save(f'{D}/{n}_r.jpg')
SOLO = sys.argv[4].split(',') if len(sys.argv) > 4 else ['canal', 'gatun', 'miraflores', 'centro', 'region', 'mundo']
_p = patch
def patch(n, *a): n in SOLO and _p(n, *a)
patch('miraflores', -79.65, 8.93, -79.55, 9.04, 1.0, 150, (-80.2, 8.8, -79.4, 9.5, 'canal_e'))
patch('canal', -80.2, 8.8, -79.4, 9.5, 1.6, 500, (-80.2, 8.8, -79.4, 9.5, 'canal_e'))
patch('gatun', -79.96, 9.235, -79.88, 9.305, 1.0, 150, (-80.2, 8.8, -79.4, 9.5, 'canal_e'))
patch('centro', -84, 6, -76, 11, 3.0, 300, (-84, 6, -76, 11, 'centro_e'))
patch('region', -96, -8, -64, 25, 9.0, 60, (-96, -8, -64, 25, 'region_e'))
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
