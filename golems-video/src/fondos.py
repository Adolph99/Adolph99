"""Fondos: mundos de bloques desenfocados, con las nubes en losas, como los del reel."""
from personajes import *
def pon(c, n, x, y, k=1.):
    """pone el fondo con el punto (x, y) de la imagen en la esquina de arriba a la izquierda, a escala k"""
    c.save(); c.scale(k, k); c.drawImage(fondo(n), -x, -y, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
def lis(a, b, t): x = max(0., min(1., (t - a) / (b - a))); return x * x * (3 - 2 * x)
def _grad(w, h, paradas): y = np.linspace(0, 1, h)[:, None]; return np.repeat(np.dstack([np.interp(y, [p[0] for p in paradas], [p[1][k] for p in paradas]) for k in range(3)]), w, 1).astype(np.float32)
def _img(a): return skia.Image.fromarray(np.dstack([np.clip(a, 0, 255).astype(np.uint8), np.full(a.shape[:2], 255, np.uint8)]).copy(), colorType=skia.kRGBA_8888_ColorType)
def _luz(a, x, y, r, col, k):
    Y, X = np.ogrid[:a.shape[0], :a.shape[1]]; d = np.exp(-((X - x) ** 2 + (Y - y) ** 2) / r ** 2)[..., None] * k; return a + (np.array(col, np.float32) - a) * d
def _pinta(a, f, blur=0.):
    h, w = a.shape[:2]; s = skia.Surface(w, h); c = s.getCanvas(); c.drawImage(_img(a), 0, 0); f(c); o = np.array(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[..., :3].astype(np.float32); return cv2.GaussianBlur(o, (0, 0), blur) if blur else o
R = lambda c, x, y, w, h, col, a=1.: c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(Color=rgb(col, a), AntiAlias=True))
def losas(c, x, y, l, col, luz, r, q=26, n=6, sesgo=.0, a=1.):
    """una nube: hileras de bloques escalonadas, con el canto de abajo encendido"""
    c.save(); c.translate(x, y); c.concat(skia.Matrix.MakeAll(1, 0, 0, sesgo, 1, 0, 0, 0, 1)); F = []
    x0, x1 = 0, l
    for i in range(n): F.append((x0, i * q, x1 - x0)); x0 += q * r.integers(-3, 5) * 1.6; x1 += q * r.integers(-5, 4) * 1.6; x1 = max(x1, x0 + q * 3)
    for X, Y, L in F: R(c, X - 4, Y + 7, L + 8, q + 5, luz, a)
    for X, Y, L in F: R(c, X, Y, L, q + 1, col, a)
    c.restore()
def arbol_b(c, x, y, s, col, r, q=30):
    """copa de bloques"""
    R(c, x - q * .5 * s, y, q * s, 190 * s, mezcla(col, (50, 34, 30), .75)); osc, cla = mezcla(col, (18, 26, 44), .45), mezcla(col, (255, 236, 150), .22)
    B = {}
    for i in range(-3, 4):
        for j in range(-2, 2):
            if (i / 3.3) ** 2 + ((j + .4) / 2.0) ** 2 < 1 + r.uniform(-.25, .25): B[i, j] = osc if j >= 1 or r.random() < .22 else cla if j <= -1 and r.random() < .55 else col
    for (i, j), k in B.items(): R(c, x + (i - .5) * q * s, y + (j - 1) * q * s, q * s + 1, q * s + 1, k); R(c, x + (i - .5) * q * s, y + (j - .45) * q * s, q * s * .5, q * s * .46, mezcla(k, osc, .45))
@functools.lru_cache(None)
def fondo(n):
    r = np.random.default_rng(7)
    if n == "aldea":      # el cuadro cuadrado del segundo 0,5 empieza en (310, 1250)
        W_, H_ = 1700, 3100; a = _grad(W_, H_, [(0, (126, 92, 186)), (.14, (146, 104, 194)), (.26, (222, 136, 190)), (.36, (253, 160, 160)), (.46, (255, 196, 120)), (.6, (255, 214, 130)), (1, (150, 140, 70))]); a = _luz(a, 60, 900, 620, (255, 176, 176), .7); a = _luz(a, 0, 1290, 520, (255, 206, 120), .7)
        def f(c):
            for x, y, l, k in ((500, 150, 900, 5), (900, 420, 700, 6), (60, 60, 420, 3), (620, 620, 760, 6), (1150, 760, 640, 4), (-60, 1010, 360, 3), (230, 1080, 330, 2)): losas(c, x, y, l, (206, 164, 158), (246, 206, 134), r, 36, k, -.05, .95)
            q = 27      # acantilado
            for i in range(-1, W_ // q + 1):
                x = i * q; top = 1230 - 130 * math.sin(i * .13 + .2) - 30 * r.integers(0, 4) + (150 if x < 420 else 0); b = r.uniform(.75, 1.1)
                for j in range(int((2330 - top) / q)):
                    k = r.random(); base = (112, 92, 146) if k < .5 else (140, 100, 124) if k < .72 else (78, 78, 146) if k < .9 else (70, 58, 96); R(c, x, top + j * q, q + 1, q * (1 + (k > .5)) + 1, tuple(v * b * (1 - .012 * j) for v in base))
                R(c, x, top - 8, q + 1, 34, (112, 82, 66) if r.random() < .5 else (92, 104, 60))
            for i in range(5): R(c, 400 + i * 20, 1430 - i % 2 * 24, 21, 520 + 26 * (i % 3), ((92, 128, 216), (140, 178, 244), (80, 112, 206))[i % 3])
            for x, y, s, k in ((470, 1300, 1.3, (80, 70, 58)), (1010, 1330, .9, (70, 96, 74)), (640, 1690, 1.5, (54, 98, 74)), (820, 1560, 1.3, (62, 104, 70)), (1060, 1540, 1.2, (60, 106, 76)), (360, 1990, 1.9, (52, 96, 84)), (250, 2140, 2., (44, 84, 78)), (520, 2160, 1.5, (56, 96, 72)), (1560, 1840, 2.2, (50, 88, 74)), (1420, 1560, 1.4, (60, 98, 70)), (90, 1850, 1.8, (62, 92, 82))): arbol_b(c, x, y, s, k, r)
            M, D = (168, 112, 66), (122, 76, 50)      # la cabaña de troncos, con el tejado escalonado
            for k in range(9): y = 1500 + k * 48; x = 790 - k * 44; [R(c, x + d, y + m * 11, 700 + k * 46 - d, 10, mezcla(M, D, r.uniform(0, .7))) for m in range(4) for d in (0,)]; R(c, x - 8, y + 40, 60, 14, (206, 146, 84))
            for y in range(1800, 2250, 22): R(c, 636, y, 640, 20, mezcla((176, 118, 70), D, r.uniform(0, .6)))
            for x in (636, 1000, 1240): R(c, x, 1800, 46, 450, (206, 148, 88)); [R(c, x + 6 + 9 * k, 1800, 3, 450, (150, 98, 58)) for k in range(4)]
            for k in range(8): R(c, 820 + 22 * k, 1630 + abs(k - 4) * 22, 24, 40, (92, 56, 44))
            R(c, 874, 2130, 108, 150, (112, 66, 44)); [R(c, x, 2110, 74, 110, (255, 214, 110)) or [R(c, x + 34, 2110, 6, 110, D), R(c, x, 2160, 74, 6, D)] for x in (780, 1010)]; R(c, 636, 2240, 640, 60, (112, 106, 128))
            for x, y in ((578, 2130), (1330, 2120), (330, 2210)): R(c, x - 20, y - 24, 40, 44, (255, 226, 140)); pinta(c, elipse(x, y, 90, 90), (255, 190, 90), a=.30, blur=26, modo=SUMA)
            for y in range(2270, 3100, 16):
                for x in range(-10, W_, 14): k = r.random(); k > .35 and R(c, x, y - 20 * k, 10, 22 + 30 * k, mezcla((176, 160, 74), (110, 112, 56), r.uniform(0, 1)) if y < 2500 or k > .6 else (112, 108, 56))
        return _img(_pinta(_pinta(a, f), lambda c: None, 4.))
    W_, H_ = 1500, 2400
    if n == "amarillo":
        a = _grad(W_, H_, [(0, (252, 200, 60)), (.3, (253, 207, 76)), (.5, (255, 232, 84)), (.68, (254, 240, 92)), (.8, (255, 206, 96)), (1, (236, 156, 78))]); a = _luz(a, 1180, 560, 620, (255, 250, 130), .8)
        def f(c):
            for x, y, l, k in ((-60, 330, 560, 2), (820, 380, 760, 2), (300, 620, 420, 1), (930, 690, 640, 2), (-80, 900, 420, 2), (700, 150, 500, 2)): losas(c, x, y, l, (252, 196, 62), (255, 238, 120), r, 20, k, -.06, .75)
            for col, y0, s in (((250, 190, 92), 1330, 3), ((238, 164, 84), 1440, 5), ((204, 146, 78), 1590, 8)):
                for i in range(0, W_ // 38 + 1): d = abs(i * 38 - 750) / 750; R(c, i * 38, y0 - 160 * d ** 1.5 - 34 * r.integers(0, s // 2 + 2) + 60, 39, 1300, tuple(min(255, v * r.uniform(.95, 1.02)) for v in col))
            for x, s in ((110, 1.7), (330, 1.2), (1290, 1.5), (1440, 1.9)): arbol_b(c, x, 1700, s, (186, 146, 66), r)
            R(c, 0, 1830, W_, 600, (196, 132, 74))
        return _img(_pinta(a, f, 5))
    if n == "naranja":
        a = _grad(W_, H_, [(0, (252, 116, 62)), (.3, (255, 134, 68)), (.5, (255, 156, 56)), (.64, (255, 182, 60)), (1, (255, 206, 90))])
        def f(c):
            for x, y, l, k in ((-100, 250, 700, 3), (700, 130, 900, 3), (420, 470, 760, 4), (-160, 660, 520, 2), (980, 600, 700, 3), (180, 850, 620, 3), (900, 900, 460, 2), (-60, 1060, 460, 2), (620, 1120, 760, 2), (300, 60, 380, 2)): losas(c, x, y, l, (255, 166, 62), (255, 196, 96), r, 24, k, -.13, .85)
        return _img(_pinta(a, f, 3.2))
    if n == "bosque":      # horizonte otoñal del plano de los dos golems, transparente por arriba
        s = skia.Surface(W_, 1300); c = s.getCanvas(); c.clear(0)
        for i in range(0, W_ // 30 + 1): d = abs(i * 30 - 750) / 750; R(c, i * 30, 380 - 210 * d ** .8 - 30 * r.integers(0, 4), 31, 900, tuple(v * r.uniform(.8, 1.1) for v in (214, 98, 40)))
        for i in range(0, W_ // 30 + 1): d = abs(i * 30 - 750) / 750; R(c, i * 30, 520 - 170 * d - 30 * r.integers(0, 5), 31, 900, tuple(v * r.uniform(.7, 1.15) for v in (150, 74, 34)))
        for x, y, z, k in ((120, 430, 1.5, (170, 74, 32)), (330, 520, 1.1, (196, 104, 40)), (1180, 500, 1.2, (184, 90, 36)), (1390, 420, 1.6, (150, 64, 32)), (560, 600, .8, (206, 124, 48)), (960, 600, .8, (206, 120, 46))): arbol_b(c, x, y, z, k, r)
        for i in range(260): x, y = r.uniform(0, W_), r.uniform(640, 1290); R(c, x, y, r.uniform(30, 120), 14, ((112, 62, 34), (146, 84, 40), (92, 50, 34), (190, 130, 52))[r.integers(4)], .8)
        o = np.array(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)); return skia.Image.fromarray(cv2.GaussianBlur(o, (0, 0), 5).copy(), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    # rosa: del magenta al amarillo en diagonal, con cubos de nube grandes y blandos
    Y, X = np.mgrid[:H_, :W_].astype(np.float32); d = np.clip((X * .72 + Y * .42) / 1750, 0, 1.2); a = np.dstack([np.interp(d, [0, .28, .5, .72, .9, 1.2], [q[k] for q in ((228, 112, 172), (244, 124, 160), (254, 166, 158), (254, 206, 150), (255, 244, 160), (255, 214, 120))]) for k in range(3)]).astype(np.float32)
    def f(c):
        for x, y, w, h, al in ((130, 640, 330, 200, .5), (560, 560, 330, 420, .55), (430, 800, 420, 300, .45), (980, 700, 260, 300, .5), (60, 1000, 300, 200, .4), (1150, 1080, 280, 220, .5), (330, 250, 420, 190, .45), (900, 330, 360, 210, .4), (700, 1180, 300, 200, .35)):
            for e, k in ((0, .55), (14, .45)): c.drawRoundRect(skia.Rect.MakeXYWH(x + e, y + e, w - 2 * e, h - 2 * e), 46, 46, skia.Paint(Color=rgb((255, 222, 176), al * k), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
        for x in range(-10, W_, 26): d = math.sin(x * .011) * 60 + math.sin(x * .031) * 40; R(c, x, 1720 + d - 26 * r.integers(0, 4), 27, 800, tuple(min(255, v * k) for v, k in zip((248, 160, 84), [r.uniform(.93, 1.02)] * 3)), .85)
        for x, y, s in ((360, 1700, 1.0), (560, 1660, 1.3), (1120, 1690, 1.2)): arbol_b(c, x, y, s, (236, 142, 72), r, 24)
    return _img(_pinta(a, f, 4))
