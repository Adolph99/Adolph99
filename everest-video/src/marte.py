"""Marte con datos reales: color de Viking MDIM 2.1 (teselas de OpenPlanetary) y altura del altímetro MOLA (USGS, 128 px por grado)."""
import os, math, urllib.request, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
import geo
VK = "https://s3-eu-west-1.amazonaws.com/whereonmars.cartodb.net/viking_mdim21_global/{z}/{x}/{y}.png"; DEM = "/vsicurl/https://asc-pds-services.s3.us-west-2.amazonaws.com/mosaic/mola128_88Nto88S_Simp_clon0.tif"
Q, N0, S0 = 64, 76, -60; ESCALA = .82 * 40075 / 21339      # píxeles por grado guardados y latitudes; Marte es más pequeño: su altura pesa más en el mapa
def baja():
    """filas de 76° N a 60° S, a la mitad de resolución, en cuatro trozos a la vez"""
    p = f"{geo.CACHE}/marte/mola.npy"
    if os.path.exists(p): return np.load(p, mmap_mode="r")
    import rasterio; from rasterio.windows import Window; os.makedirs(os.path.dirname(p), exist_ok=True)
    def tr(la):
        q = f"{p[:-4]}_{la}.npy"
        if not os.path.exists(q):
            with rasterio.open(DEM) as d: a = d.read(1, window=Window(0, (88 - la) * 128, d.width, 4 * 128)); np.save(q, cv2.resize(a.astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).astype(np.int16))
        return q
    with ThreadPoolExecutor(6) as ex: L = list(ex.map(tr, range(N0, S0, -4)))
    np.save(p, np.concatenate([np.load(q) for q in L])); [os.remove(q) for q in L]; return np.load(p, mmap_mode="r")
def vk(z, x, y):
    p = f"{geo.CACHE}/marte/vk/{z}/{x}_{y}"; b = geo.get(VK.format(z=z, x=x, y=(1 << z) - 1 - y), p); return cv2.imdecode(np.frombuffer(b, np.uint8), 1)[..., ::-1] if b else np.zeros((256, 256, 3), np.uint8)
def level(z, x0, y0, x1, y1):
    k = 1 << max(0, z - 7); zb = min(z, 7); a0, b0, a1, b1 = x0 // k, y0 // k, -(-x1 // k), -(-y1 // k); im = np.zeros((b1 - b0, a1 - a0, 3), np.uint8); T = [(i, j) for j in range(max(b0, 0) // 256, (b1 - 1) // 256 + 1) for i in range(a0 // 256, (a1 - 1) // 256 + 1) if 0 <= j < 1 << zb]
    with ThreadPoolExecutor(16) as ex:
        for (i, j), t in zip(T, ex.map(lambda q: vk(zb, q[0] % (1 << zb), q[1]), T)): u, v = i * 256 - a0, j * 256 - b0; u0, v0, u1, v1 = max(u, 0), max(v, 0), min(u + 256, im.shape[1]), min(v + 256, im.shape[0]); im[v0:v1, u0:u1] = t[v0 - v:v1 - v, u0 - u:u1 - u]
    W, H = x1 - x0, y1 - y0; f = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); N = 256 << z; lo, _ = geo.inv((np.arange(x0, x1) + .5) / N, .5); _, la = geo.inv(0, (np.arange(y0, y1) + .5) / N); D = baja()
    X = np.broadcast_to(((lo + 180) % 360 * Q - .5).astype(np.float32), (H, W)); Y = np.broadcast_to(((N0 - la) * Q - .5).astype(np.float32)[:, None], (H, W)); r0, r1 = max(0, int(Y.min()) - 3), min(D.shape[0], int(Y.max()) + 4)
    h = cv2.remap(np.asarray(D[r0:r1], np.float32), X, np.clip(Y - r0, 0, r1 - r0 - 1), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); h = np.where(h < -9000, 0, h)
    px = (21339000 / N * np.cos(np.radians(la)))[:, None].astype(np.float32); s = geo.luces(h, px, 1.5 * (40075016 / N / 300) ** .55)
    l = f @ np.array([.3, .55, .15], np.float32); g = cv2.GaussianBlur(l, (0, 0), 22); d = np.clip((l - g) * .75 / (g + 20), -.35, .4); m = np.clip(g / 118, .55, 1.35) ** 1.25; c = np.dstack([m * v for v in (176, 108, 66)]) * (1 + d)[..., None]
    c = c * .82 + f * np.array([1.12, .90, .68], np.float32) * .18; return np.dstack([np.clip(c, 0, 255), np.clip(s * 128, 0, 255)]).astype(np.uint8), cv2.resize(cv2.GaussianBlur((h + 8200) * ESCALA, (0, 0), 1.2), (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float16)
if __name__ == "__main__": D = baja(); print(D.shape, D.min(), D.max(), "cima", np.asarray(D[int((N0 - 25) * Q):int((N0 - 12) * Q), 40 * Q:53 * Q]).max())
