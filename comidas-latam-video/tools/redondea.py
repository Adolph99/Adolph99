"""Curva los bordes rectos que deja una foto cortada. Uso: python3 tools/redondea.py (una sola vez, sobre public/platos recién recortados)"""
import numpy as np, cv2
from PIL import Image
P = "public/platos/%s.png"; rng = np.random.default_rng(4)
def curva(a, giro, D, ond=0., p=2.2, tope=1.6):
    """giro: nº de rot90 que llevan el borde cortado abajo; D: flecha de la curva en píxeles; ond: irregularidad"""
    b = np.rot90(a, giro).copy(); h, w = b.shape[:2]; f = np.flatnonzero(b[-3, :, 3] > 128); x0, x1 = f.min(), f.max(); u = (np.arange(w) - (x0 + x1) / 2) / ((x1 - x0) / 2)
    r = cv2.GaussianBlur(rng.normal(size=(1, w)).astype(np.float32), (0, 0), w * .02)[0]; r = r / abs(r).max() * ond
    lim = h - 2 - D * np.minimum(abs(u), tope) ** p - ond + r; m = np.clip(lim[None] - np.arange(h)[:, None] + .5, 0, 1); b[..., 3] = (b[..., 3] * m).astype(np.uint8); return np.rot90(b, -giro)
def guarda(n, a): im = Image.fromarray(np.ascontiguousarray(a)); im.crop(im.getbbox()).save(P % n)
A = lambda n: np.asarray(Image.open(P % n).convert("RGBA"))
guarda("lomo", curva(A("lomo"), 0, 34, 0., 2., 9.)); guarda("pastel", curva(A("pastel"), 2, 14))
guarda("nacatamal", curva(curva(A("nacatamal"), 3, 34, 5), 1, 34, 5)); guarda("sopa", curva(curva(A("sopa"), 3, 30, 5), 0, 26, 4))
a = A("milanesa").copy(); h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; q = np.hypot((x - w / 2) / (w * .482), (y - h / 2) / (h * .482)); a[..., 3] = (a[..., 3] * np.clip((1 - q) * w * .48 + .5, 0, 1)).astype(np.uint8); guarda("milanesa", a)
