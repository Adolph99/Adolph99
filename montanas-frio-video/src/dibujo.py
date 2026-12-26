"""Dibujos planos sobre el cuadro ya hecho: el sol y la cancha, la lupa del cabello, la burbuja de aire y las líneas de los números. Coordenadas de 1080×1920."""
import math, numpy as np, cv2
from escenas import color, L, li, CX, ORO
TIERRA_Y = 960
def mezcla(im, a, col, k=1.):
    """pone un color con la máscara «a» (0…1) sobre un trozo del cuadro"""
    im[:] = im * (1 - a[..., None] * k) + np.asarray(col, np.float32) * 255 * a[..., None] * k
def trozo(im, e, x0, y0, x1, y1):
    h, w = im.shape[:2]; a, b, c, d = max(0, int(x0 * e)), max(0, int(y0 * e)), min(w, int(x1 * e)), min(h, int(y1 * e)); X, Y = np.meshgrid((np.arange(a, c) + .5) / e, (np.arange(b, d) + .5) / e); return im[b:d, a:c], X.astype(np.float32), Y.astype(np.float32)
borde = lambda d, e: np.clip(.5 - d * e, 0, 1)      # máscara suave de una distancia con signo (en píxeles de 1080)
def seg(X, Y, x0, y0, x1, y1): dx, dy = x1 - x0, y1 - y0; k = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); return np.hypot(X - x0 - k * dx, Y - y0 - k * dy)
def aguja(im, e, x, y, largo, a, col):
    q, X, Y = trozo(im, e, x - 24, y - largo - 8, x + 24, y + 24)
    if not q.size: return
    d = np.minimum(seg(X, Y, x, y, x, y - largo) - 1.6, np.hypot(X - x, Y - y) - 7); mezcla(q, np.exp(-np.maximum(d, 0) / 7) * .45, (0, .02, .05), a); mezcla(q, borde(d, e), col, a)
def hielo(im, e, x, y, a, k):
    """brillo sobre una cordillera con glaciares"""
    if a <= .003: return
    q, X, Y = trozo(im, e, x - 60, y - 60, x + 60, y + 60)
    if q.size: d = np.hypot(X - x, Y - y); mezcla(q, np.exp(-(d / (24 * k)) ** 2) * .62, (.45, .80, 1.), a); mezcla(q, borde(d - 6.5, e), (.94, .99, 1.), a)
def espacio(im, e, a, cancha, pelo, linea):
    if a <= .003: return
    sx, sy, r = CX, 425, 62; q, X, Y = trozo(im, e, sx - 420, 60, sx + 420, 800); d = np.hypot(X - sx, Y - sy); k = a * (1 - .8 * pelo)
    g = np.exp(-np.maximum(d - r, 0) / 26) * .75 + np.exp(-np.maximum(d - r, 0) / 95) * .30; g *= np.clip((400 - d) / 120, 0, 1); q[:] = q + 255 * k * g[..., None] * np.array([1., .66, .26], np.float32); q[:] = np.minimum(q, 255); m = borde(d - r, e); mezcla(q, m, (1., .95, .78), k)
    y0, y1 = sy + r + 26, 755; fin = li(y1, y0, linea); q, X, Y = trozo(im, e, sx - 120, y0 - 20, sx + 120, y1 + 20)      # el camino crece desde la Tierra
    if linea > .01: mezcla(q, borde(seg(X, Y, sx, y1, sx, fin) - 1.7, e), (.97, .94, .86), k * (1 - cancha))
    if cancha > .003:
        w = 82.; dx, dy = abs(X - sx) - w, abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2; caja = np.maximum(dx, dy); mezcla(q, borde(caja, e), (.16, .42, .20), k * cancha * .92); mezcla(q, borde(caja, e) * ((Y - y0) // ((y1 - y0) / 8) % 2), (.20, .49, .24), k * cancha * .9); ym = (y0 + y1) / 2
        n = np.minimum(abs(caja + 4), np.where(caja < -4, np.minimum(abs(Y - ym), abs(np.hypot(X - sx, Y - ym) - 24)), 99))
        for s, yb in ((1, y0), (-1, y1)):
            for hw, hh in ((46, 38), (22, 14)): c = np.maximum(abs(X - sx) - hw, abs(Y - yb) - hh); n = np.minimum(n, np.where(caja < -4, abs(c), 99))
        mezcla(q, borde(n - 1.4, e), (.95, .97, .94), k * cancha)
    if pelo > .003:
        cx, cy, R = CX, 585, 232 * (.86 + .14 * pelo); q, X, Y = trozo(im, e, cx - 270, cy - 270, cx + 270, cy + 270); d = np.hypot(X - cx, Y - cy); mezcla(q, np.exp(-np.maximum(d - R, 0) / 16) * .6, (0, .01, .03), pelo * a); mezcla(q, borde(d - R, e), (.055, .085, .13), pelo * a); den = borde(d - R + 5, e)
        hx, hw = cx - 62, 70.; x = X - hx + 7 * np.sin(Y / 90); s = np.clip(x / hw, -1, 1); luz = .30 + .70 * np.sqrt(1 - s * s); esc = .5 + .5 * np.sin((Y + 22 * s * s + 9 * np.sin(x / 23 + Y / 47) + 4 * np.sin(x / 7.3)) / 4.1); luz = luz * (.92 + .08 * esc) + .28 * np.exp(-((s + .35) / .16) ** 2)      # cabello: 70 µm = 140 px
        c = np.stack([.52 * luz, .31 * luz, .17 * luz], -1); m = borde(abs(x) - hw, e) * den * pelo * a; q[:] = q * (1 - m[..., None]) + 255 * np.clip(c, 0, 1) * m[..., None]
        ex = cx + 96; hv = 4.2; m = np.exp(-np.maximum(abs(X - ex) - hv, 0) / 14) * .35 * den; mezcla(q, m, ORO, pelo * a); mezcla(q, borde(abs(X - ex) - hv, e) * den, (1., .86, .48), pelo * a)      # 6.263 m: 4,2 µm = 8,4 px, misma escala
        mezcla(q, borde(abs(d - R) - 2.2, e), (.97, .94, .86), pelo * a * .9)
R_ = np.random.default_rng(5); N = 26; DIR = np.stack([R_.uniform(-1, 1, N), R_.uniform(-1, 1, N)], 1); DIR /= np.maximum(1, np.linalg.norm(DIR, axis=1) / R_.uniform(.45, .92, N))[:, None]; FA = R_.uniform(0, 6.28, (N, 2))
def burbuja(im, e, a, u, T, t):
    """una porción de aire: las mismas moléculas en cada vez más sitio, y más lentas según se enfría"""
    c = np.array(color(T), np.float32); r = li(88, 172, u); x0, y0 = CX + 6 * math.sin(t * .9), li(850, 770, u) + 5 * math.sin(t * 1.3); q, X, Y = trozo(im, e, x0 - r - 90, y0 - r - 90, x0 + r + 90, y0 + r + 90); rr = r * (1 + .007 * np.sin(3 * np.arctan2(Y - y0, X - x0) + t * 1.7) + .005 * np.sin(5 * np.arctan2(Y - y0, X - x0) - t * 1.2)); d = np.hypot(X - x0, Y - y0) / rr
    dentro = borde((d - 1) * r, e); mezcla(q, np.exp(-np.maximum(d - 1, 0) * r / 30) * (1 - dentro) * .30, c, a); mezcla(q, np.exp(-np.maximum(d - 1, 0) * r / 16) * .42, (.02, .05, .12), a); mezcla(q, dentro * (.30 + .50 * np.clip(d, 0, 1) ** 4), c * .92, a); mezcla(q, borde(abs((d - 1) * r + 1.5) - 2.4, e), np.minimum(1, c * .4 + .62), a)
    lx, ly = (X - x0 + .38 * r) / r, (Y - y0 + .46 * r) / r; mezcla(q, np.exp(-((lx * .8 + ly * .6) ** 2 / .012 + (lx * .6 - ly * .8) ** 2 / .05)) * dentro * .55, (1, 1, 1), a)
    vel = li(1., .28, u); fase = FASE(t); p = DIR * .86 + .13 * np.sin(FA + fase * np.array([5.1, 4.3]) * (1 + .25 * np.sin(FA)))
    for i in range(N): dd = np.hypot(X - x0 - p[i, 0] * r * .92, Y - y0 - p[i, 1] * r * .92); mezcla(q, np.exp(-np.maximum(dd - 5, 0) / 7) * .35, c, a); mezcla(q, borde(dd - 6.4, e), np.minimum(1, c * .35 + .68), a)
_F = None
def FASE(t):
    """integral de la velocidad de las moléculas (para que al frenar no salten)"""
    global _F
    if _F is None:
        from escenas import T as T0, S; x = np.arange(0, 200, .02); k = np.clip((x - T0["si_"]) / (S["nieve"] - .7 - T0["si_"]), 0, 1); _F = x, np.cumsum(1.0 - .72 * k) * .02
    return float(np.interp(t, *_F))
def pinta(im, f):
    e = im.shape[1] / 1080; o = im.astype(np.float32)
    for k, *q in f.trazos:
        if k == "aguja": aguja(o, e, *q)
        elif k == "espacio": espacio(o, e, *q)
        elif k == "hielo": hielo(o, e, *q)
        else: burbuja(o, e, *q)
    return o
