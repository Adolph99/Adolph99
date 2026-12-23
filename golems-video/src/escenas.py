"""«Golems»: los cinco planos del edit, movidos con las curvas medidas en el reel (tiempos.py)."""
from personajes import *
from tiempos import *
W, H = 1080, 1920; P = .6; B = lambda n: n * P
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
def escombros(c, t, n=26, col=(120, 70, 190)):
    """chispas moradas y estrellas doradas que suben entre la tropa"""
    r = np.random.default_rng(12)
    for i in range(n):
        x, y0, v, s, f = r.uniform(size=5); u = (t * (.22 + .3 * v) + f) % 1; X = 60 + x * 1000 + 40 * math.sin(t * 2 + f * 9); Y = 1980 - u * 760; k = (.4 + s) * 26 * math.sin(math.pi * u)
        if i % 3 == 0: pinta(c, [(X + (k if j % 2 == 0 else k * .45) * math.sin(j * math.pi / 5 + t * 2 + f * 6), Y - (k if j % 2 == 0 else k * .45) * math.cos(j * math.pi / 5 + t * 2 + f * 6)) for j in range(10)], (255, 208, 70), a=.95)
        else: pinta(c, [(X - k * .7, Y), (X, Y - k * .7), (X + k * .7, Y), (X, Y + k * .7)], col, a=.8)

# ---------- planos ----------
def plano(t): return max(0, sum(t >= q - 1e-6 for q in CORTES) - 1)
def dibuja(c, i, t):
    if i == 0:
        k = ALEJA(t); z = 1.19 - .19 * k; dx = JEFE_X(t) * W * .78; tr = TROPA_X(t) * W * 1.12; hx, hy = li(925, 845, k), li(880, 1110, k) + DERIVA1(t) * W; bo = lambda f, a=4: a * math.sin(t * 2 * math.pi / 1.2 + f)
        pon_fondo(c, "aldea", -95 + 90 * min(t, 1.1) / 1.1 + 170 * lis(1., 2.43, t), li(-215, 130, k) + DERIVA1(t) * W * .3, li(1.10, 1.0, k)); rayos(c, 40, 60, 62, 7, (255, 190, 200), .24 * k, t)
        with cam(c, 835 - (hx - 540) / z, 1110 - (hy - 960) / z, z):
            if t > 2.3:
                with en(c, VUELA_X(t) * W, 300 + 20 * math.sin(t * 5.2), 0, .95): volador(c, t, "es", (170, 44, 40))
            with en(c, 640 + tr, 560 + bo(1), 0, .98): hachero(c, t)
            with en(c, 915 + tr * .3 + dx + bo(2, 9), 262 + 14 * math.sin(t * 4.4 + 1), 0, .85): volador(c, t, "it", (44, 120, 74), 2)
            with en(c, 960 + tr * .4 + dx, 800 + bo(.5), 0, 1.0): frances(c, t)
            with en(c, 440 + tr, 800 + bo(0), 0, 1.02): ballestero(c, t)
            with en(c, 425 + tr, 1510 + bo(0), 0, .84): toro(c)
            with en(c, 835 + dx, 1110, 0, .76): jefe(c, t, dict(grito=.80 + .20 * math.sin(t * 15), brazo=2 + JEFE_GIRO(t) * .9 - 1.2 * lis(2.8, 3.6, t), ojo=OJOS1(t), cab=-6 + 1.2 * math.sin(t * 3), hy=2 * math.sin(t * 15)))
        if t > 1.5: escombros(c, t, int(26 * lis(1.5, 2.8, t)))
        motas(c, t, 55, (255, 220, 230))
    elif i == 1:
        z = ZOOM2(t); s = lis(5.18, 5.72, t); ab = lis(5.32, 5.7, t); ri = lis(5.2, 5.34, t)
        pon_fondo(c, "amarillo", 22 - 8 * (t - 4.1), 0, 1.0 + .5 * (z - .94)); rayos(c, 1120, 120, 128, 8, (255, 255, 200), .22, t)
        with cam(c, 540 - (X2(t) - .517) * W, 1000, z, GIRO2(t)):
            pinta(c, elipse(540, 800, 400, 400), (255, 255, 226), a=.80, blur=50); pinta(c, elipse(540, 800, 345, 345), (255, 255, 240), a=.75, blur=5)
            with en(c, 540, 950, 0, 1.08): latino(c, t, s, ab, ri)
        motas(c, t, 60, (255, 255, 220), 3)
    elif i == 2:
        # el primer golem mira de reojo, la cámara corre al segundo y este ladea la cabeza
        D = 1300; pa = PANEO3(t); cu = (CUERPO3(t) - .80) * W; ca = (CABEZA3(t) - .435) * W; ba = math.sin((t - 7.93) * math.pi / .6)
        pon_fondo(c, "naranja", 60 - 150 * pa, -60, 1.10); rayos(c, 540, 1500, -90, 9, (255, 220, 120), .20, t)
        with cam(c, 540 + D * pa, 960, 1.02):
            for m in (1, 0):
                if (m == 0 and pa > .97) or (m == 1 and pa < .01): continue
                with en(c, 540 + D * m + 9 * ba, 1160 + cu, .7 * ba, 1.06): busto(c, m == 1)
                with en(c, 540 + D * m + 12 * ba, 925 + ca, (GIRO3(t) if m else 0) - .6 * ba, 1.06): cabeza_golem(c, 318, t, (MIRA_B(t) if m else MIRA_A(t), 0), 1, tex="cn" if m else "us")
        motas(c, t, 60, (255, 226, 150), 5)
    elif i == 3:
        # cámara a ras de suelo: la perspectiva agranda pies y puños; avanzan hacia nosotros un paso por pulso
        q = paso(t); pi = imp(q["n"] * P, 7, t); av = sum(sal(B(n) - .10, B(n) + .26, t) for n in (17, 18)); z = ZOOM4(t) * (1 + .055 * av + .02 * (t - 9.59)); sx, sy = 9 * pi * math.sin(t * 58), 13 * pi * math.cos(t * 49)
        pon_fondo(c, "naranja", 10 + sx * .4, -330, 1.24 * (1 + .4 * (z - 1))); SY = 1230
        pinta(c, elipse(540, SY, 620, 620), (255, 214, 110), a=.55, blur=90); pinta(c, elipse(540, SY, 430, 430), (255, 240, 170), a=.95, blur=4); pinta(c, elipse(540, SY, 330, 330), (255, 252, 222), a=.9, blur=30); rayos(c, 540, SY, -90, 15, (255, 236, 150), .40, t)
        for k, (y, a) in enumerate(((1010, .5), (1120, .7), (1250, .8))): x = 540 + (k % 2 * 2 - 1) * (120 + 26 * t); pinta(c, elipse(x, y, 420, 13 + 5 * k), (255, 170, 84), a=a, blur=5)
        c.save(); c.translate(540 + sx, 960 + sy); c.scale(z, z); c.concat(skia.Matrix.MakeAll(1, 0, 0, 0, 1, 0, 0, -.00030, 1)); c.translate(-540, -960)
        S = .74; oy = 588; suelo = oy + 1424 * S
        pinta(c, camino([(-900, 1440), (2000, 1440), (2000, 3000), (-900, 3000)]), sh=lineal((0, 1440), (0, 2100), [(196, 92, 50), (112, 46, 40), (60, 24, 34)])); pinta(c, camino([(330, 1440), (750, 1440), (1050, 2300), (30, 2300)]), sh=lineal((0, 1440), (0, 2100), [(255, 226, 140, .75), (255, 180, 90, .10)]), blur=26)
        g = np.random.default_rng(3)
        for k in range(26): x, y = g.uniform(-300, 1380), g.uniform(1475, 1900); w_ = g.uniform(50, 190); trazo(c, [(x, y), (x + w_ * .5, y + g.uniform(-6, 9)), (x + w_, y)], 6, (70, 26, 34), .55)
        gol = ((236, False), (846, True)); L = q["lado"]
        for x, cn in gol:
            pl = -L; px = x + pl * 95      # pie que acaba de caer
            for k in range(7): a_ = math.pi * (k + .5) / 3.5 + .3 * math.sin(k * 7 + q["n"]); l = (150 + 70 * math.sin(k * 3 + q["n"])) * min(1, q["u"] * 9 + .15); trazo(c, [(px, suelo + 6, 1), (px + l * .5 * math.cos(a_), suelo + 6 + l * .16 * math.sin(a_) + 6, 1), (px + l * math.cos(a_), suelo + 6 + l * .30 * math.sin(a_), 1)], 13, (44, 14, 26), max(0, 1 - q["u"] * .8), ini=1, fin=0.)
            pinta(c, elipse(x, suelo + 8, 270, 34), (40, 10, 20), a=.62, blur=12)
        for x, cn in gol:
            c.saveLayer(None, None)
            with en(c, x, oy, 0, S): golem_pie(c, t, GIRO4(t) if cn else 0, 1, cn=cn, mira=(-.25 if cn else MIRA_A(t - 1.95) * .8 + .1, 0))
            # contraluz: sombra general y canto encendido del lado del sol
            pinta(c, camino([(x - 700, -200), (x + 700, -200), (x + 700, 2200), (x - 700, 2200)]), sh=lineal((0, oy - 200), (0, suelo), [(60, 20, 50, .0), (60, 20, 50, .05), (50, 14, 44, .30)]), modo=skia.BlendMode.kSrcATop)
            c.restore()
            polvo(c, x - L * 95, suelo + 4, (t - q["n"] * P + .04) / .46, 1.25, q["n"] * 3 + int(cn)); piedras(c, x - L * 95, suelo, (t - q["n"] * P + .02) / .55 * .98, q["n"] * 5 + int(cn), 9, .8)
        c.restore(); motas(c, t, 90, (255, 214, 120), 5)
    else:
        # todo el grupo es rígido, como en el reel: solo se mueve la cámara
        x, y, s = HEROE(t); z = s / .78 * .95; X, Y = 385 + (x - .328) * W * .82, 620 + (y - .2) * W * .8; q = math.sin(t * math.pi / .6); ch = imp(13.68, 6, t); sep = 96 * (1 - lis(13.40, 13.68, t)) * lis(12.6, 13.0, t); X += 12 * ch * math.sin(t * 60); Y += 12 * ch * math.cos(t * 47)
        pon_fondo(c, "rosa", max(-190, min(190, (X - 400) * .30)), 30 + (z - 1) * 60, 1.12 + .22 * (z - 1)); rayos(c, 1180, 200, 135, 11, (255, 246, 180), .40, t); lineas(c, .55 * ch, (255, 250, 226), t, 620)
        c.save(); c.translate(X, Y); c.scale(z, z); c.translate(-390, -600)
        pinta(c, elipse(900, 700, 560, 760), (255, 240, 170), a=.42, blur=90)
        # al alejarse la cámara, China retrocede el último palmo y chocan las espaldas
        with en(c, 24 + sep, .30 * sep, .03 * sep): final_china(c, t, q)
        with en(c, -.25 * sep - 5 * ch, 0, 0): final_heroe(c, t, q)
        if 0 <= (u := (t - 13.68) / .5) < 1: piedras(c, 700, 1010, u, 3, 14, .8)
        for k in range(26):      # ascuas que suben
            a_, b_, d_ = [(math.sin(k * 12.9898 + m * 78.233) * 43758.5453) % 1 for m in range(3)]; v = (t * (.25 + .3 * a_) + b_) % 1; r_ = (3 + 7 * d_) * math.sin(math.pi * v); X_ = 1180 * d_ - 40 + 60 * math.sin(t * 2 + k); Y_ = 1980 - 1700 * v; pinta(c, elipse(X_, Y_, r_, r_, n=10), (255, 232, 140), a=.9); pinta(c, elipse(X_, Y_, r_ * 3, r_ * 3, n=12), (255, 190, 90), a=.25)
        c.restore(); motas(c, t, 80, (255, 250, 210), 8)
def capa_(i, t, esc):
    w, h = int(W * esc), int(H * esc); s = skia.Surface(w, h); c = s.getCanvas(); c.scale(esc, esc); dibuja(c, i, t); return np.array(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[..., :3].astype(np.float32)
def lente(a, k):
    """encoge el centro y estira los bordes, con estela radial"""
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); cx, cy = w * .5, h * .47; dx, dy = x - cx, y - cy; R = np.hypot(dx, dy) / (w * .6); o = 0
    for q in (.72, .86, 1.): f = (1 + k * q) / (1 + k * q * R); o = o + cv2.remap(a, cx + dx * f, cy + dy * f, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o / 3
def cuadro(t, esc=1.):
    w, h = int(W * esc), int(H * esc); m = MEZCLA(t)
    if m < 1: a = capa_(0, t, esc); a = a if m <= 0 else a * (1 - m) + capa_(1, t, esc) * m
    else: a = capa_(max(1, plano(t)), t, esc)
    if (k := LENTE(t)) > .01 and t < 7.4: a = lente(a, k)
    if (b := BORROSO(t)) * w > 2:
        n = int(b * w) | 1
        for _ in range(2): a = cv2.blur(a, (max(3, int(n * .7) | 1), 1), borderType=cv2.BORDER_REFLECT)
    q = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q1 = np.clip(q - 176, 0, 255); br = cv2.GaussianBlur(q1, (0, 0), 7 * esc) * .30 + cv2.GaussianBlur(q1, (0, 0), 30 * esc) * .42; g = BRILLO(t)
    if g > .01: br = br + cv2.GaussianBlur(np.clip(q - 90, 0, 255), (0, 0), 34 * esc) * 2.6 * g
    a = a + cv2.resize(br, (w, h), interpolation=cv2.INTER_LINEAR); y, x = np.ogrid[:h, :w]; e = LUZ(t)
    if t < 4.1: a = a * .90 + np.array((90, 40, 120), np.float32) * .10
    v = np.clip(((x / w - .5) ** 2 * .9 + (y / h - .5) ** 2 * 1.05 - .16) / .42, 0, 1)[..., None]; a = a * (1 - .42 * v * (1 - min(1, 2.5 * e)))
    if e > .005:
        a = a * (1 + 6 * e) + 255 * e ** 4
        if 11.1 < t < 11.5: a = a + 330 * lis(11.12, 11.24, t) * np.exp(-((x / w - .76) ** 2 / .05 + (y / h - .42) ** 2 / .05))[..., None]
    if 9.58 < t < 9.95: a = a + (np.array((255, 236, 214), np.float32) - a) * .24 * (1 - lis(9.59, 9.93, t))
    a = np.minimum(a, 255); a = a * lis(-.02, .42, t); r = np.random.default_rng(int(t * 24)); a = a + cv2.resize(r.normal(0, 3.2, (h // 2, w // 2)).astype(np.float32), (w, h))[..., None]; return np.clip(a, 0, 255).astype(np.uint8)
