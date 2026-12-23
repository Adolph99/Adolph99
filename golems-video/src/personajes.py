"""Personajes: cuerpo de manga y cabeza esférica con la bandera."""
from tinta import *
NEG, ORO_, HIERRO, GUANTE = (38, 33, 46), (232, 178, 52), (150, 160, 170), (206, 200, 196)
S1, S2 = (70, 58, 110, .42), (30, 20, 50, .55)
def grab(f):
    """guarda el dibujo fijo como vectores: después se repinta a cualquier tamaño sin volver a calcularlo"""
    @functools.lru_cache(None)
    def g(*a, **k):
        r = skia.PictureRecorder(); f(r.beginRecording(skia.Rect(-3000, -3000, 3000, 3000)), *a, **k); return r.finishRecordingAsPicture()
    return lambda c, *a, **k: c.drawPicture(g(*a, **k))
class en:
    """traslada, gira y escala mientras dura el bloque"""
    def __init__(s, c, x=0, y=0, rot=0., esc=1., ey=None): s.c, s.v = c, (x, y, rot, esc, ey)
    def __enter__(s): s.c.save(); x, y, r, e, ey = s.v; s.c.translate(x, y); s.c.rotate(r); s.c.scale(e, e if ey is None else ey)
    def __exit__(s, *a): s.c.restore()

# ---------- cara ----------
def ojo(c, x, y, w, lado=1, furia=.5, iris=(60, 150, 70), pup=.5, mira=(0, 0), ab=1., h=None, brillo=0.):
    """lado = +1 si la nariz queda a la derecha del ojo"""
    h = w * .62 if h is None else h; f = furia * h * .55; L = lado
    with en(c, x, y):
        c.scale(L, 1); T = [(-w * .52, -h * .42 + f * -.35), (-w * .1, -h * .50 + f * .25), (w * .46, -h * .24 + f)]; I = [(w * .50, h * .10 + f * .5), (w * .16, h * .46), (-w * .30, h * .42), (-w * .54, h * .02)]
        if ab < .12: trazo(c, [(-w * .52, h * .05), (-w * .05, h * .30), (w * .48, h * .16 + f * .2)], w * .10, ini=.5, fin=.3); trazo(c, [(-w * .36, h * .40), (0, h * .50), (w * .3, h * .40)], w * .035); return
        if ab < 1: T = [(a, b + (h * .30 - b) * (1 - ab)) for a, b in T]
        D = curva([(*T[0], 1), T[1], (*T[2], 1), *I], True, 3.); P = camino(D); pinta(c, P, (252, 250, 246)); c.save(); c.clipPath(P, doAntiAlias=True); r = h * .46; mx, my = mira[0] * w * .22 * L, mira[1] * h * .2 + f * .22
        if pup < .3: r *= .62
        pinta(c, elipse(mx, my, r, r), sh=radial((mx, my + r * .5), r * 1.5, [mezcla(iris, (255, 255, 255), .45), iris, mezcla(iris, (0, 0, 0), .6)])); trazo(c, elipse(mx, my, r, r), w * .035, cerrada=True, densa=True); pinta(c, elipse(mx, my, r * pup, r * pup * 1.15), TINTA); pinta(c, elipse(mx - r * .36 * L, my - r * .38, r * .26, r * .22), (255, 255, 255)); pinta(c, elipse(mx + r * .34 * L, my + r * .42, r * .12, r * .10), (255, 255, 255), a=.85)
        pinta(c, curva([(-w * .6, -h), (w * .6, -h), (w * .5, T[2][1] + h * .22), (-w * .1, T[1][1] + h * .20), (-w * .55, T[0][1] + h * .20)], True), (90, 80, 130), a=.45); c.restore()
        if brillo: pinta(c, elipse(mx, my, r * 1.2, r * 1.2), iris, a=.6 * brillo, blur=r * .5, modo=SUMA)
        trazo(c, [(T[0][0] - w * .10, T[0][1] + h * .16), *T, (w * .52, T[2][1] + h * .16)], w * .145, ini=.35, fin=.35); trazo(c, [(w * .42, h * .26 + f * .2), (w * .10, h * .48), (-w * .34, h * .43)], w * .05, ini=.2, fin=.2); trazo(c, [(w * .34, h * .56), (0, h * .70), (-w * .25, h * .64)], w * .028, a=.8)
def ceja(c, x, y, w, g, lado=1, furia=.5, col=TINTA, pelo=True):
    with en(c, x, y):
        c.scale(lado, 1); f = furia * w * .36; P = [(-w * .60, -f * .55, 1), (-w * .22, -g * .75 - f * .2), (w * .2, -g * .6 + f * .35), (w * .56, f * .9 - g * .3, 1), (w * .50, f * .9 + g * .62, 1), (w * .1, g * .45 + f * .30), (-w * .25, g * .20 - f * .1)]
        if pelo: P[1:1] = [(-w * .50, -g * .75 - f * .5, 1), (-w * .44, -g * .25 - f * .5, 1), (-w * .34, -g * 1.05 - f * .35, 1), (-w * .28, -g * .5 - f * .3, 1)]
        pinta(c, curva(P, True, 3.), col); trazo(c, curva(P, True, 3.), g * .16, cerrada=True, densa=True)
def boca(c, x, y, w, tipo="grita", k=1., rot=0.):
    with en(c, x, y, rot):
        if tipo == "grita":
            h = w * (.35 + .42 * k); D = [(-w * .52, -h * .32, 1), (-w * .1, -h * .44), (w * .50, -h * .50, 1), (w * .46, h * .15), (w * .14, h * .52), (-w * .30, h * .46), (-w * .50, h * .1)]
            def int_(c): pinta(c, elipse(w * .02, h * .50, w * .30, h * .34, -6), (206, 72, 82)); trazo(c, [(w * .0, h * .28), (w * .03, h * .5)], w * .02); pinta(c, curva([(-w * .6, -h * .6), (w * .6, -h * .7), (w * .52, -h * .20), (0, -h * .10), (-w * .52, -h * .04)], True), (250, 247, 240)); trazo(c, [(-w * .52, -h * .05), (0, -h * .11), (w * .52, -h * .21)], w * .022); [trazo(c, [(q * w, -h * .5), (q * w * .98, -h * .1)], w * .014, a=.6) for q in (-.3, -.1, .12, .33)]; pinta(c, curva([(-w * .34, h * .56, 1), (-w * .26, h * .30), (-w * .16, h * .52, 1)], True), (250, 247, 240)); pinta(c, curva([(w * .20, h * .56, 1), (w * .29, h * .24), (w * .38, h * .4, 1)], True), (250, 247, 240))
            forma(c, D, (96, 18, 32), w * .055, dentro=int_); trazo(c, [(-w * .62, -h * .52), (-w * .70, -h * .1), (-w * .60, h * .3)], w * .03, a=.8)
        elif tipo == "dientes":
            h = w * .40; D = [(-w * .52, -h * .15, 1), (-w * .2, -h * .42), (w * .25, -h * .40), (w * .54, -h * .28, 1), (w * .46, h * .32), (w * .1, h * .48), (-w * .34, h * .44)]
            def int_(c): [trazo(c, [(q * w, -h * .6), (q * w * .96, h * .6)], w * .022) for q in (-.36, -.2, -.04, .13, .30, .43)]; trazo(c, [(-w * .55, h * .04), (0, h * .02), (w * .55, -h * .02)], w * .03)
            forma(c, D, (250, 247, 240), w * .06, sombras=[([(-w * .6, h * .2), (w * .6, h * .1), (w * .6, h), (-w * .6, h)], (120, 110, 160, .35))], dentro=int_); trazo(c, [(-w * .58, -h * .5), (-w * .68, 0), (-w * .58, h * .4)], w * .035); trazo(c, [(w * .60, -h * .6), (w * .70, -h * .1), (w * .60, h * .3)], w * .035)
        elif tipo == "sonrisa":      # de media sonrisa cerrada a sonrisa enseñando los dientes
            if k < .15: trazo(c, [(-w * .50, -w * .12), (-w * .40, w * .04), (-w * .05, w * .14), (w * .28, w * .08)], w * .055, ini=.4, fin=.1); trazo(c, [(-w * .60, -w * .16), (-w * .50, -w * .10), (-w * .46, -w * .20)], w * .04); return
            h = w * .46 * k; D = [(-w * .56, -h * .62, 1), (-w * .1, -h * .10), (w * .46, -h * .22, 1), (w * .30, h * .34), (-w * .06, h * .56), (-w * .40, h * .22)]
            def int_(c): [trazo(c, [(q * w, -h * .5), (q * w * .9, h * .7)], w * .012, a=.55) for q in (-.34, -.18, -.02, .14, .28)]
            forma(c, D, (252, 250, 245), w * .055, sombras=[([(-w * .6, h * .3), (0, h * .28), (w * .6, 0), (w * .5, h), (-w * .5, h)], (120, 110, 160, .30))], dentro=int_); trazo(c, [(-w * .64, -h * .78), (-w * .54, -h * .60), (-w * .52, -h * .86)], w * .045)
def ceño(c, w, g, col=(40, 38, 62)):
    """la ceja única y maciza del golem"""
    forma(c, [(-w, -g * 1.15, 1), (-w * .55, -g * .75), (0, g * .55), (w * .55, -g * .75), (w, -g * 1.15, 1), (w * 1.02, -g * .1, 1), (w * .5, g * .35), (0, g * 1.55, 1), (-w * .5, g * .35), (-w * 1.02, -g * .1, 1)], col, g * .20, sombras=[([(-w, g * .1), (0, g * 1.0), (w, g * .1), (w, g * 2), (-w, g * 2)], (10, 5, 20, .5))])

# ---------- piezas ----------
def estrella(c, x, y, r, col=(255, 214, 80), rot=0.): forma(c, [(x + (r if i % 2 == 0 else r * .46) * math.sin(i * math.pi / 5 + rot), y - (r if i % 2 == 0 else r * .46) * math.cos(i * math.pi / 5 + rot), 1) for i in range(10)], col, r * .16, sombras=[([(x, y - r), (x + r * 1.2, y - r), (x + r * 1.2, y + r * 1.2), (x, y + r * 1.2)], (200, 110, 30, .5))])
def grieta(c, pts, w=6): trazo(c, [(*p, 1) for p in pts], w, ini=.9, fin=0.)

# ---------- la marcha ----------
from tiempos import CUERPO4
PULSO = .6
def paso(t):
    """la zancada: el pie sube, aguanta arriba y se estampa en el cuadro exacto en que suena el bajo (u = 0)"""
    b = t / PULSO; n = math.floor(b + 1e-6); u = max(0., b - n); L = 1 if n % 2 == 0 else -1; a = max(0., min(1., (u - .16) / .36)); a = a * a * (3 - 2 * a) - max(0., (u - .80) / .20) ** 2
    return dict(y=(CUERPO4(t) - .553) / .02, lado=L, pie=a, peso=-L * math.sin(math.pi * u), u=u, n=n)
def golpe(t, f=1.):
    """sacudida de cada pisada: máxima en el cuadro del bajo y se apaga antes del siguiente. x, y, giro, zoom, e"""
    b = t / PULSO; n = math.floor(b + 1e-6); s = max(0., b - n) * PULSO; e = f * math.exp(-6.2 * s); l = 1 if n % 2 == 0 else -1
    return dict(x=l * 15 * e * math.sin(47 * s + .6), y=36 * e * math.cos(52 * s), giro=l * .62 * e * math.cos(39 * s), zoom=.034 * f * math.exp(-10 * s), e=e, s=s, n=n)
def gravilla(c, g, sem=0, n=22, y0=-60):
    """arenilla y cascotes que se desprenden de arriba con el temblor"""
    r = np.random.default_rng(g["n"] * 7 + sem)
    for i in range(n):
        x, v, k, w = r.uniform(-20, 1100), r.uniform(500, 1300), r.uniform(.25, 1) ** 2, r.uniform(-8, 8); s = g["s"]; y = y0 + r.uniform(0, 500) + v * s + 1300 * s * s; R = 5 + 17 * k; a = min(1, s * 14) * max(0, 1 - s / .56)
        D = [(x + R * math.cos(j * 1.2566 + w * s + i) * (1 + .25 * math.sin(j * 5 + i)), y + R * math.sin(j * 1.2566 + w * s + i)) for j in range(5)]; pinta(c, [(X + (X - x) * 4.5 / R, Y + (Y - y) * 4.5 / R) for X, Y in D], TINTA, a=a); pinta(c, D, (140, 128, 120), a=a)
def piedras(c, x, y, u, sem=0, n=9, s=1.):
    """guijarros que saltan del suelo con la pisada"""
    if not 0 <= u < 1: return
    r = np.random.default_rng(sem)
    for i in range(n):
        vx, vy, k, w, f = r.uniform(-1, 1), r.uniform(.45, 1), r.uniform(.5, 1), r.uniform(-9, 9), r.uniform(0, 6); X = x + (vx * 150 + vx * 210 * u) * s; Y = y - (vy * 700 * u - 700 * u * u) * s
        if Y > y - 14: continue
        R = 22 * k * s; forma(c, [(X + R * (1 + .25 * math.sin(j * 5 + f)) * math.cos(j * 1.2566 + w * u + f), Y + R * (.8 + .2 * math.cos(j * 3 + f)) * math.sin(j * 1.2566 + w * u + f), 1) for j in range(5)], (120, 66, 52), 5, sombras=[([(X, Y - R * 2), (X + R * 2, Y - R * 2), (X + R * 2, Y + R * 2), (X, Y + R * 2)], S2)])
def polvo(c, x, y, u, s=1., sem=0, col=(255, 206, 140)):
    """nube de polvo entintada que sale del pie al pisar; u = 0…1"""
    if not 0 <= u < 1: return
    r = np.random.default_rng(sem); k = 1 - (1 - u) ** 3; N = []; a = 1 - u ** 2.2
    for d in (-1, 1):
        for m in range(8):
            f = m / 7; R = (20 + 30 * k) * (1.25 - .75 * f) * r.uniform(.8, 1.2) * (1 - .5 * u ** 3) * s; N.append((x + d * (20 + (60 + 190 * k) * f + 40 * k) * s, y - (8 + (22 + 50 * k) * r.uniform(.1, 1) * (1 - .6 * f)) * s, R))
    c.saveLayerAlpha(None, int(255 * a))
    for X, Y, R in N: pinta(c, elipse(X, Y, R * 1.2 + 6 * s, R + 6 * s, 0, 26), (84, 36, 34))
    for X, Y, R in N: pinta(c, elipse(X, Y, R * 1.2, R, 0, 26), (222, 146, 92))
    for X, Y, R in N: pinta(c, elipse(X - R * .1, Y - R * .26, R * .98, R * .70, 0, 26), (255, 212, 146))
    c.restore()
