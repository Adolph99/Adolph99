"""Líneas de los números, dibujadas sobre el cuadro ya hecho. Coordenadas de 1080×1920."""
import math, numpy as np, cv2
def mezcla(im, a, col, k=1.):
    """pone un color con la máscara «a» (0…1) sobre un trozo del cuadro"""
    im[:] = im * (1 - a[..., None] * k) + np.asarray(col, np.float32) * 255 * a[..., None] * k
def trozo(im, e, x0, y0, x1, y1):
    h, w = im.shape[:2]; a, b, c, d = max(0, int(x0 * e)), max(0, int(y0 * e)), min(w, int(x1 * e)), min(h, int(y1 * e)); X, Y = np.meshgrid((np.arange(a, c) + .5) / e, (np.arange(b, d) + .5) / e); return im[b:d, a:c], X.astype(np.float32), Y.astype(np.float32)
borde = lambda d, e: np.clip(.5 - d * e, 0, 1)      # máscara suave de una distancia con signo (en píxeles de 1080)
def seg(X, Y, x0, y0, x1, y1): dx, dy = x1 - x0, y1 - y0; k = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); return np.hypot(X - x0 - k * dx, Y - y0 - k * dy)
def aguja(im, e, x, y, largo, a, col, size, n):
    w, h, yt = size * .24 * n + 60, size * .95, y - largo - size * .52; q, X, Y = trozo(im, e, x - w * 1.6, yt - h * 1.6, x + w * 1.6, yt + h * 1.6)      # sombra suave detrás del número, para leerlo sobre la nieve
    if q.size: mezcla(q, np.exp(-((X - x) / (w * .72)) ** 2 - ((Y - yt) / (h * .66)) ** 2) * .36, (.03, .07, .13), a)
    q, X, Y = trozo(im, e, x - 24, y - largo - 8, x + 24, y + 24)
    if not q.size: return
    d = np.minimum(seg(X, Y, x, y, x, y - largo) - 1.6, np.hypot(X - x, Y - y) - 7); mezcla(q, np.exp(-np.maximum(d, 0) / 7) * .45, (0, .02, .05), a); mezcla(q, borde(d, e), col, a)
def pinta(im, f):
    e = im.shape[1] / 1080; o = im.astype(np.float32)
    for _, *q in f.trazos: aguja(o, e, *q)
    return o
