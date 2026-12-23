"""«Golems»: los cinco planos del edit, con los tiempos contados en pulsos de la música."""
from personajes import *
W, H = 1080, 1920; P = .6; B = lambda n: n * P; CORTES = [0, 7, 12, 16, 19, 24.3]; DUR = 14.55
def lis(a, b, t): x = max(0., min(1., (t - a) / (b - a))); return x * x * (3 - 2 * x)
def sal(a, b, t): x = max(0., min(1., (t - a) / (b - a))); return 1 - (1 - x) ** 4           # entra rápido y se posa
def reb(a, d, t): x = (t - a) / d; return 0. if x <= 0 else 1 - math.exp(-5.5 * x) * math.cos(8.5 * x)
def imp(a, k, t): return math.exp(-(t - a) * k) if t >= a else 0.
def li(a, b, k): return a + (b - a) * k

# ---------- fondos pintados ----------
FW, FH = 1500, 2400
def ruido(w, h, nx, ny, oct=5, sem=0):
    r = np.random.default_rng(sem); o = np.zeros((h, w), np.float32)
    for i in range(oct): o += cv2.resize(r.normal(size=(max(2, ny * 2 ** i + 1), max(2, nx * 2 ** i + 1))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .55 ** i
    return (o - o.mean()) / o.std()
def cielo(paradas, nubes, sem=1, incl=.10, nx=2, ny=9, foco=None):
    """degradado con nubes en planos, como pintadas; nubes = [(umbral, color, alfa)]"""
    y = np.linspace(0, 1, FH)[:, None]; g = np.dstack([np.interp(y + 0 * np.zeros((1, FW)), [p[0] for p in paradas], [p[1][k] for p in paradas]) for k in range(3)]).astype(np.float32)
    n = ruido(FW, FH, nx, ny, 6, sem); X, Y = np.meshgrid(np.arange(FW, dtype=np.float32), np.arange(FH, dtype=np.float32)); n = cv2.remap(n, X, Y + incl * (X - FW / 2) * 1.6, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); br = ruido(FW, FH, 30, 60, 4, sem + 9)
    for u, col, a in nubes: m = cv2.GaussianBlur(np.clip((n + br * .07 - u) / .10, 0, 1), (0, 0), 1.6)[..., None] * a; g = g * (1 - m) + np.array(col, np.float32) * m
    if foco: x, y, r, col, a = foco; d = np.exp(-((X - x) ** 2 + (Y - y) ** 2) / r ** 2)[..., None] * a; g = g + (np.array(col, np.float32) - g) * d
    return np.clip(g * (1 + br[..., None] * .012), 0, 255)
def a_img(g): return skia.Image.fromarray(np.dstack([g.astype(np.uint8), np.full(g.shape[:2], 255, np.uint8)]).copy(), colorType=skia.kRGBA_8888_ColorType)
def con(g, f, blur=0.):
    s = skia.Surface(FW, FH); c = s.getCanvas(); c.drawImage(a_img(g), 0, 0); f(c); o = np.array(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[..., :3].astype(np.float32)
    if blur: o = cv2.GaussianBlur(o, (0, 0), blur)
    return a_img(np.clip(o + ruido(FW, FH, 200, 300, 2, 3)[..., None] * 1.6, 0, 255))
def sierra(c, y, amp, col, sem, n=14, cara=None, nieve=None):
    r = np.random.default_rng(sem); xs = np.linspace(-60, FW + 60, n); ys = y - amp * r.uniform(.15, 1, n) * np.where(np.arange(n) % 2, 1, .42); L = [(x, q, 1) for x, q in zip(xs, ys)]; pinta(c, curva([*L, (FW + 80, FH, 1), (-80, FH, 1)], True), col)
    for i in range(1, n - 1):
        if ys[i] < ys[i - 1] and ys[i] < ys[i + 1]:
            x, q = xs[i], ys[i]; d = (xs[1] - xs[0])
            if cara: pinta(c, curva([(x, q, 1), (x + d, ys[i + 1], 1), (x + d * .8, y + 260, 1), (x + d * .12, y + 260, 1), (x + d * .22, q + 190, 1), (x - 8, q + 90, 1)], True), cara, a=.7)
            if nieve: k = .34; pinta(c, curva([(x, q, 1), (x + d * k, q + (ys[i + 1] - q) * k, 1), (x + d * .16, q + 46, 1), (x + 6, q + 92, 1), (x - d * .14, q + 50, 1), (x - d * k, q + (ys[i - 1] - q) * k, 1)], True), nieve)
def arbol(c, x, y, s, col, osc, sem=0):
    r = np.random.default_rng(sem); trazo(c, [(x, y + 170 * s), (x + 5 * s, y)], 34 * s, (58, 36, 42), ini=1, fin=1)
    for k, q in ((osc, 0), (col, -26)):
        for i in range(9): pinta(c, elipse(x + (i % 3 - 1) * 74 * s + r.uniform(-14, 14) * s + q * s * .6, y - (i // 3) * 66 * s + r.uniform(-10, 10) * s + q * s, 74 * s, 56 * s), k)
def farol(c, x, y, s=1.): pinta(c, elipse(x, y, 90 * s, 90 * s), (255, 190, 90), a=.40, blur=40 * s, modo=SUMA); pinta(c, elipse(x, y, 20 * s, 26 * s), (255, 240, 190))
@functools.lru_cache(None)
def fondo(n):
    if n == "aldea":
        g = cielo([(0, (112, 92, 168)), (.22, (196, 112, 176)), (.42, (250, 140, 130)), (.62, (255, 190, 110)), (1, (255, 214, 130))], [(.35, (248, 178, 128), .75), (.95, (255, 214, 160), .85), (1.7, (255, 238, 200), .8)], 11, .12, foco=(120, 1080, 620, (255, 196, 120), .75))
        def f(c):
            sierra(c, 1240, 620, (112, 96, 160), 4, 9, (82, 70, 134), (244, 214, 226)); sierra(c, 1420, 420, (78, 74, 132), 8, 11, (56, 52, 104)); pinta(c, curva([(268, 1010, 1), (330, 1006, 1), (350, 1240), (380, 1480, 1), (280, 1480, 1), (270, 1240)], True), (140, 176, 236)); [trazo(c, [(290 + i * 17, 1020), (296 + i * 19, 1470)], 7, (226, 238, 255), a=.8) for i in range(4)]
            for i, (x, y, s) in enumerate(((90, 1480, 1.3), (470, 1490, 1.1), (1330, 1450, 1.5), (1180, 1500, 1.0), (640, 1520, .8))): arbol(c, x, y, s, (66, 122, 98), (36, 74, 80), i)
            pinta(c, curva([(-20, 1660, 1), (400, 1610), (900, 1620), (1520, 1650, 1), (1520, 2420, 1), (-20, 2420, 1)], True), (92, 124, 72))      # casa de adobe con teja
            pinta(c, curva([(560, 1360, 1), (1130, 1360, 1), (1130, 1740, 1), (560, 1740, 1)], True), (222, 150, 104)); pinta(c, curva([(900, 1360, 1), (1130, 1360, 1), (1130, 1740, 1), (900, 1740, 1)], True), (168, 96, 90)); pinta(c, curva([(510, 1376, 1), (640, 1230, 1), (1060, 1230, 1), (1190, 1376, 1)], True), (182, 76, 56)); [trazo(c, [(650 + i * 40, 1232), (560 + i * 58, 1376)], 9, (120, 44, 48), ini=1, fin=1) for i in range(11)]
            pinta(c, curva([(780, 1740, 1), (780, 1560), (825, 1520), (870, 1560), (870, 1740, 1)], True), (92, 48, 44)); [(pinta(c, curva([(x, 1470, 1), (x + 80, 1470, 1), (x + 80, 1570, 1), (x, 1570, 1)], True), (255, 222, 120)), trazo(c, [(x + 40, 1470), (x + 40, 1570)], 8, (120, 60, 50), ini=1, fin=1)) for x in (630, 960)]; farol(c, 590, 1430); farol(c, 1100, 1430)
            r = np.random.default_rng(2); [trazo(c, [(x, y), (x + r.uniform(-9, 9), y - r.uniform(26, 70))], 9, (196, 180, 92) if r.random() < .5 else (130, 150, 76), fin=0) for x, y in zip(r.uniform(-20, 1520, 500), r.uniform(1700, 2380, 500))]
        return con(g, f, 7)
    if n == "amarillo":
        g = cielo([(0, (250, 190, 36)), (.3, (255, 214, 48)), (.55, (255, 226, 92)), (.75, (255, 190, 90)), (1, (240, 140, 60))], [(.6, (255, 232, 110), .8), (1.25, (255, 246, 176), .85)], 5, .06, foco=(1180, 640, 700, (255, 252, 190), .85))
        def f(c): sierra(c, 1420, 300, (246, 176, 74), 5, 11, (232, 150, 66), (255, 226, 150)); sierra(c, 1560, 220, (222, 138, 62), 9, 13, (200, 112, 58)); [arbol(c, x, 1650, s, (206, 130, 54), (164, 92, 48), i) for i, (x, s) in enumerate(((60, 1.1), (260, .8), (1260, 1.), (1440, 1.3)))]; pinta(c, curva([(-20, 1800, 1), (700, 1760), (1520, 1800, 1), (1520, 2420, 1), (-20, 2420, 1)], True), (190, 124, 48))
        return con(g, f, 6)
    if n == "naranja":
        g = cielo([(0, (238, 92, 40)), (.35, (255, 128, 44)), (.6, (255, 166, 56)), (1, (255, 206, 96))], [(.45, (255, 158, 60), .8), (1.1, (255, 198, 92), .85), (1.9, (255, 230, 150), .7)], 21, .10, foco=(750, 1560, 560, (255, 238, 150), .8))
        def f(c): sierra(c, 1700, 330, (206, 84, 44), 3, 11, (170, 60, 44)); sierra(c, 1820, 200, (150, 52, 40), 7, 15, (116, 38, 40)); pinta(c, curva([(-20, 1900, 1), (1520, 1880, 1), (1520, 2420, 1), (-20, 2420, 1)], True), (104, 44, 36))
        return con(g, f, 5)
    g = cielo([(0, (176, 96, 186)), (.25, (240, 124, 178)), (.5, (255, 166, 164)), (.75, (255, 206, 150)), (1, (255, 226, 150))], [(.55, (255, 186, 176), .9), (1.15, (255, 220, 180), .9), (1.8, (255, 242, 212), .8)], 33, .22, 2, 4, foco=(1240, 760, 820, (255, 246, 176), .9))
    def f(c): sierra(c, 2050, 420, (246, 160, 122), 6, 9, (226, 128, 116), (255, 232, 190))
    return con(g, f, 5)

# ---------- ambiente ----------
def pon_fondo(c, n, x=0., y=0., z=1.): c.save(); c.translate(W / 2 + x, H / 2 + y); c.scale(z, z); c.translate(-FW / 2, -FH / 2); c.drawImage(fondo(n), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
class cam:
    def __init__(s, c, x, y, z=1., rot=0.): s.c, s.v = c, (x, y, z, rot)
    def __enter__(s): x, y, z, r = s.v; s.c.save(); s.c.translate(W / 2, H / 2); s.c.rotate(r); s.c.scale(z, z); s.c.translate(-x, -y)
    def __exit__(s, *a): s.c.restore()
def motas(c, t, n=60, col=(255, 240, 200), sem=1, a=.8):
    r = np.random.default_rng(sem); q = r.uniform(size=(n, 6))
    for x, y, v, s, f, d in q:
        X = (x * 1.2 * W + 46 * math.sin(t * (.5 + v) + f * 6)) % (W * 1.1); Y = (y * H - t * (30 + 90 * v)) % H; k = 1.4 + 3.4 * s ** 3; pinta(c, elipse(X, Y, k, k, n=12), col, a=a * (.35 + .65 * abs(math.sin(t * 2.2 * (v + .4) + f * 6)))); d > .86 and pinta(c, elipse(X, Y, k * 5, k * 5, n=16), col, a=.12 * a)
def rayos(c, x, y, an, n=7, col=(255, 236, 170), a=.16, t=0., largo=2600):
    r = np.random.default_rng(6)
    for i in range(n):
        u = math.radians(an + (i - n / 2) * 11 + r.uniform(-3, 3) + 1.5 * math.sin(t * .7 + i)); d = math.radians(r.uniform(1.2, 3.8)); D = [(x, y), (x + largo * math.cos(u - d), y + largo * math.sin(u - d)), (x + largo * math.cos(u + d), y + largo * math.sin(u + d))]; pinta(c, camino(D), sh=radial((x, y), largo * .8, [(*col, a * r.uniform(.5, 1.2)), (*col, 0)]), modo=PANT, blur=9)
def lineas(c, a, col=TINTA, t=0., dentro=560, n=70, cy=H / 2):
    """líneas de velocidad de manga hacia el centro; cambian doce veces por segundo"""
    if a <= .02: return
    r = np.random.default_rng(int(t * 12))
    for i in range(n): u = (i + r.uniform(-.4, .4)) / n * 2 * math.pi; q = dentro * r.uniform(1., 1.7) * (1 + .5 * abs(math.sin(u))); trazo(c, [(W / 2 + 1500 * math.cos(u), cy + 1500 * math.sin(u)), (W / 2 + q * math.cos(u), cy + q * math.sin(u))], r.uniform(8, 30), col, a, ini=1, fin=0.)
FNT = skia.Typeface.MakeFromFile(f"{AQ}/../public/fonts/bangers.ttf")
def rotulo(c, s, y, tam, k, t, ent):
    """nombre con resplandor crema, como la firma del reel; al entrar tiembla en rojo y azul"""
    if k <= .01: return
    f = skia.Font(FNT, tam); w = sum(f.getWidths(f.textToGlyphs(s))) + tam * .045 * (len(s) - 1); q = imp(ent, 9, t); z = 1 + .22 * q
    def letras(dx, p):
        x = -w / 2 + dx
        for ch in s: c.drawString(ch, x, tam * .36, f, p); x += f.getWidths(f.textToGlyphs(ch))[0] + tam * .045
    with en(c, W / 2, y, 0, z):
        for bl, col, a in ((26, (255, 150, 40), .75), (9, (150, 74, 20), .95)): p = skia.Paint(AntiAlias=True, Color=rgb(col, a * k), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=tam * .13); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl)); letras(0, p)
        if q > .05: d = 26 * q; letras(-d, skia.Paint(AntiAlias=True, Color=rgb((255, 60, 60), .8 * k), BlendMode=PANT)); letras(d, skia.Paint(AntiAlias=True, Color=rgb((60, 200, 255), .8 * k), BlendMode=PANT))
        letras(0, skia.Paint(AntiAlias=True, Color=rgb((90, 44, 18), k), Style=skia.Paint.kStroke_Style, StrokeWidth=tam * .085, StrokeJoin=skia.Paint.kRound_Join)); letras(0, skia.Paint(AntiAlias=True, Color=rgb((255, 246, 220), k)))
def escombros(c, t, n=26, col=(120, 70, 190)):
    """chispas moradas y estrellas doradas que suben entre la tropa"""
    r = np.random.default_rng(12)
    for i in range(n):
        x, y0, v, s, f = r.uniform(size=5); u = (t * (.22 + .3 * v) + f) % 1; X = 60 + x * 1000 + 40 * math.sin(t * 2 + f * 9); Y = 1980 - u * 760; k = (.4 + s) * 26 * math.sin(math.pi * u)
        if i % 3 == 0: pinta(c, [(X + (k if j % 2 == 0 else k * .45) * math.sin(j * math.pi / 5 + t * 2 + f * 6), Y - (k if j % 2 == 0 else k * .45) * math.cos(j * math.pi / 5 + t * 2 + f * 6)) for j in range(10)], (255, 208, 70), a=.95)
        else: pinta(c, [(X - k * .7, Y), (X, Y - k * .7), (X + k * .7, Y), (X, Y + k * .7)], col, a=.8)

# ---------- planos ----------
def plano(t): return max(0, min(4, sum(t >= B(q) - 1e-6 for q in CORTES[:-1]) - 1))
def dibuja(c, t):
    """devuelve los ajustes de acabado: destello, barrido (dx, dy), oscuridad"""
    i = plano(t); u = t - B(CORTES[i]); fx = dict(flash=0., barrido=(0., 0.), col=(255, 250, 226), tono=None); g = lambda a, k=9.: imp(B(a), k, t); tem = lambda q, f=0: q * math.sin(t * 61 + f)
    if i == 0:
        ab = lis(B(1.7), B(4.4), t); z = li(1.62, 1.0, ab) + .02 * g(1) + .03 * (g(2.5) + g(4) + g(4.5) + g(5.5)) + .03 * lis(B(5.5), B(7), t); cx, cy = li(590, 540, ab), li(1170, 960, ab); sh = tem(5 * (g(2.5) + g(4) + g(4.5) + g(5.5) + g(1)))
        pon_fondo(c, "aldea", -30 * u + 40 + sh * .5, li(-150, 0, ab), 1.0 + .22 * (z - 1)); rayos(c, 40, 60, 62, 7, (255, 190, 200), .20, t)
        with cam(c, cx + sh, cy + tem(4 * g(1), 2), z):
            s = lambda b: sal(B(b) - .16, B(b) + .30, t)
            with en(c, li(-420, 236, s(4.5)) + 12 * math.sin(t * 2.1), 300 + 24 * math.sin(t * 3.1), 0, .95): volador(c, t, "es", (170, 44, 40))
            with en(c, 640, li(2700, 560, s(4)) + 9 * abs(math.sin(math.pi * t / P)), 0, .98): hachero(c, t)
            with en(c, li(1500, 915, s(5.5)) + 10 * math.sin(t * 2.6), 262 + 22 * math.sin(t * 3.6 + 1), 0, .85): volador(c, t, "it", (44, 120, 74), 2)
            with en(c, li(1500, 960, s(3)), 800 + 9 * abs(math.sin(math.pi * t / P)), 0, 1.0): frances(c, t)
            with en(c, li(-500, 440, s(2.5)), 800 + 8 * abs(math.sin(math.pi * t / P)), 0, 1.02): ballestero(c, t)
            with en(c, li(-900, 425, sal(B(1.9), B(3), t)), 1510 + 10 * abs(math.sin(math.pi * t / P)), 0, .84): toro(c)
            e = sal(.06, .72, t); p = 1 + .035 * reb(B(1), .5, t); gr = .72 + .28 * math.sin(t * 23) * (.4 + .6 * g(1, 2)); ojo_ = 1 - lis(B(6) - .06, B(6), t) * (1 - lis(B(6) + .12, B(6) + .2, t)); ojo_ = min(ojo_, li(.0, 1, lis(.55, .8, t)))
            with en(c, li(1900, li(905, 835, ab), e), 1110 + 7 * math.sin(t * 5), 0, .76 * p): jefe(c, t, dict(grito=gr, brazo=li(16, 2, reb(B(.6), .45, t)) + 1.6 * math.sin(t * 7), ojo=ojo_, cab=-6 + 2 * math.sin(t * 9), hy=3 * math.sin(t * 23)))
        escombros(c, t); motas(c, t, 55, (255, 220, 230)); rotulo(c, "EUROPA", 1560, 150, lis(B(4.4), B(4.5), t) * (1 - lis(B(6.6), B(6.8), t)), t, B(4.5))
        fx["tono"] = ((90, 40, 120), .10); k = lis(B(6.62), B(7), t); fx["barrido"] = (k * 330, k * 60); fx["dx"] = -k ** 2 * 520; fx["flash"] = .35 * k ** 3 + .8 * imp(0, 14, t) * 0; fx["negro"] = 1 - lis(0, .12, t)
    elif i == 1:
        s = sal(B(8.9), B(9.5), t); ab = lis(B(9.1), B(9.45), t); ri = lis(B(9.5), B(9.9), t); z = li(1.12, 1.0, sal(0, .6, u)) + .10 * u / B(5) + .05 * g(9.5) + .55 * lis(B(11.55), B(12), t) ** 2; sh = tem(4 * g(9.5))
        pon_fondo(c, "amarillo", 20 - 22 * u, 0, 1.02 + .05 * u); pinta(c, elipse(540, 760, 420, 420), (255, 255, 226), a=.80, blur=50); pinta(c, elipse(540, 760, 350, 350), (255, 255, 240), a=.75, blur=5); rayos(c, 1120, 120, 128, 8, (255, 255, 200), .22, t); lineas(c, .55 * g(9.5, 5), (255, 250, 200), t, 600)
        with cam(c, 540 + sh, 960, z):
            with en(c, 540, 905 + 9 * math.sin(t * 2.6), .8 * math.sin(t * 1.7), 1.08): latino(c, t, s, ab, ri)
            k = imp(B(9.5), 4.5, t)
            for x in (424, 655):
                if k > .02 and s > .5:
                    for a in (0, 90): trazo(c, [(x - 210 * k * math.cos(math.radians(a)), 905 - 210 * k * math.sin(math.radians(a))), (x, 905), (x + 210 * k * math.cos(math.radians(a)), 905 + 210 * k * math.sin(math.radians(a)))], 20 * k, (255, 255, 240), ini=0, fin=0)
        motas(c, t, 60, (255, 255, 220), 3); rotulo(c, "AMÉRICA LATINA", 1560, 142, lis(B(9.45), B(9.52), t) * (1 - lis(B(11.6), B(11.8), t)), t, B(9.5)); k = 1 - lis(0, .30, u); fx["barrido"] = (k * 300, 0); fx["dx"] = k ** 2 * 480; fx["flash"] = .55 * k + lis(B(11.55), B(11.95), t) ** 2
    elif i == 2:
        # primer golem; mira de reojo y la cámara pasa al segundo, que ladea la cabeza
        D = 1420; pa = lis(8.30, 8.66, t); q, r = paso(t), paso(t - .045); pi = imp(q["n"] * P, 9, t); av = sum(sal(B(n) - .02, B(n) + .22, t) for n in (13, 14, 15)); cab = 27 * reb(8.72, .30, t) - 22 * reb(9.30, .26, t); z = 1.06 - .08 * sal(0, .8, u) + .035 * av + .035 * pi; sh = tem(9 * g(12, 7) + 6 * pi); vel = (lis(8.30, 8.66, t + .01) - lis(8.30, 8.66, t - .01)) / .02 * D
        pon_fondo(c, "naranja", 60 - 150 * pa + sh, -60 - 10 * q["y"], 1.08); rayos(c, 540, 1500, -90, 9, (255, 220, 120), .20, t); lineas(c, .8 * g(12, 3.2), (90, 20, 20), t, 620); lineas(c, .32 * pi, (120, 30, 20), t, 680)
        with cam(c, 540 + D * pa + sh, 960 + tem(6 * pi, 1), z):
            for m in (1, 0):
                if (m == 0 and pa > .97) or (m == 1 and pa < .01): continue
                gi = q["peso"] * 2.4
                with en(c, 540 + D * m + q["peso"] * 26, 1160 + 78 * q["y"], gi, 1.06):
                    busto(c)
                    with en(c, 0, 30 + 60 * (r["y"] - q["y"]), (cab if m else 0) - gi * .7):
                        mi = (.12, 0) if m else (.9 * lis(7.95, 8.1, t), 0)
                        with en(c, 0, -250): cabeza_golem(c, 318, t, mi, min(1, lis(.12, .4, u))); [pinta(c, elipse(x, 36, 210, 13), (255, 60, 40), a=.55 * (g(12.7, 3) + .4 * pi), blur=12, modo=SUMA) for x in (-125, 125)]
        motas(c, t, 60, (255, 226, 150), 5); fx["barrido"] = (abs(vel) * z / 48 * .9, 0); rotulo_ = lis(B(12.4), B(12.5), t); fx["rot"] = ("ESTADOS UNIDOS", rotulo_, B(12.5)); fx["flash"] = imp(B(12), 4.2, t) + .07 * pi
    elif i == 3:
        q = paso(t); pi = imp(q["n"] * P, 9, t); cab = 19 * reb(B(17.5), .32, t); av = sum(sal(B(n) - .03, B(n) + .24, t) for n in (17, 18)); z = 1.0 + .055 * av + .03 * pi; sh = tem(8 * pi)
        pon_fondo(c, "naranja", 20 - 20 * u + sh, -370, 1.24 + .012 * av); pinta(c, elipse(540, 1130, 130, 520), (255, 240, 150), a=.75, blur=60); rayos(c, 540, 1420, -90, 10, (255, 230, 130), .24, t)
        with cam(c, 540 + sh, 1010 + tem(7 * pi, 1), z):
            S = .59; suelo = 596 + 1420 * S
            for x, f in ((262, 0), (818, .3)): pinta(c, elipse(x, suelo + 4, 200, 24), (40, 10, 20), a=.5, blur=9)
            for x, f in ((262, 0), (818, .3)):
                with en(c, x, 596, 0, S): golem_pie(c, t, cab if f else 0, 1)
                polvo(c, x - q["lado"] * 78, suelo, (t - q["n"] * P) / .44, .82, q["n"] * 3 + int(f * 10))      # la planta que acaba de caer es la contraria a la que ahora se levanta
        motas(c, t, 60, (255, 226, 150), 5); rotulo(c, "ESTADOS UNIDOS", 1560, 142, 1, t, -9); k = lis(B(18.45), B(19), t); fx["barrido"] = (k * 360, 0); fx["dx"] = -k ** 2 * 420; fx["flash"] = .55 * g(16, 9) + .08 * pi + k ** 1.5
    else:
        # el héroe, un acercamiento al segundo golem y los dos juntos; el cuerpo sigue marcando el paso
        q, r = paso(t), paso(t - .05); pi = imp(q["n"] * P, 9, t); e = sal(0, .55, u); pa = lis(B(20), B(22.4), t); ce = lis(12.62, 13.0, t) * (1 - lis(13.42, 13.82, t)); X = lambda s: li(li(565, 712, lis(B(20), B(22.4), s)), 1015, lis(12.62, 13.0, s) * (1 - lis(13.42, 13.82, s))); vel = (X(t + .01) - X(t - .01)) / .02
        z = li(1.30, 1.14, e) - .15 * pa + .34 * ce + .04 * pi + .012 * u; sh = tem(7 * pi)
        pon_fondo(c, "rosa", -40 * pa - 60 * ce - 10 * u + sh, 30 - 14 * u, 1.12); rayos(c, 1180, 200, 135, 9, (255, 246, 180), .30, t); lineas(c, .5 * g(20, 4) + .5 * g(24, 3) + .3 * pi, (255, 250, 226), t, 660)
        with cam(c, X(t) + sh, li(860, 930, pa) - 40 * ce + tem(5 * pi, 1), z, -2.0 + 2.6 * pa):
            with en(c, li(1600, 1072, sal(B(20.2), B(21.4), t)) - q["peso"] * 9, 830 + 26 * q["y"], 3 - q["peso"] * 1.0, .74): dorado(c, t, -5 + 9 * reb(13.2, .34, t) + 14 * (r["y"] - q["y"]), lis(12.7, 12.95, t))
            with en(c, 600 + li(90, 0, e) + q["peso"] * 12, 830 + 34 * q["y"], -4 + q["peso"] * 1.4, .80): heroe(c, t, li(4, 21, reb(B(19.7), .5, t)) + 5.5 * q["y"], li(8, -4, reb(B(20), .5, t)) - q["peso"] * 1.2, 1)
        motas(c, t, 80, (255, 250, 210), 8); rotulo(c, "ESTADOS UNIDOS", 1560, 142, 1, t, -9); k = 1 - lis(0, .34, u); fx["barrido"] = (k * 380 + abs(vel) * z / 48 * .8, 0); fx["dx"] = k ** 2 * 520; fx["flash"] = .95 * (1 - lis(0, .42, u)) + .05 * pi + .22 * g(24, 9)
    return fx
def cuadro(t, esc=1., ruido_=[None]):
    w, h = int(W * esc), int(H * esc); s = skia.Surface(w, h); c = s.getCanvas(); c.scale(esc, esc); fx = dibuja(c, t); a = np.array(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[..., :3].astype(np.float32); bx, by = fx["barrido"][0] * esc, fx["barrido"][1] * esc
    if fx.get("dx"): a = cv2.warpAffine(a, np.float32([[1, 0, fx["dx"] * esc], [0, 1, 0]]), (w, h), borderMode=cv2.BORDER_REFLECT)
    if abs(bx) > 3: n = int(abs(bx)) | 1; a = cv2.blur(a, (n, max(1, int(by) | 1)), borderType=cv2.BORDER_REFLECT)
    q = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q = np.clip(q - 176, 0, 255); br = cv2.GaussianBlur(q, (0, 0), 7 * esc) * .30 + cv2.GaussianBlur(q, (0, 0), 30 * esc) * .42; a = a + cv2.resize(br, (w, h), interpolation=cv2.INTER_LINEAR)
    if fx.get("rot"):
        s2 = skia.Surface(w, h); c2 = s2.getCanvas(); c2.clear(0); c2.scale(esc, esc); rotulo(c2, fx["rot"][0], 1560, 142, fx["rot"][1], t, fx["rot"][2]); L = np.array(s2.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).astype(np.float32); al = L[..., 3:] / 255; a = a * (1 - al) + L[..., :3] * al
    if fx["tono"]: a = a * (1 - fx["tono"][1]) + np.array(fx["tono"][0], np.float32) * fx["tono"][1]
    y, x = np.ogrid[:h, :w]; v = np.clip(((x / w - .5) ** 2 * .9 + (y / h - .5) ** 2 * 1.05 - .16) / .42, 0, 1)[..., None]; a = a * (1 - .42 * v); f = min(1., fx["flash"]); a = a + (np.array(fx["col"], np.float32) - a) * f; a = a * (1 - fx.get("negro", 0.))
    r = np.random.default_rng(int(t * 24)); a = a + cv2.resize(r.normal(0, 3.2, (h // 2, w // 2)).astype(np.float32), (w, h))[..., None]; return np.clip(a, 0, 255).astype(np.uint8)
