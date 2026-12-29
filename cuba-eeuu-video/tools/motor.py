"""Piezas del montaje: clips, fotos, titulares, mapas de satélite, textos. Todo devuelve fotogramas BGR 1920x1080."""
import os, subprocess, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
M = R + '/material/'
(W, H), FPS = ((1080, 1920) if os.environ.get('VERTICAL') else (1920, 1080)), 30
AMA, ROJ, BLA, NEG, AZU = (246, 196, 50), (226, 62, 48), (255, 255, 255), (12, 14, 18), (86, 156, 230)
cv2.setNumThreads(1)

ease = lambda x: (lambda x: 1 - (1 - x) ** 3)(min(1, max(0, x)))
suave = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
fu = functools.lru_cache(None)(lambda p, w=700: ImageFont.truetype(f'{M}fuentes/Archivo-{w}.ttf', p))


@functools.lru_cache(8)
def img(f):
    a = cv2.imread(M + f)
    assert a is not None, f
    return a


def encuadra(a, w=W, h=H, z=1., cx=.5, cy=.5):
    """Recorta 'a' para cubrir w x h con zoom z (subpíxel)."""
    ih, iw = a.shape[:2]
    s = max(w / iw, h / ih) * z
    x = min(max(cx * iw, w / 2 / s), iw - w / 2 / s)
    y = min(max(cy * ih, h / 2 / s), ih - h / 2 / s)
    if s < .6:  # reducir con calidad antes de encuadrar
        k = 2 ** int(math.log2(1 / s)); a = cv2.resize(a, (iw // k, ih // k), interpolation=cv2.INTER_AREA); s *= k; x /= k; y /= k
    return cv2.warpAffine(a, np.float32([[s, 0, w / 2 - x * s], [0, s, h / 2 - y * s]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def fondo(a, osc=.38):
    b = cv2.GaussianBlur(cv2.resize(encuadra(a, 480, 270), (480, 270)), (0, 0), 14)
    return (cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) * osc).astype(np.uint8)


def pega(f, a, x, y):
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0: f[y0:y1, x0:x1] = a[y0 - y:y1 - y, x0 - x:x1 - x]


def capa(f, rgba, x=0, y=0, a=1.):
    """Mezcla una capa RGBA (PIL o np) sobre f."""
    p = np.asarray(rgba); h, w = p.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return f
    q = p[y0 - y:y1 - y, x0 - x:x1 - x]; al = q[..., 3:4].astype(np.float32) * (a / 255)
    z = f[y0:y1, x0:x1]; z[:] = (z * (1 - al) + q[..., 2::-1] * al + .5).astype(np.uint8)
    return f


@functools.lru_cache(400)
def texto(s, p, col=BLA, w=700, borde=0, caja=None, pad=(0, 0), radio=8, alin='center', sombra=True, inter=1.12):
    """Texto (con saltos de línea) como capa RGBA."""
    F = fu(p, w); L = s.split('\n'); asc, desc = F.getmetrics(); lh = int(p * inter)
    an = [F.getlength(l) for l in L]; m = borde + 14
    tw, th = int(max(an)) + 2 * (m + pad[0]), lh * (len(L) - 1) + asc + desc + 2 * (m + pad[1])
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if caja: d.rounded_rectangle((m, m, tw - m, th - m), radio, fill=caja)
    pos = [((tw - a) / 2 if alin == 'center' else m + pad[0], m + pad[1] + i * lh) for i, a in enumerate(an)]
    if sombra and not caja:
        from PIL import ImageFilter
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        for l, q in zip(L, pos): ds.text((q[0], q[1] + 3), l, font=F, fill=(0, 0, 0, 235), stroke_width=borde + 2, stroke_fill=(0, 0, 0, 235))
        im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), im); d = ImageDraw.Draw(im)
    for l, q in zip(L, pos): d.text(q, l, font=F, fill=col, stroke_width=borde, stroke_fill=(0, 0, 0))
    return im


def pon(f, s, x, y, p, a=1., ancla='c', **k):
    im = texto(s, p, **k); w, h = im.size
    return capa(f, im, x - (w / 2 if ancla == 'c' else 0 if ancla == 'i' else w), y - h / 2, a)


def credito(f, s, a=1.): return pon(f, s, 44, 62, 26, a, 'i', w=500, caja=(0, 0, 0, 150), pad=(14, 6), alin='left')


def oscurece(f, k): return cv2.convertScaleAbs(f, alpha=k)


DES = [0]  # desplazamiento para previsualizar un instante suelto


class Clip:
    """Vídeo real decodificado desde ss; modo 'cubre', 'cuatro' (4:3 con fondo) o caja (w,h) para paneles."""
    def __init__(s, f, ss, modo='cubre', recorte=None, caja=(W, H), cy=.5, gris=False):
        s.f, s.ss, s.modo, s.recorte, s.caja, s.cy, s.gris, s.p, s.u = f, ss, modo, recorte, caja, cy, gris, None, None

    def lee(s):
        if s.p is None:
            w, h = (1440, 1080) if s.modo == 'cuatro' else s.caja
            v = (f'crop={s.recorte},' if s.recorte else '') + f'scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)/2:(ih-oh)*{s.cy},fps={FPS}' + (',hue=s=0' if s.gris else '')
            s.d = (w, h); s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(s.ss + DES[0]), '-i', M + 'vid/' + s.f, '-an', '-vf', v, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        w, h = s.d; b = s.p.stdout.read(w * h * 3)
        if len(b) == w * h * 3: s.u = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        assert s.u is not None, ('clip vacío', s.f, s.ss)
        return s.u

    def cuadro(s):
        a = s.lee()
        if s.modo == 'cuatro':
            f = fondo(a, .30); f[:, 240:1680] = a; return f
        return a.copy()

    def cierra(s):
        if s.p: s.p.kill(); s.p.wait(); s.p = None


# ---------- mapas ----------
CAPAS = {'cuba': (-86.5, 18.2, -70.5, 27.2), 'hab_an': (-83.05, 22.86, -81.6463, 23.48), 'hab_hd': (-82.50, 23.02, -82.144, 23.22), 'hab_zoom': (-82.395, 23.095, -82.2705, 23.165)}


@functools.lru_cache(16)
def _nivel(base, q):
    a = img(base); ih, iw = a.shape[:2]; return a if q == 1 else cv2.resize(a, (iw // q, ih // q), interpolation=cv2.INTER_AREA)


@functools.lru_cache(8)
def _pluma():
    m = np.zeros((270, 480), np.float32); m[22:-22, 30:-30] = 1; return cv2.GaussianBlur(m, (0, 0), 11)


def _capa_geo(f, base, bb, lon, lat, an, alfa, pluma):
    if alfa <= 0: return
    ih, iw = img(base).shape[:2]; k = W / an; w, h = (bb[2] - bb[0]) * k, (bb[3] - bb[1]) * k
    x0 = (bb[0] - lon) * k + W / 2; y0 = H / 2 - (bb[3] - lat) * k
    s = w / iw; q = 1
    while s * q < .55 and q < 8: q *= 2
    a = _nivel(base, q); M2 = lambda c: np.float32([[w / c.shape[1], 0, x0], [0, h / c.shape[0], y0]]); it = cv2.INTER_CUBIC if s * q > 1 else cv2.INTER_LINEAR
    if not pluma: f[:] = cv2.warpAffine(a, M2(a), (W, H), flags=it, borderMode=cv2.BORDER_REPLICATE); return
    X0, Y0, X1, Y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x0 + w) + 1), min(H, int(y0 + h) + 1)
    if X1 <= X0 or Y1 <= Y0: return
    d = np.float32([[0, 0, -X0], [0, 0, -Y0]]); p = _pluma(); z = f[Y0:Y1, X0:X1]
    g = cv2.warpAffine(a, M2(a) + d, (X1 - X0, Y1 - Y0), flags=it, borderMode=cv2.BORDER_REPLICATE); mm = cv2.warpAffine(p, M2(p) + d, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR) * alfa
    if mm.min() > .995: z[:] = g
    else: z[:] = cv2.blendLinear(z.copy(), g, 1 - mm, mm)


def mapa(lon, lat, an, base='sat/bm2.jpg', habana=True):
    """Satélite centrado en lon/lat con 'an' grados de ancho; encadena MODIS -> Sentinel-2 al acercarse."""
    b = CAPAS['cuba']; lon = min(max(lon, b[0] + an / 2), b[2] - an / 2); lat = min(max(lat, b[1] + an * H / W / 2), b[3] - an * H / W / 2)
    f = np.zeros((H, W, 3), np.uint8); _capa_geo(f, base, b, lon, lat, an, 1, False)
    if habana:
        _capa_geo(f, 'sat/hab_an.jpg', CAPAS['hab_an'], lon, lat, an, suave((3.4 - an) / 1.6), True)
        _capa_geo(f, 'sat/hab_hd.jpg', CAPAS['hab_hd'], lon, lat, an, suave((.6 - an) / .25), True)
        _capa_geo(f, 'sat/hab_zoom.jpg', CAPAS['hab_zoom'], lon, lat, an, suave((.24 - an) / .1), True)
    k = W / an; return f, lambda lo, la: ((lo - lon) * k + W / 2, H / 2 - (la - lat) * k)


def viaje(a, b, x):
    """Interpola cámara (lon, lat, ancho): el ancho en escala logarítmica y el centro acompañándolo."""
    x = suave(x); an = math.exp(math.log(a[2]) * (1 - x) + math.log(b[2]) * x)
    q = x if abs(a[2] - b[2]) < 1e-6 else (a[2] - an) / (a[2] - b[2])
    return a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, an


def linea(f, P, col, g=4, a=1., disc=0, prog=1.):
    """Polilínea suave (discontinua si disc>0) dibujada hasta 'prog'."""
    P = np.float32(P); d = np.hypot(*np.diff(P, axis=0).T); L = np.r_[0, np.cumsum(d)]; T = L[-1] * prog; o = f.copy()
    pt = lambda s: (np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])); s = 0; paso = disc or 14
    while s < T:
        e = min(T, s + (paso * .58 if disc else paso)); q = [tuple(int(v * 16) for v in pt(z)) for z in (s, e)]
        cv2.line(o, *q, col[::-1], g, cv2.LINE_AA, 4); s += paso
    f[:] = o if a >= 1 else cv2.addWeighted(o, a, f, 1 - a, 0); return pt(T)


def aro(f, x, y, r, col, g=4, a=1.):
    o = f.copy(); cv2.circle(o, (int(x * 16), int(y * 16)), int(r * 16), col[::-1], g, cv2.LINE_AA, 4); f[:] = cv2.addWeighted(o, a, f, 1 - a, 0)


def poli(f, P, col, a=1.):
    o = f.copy(); cv2.fillPoly(o, [np.int32(np.float32(P) * 16)], col[::-1], cv2.LINE_AA, 4); f[:] = cv2.addWeighted(o, a, f, 1 - a, 0) if a < 1 else o


JET = np.float32([(0, -50), (5, -34), (8, -14), (40, 12), (40, 22), (10, 18), (9, 28), (22, 40), (22, 47), (4, 42), (0, 46), (-4, 42), (-22, 47), (-22, 40), (-9, 28), (-10, 18), (-40, 22), (-40, 12), (-8, -14), (-5, -34)])


def jet(f, x, y, k, ang, col=BLA, a=1.):
    c, s = math.cos(ang), math.sin(ang); poli(f, JET * k @ np.float32([[c, s], [-s, c]]) + (x, y), col, a)


# ---------- titulares ----------
def lineas(f, caja, n):
    """Extensión real (px CSS) de cada una de las n líneas de un titular dentro de su caja."""
    x, y, w, h = caja; g = cv2.cvtColor(img('tit/' + f), cv2.COLOR_BGR2GRAY).astype(int); O = []
    for i in range(n):
        s = g[int((y + h * i / n) * 2):int((y + h * (i + 1) / n) * 2), int(x * 2):int((x + w) * 2)]; c = np.where((abs(s - np.median(s)) > 70).any(0))[0]
        if len(c): O.append((x + c[0] / 2 - 3, y + h * i / n + 1, (c[-1] - c[0]) / 2 + 6, h / n - 2))
    return O

@functools.lru_cache(16)
def _recorte(f, r, an):
    a = img('tit/' + f)[int(r[1] * 2):int((r[1] + r[3]) * 2), int(r[0] * 2):int((r[0] + r[2]) * 2)]
    k = an / a.shape[1]; return cv2.resize(a, (an, int(a.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC), k * 2


def titular(t, f, r, marcas=(), an=1400, fdo=None, y=500, medio=None, trad=None, t0=.35, claro=True):
    """Recorte real de la página (r en px CSS), con marcador amarillo que barre las líneas 'marcas' (x,y,w,h CSS)."""
    a, k = _recorte(f, r, an); a = a.copy(); n = len(marcas)
    for i, (x, yy, w, h) in enumerate(marcas):
        p = ease((t - t0 - i * .32) / .38)
        if p > 0:
            x0, y0, x1, y1 = [int(v) for v in ((x - r[0]) * k, (yy - r[1]) * k, (x - r[0] + w * p) * k, (yy - r[1] + h) * k)]; z = a[max(0, y0):y1, max(0, x0):x1].astype(np.float32)
            if claro: z = z * (np.float32((90, 222, 255)) / 255)
            else: z = 255 - (255 - z) * .999; z = np.where(z.mean(2, keepdims=True) > 128, np.float32((60, 205, 255)), z)
            a[max(0, y0):y1, max(0, x0):x1] = z
    b = (fdo.copy() if fdo is not None else np.full((H, W, 3), (24, 18, 15), np.uint8)); h = a.shape[0]
    e = ease(t / .5); Y = y - h / 2 + (1 - e) * 70; X = (W - an) / 2
    s = np.zeros((H // 4, W // 4), np.float32); cv2.rectangle(s, (int(X / 4), int(Y / 4) + 4), (int((X + an) / 4), int((Y + h) / 4) + 6), .75 * e, -1); s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 9), (W, H))[..., None]
    b = (b * (1 - s)).astype(np.uint8); g = b.copy(); pega(g, a, X, Y); b = cv2.addWeighted(g, e, b, 1 - e, 0) if e < 1 else g
    if medio: pon(b, medio, X - 14, Y - 34, 28, e, 'i', w=700, col=AMA)
    if trad: pon(b, trad, W / 2, Y + h + 58, 38, ease((t - .5) / .5), w=700)
    return b


def foto(f, z=1., cx=.5, cy=.5, modo='cubre', borde=0):
    a = img(f)
    if modo == 'cubre': return encuadra(a, z=z, cx=cx, cy=cy)
    b = fondo(a); ih, iw = a.shape[:2]; k = min((W - 2 * borde) / iw, (H - 2 * borde) / ih) * z; q = cv2.resize(a, (int(iw * k), int(ih * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    pega(b, q, (W - q.shape[1]) / 2, (H - q.shape[0]) / 2); return b
