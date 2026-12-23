"""Recortes de detalle (mercator): la playa de Chile en tres escalas y Egipto. Uso: python3 tools/detalle.py"""
import sys, os, json; sys.path.insert(0, "src"); sys.path.insert(0, "tools")
import numpy as np, cv2, geo
from mundo import tinte
os.makedirs("cache/tex", exist_ok=True); PLAYA = (-32.862, -71.520); J = {}
def saca(n, z, lat, lon, w, h):
    N = 256 << z; cx, cy = float(geo.mx(lon)) * N, float(geo.my(lat)) * N; x0, y0 = int(cx - w / 2) // 16 * 16, int(cy - h / 2) // 16 * 16; c, _ = geo.level(z, x0, y0, x0 + w, y0 + h); f = c.astype(np.float32); o = np.clip(tinte(f[..., :3], f[..., 3]), 0, 255).astype(np.uint8)
    np.save(f"cache/tex/{n}.npy", o); J[n] = (x0 / N, y0 / N, (x0 + w) / N, (y0 + h) / N); cv2.imwrite(f"cache/tex/ver_{n}.jpg", cv2.resize(o[..., ::-1], (700, int(700 * h / w)), interpolation=cv2.INTER_AREA)); print(n, o.mean((0, 1)), flush=True)
saca("playa8", 8, *PLAYA, 2048, 2048); saca("playa10", 10, *PLAYA, 2048, 2048); saca("playa13", 13, *PLAYA, 3072, 3072); saca("egipto", 8, 27.5, 32, 3072, 3072); json.dump(J, open("cache/tex/recortes.json", "w"))

def limpia_mar(n, km_px, espuma=False):
    """agua continua junto a la costa: quita los escalones entre las dos fuentes de satélite y añade rompiente fina"""
    o = np.load(f"cache/tex/{n}.npy").astype(np.float32); m = ((o[..., 2] - o[..., 0] > 9) & (o.max(2) < 135)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); c, lb, st, _ = cv2.connectedComponentsWithStats(m); g = np.isin(lb, [i for i in range(1, c) if st[i, 4] > 60000]).astype(np.uint8)
    t = 1 - g; c, lb, st, _ = cv2.connectedComponentsWithStats(t); g[np.isin(lb, [i for i in range(1, c) if st[i, 4] < 60])] = 1      # ruido suelto en el agua
    d = cv2.distanceTransform(g, cv2.DIST_L2, 5) * km_px; w = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 1.); far = cv2.erode(g, np.ones((3, 3), np.uint8), iterations=max(3, int(9 / km_px)) if km_px > .05 else 60).astype(np.float32); s = 14 if km_px > .05 else 160
    b = cv2.resize(cv2.GaussianBlur(cv2.resize(o * far[..., None], None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), s / 4), (o.shape[1], o.shape[0]), interpolation=cv2.INTER_CUBIC); q = cv2.resize(cv2.GaussianBlur(cv2.resize(far, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), s / 4), (o.shape[1], o.shape[0]), interpolation=cv2.INTER_CUBIC); f = b / np.maximum(q, 1e-3)[..., None]; hay = np.clip(q * 3, 0, 1)[..., None]; f = f * hay + np.array([19, 64, 88], np.float32) * (1 - hay)
    a = np.exp(-d / 2.2)[..., None]; mar = f * (1 - a * .8) + np.array([30, 92, 112], np.float32) * a * .8; rs = np.random.default_rng(2).normal(size=g.shape).astype(np.float32); mar *= (1 + .035 * cv2.GaussianBlur(rs, (0, 0), 1.2) * 3 + .10 * cv2.GaussianBlur(rs, (0, 0), 18) * 18)[..., None]
    if espuma: e = np.exp(-((d - .035) / .035) ** 2) * (.55 + .9 * np.clip(cv2.GaussianBlur(rs, (0, 0), 6) * 12 + .3, 0, 1)) * g; mar = mar * (1 - e[..., None] * .8) + np.array([205, 214, 210], np.float32) * e[..., None] * .8
    r = np.clip(o * (1 - w[..., None]) + mar * w[..., None], 0, 255); 
    if espuma: r = np.where((w > .5)[..., None], r, np.clip(r * 1.32, 0, 255))
    np.save(f"cache/tex/{n}.npy", r.astype(np.uint8)); cv2.imwrite(f"cache/tex/ver_{n}.jpg", cv2.resize(r[..., ::-1], (900, 900), interpolation=cv2.INTER_AREA))
limpia_mar("playa10", .128); limpia_mar("playa13", .016, True)
