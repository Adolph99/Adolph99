"""Globo oscuro de Geomad: textura y relieve reales (NASA + Terrain Tiles), luz fría y un punto ámbar."""
import os, math, numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); _T = None
AMBAR = np.array([255, 178, 56], np.float32)
def textura():
    global _T
    if _T is None:
        d = np.load(os.path.join(AQ, "mundo4.npz")); c = d["c"].astype(np.float32); h = d["h"].astype(np.float32)
        s = c[..., 3:] / 128; rgb = c[..., :3]; l = rgb @ np.array([.3, .55, .15], np.float32)
        hh = cv2.resize(h, (4096, 4096)); mar = cv2.GaussianBlur(((rgb[..., 2] > rgb[..., 0] * 1.35) & (hh < 30)).astype(np.float32), (0, 0), .8)[..., None]
        ti = (rgb * .50 + l[..., None] * np.array([.50, .47, .43], np.float32)) * s ** 1.3 * (1 - .5 * np.clip((l - 95) / 110, 0, 1))[..., None]
        _T = (ti * (1 - mar) + rgb * np.array([.62, .92, 1.12], np.float32) * s * mar).astype(np.float32)
    return _T
def render(w, h, cx, cy, R, lon, lat, punto=None, k=1., brillo=1., halo=.34, ss=2, tam=.042):
    """punto = (lon, lat); k = intensidad del punto de luz (0..1). Devuelve RGB float 0..255"""
    W, H = w * ss, h * ss; cx, cy, R = cx * ss, cy * ss, R * ss; T = textura()
    x, y = np.meshgrid((np.arange(W, dtype=np.float32) + .5 - cx) / R, (cy - np.arange(H, dtype=np.float32) - .5) / R)
    r2 = x * x + y * y; r = np.sqrt(r2); den = r2 < 1; z = np.sqrt(np.maximum(1 - r2, 0)); a, b = math.radians(lat), math.radians(lon)
    Y = y * math.cos(a) + z * math.sin(a); Z = z * math.cos(a) - y * math.sin(a)
    la = np.arcsin(np.clip(Y, -1, 1)); lo = np.arctan2(x, Z) + b
    u = ((lo / (2 * math.pi) + .5) % 1 * 4096 - .5).astype(np.float32); v = ((.5 - np.arctanh(np.clip(np.sin(la), -.9962, .9962)) / (2 * math.pi)) * 4096 - .5).astype(np.float32)
    t = cv2.remap(T, u, v, cv2.INTER_AREA if False else cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); col = np.clip(t[..., :3], 0, 255)
    L = np.array([-.50, .55, .67]); d = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1); luz = (.08 + .84 * d ** 1.1) * brillo
    o = col * luz[..., None]; f = (1 - z) ** 3.2; o += f[..., None] * np.array([48, 104, 150], np.float32) * (.25 + .9 * d)[..., None] * brillo
    if punto is not None and k > 0:
        p, q = math.radians(punto[1]), math.radians(punto[0]) - b; P = np.array([math.cos(p) * math.sin(q), math.sin(p) * math.cos(a) - math.cos(p) * math.cos(q) * math.sin(a), math.sin(p) * math.sin(a) + math.cos(p) * math.cos(q) * math.cos(a)])
        g = np.arccos(np.clip(x * P[0] + y * P[1] + z * P[2], -1, 1)); rel = np.clip(col.mean(2) / 90, .25, 1.7)
        o += (np.exp(-(g / tam / 7) ** 1.35) * 1.05 * rel * k)[..., None] * AMBAR * .62
        n = np.exp(-(g / tam) ** 4); o = o * (1 - (n * k)[..., None]) + (n * k)[..., None] * np.array([255, 226, 158], np.float32)
        o += (np.exp(-(g / tam / 2) ** 2) * .75 * k)[..., None] * AMBAR
    fo = np.broadcast_to(np.array([5, 9, 16], np.float32), (H, W, 3)).copy(); e = np.exp(-np.clip(r - 1, 0, 9) / .055) * halo + np.exp(-np.clip(r - 1, 0, 9) / .20) * halo * .35
    fo += (e * (.30 + .85 * np.clip((x * L[0] + y * L[1]) / np.maximum(r, 1e-3) * .7 + .45, 0, 1)) * brillo)[..., None] * np.array([70, 140, 200], np.float32)
    al = np.clip((1 - r) * R + .5, 0, 1)[..., None]; o = fo * (1 - al) + o * al
    return cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA) if ss > 1 else o
def tono(o, seed=0):
    o = 255 * (1 - np.exp(-np.maximum(o, 0) / 255 * 1.35)) / (1 - math.exp(-1.35)); o += np.random.default_rng(seed).normal(0, 1.1, o.shape[:2])[..., None]
    return np.clip(o, 0, 255).astype(np.uint8)
if __name__ == "__main__":     # foto de perfil
    cv2.imwrite(AQ + "/../foto-perfil.png", tono(render(1080, 1080, 540, 540, 478, -66, 0, (-60, -8), tam=.064))[..., ::-1])
