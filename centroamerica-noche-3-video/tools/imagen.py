"""Imagen suelta del mapa de día, 2160x3840: imagen.py salida.jpg lon lat ancho_en_grados"""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np, cv2, geo, foto, capas
sal, lon, lat, an = sys.argv[1], *map(float, sys.argv[2:5]); W, H = 2160, 3840
z = min(8, max(3, math.ceil(math.log2(W * 360 / an / 256) - .35))); N = 256 << z; w = an / 360 * N; h = w * H / W; cx, cy = float(geo.mx(lon)) * N, float(geo.my(lat)) * N; m = 200
x0, y0, x1, y1 = int(cx - w / 2) - m, max(0, int(cy - h / 2) - m), int(cx + w / 2) + m, min(N, int(cy + h / 2) + m)
c = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); e = np.zeros(c.shape[:2], np.float32)
for _, i, j in geo.losetas(z, x0, y0, x1, y1):
    a, b = geo.loseta(z, i, j); u, v = i * 512 - x0, j * 512 - y0; u0, v0, u1, v1 = max(u, 0), max(v, 0), min(u + 512, x1 - x0), min(v + 512, y1 - y0); c[v0:v1, u0:u1] = a[v0 - v:v1 - v, u0 - u:u1 - u]; e[v0:v1, u0:u1] = b[v0 - v:v1 - v, u0 - u:u1 - u]
c = capas.limpia_mar(c, z, x0, y0); c = capas.limpia_lagos(c, z, x0, y0); c = capas.cocibolca(c, z, x0, y0); o = foto.color(c, e, z, lat); k = W / w; T = np.float32([[k, 0, (x0 - (cx - w / 2)) * k], [0, k, (y0 - (cy - h / 2)) * k]])
o = cv2.warpAffine(cv2.GaussianBlur(o, (0, 0), .4 / k) if k < .8 else o, T, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
yy, xx = np.mgrid[:H, :W].astype(np.float32); o = o * (1 - .30 * foto.ss(np.hypot(xx / W - .5, (yy / H - .5) * 1.15), .28, .80))[..., None]; o = o + np.random.default_rng(3).normal(0, .006, (H, W, 1))
cv2.imwrite(sal, (np.clip(o, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [1, 93]); print(sal, "nivel", z)
