"""Versión 9:16 del montaje: mismos tiempos, planos recolocados. Uso: vertical.py ver out.jpg [guia] t1 t2 ... | render | unir salida.mp4 ligera|final
Todo lo importante va en x 86-918, y 346-1344 (zona segura de TikTok, Reels y Shorts)."""
import os, sys
os.environ['VERTICAL'] = '1'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montaje as m
from montaje import *
X0, X1, Y0, Y1, CX, AN = 86, 918, 346, 1344, 502, 832
SEGV = R + '/build/seg_v/'; N = {f.__name__: i for i, (_, f) in enumerate(P)}
VER = {}


def v(fn): assert fn.__name__ in N, fn.__name__; VER[fn.__name__] = fn; return fn


# ---------- textos ----------
def parte(s, p, w=700, ancho=AN - 60):
    """Reparte en líneas equilibradas que caben en 'ancho'."""
    F = fu(p, w); pal = s.split(' ')
    if '\n' in s or F.getlength(s) <= ancho: return s
    for n in (2, 3, 4):
        lim = F.getlength(s) / n
        while lim <= ancho:
            L = ['']
            for q in pal:
                z = (L[-1] + ' ' + q).strip()
                if F.getlength(z) <= lim or not L[-1]: L[-1] = z
                else: L.append(q)
            if len(L) <= n: return '\n'.join(L)
            lim += 8
    return s


def cabe(s, p, w, ancho=AN):
    while max(fu(p, w).getlength(l) for l in s.split('\n')) > ancho: p -= 2
    return p


def tx(f, s, y, p, a=1., x=CX, w=700, **k):
    lim = 2 * min(x - X0, X1 - x) if k.get('ancla', 'c') == 'c' else AN; p = p if len(s) > 22 else cabe(s, p, w, lim); pad = k.get('pad', (0, 0))[0] * 2; s = parte(s, p, w, lim - pad); return pon(f, s, x, y, cabe(s, p, w, lim - pad), a, w=w, **k)


def G(f, s, y, p, t, t0=0, col=BLA, x=CX, **k): return gran(f, s, x, y, cabe(s, p, 800, 2 * min(x - X0, X1 - x) - 2 * k.get('pad', (0, 0))[0]), t, t0, col, **k)


CAJA = dict(caja=(10, 12, 16, 220), pad=(20, 8))


def cred(f, s, a=1.): p = cabe(s, 25, 500, AN - 28); return pon(f, s, X0 - 14, 372, p, a, 'i', w=500, caja=(0, 0, 0, 150), pad=(12, 5), alin='left')


def etq(f, s, col, t, y=440): return pon(f, s, X0 - 14, y, 38, ease(t / .35), 'i', w=800, col=NEG, caja=col + (255,), pad=(16, 7))


def clv(f, n, t): return etq(f, f'{n} · {CLAVES[n - 1].upper()}', AMA, t)


def subt(f, T0):
    for a, b, s in SUB:
        if a - .04 <= T0 < b - .04: return pon(f, parte(s, 54, 700, AN - 48), CX, 1236, 54, 1, w=700, caja=(8, 10, 14, 205), pad=(22, 8), radio=12)
    return f


# ---------- imagen ----------
def lleno(n, z=1., cx=.5, cy=.5): return encuadra(img(n), z=z, cx=cx, cy=cy)


def panel(a, h=1080, y=240, z=1., cx=.5, cy=.5, osc=.34):
    """Imagen a todo el ancho y alto h, sobre su propio fondo desenfocado."""
    b = cv2.GaussianBlur(encuadra(a, 270, 480), (0, 0), 14); f = (cv2.resize(b, (W, H)) * osc).astype(np.uint8); pega(f, encuadra(a, W, h, z, cx, cy), 0, y); return f


def pan(n, **k): return panel(img(n), **k)


def clip(C, f, ss, t, rec, c=None, h=None, y=240, osc=.34):
    """Clip con recorte 'w:h:x:y'; a pantalla completa o en panel de alto h."""
    q = C.get((f, ss)) or C.setdefault((f, ss), Clip(f, ss, recorte=rec, caja=(W, h or H))); a = q.cuadro()
    if h: a = panel(a, h, y, osc=osc)
    return cred(a, c, ease(t / .4)) if c else a


TR, RU, RU2 = '1215:2160:1293:0', '1215:2160:1332:0', '1215:2160:1300:0'
CASA = ' · Vídeo: Casa Blanca'


def mapav(lon, lat, an, x=CX, y=800, base='sat/bmv.jpg', hab=True):
    """Satélite con lon/lat situado en el píxel (x, y)."""
    k = W / an; B = (-88., 9., -70., 36.); lon = min(max(lon + (W / 2 - x) / k, B[0] + W / 2 / k), B[2] - W / 2 / k); lat = min(max(lat + (y - H / 2) / k, B[1] + H / 2 / k), B[3] - H / 2 / k)
    f = np.zeros((H, W, 3), np.uint8); m.montaje_geo(f, base, B, lon, lat, an, 1, False)
    if hab:
        for n, a in (('bm2', (9 - an) / 3), ('hab_an', (3.4 - an) / 1.6), ('hab_hd', (.6 - an) / .25), ('hab_zoom', (.24 - an) / .1)): m.montaje_geo(f, f'sat/{n}.jpg', CAPAS['cuba' if n == 'bm2' else n], lon, lat, an, suave(a), True)
    return f, lambda lo, la: ((lo - lon) * k + W / 2, H / 2 - (la - lat) * k)


import motor; m.montaje_geo = motor._capa_geo


def dos(f, a, lado, cx=.5, cy=.5, k=.55, t=9.):
    """Mitad superior (0) o inferior (1) de la pantalla."""
    h = 822 if lado == 0 else 1092; q = oscurece(encuadra(a, W, h, 1.02, cx, cy), k); e = ease(t / .45); pega(f, q, (-W if lado == 0 else W) * (1 - e), 0 if lado == 0 else 828)


def negro(): return np.full((H, W, 3), (24, 18, 15), np.uint8)


@functools.lru_cache(16)
def _tit(f, r, an): a = cv2.imread(M + 'titv/' + f)[int(r[1] * 3):int((r[1] + r[3]) * 3), int(r[0] * 3):int((r[0] + r[2]) * 3)]; k = an / a.shape[1]; return cv2.resize(a, (an, int(a.shape[0] * k)), interpolation=cv2.INTER_AREA), k * 3


def hoja(t, f, rec, caja, n, medio, trad=None, marca=None, claro=True, t0=.45, top=412, marcas=None, an=AN):
    """Titular real en su versión de móvil, con marcador que barre las líneas."""
    a, k = _tit(f, rec, an); a = a.copy(); x, y, w, h = caja; g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(int); L = marcas or []
    if not L:
        for i in (marca if marca is not None else range(n)):
            q = [int(c * k) for c in (x - rec[0], y - rec[1] + h * i / n, w, h / n)]; s = g[q[1] + 4:q[1] + q[3] - 4, max(0, q[0]):q[0] + q[2]]; c = np.where((abs(s - np.median(s)) > 70).any(0))[0]; L.append((q[0] + c[0] - 6, q[1] + 2, c[-1] - c[0] + 12, q[3] - 4))
    else: L = [((a_ - rec[0]) * k, (b - rec[1]) * k, c * k, d * k) for a_, b, c, d in L]
    for i, (mx, my, mw, mh) in enumerate(L):
        p = ease((t - t0 - i * .28) / .34)
        if p > 0:
            z0 = a[max(0, int(my)):int(my + mh), max(0, int(mx)):int(mx + mw * p)]; z = z0.astype(np.float32)
            z0[:] = z * (np.float32((90, 222, 255)) / 255) if claro else np.where(z.mean(2, keepdims=True) > 128, np.float32((60, 205, 255)), z)
    e = ease(t / .5); b = negro(); g = b.copy(); pega(g, a, X0 + (AN - an) / 2, top + (1 - e) * 60); b = cv2.addWeighted(g, e, b, 1 - e, 0) if e < 1 else g
    pon(b, medio, X0 - 14, 376, cabe(medio, 30, 700), e, 'i', w=700, col=AMA)
    if trad: s = parte(trad, 42, 700, AN); nl = s.count('\n') + 1; pon(b, s, CX, top + a.shape[0] + 24 + 25 * nl, 42, ease((t - .4) / .4), w=700)
    return b


@v
def gancho(t, d, C):
    cam = viaje((-79.4, 22.3, 14.2), (PUERTO[0], PUERTO[1], .13), t / 3.5); f, g = mapav(*cam, y=880)
    if t > 2.2:
        for i in range(5):
            tt = t - 2.2 - i * .22
            if tt > 0: x, y = g(*PUERTO); aro(f, x, y, 20 + 260 * ease(tt / .9), ROJ, 7, max(0, 1 - tt))
    cred(f, NASA); return G(f, f'{min(32, int(32 * ease(t / 1.3)))} BOMBAS', 540, 150, t, .05)


DANO = 'Instalación atacada en La Habana · 28 dic. 2026'


@v
def nadie(t, d, C):
    f = cred(pan('img/danos.png', z=1.02 + .02 * t / d, cx=.55), DANO)
    if t > 1.95: f = G(oscurece(f, 1 - .4 * ease((t - 1.95) / .3)), '0 MUERTOS', 640, 170, t, 2.0); tx(f, 'según el gobierno cubano', 760, 48, ease((t - 2.15) / .3))
    return f


NT = '700:700:0:200'


@v
def calle(t, d, C): return clip(C, 'nowthis.mp4', 25.2, t, NT, '11 de julio de 2021 · Vídeo: NowThis', 1080)


@v
def once(t, d, C): return cred(pan('img/2021a.png', z=1.02 + .02 * t / d, cx=.42), 'Protestas del 11J · 14ymedio (CC BY)')


@v
def unmuerto(t, d, C): return G(cred(oscurece(lleno('img/2021b.png', 1.03, .5, .42), 1 - .45 * ease(t / .4)), '11J, 2021 · Radio Viva 24 (CC BY)'), '1 MUERTO', 700, 190, t, .75, ROJ)


@v
def trampa1(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); dos(f, img('img/danos.png'), 0, .4, t=t); dos(f, img('img/2021a.png'), 1, .4, t=t); a = ease((t - .35) / .35)
    tx(f, '32 bombas', 440, 62, a); tx(f, '0 muertos', 560, 140, a, w=800); tx(f, 'Una protesta', 935, 62, a); tx(f, '1 muerto', 1055, 140, a, w=800, col=ROJ)
    return G(f, '¿?', 775, 190, t, 3.25, AMA)


@v
def fecha(t, d, C):
    f = oscurece(mapav(-80.8, 23.4, 11 - .5 * t / d, y=880, base='sat/viv.jpg', hab=False)[0], .8); cred(f, 'Satélite NOAA-20 · 27 de diciembre de 2026'); return G(f, '28 DIC\n2026', 720, 200, t, .5, inter=1.0)


@v
def f35(t, d, C): return clip(C, 'f35_noche.webm', 1.0, t, '900:900:560:40', 'F-35 · Archivo, Fuerza Aérea de EE. UU.', 1080, osc=0)


@v
def ruta(t, d, C):
    f, g = mapav(PUERTO[0], PUERTO[1], .67 - .02 * t / d, y=1080); f = oscurece(f, .86); px, py = g(*PUERTO)
    if t > 1.75: linea(f, [g(a, b + .19) for a, b in COSTA], AMA, 5, 1, 30, suave((t - 1.75) / .9)); pon(f, 'Límite del espacio\naéreo cubano (aprox.)', X0 - 14, 965, 31, ease((t - 2.1) / .4), 'i', col=AMA, alin='left')
    for i, (lo, la) in enumerate(AVI):
        s = ease((t + .1 - i * .07) / .8); x, y = CX + (i - 1.5) * 205, 560 + abs(i - 1.5) * 26 - (1 - s) * 260; tt = (t - .7 - i * .1) / 1.35
        if tt > 0:
            z = np.linspace(0, min(1, tt), 30)[:, None]; c = ((x + px) / 2 + (x - px) * .25, (y + py) / 2 - 20); B = (1 - z) ** 2 * np.float32([x, y + 40]) + 2 * z * (1 - z) * np.float32(c) + z ** 2 * np.float32([px, py])
            linea(f, B, ROJ, 5, .95); cv2.circle(f, tuple(int(q) for q in B[-1]), 9, BLA, -1, cv2.LINE_AA)
        jet(f, x, y, 1.05, math.pi + math.atan2(-(px - x), (py - y)) * .6, a=s)
    tx(f, '4 F-35', 450, 72, ease((t - .4) / .4), w=800)
    if t > 1.9: pin(f, px, py, None, t - 1.9); pon(f, 'Puerto de\nLa Habana', px + 40, py + 14, 40, ease((t - 1.9) / .35), 'i', alin='left')
    return cred(f, 'Recreación sobre satélite · Copernicus')


AST = 'Astillero naval de La Habana · Imagen difundida por EE. UU.'


@v
def astillero(t, d, C): return cred(pan('img/ast1.jpg', z=1.10 + .03 * t / d, cx=.45, cy=.5), AST)


@v
def astillero2(t, d, C): return cred(pan('img/ast2.jpg', z=1.12 + .03 * t / d, cx=.52, cy=.52), AST)


F24 = 'Flightradar24, 28 dic. 2026 · vía '


@v
def vacio(t, d, C):
    f = panel(img('img/fr_blk.png')[:, 356:], 1066, 285, 1.0 + .03 * t / d, .5, .5); cred(f, F24 + 'CiberCuba'); return G(f, 'Los vuelos rodean Cuba', 1105, 76, t, .45, **CAJA)


N59 = '460:460:90:10'


@v
def cochinos(t, d, C):
    f = clip(C, 'n1961.mp4', 101, t, N59, None, 1080) if t < 1.75 else pan('img/brigadistas.jpg', z=1.03 + .02 * t / d, cx=.42, cy=.4)
    return G(cred(f, 'Bahía de Cochinos, 1961 · Archivo'), '1961', 560, 200, t, .95)


@v
def claves(t, d, C):
    f = oscurece(mapav(*PUERTO, .13 + .01 * t / d)[0], .42); tx(f, '¿Por qué\nno hubo muertos?', 500, 100, ease(t / .35), w=800)
    for i, c in enumerate(CLAVES):
        a = ease((t - 2.05 - i * .3) / .3)
        if a > 0: y = 720 + i * 150; aro(f, 250, y, 56, AMA, 6, a); pon(f, str(i + 1), 250, y - 2, 68, a, w=800, col=AMA); pon(f, c, 340, y, 72, a, 'i')
    return f


@v
def arma(t, d, C):
    if t < 1.75: return clv(cred(lleno('img/gbu_sdb3.jpg', 1.0 + .02 * t / d, .52, .5), 'Bombas GBU-39 bajo un F-15 · Archivo, Fuerza Aérea de EE. UU.'), 1, t)
    f = cred(pan('img/gbu_f35_1.jpg', z=1.02 + .02 * t / d, cx=.62), 'Bombas GBU-39 y un F-35 neerlandés · Archivo (CC0)')
    G(f, 'GBU-39', 960, 140, t, 1.75); tx(f, 'unos 110 kg', 1070, 58, ease((t - 3) / .3), col=AMA); return clv(f, 1, t)


@v
def planeo(t, d, C):
    f = cielo(); S = 1110; cv2.rectangle(f, (0, S), (W, H), (30, 24, 20), -1); r = np.random.RandomState(5); x = -30; bx, by, hit = 660, S - 66, 3.35
    while x < W:
        w = r.randint(76, 124); h = r.randint(90, 220)
        if bx - 95 < x + w and x < bx + 98: x = bx + 98; continue
        cv2.rectangle(f, (x, S - h), (x + w, S), (66, 52, 44), -1)
        for yy in range(S - h + 16, S - 14, 30):
            for xx in range(x + 12, x + w - 14, 26): cv2.rectangle(f, (xx, yy), (xx + 9, yy + 12), (92, 140, 170) if r.rand() < .3 else (84, 68, 58), -1)
        x += w + 14
    if t < hit: cv2.rectangle(f, (bx - 80, S - 80), (bx + 80, S), (80, 96, 200), -1); poli(f, [(bx - 90, S - 80), (bx, S - 122), (bx + 90, S - 80)], (170, 76, 62))
    jx = -40 + 210 * t; poli(f, np.float32([(70, 0), (40, -10), (-30, -13), (-62, -40), (-74, -40), (-64, -8), (-66, 6), (20, 10)]) * 1.4 + (jx + 200, 540), (205, 212, 220))
    u = (t - .45) / (hit - .45); pts = lambda z: ((1 - z) ** 2 * 225 + 2 * z * (1 - z) * 600 + z ** 2 * bx, (1 - z) ** 2 * 566 + 2 * z * (1 - z) * 610 + z ** 2 * by)
    if u > 0:
        z = min(1, u); linea(f, [pts(k) for k in np.linspace(0, z, 40)], AMA, 5, .9, 26)
        if u < 1:
            a, b = pts(z), pts(z + .01); an = math.atan2(b[1] - a[1], b[0] - a[0]); c, s = math.cos(an), math.sin(an); R2 = np.float32([[c, s], [-s, c]]) * 1.3
            poli(f, np.float32([(34, 0), (22, -6), (-30, -6), (-30, 6), (22, 6)]) @ R2 + a, BLA); poli(f, np.float32([(10, -4), (-18, -30), (-24, -30), (-8, -2)]) @ R2 + a, (210, 210, 210)); poli(f, np.float32([(-24, 0), (-40, -14), (-40, 14)]) @ R2 + a, (190, 190, 190))
    pon(f, 'Planea decenas\nde kilómetros', X0, 790, 54, ease((t - .8) / .4) * (1 - ease((t - 3.2) / .3)), 'i', col=AMA, alin='left')
    if t >= hit:
        q = t - hit; mk = np.zeros((H, W), np.float32); hum = np.float32((96, 150, 214)) * (1 - .55 * ease(q / 1.4)) + 30
        for i in range(14): a = r.uniform(-3.0, -.14); w = r.uniform(60, 200); k = ease(q / .8); cv2.circle(mk, (int(bx + w * k * math.cos(a) * .5), int(S - 20 + w * k * math.sin(a))), int(12 + 32 * k), 1, -1, cv2.LINE_AA)
        z = f[S - 360:S]; mk = cv2.GaussianBlur(mk[S - 360:S], (0, 0), 9)[..., None] * max(0, .95 - q / 2.6); z[:] = (z * (1 - mk) + hum * mk).astype(np.uint8)
        if q < .12: f = cv2.convertScaleAbs(f, alpha=1.4, beta=40)
        poli(f, [(bx - 80, S), (bx - 76, S - 42), (bx - 44, S - 22), (bx - 8, S - 50), (bx + 30, S - 18), (bx + 70, S - 38), (bx + 80, S)], (52, 44, 40))
        if q > .5: a = ease((q - .5) / .3); cv2.rectangle(f, (bx - 100, S - 270), (bx + 100, S + 6), AMA[::-1], 5, cv2.LINE_AA); pon(f, 'Un edificio', bx, S - 315, 56, a, col=AMA)
        pon(f, 'no la manzana entera', 600, S - 400, 56, ease((q - 1.9) / .3))
    return clv(cred(f, 'Animación explicativa · no es a escala'), 1, 9)


@v
def hora(t, d, C): return clv(clip(C, 'f35_noche.webm', 9.3, t, '1000:1000:420:0', 'Despegue nocturno de F-35 · Archivo, Fuerza Aérea de EE. UU.', 1080, osc=0), 2, t)


@v
def nubes(t, d, C):
    f, g = mapav(*viaje((-81.9, 23.2, 11), (-82.2, 23.15, 7), t / d), y=880, base='sat/viv.jpg', hab=False); pin(f, *g(*HAB), 'La Habana', t - .2, p=46, dy=-80); tx(f, 'Nubes sobre Cuba el día antes', 580, 56, ease((t - .4) / .4), **CAJA); return clv(cred(f, 'Satélite NOAA-20 · 27 de diciembre de 2026'), 2, 9)


@v
def blanco(t, d, C):
    f, g = mapav(*PUERTO, .13 - .02 * t / d); x, y = g(*PUERTO); pin(f, x, y, 'Puerto', t - .2, dy=-90, p=52); return clv(cred(f, 'La Habana, 8 dic. 2026 · Satélite Sentinel-2'), 3, t)


@v
def esquirlas(t, d, C):
    if t < 1.0: return clv(cred(pan('img/danos.png', z=1.2 + .02 * t, cx=.5, cy=.6), DANO), 3, 9)
    return hoja(t - 1.0, 'aj_esquirlas.png', (0, 250, 430, 272), (15, 399, 400, 68), 2, 'Al Jazeera · 29 dic. 2026', 'Ojo: vecinos cuentan que cayeron esquirlas en sus casas', claro=False, t0=.15)


@v
def herido(t, d, C): return hoja(t, 'inf_herido.png', (0, 197, 430, 345), (16, 206, 398, 216), 6, 'Infobae · 29 dic. 2026', marca=[0, 1, 2], t0=.3)


@v
def rubio(t, d, C): return clip(C, 'trump.webm', 26.8, t, RU, 'Marco Rubio, secretario de Estado' + CASA)


@v
def fotos(t, d, C):
    f = negro()
    for i, (n, cx) in enumerate([('dron3', .5), ('dron2', .35), ('dron1', .45), ('ast2', .52)]):
        e = ease((t - i * .16) / .3)
        if e > 0: g = f.copy(); pega(g, encuadra(img(f'img/{n}.jpg'), 410, 370, 1.05, cx), X0 + (i % 2) * 422, 412 + (i // 2) * 382 + 40 * (1 - e)); f = cv2.addWeighted(g, e, f, 1 - e, 0)
    return cred(f, 'Fotos difundidas por la Casa Blanca')


BR = '1000:1000:%d:40'


@v
def niega(t, d, C): return clip(C, 'expulsa.webm', 60.0, t, BR % 460, 'Bruno Rodríguez, canciller de Cuba · Cubavisión Internacional', 1080)


@v
def quien(t, d, C): return hoja(t, 'tel.png', (0, 82, 430, 378), (20, 133, 397, 192), 6, 'Telemundo · 29 dic. 2026', marca=[1, 2, 3], claro=False, t0=1.3)


@v
def corto(t, d, C): return cred(pan('img/dron1.jpg', z=1.02 + .025 * t / d, cx=.35), 'Taller de drones en Cuba, según EE. UU. · Casa Blanca')


@v
def modelo(t, d, C):
    f = pan('img/dron3.jpg', h=800, y=530, z=1.0 + .02 * t / d); cred(f, 'Foto: Casa Blanca'); tx(f, 'Se parece al Skywalker X8, un modelo comercial', 464, 46, ease((t - .3) / .3)); return G(f, 'menos de 200 US$', 1080, 110, t, 2.2, AMA)


@v
def alcance(t, d, C):
    f, g = mapav(*viaje((-77.0, 20.9, 8), (-79.3, 22.4, 14.4), (t - 3.2) / 1.4), y=850); f = oscurece(f, .92); gt, st, hb, fl = g(-75.13, 19.93), g(-76.0, 20.25), g(*HAB), g(-81.3, 24.95)
    pin(f, *gt, None, t - .2, AZU); pon(f, 'Base de Guantánamo\n(EE. UU.)', X1, gt[1] + 88, 42, ease((t - .2) / .35), 'd', alin='center'); e = suave((t - .9) / .9)
    if e > 0: linea(f, [st, ((st[0] + gt[0]) / 2, st[1] - 26), gt], AMA, 5, 1, 0, e)
    pon(f, 'QUIZÁS', X1, gt[1] - 90, 72, ease((t - 1.9) / .25), 'd', w=800, col=AMA)
    if t > 3.9: pin(f, *hb, 'La Habana', t - 3.9, dy=62, p=42); linea(f, [hb, ((hb[0] + fl[0]) / 2 + 12, (hb[1] + fl[1]) / 2), fl], AMA, 5, 1, 22, max(.02, suave((t - 4.0) / .8) * .5))
    if t > 4.8:
        pon(f, 'Florida', *g(-81.4, 27.0), 60, 1); x, y = g((HAB[0] - 81.3) / 2, (HAB[1] + 24.95) / 2)
        for s in (1, -1): cv2.line(f, (int(x - 26), int(y - 26 * s)), (int(x + 26), int(y + 26 * s)), ROJ[::-1], 11, cv2.LINE_AA)
        pon(f, 'NO', x + 110, y, 80, ease((t - 4.8) / .2), w=800, col=ROJ)
    return cred(f, 'Según expertos citados por la prensa · Satélite: NASA')


@v
def pruebas(t, d, C): return clip(C, 'trump.webm', 15.6, t, TR, 'Donald Trump' + CASA)


@v
def noasunto(t, d, C): return clip(C, 'trump.webm', 17.0, t, '880:1564:1450:60', 'Donald Trump' + CASA)


@functools.lru_cache(1)
def base_f(): return oscurece(cv2.GaussianBlur(mapav(-79.4, 22, 12)[0], (0, 0), 9), .3)


@v
def fuerzas(t, d, C):
    f = base_f().copy(); n = int(400 * suave((t - 1.5) / 1.8)); tx(f, 'CUBA', 440, 60, ease(t / .3), w=800); cred(f, 'Fuente: estimaciones del IISS citadas por la prensa')
    if t > 1.4: pon(f, f'{n}' if n < 400 else '~400', CX - 16, 535, 100, 1, 'd', w=800, col=AMA); pon(f, 'tanques', CX, 545, 56, 1, 'i')
    for i in range(n): poli(f, TAN * .52 + (X0 + 22 + (i % 23) * 35.6, 622 + (i // 23) * 20), (206, 196, 150))
    tx(f, 'casi todos de diseño soviético, de hace más de 50 años', 1010, 34, ease((t - 3.9) / .3))
    if t > 6.4:
        k = min(8, int((t - 6.4) / .13) + 1); f[970:1062] = base_f()[970:1062]; pon(f, str(k), CX - 190, 1030, 84, 1, 'd', w=800, col=AMA); pon(f, 'aviones de combate', CX - 176, 1036, 50, 1, 'i')
        for i in range(k): off = t > 8.4 + i * .14; jet(f, 142 + i * 103, 1118, .95, 0, (110, 110, 116) if off else (206, 196, 150), .55 if off else 1)
    if t > 8.6: tx(f, 'quizá ya ni vuelan', 1118, 62, ease((t - 8.6) / .3), w=800, col=ROJ)
    return f


@v
def enfrente(t, d, C): return clip(C, 'f35_b61.webm', 1.7, t, '840:840:740:20', 'F-35A en pruebas · Archivo, Departamento de Defensa de EE. UU.', 1080)


def cist(n, t, d, s): f = panel(img(n)[:, 218:], 818, 500, 1.0 + .02 * t / d); cred(f, F24 + 'América TeVé'); return tx(f, s, 470, 46, ease((t - .25) / .3), **CAJA)


@v
def cisterna(t, d, C): return cist('img/fr_kc46.png', t, d, 'Avión cisterna KC-46 de EE. UU., junto a Cuba')


@v
def vigilancia(t, d, C):
    f = panel(img('img/fr_map.png')[:, 440:], 895, 330); k = 895 / 630
    for i in range(2): q = (t * .8 + i * .5) % 1; aro(f, (1032 - 440) * k, 553 * k + 330, 34 + 60 * q, ROJ, 5, 1 - q)
    cred(f, F24 + 'CiberCuba'); return pon(f, 'Aeronave de vigilancia\nde la Marina de EE. UU.', X0 - 14, 1075, 46, ease((t - .3) / .3), 'i', **CAJA)


@v
def opciones(t, d, C): return hoja(t, 'aj_opciones.png', (0, 199, 430, 285), (15, 256, 400, 68), 2, 'Al Jazeera', '«¿Luchar, someterse o rebelarse? Las opciones de Cuba»', t0=.35)


@v
def a1959(t, d, C): return clip(C, 'n1959.mp4', 125.8, t, N59, 'Noticiero, enero de 1959 · Archivo', 1080)


@v
def fidel(t, d, C): f = clip(C, 'n1959.mp4', 13.0, t, N59, 'Fidel Castro, 1959 · Archivo', 1080); return G(f, '1959', 1040, 190, t, .5) if t < 2.6 else f


@v
def capitolio(t, d, C): return clip(C, 'n1959.mp4', 23.6, t, N59, 'La Habana, 1959 · Archivo', 1080)


@v
def embargo(t, d, C):
    f = cred(oscurece(clip(C, 'n1959.mp4', 100, t, N59, None, 1080), .5), 'Archivo, 1959'); e = suave((t - 1.2) / 1.6); tx(f, 'EMBARGO', 560, 130, ease((t - 1) / .3), w=800); x0, x1 = 190, 795
    cv2.line(f, (x0, 880), (x1, 880), (120, 120, 120), 7, cv2.LINE_AA); cv2.line(f, (x0, 880), (int(x0 + (x1 - x0) * e), 880), ROJ[::-1], 12, cv2.LINE_AA); pon(f, '1962', x0, 945, 52, 1); pon(f, str(int(1962 + 64 * e)), x0 + (x1 - x0) * e, 790, 92, 1, w=800, col=AMA); return f


@v
def misiles(t, d, C): return cred(pan('img/u2.jpg', z=1.02 + .02 * t / d, cx=.45), 'Foto de un avión espía U-2 sobre Cuba, 1962')


@v
def obama(t, d, C): return cred(pan('img/obama.jpg', z=1.02, cx=.62), 'La Habana, 2016 · Casa Blanca')


@v
def trumpatras(t, d, C): return clip(C, 'trump.webm', 17.2, t, TR, 'Donald Trump, 2026 · Casa Blanca')


@v
def petroleo(t, d, C):
    f, g = mapav(-79.4, 21.9, 14.4 - .4 * t / d, y=860); f = oscurece(f, .85); n = int(60 * suave((t - .5) / 1.2))
    for i in range(n): a = i / 60 * 6.283 - 1.57 + t * .06; linea(f, [(CX + 412 * math.cos(a + q), 860 + 235 * math.sin(a + q)) for q in (0, .055)], ROJ, 7)
    for i, (a, b) in enumerate([((60, 1090), (175, 1010)), ((980, 640), (822, 700))]):
        s = suave((t - .4) / 2.0); x, y = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s; poli(f, np.float32([(-46, -6), (-40, 14), (38, 14), (50, -8), (20, -8), (20, -4), (-22, -4), (-22, -24), (-38, -24), (-38, -6)]) * ((1.2, 1.2) if i == 0 else (-1.2, 1.2)) + (x, y), BLA); pon(f, 'PETRÓLEO', x, y + 46, 32, ease((t - 2) / .3), col=AMA)
    tx(f, 'Bloqueo petrolero, 2026', 510, 68, ease((t - .6) / .4), w=800); return cred(f, 'Recreación · Satélite: NASA')


@v
def apagon(t, d, C):
    f = clip(C, 'apagon.webm', .6, t, '1640:960:170:0', None, 632, 520, .3); cred(f, 'Satélite VIIRS · CIRA / NOAA'); tx(f, 'Antes del apagón' if t < 2.1 else 'Durante el apagón, marzo de 2026', 462, 50, 1, w=800, col=BLA if t < 2.1 else AMA)
    if t > 3.3:
        a = ease((t - 3.3) / .35); f = oscurece(f, 1 - .5 * a)
        for i in range(4):
            x = int(CX + (i - 1.5) * 190); c = (110, 110, 116) if i < 3 and t > 3.9 + i * .25 else BLA; o = f.copy(); cr = ROJ[::-1] if c == BLA else (70, 70, 70); cv2.rectangle(o, (x - 66, 690), (x + 66, 920), c[::-1], -1, cv2.LINE_AA); cv2.rectangle(o, (x - 48, 652), (x + 48, 690), tuple(int(q * .7) for q in c[::-1]), -1); cv2.line(o, (x, 755), (x, 855), cr, 18); cv2.line(o, (x - 50, 805), (x + 50, 805), cr, 18); f = cv2.addWeighted(o, a, f, 1 - a, 0)
        tx(f, 'Faltan 3 de cada 4 medicinas esenciales, según la ONU', 1030, 50, a)
    return f


def frente(C, a, b, t, k):
    f = np.zeros((H, W, 3), np.uint8)
    for q in ((('trump.webm', a), '2100:1599:890:0', 822), (('expulsa.webm', b), '959:970:400:110', 1092)):
        if q[0] not in C: C[q[0]] = Clip(*q[0], recorte=q[1], caja=(W, q[2]))
    dos(f, C[('trump.webm', a)].cuadro(), 0, k=k, t=t); dos(f, C[('expulsa.webm', b)].cuadro(), 1, k=k, t=t); return f


@v
def defiende(t, d, C):
    f = frente(C, 36.1, 187, t, .85); a = ease((t - .3) / .3); tx(f, 'WASHINGTON', 755, 78, a, w=800); pon(f, 'LA\nHABANA', X0, 1000, 62, a, 'i', w=800, alin='left'); return f


@v
def washington(t, d, C): return clip(C, 'trump.webm', 36.0, t, RU2, 'Marco Rubio' + CASA)


@v
def distancia(t, d, C):
    f, g = mapav(-81.77, 23.86, 4.5 - .3 * t / d, x=330, y=790); a, b = g(-81.75, 23.17), g(-81.78, 24.55); pin(f, *a, None, t); pin(f, *b, None, t, AZU); pon(f, 'Cuba', a[0], a[1] + 62, 60, 1); pon(f, 'Cayo Hueso (Florida)', X0, b[1] - 66, 50, 1, 'i')
    e = suave((t - .9) / .8); linea(f, [a, b], AMA, 7, 1, 26, e) if e > 0 else 0
    return cred(G(f, 'menos de\n150 km', 790, 104, t, 1.4, AMA, x=640), 'Satélite: NASA Blue Marble')


@v
def habana(t, d, C): return clip(C, 'expulsa.webm', 176, t, BR % 500, 'Bruno Rodríguez, canciller · Cubavisión Internacional', 1080)


@v
def vuelta(t, d, C): return G(cred(oscurece(pan('img/2021a.png', z=1.02 + .02 * t / d, cx=.42), .7), '14ymedio (CC BY)'), '11 JUL\n2021', 740, 200, t, .9, inter=1.0)


@v
def miles(t, d, C): return clip(C, 'nowthis.mp4', 17.2, t, '720:720:0:125', 'Frente al Capitolio, 11J · Vídeo: NowThis', 1080)


@v
def miles2(t, d, C): return cred(lleno('img/2021b.png', 1.03 + .02 * t / d, .5, .42), 'Protestas del 11J · Radio Viva 24 (CC BY)')


@v
def orden(t, d, C): f = negro(); tx(f, 'Miguel Díaz-Canel\n11 de julio de 2021, en televisión', 470, 48, ease(t / .4)); return G(f, '«La orden\nde combate\nestá dada»', 800, 134, t, 2.75, AMA)


@v
def guinera(t, d, C): f, g = mapav(*viaje((-82.36, 23.10, .26), (-82.375, 23.06, .10), t / 2.6)); f = oscurece(f, .9); pin(f, *g(-82.375, 23.056), 'La Güinera', t - .9, p=66, dy=-100); return cred(f, 'La Habana · Satélite Sentinel-2')


@v
def diubis(t, d, C):
    f = np.full((H, W, 3), (18, 14, 12), np.uint8); tx(f, 'Diubis\nLaurencio\nTejeda', 690, 130, ease(t / .6), w=800); tx(f, '36 años', 1010, 64, ease((t - 1.7) / .5), col=AMA); e = suave((t - .3) / 1.2); cv2.line(f, (int(CX - 260 * e), 930), (int(CX + 260 * e), 930), (90, 90, 96), 3, cv2.LINE_AA); return f


@v
def cuenta(t, d, C):
    f = cred(oscurece(lleno('img/2021b.png', 1.1, .5, .42), .35), '11J · Radio Viva 24 (CC BY)')
    for s, y, c, a in (('1', 700, BLA, ease(t / .3)), ('5', 700, ROJ, ease((t - 2.5) / .3))): x = 290 if s == '1' else 714; pon(f, s, x, y, 280, a, w=800, col=c); pon(f, 'muerte\nreconocida por\nel gobierno' if s == '1' else 'según\nun grupo\nopositor', x, 950, 50, a)
    return f


@v
def presos(t, d, C):
    f = hoja(t, 'hrw.png', (0, 222, 430, 345), (24, 240, 382, 90), 3, 'Human Rights Watch · 10 de julio de 2026', t0=2.5); return G(f, '+1.400\ndetenidos', 950, 130, t, .4, AMA, caja=(10, 12, 16, 235), pad=(34, 10)) if t < 2.6 else f


@v
def eso(t, d, C): return cred(pan('img/versailles.jpg', z=1.62 + .02 * t / d, cx=.52, cy=1), 'Cubanos en Miami, 13 de julio de 2021 · ZorphDark (CC BY-SA)')


@v
def trampa2(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); dos(f, img('img/danos.png'), 0, .4, k=.3, t=t); dos(f, img('img/2021a.png'), 1, .4, k=.3, t=t); tx(f, 'LA TRAMPA', 420, 100, ease(t / .3), w=800, col=AMA)
    tx(f, 'Un ataque sin muertos', 545, 60, ease((t - 1.8) / .3))
    if t > 3.6: distinto(f, CX, 640, t - 3.6); tx(f, 'legal ni necesario', 735, 68, ease((t - 3.9) / .3), w=800)
    tx(f, 'Un gobierno que reprime', 885, 60, ease((t - 6.1) / .3))
    if t > 7.7: distinto(f, CX, 972, t - 7.7); tx(f, 'tener armas para\natacar a otro país', 1085, 64, ease((t - 8) / .3), w=800)
    return f


@v
def sincombustible(t, d, C):
    x = suave((t - 1) / 2.5); a, b = [cv2.convertScaleAbs(panel(img(f'sat/noche_{k}.jpg'), 700, 440, 1.0 + .02 * t / d, .45, osc=.6), alpha=1.5, beta=6) for k in (21, 22)]; f = cv2.addWeighted(a, 1 - x, b, x, 0)
    tx(f, '21 de marzo de 2026' if x < .5 else '22 de marzo de 2026\nApagón nacional', 1065, 54, 1, w=800, col=BLA if x < .5 else AMA); return cred(f, 'Cuba de noche · Satélite NOAA-20, NASA')


@v
def nosalen(t, d, C): return cred(pan('img/danos.png', z=1.02 + .02 * t / d, cx=.55), DANO)


@v
def debio(t, d, C): return G(frente(C, 15.8, 184, 9, .55), '¿Debió\natacar?', 660, 180, t, .55, inter=1.0)


@v
def apoya(t, d, C): return etq(clip(C, 'trump.webm', 29.5, t, RU, 'Marco Rubio' + CASA), 'A FAVOR', AMA, t)


@v
def apoya2(t, d, C): return etq(clip(C, 'trump.webm', 40.9, t, '1789:1789:1060:0', 'Celebración en Miami' + CASA, 1080), 'A FAVOR', AMA, 9)


CON = (240, 120, 104)


@v
def miami(t, d, C): return hoja(t, 'aj_miami.png', (0, 214, 430, 270), (15, 221, 400, 68), 2, 'Al Jazeera', '«En Miami, los ataques dejan emociones encontradas»', t0=.3)


@v
def ilegal(t, d, C): return etq(hoja(t, 'aj_ilegal.png', (0, 215, 430, 213), (15, 221, 400, 101), 3, 'Al Jazeera', '«Expertos: el ataque viola la ley de EE. UU. y la internacional»', t0=.8, top=496), 'EN CONTRA', CON, t)


@v
def onu(t, d, C): return etq(hoja(t, 'cbs_onu.png', (0, 306, 430, 254), (0, 0, 0, 0), 0, 'CBS News · António Guterres, ONU · 29 dic. 2026', '«Condeno estos ataques como una violación del derecho internacional»', t0=1.9, top=496, marcas=[(256, 341, 150, 27), (17, 368, 345, 27)]), 'EN CONTRA', CON, 9)


@v
def analisis(t, d, C):
    f = cred(pan('img/dron2.jpg', h=860, y=400, z=1.0 + .02 * t / d, cx=.36), 'Dron submarino, según EE. UU. · Casa Blanca')
    if t < 1.05: return G(oscurece(f, .35), 'MI\nANÁLISIS', 760, 190, t, .05, AMA, inter=1.0)
    return G(oscurece(f, .5), 'Amenaza\ninmediata:\nNO PROBADA', 780, 150, t, 4.4) if t > 4.35 else f


@v
def docu(t, d, C): return G(cred(oscurece(clip(C, 'nowthis.mp4', 30.5, t, NT, None, 1080), .6), '11J, 2021 · Vídeo: NowThis'), 'Represión:\nDOCUMENTADA', 780, 150, t, .45)


@v
def alego(t, d, C): return clip(C, 'trump.webm', 15.7, t, TR, 'Donald Trump' + CASA) if t < 3.4 else clip(C, 'trump.webm', 33.8, t, RU2, 'Marco Rubio' + CASA)


@v
def manana(t, d, C): return cred(pan('img/ast2.jpg', z=1.35 + .06 * t / d, cx=.53, cy=.5), 'Astillero naval · Imagen difundida por EE. UU.')


@v
def sigue(t, d, C): return cist('img/fr_kc135.png', t, d, 'Avión cisterna KC-135 de EE. UU., horas después')


@v
def rompe(t, d, C): return hoja(t, 'aj_rompe.png', (0, 128, 430, 345), (15, 399, 400, 68), 2, 'Al Jazeera · 28 dic. 2026', '«Cuba rompe relaciones diplomáticas con EE. UU.»', claro=False, t0=.35, an=690)


@v
def fase(t, d, C): return hoja(t, 'nbc.png', (0, 82, 430, 212), (20, 133, 397, 96), 3, 'NBC News · 29 dic. 2026', '«La fase 1 de los ataques “no es el final”»', claro=False, t0=.6, top=480)


@v
def dificil(t, d, C):
    f, g = mapav(-79.3, 21.9, 14.4 - 1.2 * t / d, y=900); cred(f, 'Satélite: NASA Blue Marble'); tx(f, '¿Desde el aire…', 510, 88, ease((t - 3.4) / .4), w=800); return tx(f, '…o desde dentro?', 625, 88, ease((t - 5.7) / .4), w=800, col=AMA)


@v
def gente(t, d, C): return G(cred(oscurece(mapav(-82.355, 23.12, .24 - .04 * t / d)[0], .72), 'La Habana, 8 dic. 2026 · Satélite Sentinel-2'), 'casi\n10 millones', 700, 160, t, .4)


@v
def final(t, d, C):
    f = np.zeros((H, W, 3), np.uint8); a = img('img/versailles.jpg'); dos(f, a[int(a.shape[0] * .45):, 1100:3300], 0, .5, .4, k=.6); dos(f, img('img/danos.png'), 1, .55, .55, k=.6); G(f, '¿AYUDA?', 590, 160, t, .62, AMA); G(f, '¿AGRESIÓN?', 1010, 160, t, 1.3, ROJ); return oscurece(f, 1 - ease((t - 5.2) / .6)) if t > 5.2 else f


assert set(VER) == set(N), set(N) - set(VER)
COM = ''.join(inspect.getsource(q) for q in (parte, cabe, tx, G, cred, etq, clv, subt, lleno, panel, clip, mapav, dos, _tit, hoja, cist, frente, gran, pin, distinto)) + open(R + '/tools/motor.py').read()


def clave_v(i): fn = VER[P[i][1].__name__]; return hashlib.md5((inspect.getsource(fn) + COM + repr((cuadros(i), TR, RU, RU2, NT, N59, BR, [x for x in SUB if x[1] > INI[i] and x[0] < INI[i + 1]]))).encode()).hexdigest()[:12]


def ruta_v(i): return f'{SEGV}{P[i][1].__name__}_{clave_v(i)}.mp4'


def render_v(i):
    o = ruta_v(i); os.makedirs(SEGV, exist_ok=True)
    if os.path.exists(o): return o
    q = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '14', '-g', '30', o + '.t.mp4'], stdin=subprocess.PIPE)
    a, b = cuadros(i); C = {}; fn = VER[P[i][1].__name__]
    for n in range(a, b): q.stdin.write(subt(np.ascontiguousarray(fn((n - a) / FPS, (b - a) / FPS, C)), n / FPS).tobytes())
    for c in C.values(): c.cierra()
    q.stdin.close(); assert q.wait() == 0; os.rename(o + '.t.mp4', o); return o


if __name__ == '__main__':
    o = sys.argv[1]
    if o == 'ver':
        guia = 'guia' in sys.argv; L = []
        for T0 in [float(x) for x in sys.argv[3:] if x != 'guia']:
            i = max(k for k in range(len(P)) if INI[k] <= T0 + 1e-6); a, b = cuadros(i); DES[0] = tt = T0 - INI[i]; C = {}
            u = subt(np.ascontiguousarray(VER[P[i][1].__name__](tt, (b - a) / FPS, C)), T0); [c.cierra() for c in C.values()]
            if guia: cv2.rectangle(u, (X0, Y0), (X1, Y1), (0, 255, 0), 3)
            u = cv2.resize(u, (378, 672), interpolation=cv2.INTER_AREA); cv2.putText(u, f'{T0} {P[i][1].__name__}', (6, 664), 0, .55, (0, 255, 0), 2); L.append(u)
        c = 5; L += [np.zeros_like(L[0])] * (-len(L) % c); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(L[k:k + c]) for k in range(0, len(L), c)]), [1, 88])
    elif o == 'render':
        from multiprocessing import Pool
        with Pool(4) as p: print(len(p.map(render_v, sorted(range(len(P)), key=lambda i: INI[i] - INI[i + 1]), chunksize=1)), 'planos listos')
    elif o == 'unir':
        l = SEGV + 'l.txt'; open(l, 'w').write(''.join(f"file '{ruta_v(i)}'\n" for i in range(len(P)))); lig = sys.argv[3] == 'ligera'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-i', R + '/build/mezcla.wav', '-map', '0:v', '-map', '1:a', *(['-vf', 'scale=720:1280:flags=lanczos', '-preset', 'fast', '-crf', '27'] if lig else ['-preset', 'slow', '-crf', '20']), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '112k' if lig else '192k', '-shortest', '-movflags', '+faststart', sys.argv[2] + '.t.mp4'], check=True); os.rename(sys.argv[2] + '.t.mp4', sys.argv[2])
