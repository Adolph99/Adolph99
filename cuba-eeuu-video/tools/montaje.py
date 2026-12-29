"""Lista de planos y render. Uso: montaje.py ver t1 t2 ... | render [alto] [plano,plano] | unir salida.mp4 audio [alto crf]"""
import sys, os, json, math, hashlib, inspect, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor import *
HAB, CUBA = (-82.345, 23.135), (-79.2, 22.0)
PUERTO = (-82.337, 23.133)
P = []


def plano(ini):
    def d(fn): P.append((ini, fn)); return fn
    return d


# cada plano: fn(t, d, C) -> fotograma; t = segundos desde el inicio del plano, d = duración, C = clips abiertos
def V(C, f, ss, cred=None, t=0, **k):
    q = C.setdefault((f, ss), None) or C.__setitem__((f, ss), Clip(f, ss, **k)) or C[(f, ss)]
    b = q.cuadro()
    return credito(b, cred, ease(t / .4)) if cred else b


def gran(f, s, x, y, p, t, t0=0, col=BLA, **k):
    """Rótulo grande que entra con un golpe corto."""
    a = (t - t0) / .22
    if a <= 0: return f
    e = ease(a); im = texto(s, p, col, k.pop('w', 800), **k); z = 1.18 - .18 * e
    if z > 1.001: q = im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR)
    else: q = im
    return capa(f, q, x - q.width / 2, y - q.height / 2, min(1, e))


def pin(f, x, y, s, t, col=ROJ, dy=-70, p=34):
    if t <= 0: return f
    for i in range(2):
        r = ((t * .7 + i * .5) % 1); aro(f, x, y, 10 + 46 * r, col, 3, (1 - r) * .8)
    cv2.circle(f, (int(x), int(y)), 9, col[::-1], -1, cv2.LINE_AA)
    if s: pon(f, s, x, y + dy, p, ease(t / .35))
    return f


def distinto(f, x, y, t):
    e = ease(t / .25)
    for a, b in (((-46, -16), (46, -16)), ((-46, 16), (46, 16)), ((26, -46), (-26, 46))): cv2.line(f, (int(x + a[0]), int(y + a[1])), (int(x + a[0] + (b[0] - a[0]) * e), int(y + a[1] + (b[1] - a[1]) * e)), ROJ[::-1], 15, cv2.LINE_AA)


NASA = 'Satélite · NASA / Copernicus'


@plano(0)
def gancho(t, d, C):
    cam = viaje((-80.6, 23.3, 11.5), (PUERTO[0] + .006, PUERTO[1] - .002, .15), t / 3.5); f, g = mapa(*cam)
    if t > 2.2:
        for i in range(5):
            tt = t - 2.2 - i * .22
            if tt > 0: x, y = g(*PUERTO); aro(f, x, y, 20 + 230 * ease(tt / .9), ROJ, 6, max(0, 1 - tt / 1.0))
    credito(f, NASA)
    n = min(32, int(32 * ease(t / 1.3)))
    return gran(f, f'{n} BOMBAS', W / 2, 250, 150, t, .05) if t < 3.4 else f


@plano(3.5)
def nadie(t, d, C):
    f = foto('img/danos.png', 1.02 + .02 * t / d, .5, .5); credito(f, 'Instalación atacada en La Habana · 28 dic. 2026')
    if t > 1.95: f = gran(oscurece(f, 1 - .35 * ease((t - 1.95) / .3)), '0 MUERTOS', W / 2, 400, 170, t, 2.0); pon(f, 'según el gobierno cubano', W / 2, 520, 42, ease((t - 2.15) / .3))
    return f


@plano(6.75)
def calle(t, d, C): return V(C, 'nowthis.mp4', 25.2, '11 de julio de 2021 · Vídeo: NowThis', t, modo='cuatro', recorte='720:540:0:200')


@plano(11.4)
def once(t, d, C): return credito(foto('img/2021a.png', 1.03 + .02 * t / d, .5, .6), 'Protestas del 11J · 14ymedio (CC BY)')


@plano(13.55)
def unmuerto(t, d, C):
    f = oscurece(foto('img/2021b.png', 1.03, .5, .42), 1 - .45 * ease(t / .4)); credito(f, '11J, 2021 · Radio Viva 24 (CC BY)')
    return gran(f, '1 MUERTO', W / 2, 430, 190, t, .75, ROJ)


def mitad(f, a, lado, cx=.5, cy=.5, k=.55, t=9.):
    q = oscurece(encuadra(a, W // 2 - 3, H, 1.02, cx, cy), k); e = ease(t / .45); pega(f, q, (-(W // 2) * (1 - e)) if lado == 0 else W // 2 + 3 + (W // 2) * (1 - e), 0)


@plano(16.05)
def trampa1(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); mitad(f, img('img/danos.png'), 0, .3, t=t); mitad(f, img('img/2021a.png'), 1, .4, t=t)
    if t > .35:
        a = ease((t - .35) / .35); pon(f, '32 bombas', 480, 330, 56, a); pon(f, '0 muertos', 480, 440, 120, a, w=800); pon(f, 'Una protesta', 1440, 330, 56, a); pon(f, '1 muerto', 1440, 440, 120, a, w=800, col=ROJ)
    if t > 3.25: gran(f, '¿?', W / 2, 640, 210, t, 3.25, AMA)
    return f


@plano(22.6)
def fecha(t, d, C):
    a = img('sat/cuba_27.jpg'); f = oscurece(encuadra(a, z=1.5 + .06 * t / d, cx=.33, cy=.45), .8); credito(f, 'Satélite NOAA-20 · 27 de diciembre de 2026')
    return gran(f, '28 DIC 2026', W / 2, 440, 170, t, .5) if t > .5 else f


@plano(26.25)
def f35(t, d, C): return V(C, 'f35_noche.webm', 1.0, 'F-35 · Archivo, Fuerza Aérea de EE. UU.', t)


COSTA = [(-83.02, 23.0), (-82.75, 23.03), (-82.5, 23.085), (-82.36, 23.152), (-82.2, 23.18), (-81.95, 23.17), (-81.66, 23.16)]
AVI = [(-82.62, 23.462), (-82.50, 23.475), (-82.38, 23.475), (-82.26, 23.462)]


@plano(29.05)
def ruta(t, d, C):
    f, g = mapa(*viaje((-82.35, 23.245, .94), (-82.35, 23.252, .90), t / d)); f = oscurece(f, .86)
    if t > 1.75:
        e = suave((t - 1.75) / .9); L = [g(a, b + .19) for a, b in COSTA]; linea(f, L, AMA, 5, 1, 30, e); x, y = g(-82.76, 23.285)
        pon(f, 'Límite del espacio aéreo cubano (aprox.)', x, y - 40, 32, ease((t - 2.1) / .4), 'i', col=AMA)
    px, py = g(*PUERTO)
    for i, (lo, la) in enumerate(AVI):
        s = ease((t + .1 - i * .07) / .8); x, y = g(lo, la); y -= (1 - s) * 260; x += 60 * (1 - s) * (lo + 82.44) / .1
        tt = (t - .7 - i * .1) / 1.35
        if tt > 0:
            u = min(1, tt); c = ((x + px) / 2 + (x - px) * .25, (y + py) / 2 - 20); z = np.linspace(0, u, 30)[:, None]; B = (1 - z) ** 2 * np.float32([x, y + 40]) + 2 * z * (1 - z) * np.float32(c) + z ** 2 * np.float32([px, py])
            linea(f, B, ROJ, 4, .95); cv2.circle(f, tuple(int(v) for v in B[-1]), 8, BLA, -1, cv2.LINE_AA)
        jet(f, x, y, .85, math.pi + math.atan2(-(px - x), (py - y)) * .6, a=s)
    pon(f, '4 F-35', g(-82.13, 23.47)[0], g(-82.13, 23.47)[1], 54, ease((t - .4) / .4), 'i', w=800)
    if t > 1.9: pin(f, px, py, None, t - 1.9); pon(f, 'Puerto de La Habana', px + 40, py + 6, 34, ease((t - 1.9) / .35), 'i')
    return credito(f, 'Recreación sobre satélite · Copernicus')


@plano(33.65)
def astillero(t, d, C): return credito(foto('img/ast1.jpg', 1.08 + .03 * t / d, .5, .52), 'Astillero naval de La Habana · Imagen difundida por EE. UU.')


@plano(35.4)
def astillero2(t, d, C): return credito(foto('img/ast2.jpg', 1.08 + .03 * t / d, .5, .55), 'Astillero naval de La Habana · Imagen difundida por EE. UU.')


@plano(37.05)
def vacio(t, d, C):
    f = foto('img/fr_blk.png', 1.44 + .05 * t / d, .655, .46); credito(f, 'Flightradar24, 28 dic. 2026 · vía CiberCuba')
    return gran(f, 'Los vuelos rodean Cuba', W / 2, 800, 76, t, .45, caja=(10, 12, 16, 215), pad=(26, 8))


@plano(39.95)
def cochinos(t, d, C):
    if t < 1.75: f = V(C, 'n1961.mp4', 101, None, t, modo='cuatro')
    else: f = foto('img/brigadistas.jpg', 1.03 + .02 * t / d, .5, .4)
    credito(f, 'Bahía de Cochinos, 1961 · Archivo'); return gran(f, '1961', W / 2, 300, 190, t, .95)


hay = lambda f: os.path.exists(M + f)
INST = (4, 30, 50, 70)
CLAVES = ['El arma', 'La hora', 'El blanco']


@plano(43.45)
def claves(t, d, C):
    f, g = mapa(PUERTO[0] + .006, PUERTO[1] - .002, .15 + .012 * t / d); f = oscurece(f, .42); pon(f, '¿Por qué no hubo muertos?', W / 2, 330, 92, ease(t / .35), w=800)
    for i, c in enumerate(CLAVES):
        a = ease((t - 2.05 - i * .3) / .3)
        if a > 0: x = W / 2 + (i - 1) * 480; aro(f, x, 560, 62, AMA, 5, a); pon(f, str(i + 1), x, 558, 72, a, w=800, col=AMA); pon(f, c, x, 680, 52, a)
    return f


def etiqueta(f, n, t): return pon(f, f'{n} · {CLAVES[n - 1].upper()}', W - 40, 66, 38, ease(t / .35), 'd', w=800, col=NEG, caja=AMA + (255,), pad=(18, 8))


@plano(46.75)
def arma(t, d, C):
    if t < 1.75: return etiqueta(credito(foto('img/gbu_sdb3.jpg', 1.02 + .02 * t / d, .5, .3), 'Bombas GBU-39 bajo un F-15 · Archivo, Fuerza Aérea de EE. UU.'), 1, t)
    f = foto('img/gbu_f35_1.jpg', 1.02 + .02 * t / d, .5, .5); credito(f, 'Bombas GBU-39 y un F-35 neerlandés · Archivo (CC0)')
    if t > 1.7: gran(f, 'GBU-39', 420, 760, 110, t, 1.75); 
    if t > 3: pon(f, 'unos 110 kg', 420, 850, 50, ease((t - 3) / .3), col=AMA)
    return etiqueta(f, 1, t)


def cielo():
    g = np.linspace(0, 1, H)[:, None, None]; return (np.float32((58, 36, 20)) * (1 - g) + np.float32((110, 78, 52)) * g).repeat(W, 1).astype(np.uint8)


@plano(51.65)
def planeo(t, d, C):
    f = cielo(); S = 830; cv2.rectangle(f, (0, S), (W, H), (30, 24, 20), -1)
    r = np.random.RandomState(5); x = 1010
    while x < W:   # manzana de edificios; el blanco es el almacén
        w = r.randint(70, 120); h = r.randint(90, 230)
        if 1390 < x + w and x < 1560: x = 1560; continue
        cv2.rectangle(f, (x, S - h), (x + w, S), (66, 52, 44), -1)
        for yy in range(S - h + 16, S - 14, 30):
            for xx in range(x + 12, x + w - 14, 26): cv2.rectangle(f, (xx, yy), (xx + 9, yy + 12), (92, 140, 170) if r.rand() < .3 else (84, 68, 58), -1)
        x += w + 14
    hit = 3.35; bx, by = 1475, S - 62
    if t < hit: cv2.rectangle(f, (1396, S - 74), (1546, S), (80, 96, 200), -1); poli(f, [(1386, S - 74), (1471, S - 112), (1556, S - 74)], (170, 76, 62))
    jx = -80 + 300 * t; jy = 190
    if jx < W + 200: poli(f, np.float32([(70, 0), (40, -10), (-30, -13), (-62, -40), (-74, -40), (-64, -8), (-66, 6), (20, 10)]) * 1.15 + (jx + 330, jy), (205, 212, 220))
    u = (t - .45) / (hit - .45)
    pts = lambda z: ((1 - z) ** 2 * 440 + 2 * z * (1 - z) * 1230 + z ** 2 * bx, (1 - z) ** 2 * 212 + 2 * z * (1 - z) * 300 + z ** 2 * by)
    if u > 0:
        z = min(1, u); L = [pts(k) for k in np.linspace(0, z, 40)]; linea(f, L, AMA, 4, .9, 26)
        if u < 1:
            a, b = pts(z), pts(z + .01); an = math.atan2(b[1] - a[1], b[0] - a[0]); c, s = math.cos(an), math.sin(an); R2 = np.float32([[c, s], [-s, c]])
            poli(f, np.float32([(34, 0), (22, -6), (-30, -6), (-30, 6), (22, 6)]) @ R2 + a, BLA); poli(f, np.float32([(10, -4), (-18, -30), (-24, -30), (-8, -2)]) @ R2 + a, (210, 210, 210)); poli(f, np.float32([(-24, 0), (-40, -14), (-40, 14)]) @ R2 + a, (190, 190, 190))
    pon(f, 'Planea decenas de kilómetros', 640, 520, 46, ease((t - .8) / .4) * (1 - ease((t - 3.2) / .3)), col=AMA)
    if t >= hit:
        q = t - hit
        m = np.zeros((H, W), np.float32); hum = np.float32((96, 150, 214)) * (1 - .55 * ease(q / 1.4)) + 30
        for i in range(14):
            a = r.uniform(-3.0, -.14); v = r.uniform(60, 190); k = ease(q / .8); cv2.circle(m, (int(bx + v * k * math.cos(a) * .5), int(S - 20 + v * k * math.sin(a))), int(12 + 30 * k), 1, -1, cv2.LINE_AA)
        z = f[S - 340:S, 1180:1780]; m = cv2.GaussianBlur(m[S - 340:S, 1180:1780], (0, 0), 9)[..., None] * max(0, .95 - q / 2.6); z[:] = (z * (1 - m) + hum * m).astype(np.uint8)
        if q < .12: f = cv2.convertScaleAbs(f, alpha=1.4, beta=40)
        poli(f, [(1396, S), (1400, S - 40), (1430, S - 22), (1465, S - 48), (1500, S - 18), (1540, S - 36), (1546, S)], (52, 44, 40))
        if q > .5: a = ease((q - .5) / .3); cv2.rectangle(f, (1376, S - 270), (1566, S + 6), AMA[::-1], 4, cv2.LINE_AA) if a > .5 else 0; pon(f, 'Un edificio', 1471, S - 310, 44, a, col=AMA)
        if q > 1.9: pon(f, 'no la manzana entera', 1471, S - 400, 44, ease((q - 1.9) / .3))
    credito(f, 'Animación explicativa · no es a escala'); return etiqueta(f, 1, 9)


@plano(58.4)
def hora(t, d, C): return etiqueta(V(C, 'f35_noche.webm', 9.3, 'Despegue nocturno de F-35 · Archivo, Fuerza Aérea de EE. UU.', t), 2, t)


@plano(61.6)
def nubes(t, d, C):
    f, g = mapa(*viaje((-81.6, 23.3, 9), (-82.2, 23.2, 5.2), t / d), base='sat/cuba_27.jpg', habana=False); x, y = g(*HAB); pin(f, x, y, 'La Habana', t - .2)
    pon(f, 'Nubes sobre Cuba el día antes', W / 2, 200, 46, ease((t - .4) / .4)); return etiqueta(credito(f, 'Satélite NOAA-20 · 27 de diciembre de 2026'), 2, 9)


@plano(64.9)
def blanco(t, d, C):
    f, g = mapa(PUERTO[0] + .006, PUERTO[1] - .002, .15 - .02 * t / d); x, y = g(*PUERTO); pin(f, x, y, 'Puerto', t - .2, dy=-80); return etiqueta(credito(f, 'La Habana, 8 dic. 2026 · Satélite Sentinel-2'), 3, t)


def T(t, f, caja, n, rec, medio, trad=None, an=1400, marca=None, y=500, claro=True, t0=.45, fdo=None):
    L = lineas(f, caja, n); L = [L[i] for i in marca] if marca is not None else L
    return titular(t, f, rec, L, an, fdo, y, medio, trad, t0, claro)


@plano(67.2)
def esquirlas(t, d, C):
    if t < 1.0: return etiqueta(credito(foto('img/danos.png', 1.35 + .02 * t, .45, .55), 'Instalación atacada · 28 dic. 2026'), 3, 9)
    return T(t - 1.0, 'aj_esquirlas.png', (15, 543, 637, 73), 2, (0, 130, 660, 545), 'Al Jazeera · 29 dic. 2026', 'Ojo: vecinos cuentan que cayeron esquirlas en sus casas', 860, y=440, claro=False, t0=.15)


@plano(69.7)
def herido(t, d, C): return T(t, 'inf_herido.png', (16, 344, 953, 221), 4, (0, 300, 985, 380), 'Infobae · 29 dic. 2026', None, 1330, [0, 1], 470)


@plano(72.15)
def rubio(t, d, C): return V(C, 'trump.webm', 26.8, 'Marco Rubio, secretario de Estado · Vídeo: Casa Blanca', t)


@plano(79.2)
def fotos(t, d, C):
    f = np.full((H, W, 3), (24, 18, 15), np.uint8)
    for i, (n, x, y) in enumerate([('dron3', 500, 295), ('dron2', 1420, 295), ('dron1', 500, 695), ('ast2', 1420, 695)]):
        e = ease((t - i * .16) / .3)
        if e > 0: a = encuadra(img(f'img/{n}.jpg'), 880, 380, 1.03); g = f.copy(); pega(g, a, x - 440, y - 190 + 40 * (1 - e)); f = cv2.addWeighted(g, e, f, 1 - e, 0)
    return credito(f, 'Fotos difundidas por la Casa Blanca')


@plano(80.95)
def niega(t, d, C): return V(C, 'expulsa.webm', 60.0, 'Bruno Rodríguez, canciller de Cuba · Cubavisión Internacional', t)


@plano(87.15)
def quien(t, d, C): return T(t, 'tel.png', (60, 490, 828, 120), 3, (30, 425, 900, 300), 'Telemundo · 29 dic. 2026', None, 1500, [0, 1], 470, claro=False, t0=1.5)


@plano(90.25)
def corto(t, d, C):
    f = foto('img/dron1.jpg', 1.02 + .025 * t / d, .5, .5); return credito(f, 'Taller de drones en Cuba, según EE. UU. · Casa Blanca')


@plano(93.2)
def modelo(t, d, C):
    f = foto('img/dron3.jpg', 1.02 + .025 * t / d, .5, .55); credito(f, 'Foto: Casa Blanca'); pon(f, 'Se parece al Skywalker X8, un modelo comercial', W / 2, 200, 44, ease((t - .3) / .3))
    return gran(f, 'menos de 200 US$', W / 2, 330, 120, t, 2.2, AMA) if t > 2.2 else f


@plano(97.3)
def alcance(t, d, C):
    f, g = mapa(*viaje((-78.4, 21.6, 12.4), (-79.2, 22.2, 13.6), (t - 3.2) / 1.4)); f = oscurece(f, .92)
    gt, st, hb, fl = g(-75.13, 19.93), g(-76.0, 20.25), g(*HAB), g(-81.3, 24.95)
    pin(f, *gt, 'Base de Guantánamo (EE. UU.)', t - .2, AZU, dy=74); e = suave((t - .9) / .9)
    if e > 0: linea(f, [st, ((st[0] + gt[0]) / 2, st[1] - 26), gt], AMA, 5, 1, 0, e)
    if t > 1.9: pon(f, 'QUIZÁS', gt[0] + 175, gt[1] - 34, 58, ease((t - 1.9) / .25), w=800, col=AMA)
    if t > 3.9:
        pin(f, *hb, 'La Habana', t - 3.9, dy=60); e = suave((t - 4.0) / .8) * .5; linea(f, [hb, ((hb[0] + fl[0]) / 2 + 20, (hb[1] + fl[1]) / 2), fl], AMA, 5, 1, 22, e)
    if t > 4.8:
        pon(f, 'Florida', *g(-81.2, 26.5), 50, 1); x, y = g((HAB[0] - 81.3) / 2 - .03, (HAB[1] + 24.95) / 2)
        for s in (1, -1): cv2.line(f, (int(x - 26), int(y - 26 * s)), (int(x + 26), int(y + 26 * s)), ROJ[::-1], 10, cv2.LINE_AA)
        pon(f, 'NO', x + 95, y, 66, ease((t - 4.8) / .2), w=800, col=ROJ)
    return credito(f, 'Según expertos citados por la prensa · Satélite: NASA')


@plano(103.6)
def pruebas(t, d, C): return V(C, 'trump.webm', 15.6, 'Donald Trump · Vídeo: Casa Blanca', t)


@plano(107.15)
def noasunto(t, d, C): return V(C, 'trump.webm', .15, 'Donald Trump · Vídeo: Casa Blanca', t, recorte='2100:1181:1150:120')


TAN = np.float32([(-24, 10), (-26, 2), (-14, -1), (-12, -10), (6, -10), (8, -7), (32, -9), (32, -6), (8, -3), (10, -1), (24, 2), (22, 10)])


@functools.lru_cache(1)
def base_fuerzas():
    f = oscurece(cv2.GaussianBlur(mapa(*CUBA, 9)[0], (0, 0), 7), .3); return f


@plano(109.05)
def fuerzas(t, d, C):
    f = base_fuerzas().copy(); n = int(400 * suave((t - 1.5) / 1.8)); pon(f, 'CUBA', W / 2, 130, 60, ease(t / .3), w=800)
    for i in range(n): poli(f, TAN * .56 + (130 + (i % 25) * 38, 350 + (i // 25) * 26.5), (206, 196, 150))
    if t > 1.4: pon(f, f'{n}' if n < 400 else '~400', 590, 215, 100, 1, w=800, col=AMA); pon(f, 'tanques', 590, 292, 40, 1)
    if t > 3.9: pon(f, 'casi todos de diseño soviético, de hace más de 50 años', 590, 800, 32, ease((t - 3.9) / .3))
    if t > 6.4:
        m = min(8, int((t - 6.4) / .13) + 1); pon(f, str(m), 1480, 215, 100, 1, w=800, col=AMA); pon(f, 'aviones de combate', 1480, 292, 40, 1)
        for i in range(m): off = t > 8.4 + i * .14; jet(f, 1270 + (i % 4) * 140, 430 + (i // 4) * 190, 1.15, 0, (110, 110, 116) if off else (206, 196, 150), .55 if off else 1)
    if t > 8.6: pon(f, 'quizá ya ni vuelan', 1480, 760, 44, ease((t - 8.6) / .3), col=ROJ)
    return pon(f, 'Fuente: estimaciones del IISS citadas por la prensa', 44, 62, 26, 1, 'i', w=500)


@plano(119.8)
def enfrente(t, d, C): return V(C, 'f35_b61.webm', 1.7, 'F-35A en pruebas · Archivo, Departamento de Defensa de EE. UU.', t, recorte='1408:792:260:40')


@plano(121.55)
def cisterna(t, d, C):
    f = foto('img/fr_kc46.png', 1.0 + .02 * t / d, modo='caja', borde=96); f[880:] = oscurece(f[880:], .35)
    credito(f, 'Flightradar24, 28 dic. 2026 · vía América TeVé'); return pon(f, 'Avión cisterna KC-46 de EE. UU., junto a Cuba', W / 2, 868, 44, ease((t - .3) / .3), caja=(10, 12, 16, 225), pad=(20, 7))


@plano(123.4)
def vigilancia(t, d, C):
    z = 1.05 + .10 * suave(t / d); f = foto('img/fr_map.png', z, .56, .5); ih, iw = 630, 1200; s = W / iw * z; cx = min(max(.56 * iw, W / 2 / s), iw - W / 2 / s); cy = min(max(.5 * ih, H / 2 / s), ih - H / 2 / s)
    x, y = (1032 - cx) * s + W / 2, (553 - cy) * s + H / 2
    for i in range(2): q = (t * .8 + i * .5) % 1; aro(f, x, y, 34 + 70 * q, ROJ, 5, 1 - q)
    credito(f, 'Flightradar24, 28 dic. 2026 · vía CiberCuba'); return pon(f, 'Aeronave de vigilancia de la Marina de EE. UU.', W / 2, 180, 48, ease((t - .3) / .3), caja=(10, 12, 16, 225), pad=(22, 8))


@plano(125.55)
def opciones(t, d, C): return T(t, 'aj_opciones.png', (15, 486, 637, 104), 2, (0, 410, 660, 425), 'Al Jazeera', '«¿Luchar, someterse o rebelarse? Las opciones de Cuba»', 1050, y=450, t0=.35)


@plano(129.0)
def a1959(t, d, C): return credito(V(C, 'n1959.mp4', 125.8, None, t, modo='cuatro'), 'Noticiero, enero de 1959 · Archivo')


@plano(131.05)
def fidel(t, d, C):
    f = V(C, 'n1959.mp4', 13.0, 'Fidel Castro, 1959 · Archivo', t, modo='cuatro'); return gran(f, '1959', W / 2, 250, 170, t, .5) if .5 < t < 2.6 else f


@plano(134.95)
def capitolio(t, d, C): return V(C, 'n1959.mp4', 23.6, 'La Habana, 1959 · Archivo', t, modo='cuatro')


@plano(136.95)
def embargo(t, d, C):
    f = oscurece(V(C, 'n1959.mp4', 100, None, t, modo='cuatro'), .5); credito(f, 'Archivo, 1959'); e = suave((t - 1.2) / 1.6); a = int(1962 + 64 * e); pon(f, 'EMBARGO', W / 2, 300, 90, ease((t - 1) / .3), w=800)
    x0, x1 = 460, 1460; cv2.line(f, (x0, 560), (x1, 560), (120, 120, 120), 6, cv2.LINE_AA); cv2.line(f, (x0, 560), (int(x0 + (x1 - x0) * e), 560), ROJ[::-1], 10, cv2.LINE_AA); pon(f, '1962', x0, 620, 44, 1); pon(f, str(a), x0 + (x1 - x0) * e, 480, 80, 1, w=800, col=AMA); return f


@plano(141.05)
def misiles(t, d, C): return credito(foto('img/u2.jpg', 1.02 + .02 * t / d, .45, .5), 'Foto de un avión espía U-2 sobre Cuba, 1962')


@plano(142.7)
def obama(t, d, C): return credito(foto('img/obama.jpg', 1.03, .5, .55), 'La Habana, 2016 · Casa Blanca')


@plano(144.0)
def trumpatras(t, d, C): return V(C, 'trump.webm', 17.2, 'Donald Trump, 2026 · Casa Blanca', t)


@plano(145.8)
def petroleo(t, d, C):
    f, g = mapa(*viaje((-79.4, 21.9, 12.6), (-79.4, 21.9, 11.8), t / d)); f = oscurece(f, .85); e = suave((t - .5) / 1.2); c = g(-79.4, 21.8); n = int(72 * e)
    for i in range(n): a = i / 72 * 6.283 - 1.57 + t * .06; linea(f, [(c[0] + 760 * math.cos(a + q), c[1] + 330 * math.sin(a + q)) for q in (0, .045)], ROJ, 7)
    for i, (x0, y0) in enumerate([(-86.2, 20.3), (-73.2, 18.6)]):
        s = min(suave((t - .4) / 2.0), 1) * .55; a, b = g(x0, y0), g(-79.4, 21.8); x, y = a[0] + (b[0] - a[0]) * s * .55, a[1] + (b[1] - a[1]) * s * .55
        poli(f, np.float32([(-46, -6), (-40, 14), (38, 14), (50, -8), (20, -8), (20, -4), (-22, -4), (-22, -24), (-38, -24), (-38, -6)]) * (1 if i == 0 else 1) * ((1, 1) if i == 0 else (-1, 1)) + (x, y), BLA)
        if t > 2.0: pon(f, 'PETRÓLEO', x, y + 46, 28, ease((t - 2) / .3), col=AMA)
    pon(f, 'Bloqueo petrolero, 2026', W / 2, 180, 62, ease((t - .6) / .4), w=800); return credito(f, 'Recreación · Satélite: NASA')


@plano(150.8)
def apagon(t, d, C):
    f = encuadra(V(C, 'apagon.webm', .6, None, t), z=1.13, cx=.5, cy=.1)
    pon(f, 'Antes del apagón' if t < 2.1 else 'Durante el apagón · marzo de 2026', W / 2, 150, 54, 1, w=800, col=BLA if t < 2.1 else AMA); credito(f, 'Satélite VIIRS · CIRA / NOAA')
    if t > 3.3:
        a = ease((t - 3.3) / .35); f = oscurece(f, 1 - .5 * a)
        for i in range(4): x = W / 2 + (i - 1.5) * 190; c = (110, 110, 116) if i < 3 and t > 3.9 + i * .25 else BLA; o = f.copy(); cv2.rectangle(o, (int(x - 62), 380), (int(x + 62), 600), c[::-1], -1, cv2.LINE_AA); cv2.rectangle(o, (int(x - 46), 344), (int(x + 46), 380), tuple(int(v * .7) for v in c[::-1]), -1); cv2.line(o, (int(x), 440), (int(x), 540), ROJ[::-1] if c == BLA else (70, 70, 70), 18); cv2.line(o, (int(x - 50 + 0), 490), (int(x + 50), 490), ROJ[::-1] if c == BLA else (70, 70, 70), 18); f = cv2.addWeighted(o, a, f, 1 - a, 0)
        pon(f, 'Faltan 3 de cada 4 medicinas esenciales, según la ONU', W / 2, 700, 46, a)
    return f


@plano(156.65)
def defiende(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); mitad(f, V(C, 'trump.webm', 36.1, None, recorte='1920:2160:940:0', caja=(960, 1080)), 0, t=t, k=.85); mitad(f, V(C, 'expulsa.webm', 187, caja=(960, 1080)), 1, t=t, k=.85)
    pon(f, 'WASHINGTON', 480, 850, 64, ease((t - .3) / .3), w=800); pon(f, 'LA HABANA', 1440, 850, 64, ease((t - .3) / .3), w=800); return f


@plano(158.2)
def washington(t, d, C): return V(C, 'trump.webm', 36.0, 'Marco Rubio · Vídeo: Casa Blanca', t)


@plano(161.6)
def distancia(t, d, C):
    f, g = mapa(*viaje((-81.4, 23.9, 6.6), (-81.4, 23.9, 6.0), t / d)); a, b = g(-81.75, 23.17), g(-81.78, 24.55); pin(f, *a, None, t); pin(f, *b, None, t, AZU); pon(f, 'Cuba', a[0] - 90, a[1] + 26, 50, 1); pon(f, 'Cayo Hueso (Florida)', b[0] - 230, b[1] - 34, 44, 1)
    e = suave((t - .9) / .8); linea(f, [a, b], AMA, 6, 1, 26, e) if e > 0 else 0
    if t > 1.4: gran(f, 'menos de 150 km', (a[0] + b[0]) / 2 + 330, (a[1] + b[1]) / 2, 88, t, 1.4, AMA)
    return credito(f, 'Satélite: NASA Blue Marble')


@plano(165.2)
def habana(t, d, C): return V(C, 'expulsa.webm', 176, 'Bruno Rodríguez, canciller · Cubavisión Internacional', t)


@plano(170.65)
def vuelta(t, d, C):
    f = oscurece(foto('img/2021a.png', 1.03 + .02 * t / d, .5, .6), .7); credito(f, '14ymedio (CC BY)'); return gran(f, '11 JUL 2021', W / 2, 430, 170, t, .9)


@plano(173.6)
def miles(t, d, C): return V(C, 'nowthis.mp4', 17.2, 'Frente al Capitolio, 11J · Vídeo: NowThis', t, modo='cuatro', recorte='720:540:0:200')


@plano(177.2)
def miles2(t, d, C): return credito(foto('img/2021b.png', 1.03 + .02 * t / d, .5, .42), 'Protestas del 11J · Radio Viva 24 (CC BY)')


@plano(179.6)
def orden(t, d, C):
    if hay('vid/canel.webm'): f = V(C, 'canel.webm', CAN, 'Miguel Díaz-Canel · Imagen de 2026, Cubavisión', t); f = oscurece(f, 1 - .5 * ease((t - 2.6) / .4))
    else: f = np.full((H, W, 3), (24, 18, 15), np.uint8); pon(f, 'Miguel Díaz-Canel · 11 de julio de 2021, en televisión', W / 2, 290, 44, ease(t / .4))
    s = '«La orden de combate\nestá dada»'; return gran(f, s, W / 2, 500, 118, t, 2.75, AMA) if t > 2.75 else f


CAN = 60


@plano(184.6)
def guinera(t, d, C):
    f, g = mapa(*viaje((-82.36, 23.10, .30), (-82.375, 23.06, .12), t / 2.6)); x, y = g(-82.375, 23.056); f = oscurece(f, .9); pin(f, x, y, 'La Güinera', t - .9, p=52, dy=-90); return credito(f, 'La Habana · Satélite Sentinel-2')


@plano(188.3)
def diubis(t, d, C):
    f = np.full((H, W, 3), (18, 14, 12), np.uint8); pon(f, 'Diubis Laurencio Tejeda', W / 2, 450, 104, ease(t / .6), w=800); pon(f, '36 años', W / 2, 570, 56, ease((t - 1.7) / .5), col=AMA)
    e = suave((t - .3) / 1.2); cv2.line(f, (int(W / 2 - 300 * e), 640), (int(W / 2 + 300 * e), 640), (90, 90, 96), 2, cv2.LINE_AA); return f


@plano(191.85)
def cuenta(t, d, C):
    f = oscurece(foto('img/2021b.png', 1.1, .5, .42), .35); credito(f, '11J · Radio Viva 24 (CC BY)'); a = ease(t / .3); pon(f, '1', 620, 400, 260, a, w=800); pon(f, 'muerte reconocida\npor el gobierno', 620, 620, 46, a)
    a = ease((t - 2.5) / .3); pon(f, '5', 1300, 400, 260, a, w=800, col=ROJ); pon(f, 'según un grupo\nopositor', 1300, 620, 46, a); return f


@plano(196.4)
def presos(t, d, C):
    f = T(t, 'hrw.png', (96, 204, 844, 100), 2, (80, 190, 880, 580), 'Human Rights Watch · 10 de julio de 2026', None, 1060, y=490, t0=2.5)
    return gran(f, '+1.400 detenidos', W / 2, 700, 110, t, .4, AMA, caja=(10, 12, 16, 235), pad=(34, 10)) if .4 < t < 2.6 else f


@plano(202.0)
def eso(t, d, C):
    f = foto('img/versailles.jpg', 1.28 + .02 * t / d, .55, .75); return credito(f, 'Cubanos en Miami, 13 de julio de 2021 · ZorphDark (CC BY-SA)')


@plano(206.35)
def trampa2(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); mitad(f, img('img/danos.png'), 0, .3, k=.3, t=t); mitad(f, img('img/2021a.png'), 1, .4, k=.3, t=t); pon(f, 'LA TRAMPA', W / 2, 150, 90, ease(t / .3) , w=800, col=AMA)
    a = ease((t - 1.8) / .3); pon(f, 'Un ataque sin muertos', 480, 370, 54, a)
    if t > 3.6: distinto(f, 480, 490, t - 3.6); a = ease((t - 3.9) / .3); pon(f, 'legal ni necesario', 480, 620, 60, a, w=800)
    a = ease((t - 6.1) / .3); pon(f, 'Un gobierno que reprime', 1440, 370, 54, a)
    if t > 7.7: distinto(f, 1440, 490, t - 7.7); a = ease((t - 8) / .3); pon(f, 'tener armas para\natacar a otro país', 1440, 640, 60, a, w=800)
    return f


@plano(218.6)
def sincombustible(t, d, C):
    x = suave((t - 1) / 2.5); a, b = [cv2.convertScaleAbs(encuadra(img(f'sat/noche_{k}.jpg'), z=1.05 + .02 * t / d, cy=.5), alpha=1.5, beta=6) for k in (21, 22)]; f = cv2.addWeighted(a, 1 - x, b, x, 0)
    pon(f, '21 de marzo de 2026' if x < .5 else '22 de marzo de 2026 · apagón nacional', W / 2, 800, 48, 1, w=800, col=BLA if x < .5 else AMA); return credito(f, 'Cuba de noche · Satélite NOAA-20, NASA')


@plano(225.3)
def nosalen(t, d, C):
    f = foto('img/danos.png', 1.02 + .02 * t / d); return credito(f, 'Instalación atacada en La Habana · 28 dic. 2026')


@plano(228.15)
def debio(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); mitad(f, V(C, 'trump.webm', 15.8, None, recorte='1920:2160:980:0', caja=(960, 1080)), 0, t=9, k=.6); mitad(f, V(C, 'expulsa.webm', 184, caja=(960, 1080)), 1, t=9, k=.6); return gran(f, '¿Debió atacar?', W / 2, 460, 150, t, .55)


def bando(f, s, col, t): return pon(f, s, W - 40, 66, 38, ease(t / .35), 'd', w=800, col=NEG, caja=col + (255,), pad=(18, 8))


@plano(230.7)
def apoya(t, d, C): return bando(V(C, 'trump.webm', 29.5, 'Marco Rubio · Vídeo: Casa Blanca', t), 'A FAVOR', AMA, t)


@plano(235.0)
def apoya2(t, d, C): return bando(V(C, 'trump.webm', 40.9, 'Celebración en Miami · Vídeo: Casa Blanca', t, recorte='3180:1789:330:0'), 'A FAVOR', AMA, 9)


@plano(237.95)
def miami(t, d, C): return T(t, 'aj_miami.png', (15, 446, 637, 104), 2, (0, 410, 660, 425), 'Al Jazeera', '«En Miami, los ataques dejan emociones encontradas»', 1050, y=450, t0=.3)


@plano(240.2)
def ilegal(t, d, C): return bando(T(t, 'aj_ilegal.png', (15, 446, 637, 156), 3, (0, 410, 660, 425), 'Al Jazeera', '«Expertos: el ataque viola la ley de EE. UU. y la internacional»', 1050, y=450, t0=.8), 'EN CONTRA', (240, 120, 104), t)


@plano(244.35)
def onu(t, d, C):
    return bando(titular(t, 'cbs_onu.png', (0, 150, 670, 300), [(18, 375, 558, 28)], 1400, None, 450, 'CBS News · António Guterres, ONU · 29 dic. 2026', '«Condeno estos ataques como una violación del derecho internacional»', 1.9), 'EN CONTRA', (240, 120, 104), 9)


@plano(248.95)
def analisis(t, d, C):
    f = foto('img/dron2.jpg', 1.02 + .03 * t / d, .5, .5); credito(f, 'Dron submarino, según EE. UU. · Casa Blanca')
    if t < 1.05: return gran(oscurece(f, .35), 'MI ANÁLISIS', W / 2, 460, 160, t, .05, AMA)
    if t > 4.35: f = gran(oscurece(f, .55), 'Amenaza inmediata:\nNO PROBADA', W / 2, 450, 120, t, 4.4)
    return f


@plano(255.75)
def docu(t, d, C):
    f = oscurece(V(C, 'nowthis.mp4', 30.5, None, t, modo='cuatro', recorte='720:540:0:200'), .6); credito(f, '11J, 2021 · Vídeo: NowThis'); return gran(f, 'Represión:\nDOCUMENTADA', W / 2, 450, 120, t, .45)


@plano(257.6)
def alego(t, d, C): return V(C, 'trump.webm', 15.7, 'Donald Trump · Vídeo: Casa Blanca', t) if t < 3.4 else V(C, 'trump.webm', 33.8, 'Marco Rubio · Vídeo: Casa Blanca', t)


@plano(262.85)
def manana(t, d, C): return credito(foto('img/ast2.jpg', 1.25 + .06 * t / d, .53, .5), 'Astillero naval · Imagen difundida por EE. UU.')


@plano(265.45)
def sigue(t, d, C):
    f = foto('img/fr_kc135.png', 1.0 + .02 * t / d, modo='caja', borde=96); f[880:] = oscurece(f[880:], .35); credito(f, 'Flightradar24, 28 dic. 2026 · vía América TeVé')
    return pon(f, 'Avión cisterna KC-135 de EE. UU., horas después', W / 2, 868, 44, ease((t - .2) / .3), caja=(10, 12, 16, 225), pad=(20, 7))


@plano(267.2)
def rompe(t, d, C): return T(t, 'aj_rompe.png', (15, 543, 637, 73), 2, (0, 125, 660, 545), 'Al Jazeera · 28 dic. 2026', '«Cuba rompe relaciones diplomáticas con EE. UU.»', 900, y=440, claro=False, t0=.35)


@plano(269.2)
def fase(t, d, C): return T(t, 'nbc.png', (60, 421, 828, 80), 2, (30, 350, 930, 210), 'NBC News · 29 dic. 2026', '«La fase 1 de los ataques “no es el final”»', 1560, None, 460, claro=False, t0=.6)


@plano(272.3)
def dificil(t, d, C):
    f, g = mapa(*viaje((-79.4, 21.9, 14.5), (-79.3, 21.9, 11.5), t / d)); credito(f, 'Satélite: NASA Blue Marble')
    if t > 3.2: pon(f, '¿Desde el aire…', W / 2, 190, 84, ease((t - 3.4) / .4), w=800)
    if t > 5.4: pon(f, '…o desde dentro?', W / 2, 300, 84, ease((t - 5.7) / .4), w=800, col=AMA)
    return f


@plano(279.85)
def gente(t, d, C):
    f = oscurece(mapa(*viaje((-82.36, 23.12, .34), (-82.36, 23.115, .27), t / d))[0], .72); credito(f, 'La Habana, 8 dic. 2026 · Satélite Sentinel-2'); return gran(f, 'casi 10 millones', W / 2, 330, 130, t, .4) if t > .4 else f


@plano(286.35)
def final(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); mitad(f, encuadra(img('img/versailles.jpg'), 960, 1080, 1.8, .72, .8), 0, k=.6, t=9); mitad(f, img('img/danos.png'), 1, .75, .55, k=.6, t=9)
    if t > .6: gran(f, '¿AYUDA?', 480, 470, 130, t, .62, AMA)
    if t > 1.2: gran(f, '¿AGRESIÓN?', 1440, 470, 130, t, 1.3, ROJ)
    if t > 3.2: pon(f, 'Te leo en los comentarios', W / 2, 720, 54, ease((t - 3.2) / .3))
    return oscurece(f, 1 - ease((t - 5.2) / .6)) if t > 5.2 else f


FIN = 292.2
P.sort(key=lambda x: x[0]); INI = [p[0] for p in P] + [FIN]
SUB = json.load(open(R + '/datos/subs.json')); SEG = R + '/build/seg/'


def subtitulo(f, T0):
    for a, b, s in SUB:
        if a - .04 <= T0 < b - .04: return pon(f, s, W / 2, 968, 54, 1, w=700, caja=(8, 10, 14, 200), pad=(24, 9), radio=12)
    return f


def cuadros(i):
    a, b = round(INI[i] * FPS), round(INI[i + 1] * FPS); return a, b


def genera(i, hasta=None):
    a, b = cuadros(i); C = {}; fn = P[i][1]
    for n in range(a, b):
        t = (n - a) / FPS; f = fn(t, (b - a) / FPS, C)
        yield n, subtitulo(np.ascontiguousarray(f), n / FPS)
        if hasta is not None and t >= hasta: break
    for c in C.values(): c.cierra()


def clave(i, alto):
    s = inspect.getsource(P[i][1]) + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motor.py')).read() + ''.join(inspect.getsource(g) for g in (V, T, gran, pin, mitad, bando, etiqueta, subtitulo)) + repr((cuadros(i), alto, INST, CAN, [x for x in SUB if x[1] > INI[i] and x[0] < INI[i + 1]]))
    return hashlib.md5(s.encode()).hexdigest()[:12]


def render(i, alto):
    os.makedirs(SEG, exist_ok=True); o = f'{SEG}{P[i][1].__name__}_{clave(i, alto)}.mp4'
    if os.path.exists(o): return o
    w = alto * 16 // 9; q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', f'scale={w}:{alto}:flags=area,format=yuv420p' if alto != H else 'format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '14', '-g', '30', o + '.t.mp4'], stdin=subprocess.PIPE)
    for _, f in genera(i): q.stdin.write(f.tobytes())
    q.stdin.close(); assert q.wait() == 0; os.rename(o + '.t.mp4', o); return o


if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'ver':
        ts = [float(x) for x in sys.argv[3:]]; L = []
        for T0 in ts:
            i = max(k for k in range(len(P)) if INI[k] <= T0 + 1e-6); u = None
            a, b = cuadros(i); DES[0] = tt = T0 - INI[i]; C = {}; u = subtitulo(np.ascontiguousarray(P[i][1](tt, (b - a) / FPS, C)), T0); [c.cierra() for c in C.values()]
            u = cv2.resize(u, (960, 540), interpolation=cv2.INTER_AREA); cv2.putText(u, f'{T0} {P[i][1].__name__}', (8, 530), 0, .6, (0, 255, 0), 2); L.append(u)
        c = 2; L += [np.zeros_like(L[0])] * (-len(L) % c); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(L[k:k + c]) for k in range(0, len(L), c)]), [1, 88])
    elif m == 'lista': print([(round(a, 2), p[1].__name__) for a, p in zip(INI, P)])
    elif m == 'render':
        alto = int(sys.argv[2]); from multiprocessing import Pool
        with Pool(4) as p: print(len(p.starmap(render, [(i, alto) for i in range(len(P))], chunksize=1)), 'planos listos')
    elif m == 'unir':
        sal, aud, alto, crf = sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]; o = [f'{SEG}{P[i][1].__name__}_{clave(i, alto)}.mp4' for i in range(len(P))]; open(SEG + 'l.txt', 'w').write(''.join(f"file '{x}'\n" for x in o))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', SEG + 'l.txt', '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-c:a', 'aac', '-b:a', '128k' if alto < 1080 else '192k', '-shortest', '-movflags', '+faststart', sal], check=True)
