"""«Golems»: los cinco planos del edit, movidos con las curvas medidas en el reel (tiempos.py)."""
from personajes import *
from fondos import *
from europa import *
from tiempos import *
W, H = 1080, 1920; P = .6; B = lambda n: n * P
def sal(a, b, t): x = max(0., min(1., (t - a) / (b - a))); return 1 - (1 - x) ** 4           # entra rápido y se posa
def imp(a, k, t): return math.exp(-(t - a) * k) if t >= a else 0.
def li(a, b, k): return a + (b - a) * k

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
# ---------- planos ----------
def plano(t): return max(0, sum(t >= q - 1e-6 for q in CORTES) - 1)
K = W / 980      # todo se dibuja en el cuadro del reel (980 de ancho) y se lleva a la pantalla vertical
def dibuja(c, i, t):
    if i == 0:
        k = ALEJA(t); z = 1.19 - .19 * k; dx, tr = JEFE_X(t) * 980 / z, TROPA_X(t) * 980; hx, hy = li(.585, .678, k) * W, 470 + (li(.375, .495, k) + DERIVA1(t)) * W; bo = lambda f, a=3: a * math.sin(t * 2 * math.pi / 1.2 + f)
        kb = li(1.12, 1.0, k); pon(c, "aldea", li(310, 215, min(1, max(0, t / 1.2))) - 70 * k, li(1250, 860, k) - 430 - DERIVA1(t) * 330, W / 980 * kb); rayos(c, -40, 380, 52, 8, (255, 190, 200), .30 * k, t)
        c.save(); c.translate(hx, hy); c.scale(K * z, K * z); c.translate(-664, -484)
        with en(c, tr * .9, 0): masa(c)
        with en(c, (VUELA_X(t) - .225) * 980, 0):
            with en(c, 418, 92 + 9 * math.sin(t * 5.2), 0, .62): espiritu(c, t, "es", (206, 60, 74))
        with en(c, tr * .95, bo(1)): hachero(c, t)
        with en(c, tr * .55, bo(2)):
            frances(c, t)
        with en(c, tr * .32, 0):
            with en(c, 806, 232 + 10 * math.sin(t * 4.4 + 1), 0, 1.12): espiritu(c, t, "it", (214, 70, 92), 2)
        with en(c, tr * .85, bo(0)): bestia(c)
        with en(c, tr * .8, bo(0)): ballestero(c, t)
        with en(c, dx, 0): jefe(c, t, dict(grito=.80 + .20 * math.sin(t * 15), brazo=-8 + 8 * k + JEFE_GIRO(t) * -.6, ojo=OJOS1(t), cab=1.2 * math.sin(t * 3), hy=2 * math.sin(t * 15)))
        if t > 1.7: molinillos(c, t, lis(1.7, 2.7, t))
        c.restore(); pinta(c, camino([(0, 1500), (W, 1500), (W, H), (0, H)]), sh=lineal((0, 1500), (0, H), [(40, 20, 50, 0), (40, 20, 50, .3)])); motas(c, t, 55, (255, 220, 230))
    elif i == 1:
        z = ZOOM2(t); s = lis(5.18, 5.72, t); ab = lis(5.32, 5.7, t); ri = lis(5.2, 5.34, t); kb = 1.02 + .4 * (z - .94)
        pon(c, "amarillo", 260 - 14 * (t - 4.1) + (kb - 1) * 400, 330 + (kb - 1) * 400, 1.08 * kb); rayos(c, 1120, 120, 128, 8, (255, 255, 200), .20, t)
        c.save(); c.translate(X2(t) * W, 1000); c.rotate(GIRO2(t)); c.scale(1.013 * z, 1.013 * z); c.translate(-520, -566)
        for e, a in ((0, .30), (46, .45), (96, .55)): pinta(c, [(272 + e, 290 + e), (740 - e, 290 + e), (740 - e, 760 - e), (272 + e, 760 - e)], (255, 255, 236), a=a, blur=3)
        latino(c, t, s, ab, ri); c.restore(); motas(c, t, 50, (255, 255, 220), 3)
    elif i == 2:
        # el primer golem mira de reojo, la cámara corre al segundo y este ladea la cabeza
        D = 1300; pa = PANEO3(t); cu = (CUERPO3(t) - .80) * W; ca = (CABEZA3(t) - .435) * W; ba = math.sin((t - 7.93) * math.pi / .6); g = golpe(t, 1.15 if t > 7.79 else 0.); hu = 34 * (t > 7.79) * math.exp(-8 * g["s"]) * math.cos(22 * g["s"]); cu += hu; ca += hu * 1.3
        pon(c, "naranja", 80 + 240 * pa - g["x"] * .4, 150 - g["y"] * .4, 1.12 + g["zoom"])
        c.save(); c.translate(540 + g["x"], 960 + g["y"]); c.rotate(g["giro"]); c.scale(1.012 + g["zoom"], 1.012 + g["zoom"]); c.translate(-540, -960)
        for m in (1, 0):
            if (m == 0 and pa > .97) or (m == 1 and pa < .01): continue
            x = 540 + D * m - D * pa
            with en(c, x + 6 * ba, 1190 + cu, .5 * ba): busto(c, m == 1)
            with en(c, x + 8 * ba, 944 + ca, (GIRO3(t) if m else 0) - .5 * ba): cara_golem(c, 268, t, "cn" if m else "us", MIRA_B(t) if m else MIRA_A(t))
        c.restore(); g["e"] and gravilla(c, g, 3, 16)
        motas(c, t, 40, (255, 226, 150), 5)
    elif i == 3:
        # los dos de frente, un paso por pulso: el cuerpo sube, el pie cae con el golpe y la cámara tiembla
        q = paso(t); g = golpe(t); av = sum(sal(B(n) - .10, B(n) + .26, t) for n in (17, 18)); z = (1 + .4 * (ZOOM4(t) - 1)) * (1 + .018 * av + .012 * (t - 9.59) + g["zoom"]); kb = 1 + .35 * (z - 1)
        pon(c, "naranja", 210 + 300 * (kb - 1) - g["x"] * .4, 60 + 300 * (kb - 1) - g["y"] * .4, 1.05 * kb); S, oy = 1.05, 850; suelo = oy + 698 * S
        c.save(); c.translate(540 + g["x"], 960 + g["y"]); c.rotate(g["giro"]); c.scale(z, z); c.translate(-540, -960)
        c.drawImageRect(fondo("bosque"), skia.Rect(210, 0, 1290, 1300), skia.Rect(-120, 860 - 34 * g["e"] * math.sin(24 * g["s"]), 1200, 860 + 1588), skia.SamplingOptions(skia.FilterMode.kLinear))
        pinta(c, elipse(540, 1180, 150, 620), (255, 226, 96), a=.75, blur=60); pinta(c, camino([(508, 760), (572, 760), (596, 1660), (484, 1660)]), (255, 250, 190), a=.85, blur=30); pinta(c, elipse(555, 1690, 520, 60), (255, 214, 110), a=.5, blur=40)
        L = q["lado"]; gol = ((289, False), (786, True)); dy = (CUERPO4(t) - .553) * 720 * 1.35 + 15 * math.exp(-9 * g["s"]) * math.cos(24 * g["s"])
        for x, cn in gol:
            px = x + 5 - L * 66 * S
            pinta(c, elipse(x, suelo + 4, 180, 22), (40, 14, 16), a=.6, blur=10)
            # anillo de choque a ras de suelo y grietas; las de los pasos anteriores se quedan
            o = min(1, g["s"] / .34); R_ = 70 + 420 * (1 - (1 - o) ** 2)
            for w_, k_, a in ((30, (90, 36, 30), .55), (16, (255, 236, 176), .95)): o < 1 and c.drawOval(skia.Rect(px - R_, suelo + 8 - R_ * .17, px + R_, suelo + 8 + R_ * .17), skia.Paint(Color=rgb(k_, a * (1 - o)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w_ * (1 - .7 * o)))
            for m_ in range(16, q["n"]):
                lx = x + 5 + (1 if m_ % 2 else -1) * -66 * S
                for k in range(9): a_ = 2 * math.pi * (k + .5) / 9 + .3 * math.sin(k * 7 + m_); l = 150 + 60 * math.sin(k * 3 + m_); trazo(c, [(lx, suelo + 6, 1), (lx + l * .5 * math.cos(a_), suelo + 11 + l * .16 * math.sin(a_), 1), (lx + l * math.cos(a_), suelo + 6 + l * .30 * math.sin(a_), 1)], 8, (44, 14, 26), .7, ini=1, fin=0.)
            for k in range(11): a_ = 2 * math.pi * (k + .5) / 11 + .3 * math.sin(k * 7 + q["n"]); l = (190 + 80 * math.sin(k * 3 + q["n"])) * min(1, q["u"] * 7 + .35); trazo(c, [(px, suelo + 6, 1), (px + l * .5 * math.cos(a_), suelo + 6 + l * .16 * math.sin(a_) + 5, 1), (px + l * math.cos(a_), suelo + 6 + l * .30 * math.sin(a_), 1)], 12, (44, 14, 26), ini=1, fin=0.)
        for x, cn in gol:
            with en(c, x, oy, 0, S): golem(c, t, q, dy, dy * 1.25, GIRO4(t) if cn else 0, cn, -.2 if cn else MIRA_A(t - 1.95) * .8 + .1)
            polvo(c, x + 5 - L * 66 * S, suelo + 4, (t - q["n"] * P + .035) / .54, 1.2, q["n"] * 3 + int(cn)); piedras(c, x - L * 66 * S, suelo, (t - q["n"] * P + .03) / .60, q["n"] * 5 + int(cn), 13, .85)
        c.restore(); gravilla(c, g, 5, 14); motas(c, t, 70, (255, 214, 120), 5)
    else:
        # todo el grupo es rígido, como en el reel: solo se mueve la cámara, y al final chocan las espaldas
        x, y, s = HEROE(t); z = s / .78 * K; X, Y = x * W, 430 + y * W; q = math.sin(t * math.pi / .6); ch = imp(13.68, 6, t); sep = 70 * (1 - lis(13.40, 13.68, t)) * lis(12.9, 13.2, t); X += 11 * ch * math.sin(t * 60); Y += 11 * ch * math.cos(t * 47); kb = 1.0 + .3 * (z / K - 1)
        pon(c, "rosa", max(0, min(360, 180 - (X - 354) * .22)), 210 + (kb - 1) * 420, 1.10 * kb); rayos(c, 1180, 260, 135, 10, (255, 246, 180), .34, t); lineas(c, .5 * ch, (255, 250, 226), t, 620)
        c.save(); c.translate(X, Y); c.scale(z, z); c.translate(-326, -208)
        pinta(c, elipse(1010, 420, 420, 620), (255, 244, 170), a=.42, blur=90)
        with en(c, sep - 24, .25 * sep): companero(c, t, q)
        with en(c, -4 * ch, 0): heroe(c, t, q)
        if 0 <= (u := (t - 13.68) / .5) < 1: piedras(c, 560, 700, u, 3, 12, .6)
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
    if 7.79 < t < 11.1:
        g = golpe(t); k = math.exp(-26 * g["s"]); n = int(.016 * h * k) | 1; n > 2 and (a := cv2.blur(a, (1, n), borderType=cv2.BORDER_REFLECT)) is None; a = a * (1 + .13 * math.exp(-13 * g["s"]))
    q = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA); q1 = np.clip(q - 176, 0, 255); br = cv2.GaussianBlur(q1, (0, 0), 7 * esc) * .30 + cv2.GaussianBlur(q1, (0, 0), 30 * esc) * .42; g = BRILLO(t)
    if g > .01: br = br + cv2.GaussianBlur(np.clip(q - 90, 0, 255), (0, 0), 34 * esc) * 2.6 * g
    a = a + cv2.resize(br, (w, h), interpolation=cv2.INTER_LINEAR); y, x = np.ogrid[:h, :w]; e = LUZ(t)
    if t < 4.1: a = np.clip((a - 118) * 1.10 + 112, 0, None)
    v = np.clip(((x / w - .5) ** 2 * .9 + (y / h - .5) ** 2 * 1.05 - .16) / .42, 0, 1)[..., None]; a = a * (1 - .42 * v * (1 - min(1, 2.5 * e)))
    if e > .005:
        a = a * (1 + 6 * e) + 255 * e ** 4
        if 11.1 < t < 11.5: a = a + 330 * lis(11.12, 11.24, t) * np.exp(-((x / w - .76) ** 2 / .05 + (y / h - .42) ** 2 / .05))[..., None]
    if 9.58 < t < 9.95: a = a + (np.array((255, 236, 214), np.float32) - a) * .24 * (1 - lis(9.59, 9.93, t))
    a = np.minimum(a, 255); a = a * lis(-.02, .42, t); r = np.random.default_rng(int(t * 24)); a = a + cv2.resize(r.normal(0, 3.2, (h // 2, w // 2)).astype(np.float32), (w, h))[..., None]; return np.clip(a, 0, 255).astype(np.uint8)
