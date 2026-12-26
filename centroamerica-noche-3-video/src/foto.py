"""Acabado de foto aérea del mapa (el mismo de «mapa-realista», América del Sur): sombras que arrojan las montañas, contraste local, luz cálida y sombra fría.
color(c, h, z, lat) recibe la textura de geo.py (color + sombreado), la altura al mismo tamaño y el nivel de zoom."""
import numpy as np, cv2, math, geo
def ss(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def G(a, s):
    if s <= 8: return cv2.GaussianBlur(a, (0, 0), s)
    k = int(s // 4); q = cv2.resize(a, (max(8, a.shape[1] // k), max(8, a.shape[0] // k)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
LU = np.array([.3, .55, .15], np.float32); PANT = 1475.      # píxeles de textura por ancho de pantalla
def sombra(h, z, lat):
    """0..1: cuánto tapa la luz (del noroeste) el terreno que hay delante"""
    wm = PANT / (256 << z); kz = geo.exag(wm) / (40075016 * math.cos(math.radians(lat))) / wm; H, W = h.shape; s = np.zeros_like(h); hh = G(h, .8)
    for j in range(1, 8): e = .0016 * j ** 1.55; T = np.float32([[1, 0, -.72 * e * PANT], [0, 1, -.69 * e * PANT]]); q = cv2.warpAffine(hh, T, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); s = np.maximum(s, ss(((q - hh) * kz - e * .62) / e, 0, .35))
    return s
def color(c, h, z, lat):
    k = c[..., :3].astype(np.float32) / 255; s = c[..., 3].astype(np.float32) / 127.5; g = G(k, 4.6); ar = (ss(k[..., 0], .36, .62) * ss(k[..., 0] / np.maximum(k[..., 2], .01), 1.08, 1.25))[..., None]
    k = np.maximum(k + (k - g) * (.35 + .30 * ar), 0); k = k + ((k @ LU)[..., None] - k) * .14 * ar; k = k * (1 - .17 * ar); lu = (s * (1 - .58 * sombra(h, z, lat)))[..., None]
    k = k * .98; k = k * lu * (np.array([.84, .97, 1.18], np.float32) * (1 - ss(lu, .30, 1.15)) + np.array([1.06, 1.01, .92], np.float32) * ss(lu, .30, 1.15)); k = np.clip(k, 0, 1)
    k = k + np.maximum(G(k, 10) - .42, 0) * .10 + np.maximum(G(k, 40) - .36, 0) * .16; k = k ** .90 * 1.20; k = k + (k * k * (3 - 2 * np.minimum(k, 1)) - k) * .34; x = np.maximum(k - .72, 0); k = np.minimum(k, .72) + .28 * (1 - np.exp(-x / .28))
    l = (k @ LU)[..., None]; k = l + (k - l) * 1.04; w = ss(l, .05, .6); return np.clip(k * (np.array([.93, .99, 1.07], np.float32) * (1 - w) + np.array([1.05, 1., .94], np.float32) * w), 0, 1)
