"""Rótulos: una sola letra (Barlow Condensed), sin cajas, siempre dentro de la zona segura (x 86-918, y 346-1344 a 1080x1920)."""
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from motor import PUB
CX = 502
@lru_cache(64)
def fuente(p, t): return ImageFont.truetype(PUB + ('bc600.ttf' if p else 'bc500.ttf'), t)
@lru_cache(512)
def ancho(s, p, t, tr): f = fuente(p, t); return sum(f.getlength(c) + tr for c in s) - tr
@lru_cache(512)
def sello(s, p, t, tr, S):
    """Línea ya dibujada (máscara) a escala S."""
    f = fuente(p, max(4, int(round(t * S)))); w = int(ancho(s, p, t, tr) * S) + int(60 * S); h = int(t * S * 1.5) + 2; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); x = 30 * S
    for c in s: d.text((x, h * .80), c, font=f, fill=255, anchor='ls'); x += (ancho(c, p, t, 0) + tr) * S
    return im
class Hoja:
    def __init__(s, W, H): s.W, s.H, s.S = W, H, W / 1080; s.c = np.zeros((H, W, 3), 'f4'); s.a = np.zeros((H, W), 'f4'); s.caja = [9e9, 9e9, -9e9, -9e9]
    def linea(s, txt, y, tam, col=(1, 1, 1), op=1., peso=1, tr=2., dy=0., x=CX, sombra=.85, cort=1.):
        """y = línea base en px de 1920. cort 0..1 descubre de izquierda a derecha."""
        if op <= .003: return
        m = sello(txt, peso, tam, tr, s.S); w, h = m.size; an = ancho(txt, peso, tam, tr); X = (x - an / 2 - 30) * s.S; Y = (y + dy) * s.S - h * .80; ix, iy = int(np.floor(X)), int(np.floor(Y))
        q = m.transform((w + 1, h + 1), Image.AFFINE, (1, 0, -(X - ix), 0, 1, -(Y - iy)), Image.BILINEAR); a = np.asarray(q, 'f4') / 255
        if cort < 1: g = np.linspace(0, 1, w + 1); a = a * np.clip((cort * 1.25 - g) / .25, 0, 1)[None]
        so = np.asarray(q.filter(ImageFilter.GaussianBlur(9 * s.S)), 'f4') / 255 * 1.5
        y0, y1, x0, x1 = max(iy, 0), min(iy + h + 1, s.H), max(ix, 0), min(ix + w + 1, s.W); r = (slice(y0, y1), slice(x0, x1)); z = (slice(y0 - iy, y1 - iy), slice(x0 - ix, x1 - ix)); a = a[z] * op; so = np.clip(so[z], 0, 1) * sombra * op
        s.c[r] *= (1 - so)[..., None]; s.a[r] = s.a[r] + (1 - s.a[r]) * so; s.c[r] = s.c[r] * (1 - a)[..., None] + np.asarray(col, 'f4') * a[..., None]; s.a[r] = s.a[r] * (1 - a) + a
        s.caja = [min(s.caja[0], x - an / 2), min(s.caja[1], y - tam * .75), max(s.caja[2], x + an / 2), max(s.caja[3], y + tam * .2)]
    def rgba(s): return (np.clip(np.dstack([s.c, s.a]), 0, 1) * 255).astype('u1')
