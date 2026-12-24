"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav)."""
import math, os, json, numpy as np
import geo, capas
from engine import *
from engine import _agrupa, H as H_
APERTURA = 5.4      # hasta aquí el cuadro lleva encima el título de vidrio (apertura/titulo.py, Blender)
DUR = 208.0; EV = (86.925, 27.988)
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
Dr = "l"
def H(w, y=.07):
    """inclinación exacta que deja el horizonte de la Tierra a la altura «y» del cuadro (0 = arriba, 1 = abajo)"""
    R = 1 / (math.radians(w) * math.cos(math.radians(25))); a, b = 0., 85.
    for _ in range(40):
        p = (a + b) / 2; q = math.radians(p); X, Y = DIST * math.sin(q), R + DIST * math.cos(q); k = math.asin(R / math.hypot(X, Y)) - (q - math.atan2(X, Y)); a, b = (p, b) if .5 - math.tan(min(k, 1.4)) / (2 * math.tan(FOV / 2)) < y else (a, p)
    return p
# cámara: (t, lon, lat, ancho°, inclinación°, rumbo°[, "l" = deriva uniforme])
CAM = Cam([
 (-.6, 86.93, 27.93, .74, H(.74, .09), -24), (4.9, 86.93, 27.91, 1.0, H(1.0, .08), -12, Dr), (7.0, 86.9, 27.85, 2.7, H(2.7, .06), -3), (9.0, 86.9, 27.85, 2.6, H(2.6, .05), -1, Dr), (10.8, 86.93, 27.97, 1.35, 58, 6), (17.6, 86.93, 27.97, 1.2, 60, 13, Dr),
 (20.9, 74, 3, 102, 0, 0), (28.9, 81, 5, 98, 0, 0, Dr), (31.6, 81, 20, 50, H(50, .12), 0), (34.0, 83, 27, 32, H(32, .09), 0), (35.6, 85.5, 28.2, 13, H(13, .06), 0), (37.2, 86.6, 28.1, 6, H(6, .04), 3),
 (39.2, 86.93, 27.97, 1.05, 60, 10), (46.4, 86.93, 27.975, .92, 61, 24, Dr),
 (49.2, 83, 22.5, 37, H(37, .09), 0), (54.6, 83.5, 24, 33, H(33, .08), 0, Dr),
 (57.8, 87.2, 27.72, 2.6, 46, 0), (61.0, 87.2, 27.72, 2.45, 48, 3, Dr), (63.6, 87.2, 27.8, 3.0, H(3.0, .08), 2), (68.0, 87.2, 27.75, 2.8, H(2.8, .08), -2, Dr), (70.4, 87.02, 27.85, 1.9, 55, -6), (76.0, 86.98, 27.87, 1.7, 57, -12, Dr),
 (79.4, 86.925, 28.03, 1.10, H(1.1, .08), -22), (92.2, 86.925, 28.03, 1.02, H(1.02, .08), -2, Dr),
 (95.0, 85.7, 27.95, 4.6, H(4.6, .07), 0), (101.6, 85.75, 28.0, 4.2, H(4.2, .07), 3, Dr), (103.6, 86.7, 27.95, 2.3, 53, 6), (106.4, 86.75, 27.95, 2.2, 54, 8, Dr), (108.6, 86.3, 28.05, 3.4, H(3.4, .05), 2), (110.6, 86.3, 28.05, 3.3, H(3.3, .05), 0, Dr),
 (112.6, 86.95, 27.9, 1.5, H(1.5, .08), -10), (117.0, 87.0, 27.88, 1.35, H(1.35, .08), -20, Dr),
 (121.0, 86.9, 28.7, 11.5, 38, -90), (138.6, 86.9, 28.6, 10.8, 39, -90, Dr),
 (142.0, 87.5, 31, 36, H(36, .08), 0), (151.6, 87.5, 31, 34, H(34, .08), 0, Dr), (155.4, 86, 14, 102, 0, 0), (161.0, 76, 12, 104, 0, 0, Dr),
 (194.2, 86.93, 27.97, 1.5, H(1.5, .10), -16), (199.3, 86.93, 27.97, 1.35, H(1.35, .10), -8, Dr), (201.6, 86.0, 27.7, 5.5, H(5.5, .07), 0), (204.4, 84, 24, 40, H(40, .11), 0), (208.5, 80, 18, 118, 0, 0)])
CORTES = [0, 5.4, 9.9, 18.0, 19.1, 20.1, 29.8, 33.2, 34.6, 36.3, 38.2, 46.9, 48.0, 55.4, 56.6, 62.2, 69.2, 77.8, 92.8, 93.6, 102.4, 107.4, 111.5, 117.8, 118.6, 119.4, 139.6, 140.5, 152.6, 154.2, 162.2, 192.8, 200.2, 201.2, 202.6, 204.2, 208.5]
MARTE = (160.7, 193.95)      # tramo en que se ve Marte (con sus dos fundidos)
OL = (-133.8, 18.4)
CAM_M = Cam([(159.5, -106, 12, 104, 0, 0), (161.6, -114, 14, 100, 0, 0, Dr), (165.4, -133.6, 17.2, 17.5, H(17.5, .07), 0), (178.4, -133.6, 17.3, 16, H(16, .07), 14, Dr), (180.0, -133.6, 17.8, 17.2, H(17.2, .07), 16), (185.8, -133.6, 17.8, 16.6, H(16.6, .07), 20, Dr), (188.4, -126, 12, 52, H(52, .25), 0), (193.0, -128, 12.5, 46, H(46, .24), 3, Dr), (195, -128, 12.5, 45, H(45, .24), 4, Dr)])
CORTES_M = [160.2, 162.2, 163.7, 166.5, 186.6, 194.4]

BOL, MED = "barlow-condensed-latin-700-normal", "barlow-condensed-latin-500-normal"
ORO, HUESO, CIELO, BRASA = (1., .74, .24), (.95, .91, .82), (.50, .86, 1.), (1., .45, .22)
ARUN = np.array(json.load(open(HERE + "/../datos/arun.json"))); CONF = int(np.argmin(np.hypot(ARUN[:, 0] - 87.36, ARUN[:, 1] - 28.10)))      # donde el río empieza a cortar la cordillera
def curva(P, n=22):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(r + [P[-1]])
ARCO = curva([(74.6, 34.2), (77.5, 31.9), (80.2, 30.1), (82.6, 28.9), (84.6, 28.3), (86.9, 27.95), (89.5, 27.9), (92.2, 28.0), (94.8, 29.2)])
RIOS = [(n, np.array(P)) for n, P in json.load(open(HERE + "/../datos/rios.json")).items()]     # afluentes que bajan del Himalaya, trazados sobre el relieve
def grados(v, m): return m * v.kz * v.w * 360      # metros → altura en grados del mapa, como la pide el motor
def poste(f, lon, lat, m0, m1, col, a, w=5., n=2):
    """línea vertical a escala con el relieve, de m0 a m1 metros"""
    if a <= .003 or m1 <= m0: return
    z = np.linspace(m0, m1, 24)[None]; k = np.ones_like(z); f.aire.append(("estelas", [lon * k, lat * k, grados(f.v, 1) * z], np.stack([col[0] * k, col[1] * k, col[2] * k, a * k], -1), w, k, False))
def tope(f, st, lon, lat, m, a, size=70, col=BLANCO, font=BOL, dy=0., dx=0., pivot=(.5, .5), suelo=0., pill=None):
    """rótulo en pantalla clavado a una altura del mapa"""
    if a <= .003: return
    v = f.v; q = v.esf([[(float(geo.mx(lon)) - v.x) / v.w, -(float(geo.my(lat)) - v.y) / v.w, (m - f.h0) * v.kz]])[0]; P = v.vp @ np.r_[q, 1.]; x, y = (P[0] / P[3] * .5 + .5) * W, (1 - (P[1] / P[3] * .5 + .5)) * H_; f.cifra(st, x + dx, y + dy, size, a, col, font, pivot=pivot, pill=pill)
def raya(f, lon, lat, m, largo, col, a, w=4.):
    if a <= .003: return
    b = f.v.b; k = np.linspace(-1, 1, 12)[None]; g = largo * f.v.w * 360; f.aire.append(("estelas", [lon + k * g * math.cos(b), lat - k * g * math.sin(b) * math.cos(math.radians(lat)), np.full_like(k, grados(f.v, m))], np.stack([np.full_like(k, c) for c in (*col, a)], -1), w, np.ones_like(k), False))
def mastil(f, st, a, size=72, col=BLANCO, lon=EV[0], lat=EV[1], m=8849, alto=.105, font=BOL, dy=0.):
    """rótulo sobre un mástil fino clavado en la cima, para que no pise la nieve"""
    h = m + alto * min(1, a * 1.4) / f.v.kz; poste(f, lon, lat, m, h, col, a * .9, 3.4); tope(f, st, lon, lat, h, a, size * .84, col, font, dy=-size * .60 + dy, pill=1)
def titulo(f, t, a, b, grande, chico=None, y=300, s=120, col=BLANCO): q = vis(t, a, b, .55); f.velo(y + (s * .40 if chico else 0), 1300, s * (4.6 if chico else 3.4), q * (.75 if not f.e.exo else .25)); f.cifra(grande, 540, y, s, q, col, BOL); chico and f.cifra(chico, 540, y + s * .82, max(54, s * .5), vis(t, a + .25, b, .55), HUESO, MED)

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = 1., 0.; f.fade = 1 - L(207.0, 207.9, t); G = {}; v = f.v; f.bultos = []
    def pon(who, k, lift=0., col=VERDE_, edge=None, ecol=None, w=3.2):
        if k > .004 or (edge or 0) > .004: G[who] = dict(k=k, lift=lift, col=col, ecol=ecol or col, edge=k if edge is None else edge, wpx=w, on=min(1., k))
    def bulto(lon, lat, r, m, col=ORO, k=0.):
        if abs(m) > 1e-3 or k > .003: f.bultos.append((lon, lat, r, m, col, k))
    f.nube = .75 * L(9., 40., v.w * 360) * (1 - .35 * L(20, 22, t) * (1 - L(30, 33, t)))      # las nubes solo se ven desde lejos
    # ---------- apertura: media luz y el Everest que se enciende ----------
    f.dim = li(.60, 1., L(.4, 3.6, t)); 
    if t < 9: bulto(*EV, .10, 0, (1., .80, .46), .62 * v_(t, .5, 7.2, 2.0, 2.2))
    # ---------- China y Nepal, y la medida ----------
    k = v_(t, 5.7, 9.8, .6, .8); pon("CHN", .005, edge=k * .9, ecol=ORO, w=4.2); pon("NPL", .005, edge=k * .9, ecol=ORO, w=4.2)
    f.pais("CHINA", 86.75, 28.62, .085, vis(t, 5.9, 9.3, .5), .004, 2.5); f.pais("NEPAL", 86.75, 27.30, .085, vis(t, 6.5, 9.3, .5), .004, 2.5)
    a = vis(t, 10.1, 18.0, .6); mastil(f, "8.848,86 m", a, 118)
    mastil(f, "+2 mm cada año", vis(t, 16.1, 18.1, .5), 78, ORO, dy=-114)
    # ---------- hace 80 millones de años ----------
    if 18 < t < 37:
        u = L(19.3, 22.0, t) if t < 24 else 1 - (.10 * L(26.6, 28.6, t) + .90 * float(np.clip((t - 27.4) / 4.0, 0, 1)) ** 1.35)
        u = max(0., u); f.pas = L(18.9, 20.9, t) * (1 - L(31.5, 34.6, t)); f.india = (u, L(18.6, 19.2, t) * (1 - L(33.6, 35.0, t)))
        lo, la = capas.lleva(79, 21.5, u); f.pais("INDIA", lo, la, .085, vis(t, 22.7, 31.0, .5), .004, 72); f.pais("ASIA", 90, 35.5, .105, vis(t, 21.0, 30.4, .5), .004, 72)
        ma = 80 if t < 27.2 else 80 - 30 * float(np.clip((t - 27.2) / 4.2, 0, 1)); q = vis(t, 20.2, 33.2, .6); f.velo(285, 1300, 330, q * .7 * L(28.9, 30.4, t)); f.cifra(f"HACE {int(round(ma))} MILLONES DE AÑOS", 540, 285, 92, q, BLANCO, BOL)
        a = vis(t, 23.9, 27.4, .5); p = capas.lleva(83, 28, u); f.linea("dist%.3f" % u, [(p[0], p[1] + 1.4), (82.6, 26.2)], ORO, a, w=6, fin=max(.01, L(24.0, 25.5, t))); f.pais("6.400 km", 86.6, 0.5, .062, vis(t, 24.6, 27.4, .5), .004, 72, col=ORO, track=.03)
        f.pais("9 m por siglo", capas.lleva(84, 12, u)[0] + 21, capas.lleva(84, 12, u)[1] + 5, .052, vis(t, 27.8, 30.6, .45), .004, 72, col=ORO, track=.03)
    f.pais("HIMALAYA", 84.8, 31.2, .085, vis(t, 34.6, 36.9, .5), .01, 13)
    # ---------- la cima fue fondo del mar ----------
    f.mar0 = .72 * v_(t, 42.0, 47.0, 1.3, 1.1); mastil(f, "ROCA CALIZA", vis(t, 39.3, 42.0, .5), 96); mastil(f, "+450 MILLONES DE AÑOS", vis(t, 43.9, 47.0, .55), 88, CIELO)
    # ---------- India sigue empujando ----------
    a = v_(t, 48.6, 56.0, .8, .9); f1 = L(52.6, 53.8, t)
    if a > 0:
        cam = lambda i, u: (li(70.5, 91.5, fila(i, 26)) + (u * li(2.2, 1.0, fila(i, 26))), li(6, li(31.4, 26.9, np.clip((fila(i, 26) - .05) * 1.5, 0, 1)), u), .25 + .5 * u)
        f.aire.extend(corriente(t, 26, cam, lambda u, i: (*ORO, liso(0, .10, u) * (1 - liso(.93, 1, u)) * .95), .20, .32, 9., a, sombra=.35, hilo=.14))
        f.pais("INDIA", 79, 20.8, .085, vis(t, 48.9, 55.6, .5), .004, 34); f.pais("4 cm al año", 79, 17.3, .062, vis(t, 51.2, 55.6, .5), .004, 34, col=ORO, track=.03)
        h = v_(t, 52.9, 56.0, .8, .9); [bulto(x, y, 3.4, 0, BRASA, .62 * h * L(52.6 + i * .3, 53.7 + i * .3, t)) for i, (x, y) in enumerate(((78.0, 31.8), (84.4, 28.9), (91.2, 28.2)))]; f.linea("arco2", ARCO, (1., .80, .55), h * .9, w=5, dash=None, halo=0, fin=L(52.7, 54.0, t)); f.pais("la mitad", 86.5, 31.2, .062, vis(t, 53.3, 55.7, .5), .02, 34, col=(1., .72, .5), track=.03)
    # ---------- el río Arun ----------
    a = v_(t, 57.6, 79.8, .6, 1.6)
    if a > .003:
        mastil(f, "EVEREST", vis(t, 57.0, 72.0, .6), 66, alto=.06); bajo = L(57.8, 60.6, t); alto = L(64.0, 66.6, t); fz = L(66.6, 68.6, t); q = .35 + .65 * alto
        f.linea("arunb", ARUN[CONF:], (.16, .55, .95), a * (.55 + .25 * fz), w=9 + 5 * fz, dash=None, fin=bajo, halo=0); f.linea("arunb2", ARUN[CONF:], (.66, .92, 1.), a, w=3.2 + 1.4 * fz, dash=.075, duty=.5, ph=t * li(.030, .085, fz), fin=bajo, halo=0)
        f.linea("aruna", ARUN[:CONF + 1], (.16, .55, .95), a * .6 * alto, w=11, dash=None, fin=alto, halo=0); f.linea("aruna2", ARUN[:CONF + 1], (.66, .92, 1.), a * alto, w=3.2, dash=.075, duty=.5, ph=t * .06, fin=alto, halo=0)
        f.pais("RÍO ARUN", 87.62, 27.35, .062, vis(t, 58.9, 68.4, .5), .01, 2.6, col=CIELO, track=.06)
        titulo(f, t, 62.3, 68.4, "HACE 89.000 AÑOS", "según un estudio de 2024", s=104)
        sb = L(70.6, 75.8, t) * (1 - L(77.4, 79.6, t)); bulto(87.0, 27.95, .36, 900 * sb, ORO, .55 * sb); bulto(87.17, 27.45, .20, -700 * fz * (1 - L(77.4, 79.6, t)), CIELO, .22 * fz * a)
        mastil(f, "+15 a 50 m", vis(t, 74.3, 77.6, .5), 112, ORO)
    # ---------- ¿hasta dónde? ----------
    a = v_(t, 79.8, 93.2, .6, .9)
    if a > .003:
        sub = L(86.3, 88.6, t); cae = L(90.0, 92.6, t); hh = li(8849, 9849, sub); y1 = 1.0
        raya(f, *EV, 8849, .20, BLANCO, a * .85, 3.6); tope(f, "HOY", *EV, 8849, vis(t, 80.2, 92.6, .5), 58, HUESO, BOL, dx=270, dy=24, pivot=(0, .5)); poste(f, *EV, 8849, hh, li(1, 0, 0) * np.array(ORO), a * (1 - cae) * sub ** .3, 6.)
        tope(f, "+1.000 m", *EV, hh, vis(t, 88.2, 92.0, .5), 62, ORO, BOL, dx=270, dy=-30, pivot=(0, .5)); raya(f, *EV, hh, .20, ORO, a * sub ** .4 * (1 - .75 * cae), 4.4)
        titulo(f, t, 80.4, 83.4, "1 MM AL AÑO", "ritmo a largo plazo"); titulo(f, t, 83.6, 86.7, "+10 CM", "en 100 años", s=150); q = vis(t, 86.9, 92.8, .6); f.cifra("CASI 10.000 M", 540, 300, 140, q * (1 - .55 * cae), ORO, BOL); f.cifra("en un millón de años, si nada lo frenara", 540, 408, 56, q * (1 - .55 * cae), HUESO, MED)
    # ---------- terremoto de 2015 ----------
    a = v_(t, 93.0, 111.4, .8, 1.2)
    if a > .003:
        k = v_(t, 93.0, 104, .6, .8); pon("NPL", .005, edge=k * .75, ecol=HUESO, w=3.); titulo(f, t, 93.4, 101.4, "25 DE ABRIL DE 2015", "terremoto de magnitud 7,8", s=100)
        f.spr(e.img("punto", punto), 84.73, 28.23, 38 * pop(t, 95.0, .5), vis(t, 95.0, 101.8, .5), 1)
        for i in range(5):
            s = 95.9 + i * .55; q = (t - s) / 2.6
            if 0 < q < 1: c = np.linspace(0, 2 * np.pi, 90)[None]; r = 2.3 * q ** .8; o = np.ones_like(c); f.aire.append(("estelas", [84.73 + r * np.cos(c), 28.23 + r * .88 * np.sin(c), o * grados(v, 6500)], np.stack([o, o * .62, o * .36, o * (1 - q) ** 1.4 * .85], -1), 5., o, False))
        baja = L(98.6, 101.0, t) * (1 - L(108.8, 111.6, t)); bulto(85.55, 28.30, .62, -1900 * baja, CIELO, .85 * baja); mastil(f, "−60 cm", vis(t, 100.4, 104.0, .5), 118, CIELO, 85.5, 28.25, 6300, .09)
        mastil(f, "EVEREST", vis(t, 102.9, 110.6, .5), 76, alto=.06); mastil(f, "apenas unos centímetros", vis(t, 104.3, 107.4, .5), 58, HUESO, alto=.06, font=MED, dy=-72)
        sb = v_(t, 107.9, 110.8, .9, .9); bulto(*EV, .35, 700 * sb, ORO, .5 * sb)
    # ---------- hielo y ríos ----------
    a = v_(t, 111.4, 119.2, .9, 1.2); f.hielo = v_(t, 111.7, 119.0, .9, 1.4) * .9
    if a > .003:
        for n, P in RIOS: f.linea(n, P, (.16, .55, .95), a * .55 * L(112.7, 113.6, t), w=9, dash=None, halo=0, fin=L(112.7, 114.4, t)); f.linea(n + "b", P, (.66, .92, 1.), a * L(112.7, 113.6, t), w=4, dash=.028, duty=.60, ph=t * .05, halo=0, fin=L(112.7, 114.4, t))
        f.linea("arunb", ARUN, (.16, .55, .95), a * .55 * L(112.7, 113.6, t), w=9, dash=None, halo=0, fin=L(112.7, 114.4, t)); f.linea("arunb2", ARUN, (.66, .92, 1.), a * L(112.7, 113.6, t), w=4, dash=.028, duty=.60, ph=t * .05, halo=0, fin=L(112.7, 114.4, t))
        titulo(f, t, 114.4, 117.4, "¿LA EROSIÓN?", None, s=110)
    # ---------- corte: empuje contra peso ----------
    if 117.9 < t < 143:
        ab = L(118.3, 121.4, t) * (1 - L(139.0, 141.4, t)); x = 86.93 + 46 * (1 - ab) ** 2; v.kz *= 1 + 1.0 * ab
        em = .25 * L(121, 123, t) + .75 * v_(t, 124.0, 134.0, .9, 2.) + .35 * L(133, 135, t); pe = v_(t, 120.9, 124.4, .8, 1.) + v_(t, 126.2, 139.6, .9, 1.) * (.75 + .25 * L(128, 129.4, t))
        f.corte = dict(lon=x, lat=28, a=1., kd=v.kz * .66, empuje=em, peso=min(1, pe), brillo=v_(t, 131, 134.5, .8, 1.)); sube = L(126.2, 129.4, t) * (1 - L(131.4, 134.6, t)); bulto(86.9, 28.3, 1.15, 3400 * sube, BRASA, .35 * sube)
        titulo(f, t, 118.0, 121.3, "ESTUDIO DE 2020", "revista Nature", s=100); titulo(f, t, 121.5, 124.0, "SU PROPIO PESO", None, s=124, col=CIELO); tope(f, "EMPUJE", 86.93, 24.3, -31000, vis(t, 124.5, 138.4, .5), 66, ORO, BOL); tope(f, "PESO", 86.93, 30.5, -19000, vis(t, 127.4, 138.4, .5), 66, CIELO, BOL)
        tope(f, "INDIA", 86.93, 24.2, 200, vis(t, 121.4, 139.2, .6), 58, HUESO, BOL, dy=-48); tope(f, "TÍBET", 86.93, 31.6, 5000, vis(t, 121.6, 139.2, .6), 58, HUESO, BOL, dy=-48)
        m = vis(t, 135.6, 139.4, .6)
        if m > .003:
            k = np.linspace(0, L(135.6, 137.0, t), 60)[None]; o = np.ones_like(k); f.aire.append(("estelas", [86.93 * o, 27.4 + 6.4 * k, o * grados(v, 5000)], np.stack([o, o * .74, o * .24, o * m * (np.arange(60) % 6 < 4)], -1), 6., o, False)); titulo(f, t, 136.0, 139.4, "ALTURA MEDIA", "la que ya tiene", s=104, col=ORO)
    # ---------- el Tíbet se estira ----------
    a = v_(t, 141.0, 153.6, .9, 1.2)
    if a > .003:
        z = grados(v, 6200); aa = a * L(143.8, 145.0, t)
        for s in (-1, 1): f.aire.extend(corriente(t, 10, lambda i, u, s=s: (87.4 + s * (3.4 + 9.6 * u), li(29.6, 35.6, fila(i, 10)) + (.5 * np.sin(u * 3)) * (1 if s > 0 else .4), z + 0 * u), lambda u, i: (*BRASA, liso(0, .10, u) * (1 - liso(.80, 1, u))), .24, .42, 11., aa, sombra=.40, hilo=.22))
        f.pais("TÍBET", 87.5, 32.6, .100, vis(t, 141.3, 152.8, .5), .02, 34); f.pais("más de 4.000 m", 87.5, 30.7, .052, vis(t, 142.2, 145.6, .5), .02, 34, track=.03); f.pais("2 cm al año", 87.5, 30.7, .058, vis(t, 146.1, 152.6, .5), .02, 34, col=(1., .72, .5), track=.03); q = v_(t, 149.6, 153.4, 1., 1.1); bulto(87.5, 32.5, 6.5, -500 * q, BRASA, .45 * q)
    # ---------- la gravedad ----------
    titulo(f, t, 155.0, 158.0, "LA GRAVEDAD", None, y=300, s=130)
    # ---------- cierre ----------
    f.dim *= 1 - .0 * L(200, 206, t)
    if t > 193:
        bulto(*EV, .16, 0, (1., .80, .46), .40 * v_(t, 194.2, 201.5, 1.2, 1.6)); a = v_(t, 201.6, 207.9, .9, .8)
        if a > 0: f.aire.extend(corriente(t, 13, lambda i, u: (li(77, 93, fila(i, 13)), li(19.5, li(29.2, 26.6, np.clip(fila(i, 13) * 1.5, 0, 1)), u), .10 + .18 * u), lambda u, i: (*ORO, liso(0, .15, u) * (1 - liso(.92, 1, u)) * .9), .20, .36, 10., a, sombra=.35, hilo=.10))
        mastil(f, "EVEREST", vis(t, 194.6, 207.4, .7), 80, alto=.06)
    f.groups = _agrupa(dict(sorted(G.items())))

def pinta_m(f, t):
    """Marte: alturas en metros sobre el nivel de referencia; el motor las guarda con +8.200 m y la escala del planeta"""
    import marte; e = f.e; f.borders = 0.; f.dim, f.desat = 1., 0.; f.bultos = []; f.groups = []; A = lambda m: (m + 8200) * marte.ESCALA; v = f.v; top = 21200; f.fade = 1.
    titulo(f, t, 161.7, 164.2, "MARTE", None, s=170, y=245); tope(f, "MONTE OLIMPO", *OL, A(top), vis(t, 163.7, 169.0, .6), 88, BLANCO, BOL, dy=-105)
    base = 0; lon = OL[0] + 6.1; a = vis(t, 165.5, 170.0, .6)     # comparación a la misma escala, junto al volcán
    def par(a, h1, h2, l1, l2, c1, c2, g1=1., g2=1.):
        for x, h, l, c, g in ((OL[0] - 6.4, h1, l1, c1, g1), (OL[0] + 5.2, h2, l2, c2, g2)): poste(f, x, OL[1] - 3.4, A(base), A(base + h * g), c, a * (g > .01), 17.); tope(f, l, x, OL[1] - 3.4, A(base + h * g), a * min(1, g * 1.5), 80, c, BOL, dy=-46)
    if a > .003: par(a, 21200, 8849, "+21 km", "8,85 km", BLANCO, CIELO, L(165.6, 166.9, t), L(167.9, 168.8, t)); tope(f, "EVEREST", OL[0] + 5.2, OL[1] - 3.4, A(base), vis(t, 167.9, 170.0, .5), 60, CIELO, BOL, dy=44)
    titulo(f, t, 170.5, 177.8, "38 %", "de la gravedad de la Tierra", s=200, col=ORO, y=290)
    q = v_(t, 173.2, 178.0, .8, .8); r = .90 + .10 * L(174.2, 177.0, t); 
    # la cuenta
    a = vis(t, 178.7, 186.6, .6); f.cifra("8,85 km", 300, 290, 120, a, CIELO, BOL); f.cifra("÷ 0,38", 640, 290, 120, vis(t, 180.3, 186.6, .5), ORO, BOL); f.cifra("UNOS 23 km", 540, 430, 150, vis(t, 181.9, 186.6, .5), BLANCO, BOL)
    b = vis(t, 181.9, 186.6, .6); b > .003 and (par(b, 21200, 23300, "Olimpo", "23 km", BLANCO, ORO, L(183.9, 185.0, t), L(182.0, 183.4, t)))
    # sin placas que se muevan, el volcán crece en el mismo sitio
    c = v_(t, 187.6, 194.4, .8, .5); s = L(190.0, 193.2, t); hue = v_(t, 188.0, 194.6, 1., .1) * (1 - s)
    f.bultos.append((OL[0], OL[1], 4.3, -7600 * marte.ESCALA * v_(t, 187.0, 199, 2.4, 1.) * (1 - s), (1., .42, .12), .55 * c)); titulo(f, t, 187.8, 190.7, "SIN PLACAS EN MOVIMIENTO", None, s=92); titulo(f, t, 190.9, 193.0, "CRECIÓ EN EL MISMO SITIO", None, s=92)
