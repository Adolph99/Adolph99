"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav)."""
import math, numpy as np
import geo, zonas
from engine import *
DUR = 169.0; VERDE, ARENA, FRIO_ = (.36, .82, .42), (1., .70, .28), (.62, .80, .90)
def v_(t, a, b, e=.5, s=.5): return float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
def li(a, b, k): return a + (b - a) * k
def L(a, b, t): return float(liso(a, b, t))

# cámara: (t, lon, lat, ancho°, inclinación°, rumbo°[, "l" = deriva uniforme])
CAM = Cam([
 (0, 18, 7, 282, 0, 0), (12.8, 18, 6.5, 276, 0, 0, "l"), (24.8, 18, 5, 268, 4, 0, "l"),
 (29.2, 13, 3, 111, 41, 1), (34.8, 12, 3, 104, 50, 7, "l"), (42.3, 11, 3, 100, 53, 12, "l"),
 (46.2, 18, 2, 282, 3, 0), (47.6, 18, 2, 279, 3, 0, "l"),
 (52.0, 9, 7, 86, 55, 33), (62.9, 12, 9, 86, 58, 39, "l"),
 (68.8, 12, 19, 74, 59, 14), (81.4, 13, 23, 64, 60, 3, "l"), (87.2, 14, 22, 66, 54, -3, "l"),
 (91.0, 18, 3, 280, 23, 0), (91.5, 18, 3, 279, 22, 0, "l"),
 (95.7, -69.5, -22, 47, 31, 0), (100.0, -69.5, -22.6, 42, 39, 0, "l"), (103.2, -69.5, -22.8, 40, 45, 2, "l"),
 (106.7, -65.5, -17.0, 42, 50, -8), (111.2, -65.6, -18.0, 37, 55, -15, "l"),
 (114.7, -74.5, -26, 50, 32, 0), (117.0, -74.5, -25.2, 47, 33, -2, "l"), (120.9, -72.0, -22.6, 29, 46, -10), (123.2, -72.0, -22.6, 28, 47, -13, "l"),
 (127.8, -70.4, -18.9, 19, 42, -6), (132.6, -70.45, -18.8, 16.5, 47, -13, "l"),
 (136.9, 97, 35, 102, 18, 0), (139.8, 97, 34, 98, 24, 0, "l"), (143.1, 95, 31, 87, 39, 3, "l"),
 (147.2, 12, 20, 88, 26, 0), (148.0, 11, 19.6, 87, 28, 0, "l"),
 (153.9, -48, 2, 82, 36, 0), (155.6, -50, 1, 78, 38, 0, "l"), (159.4, -26, 8, 130, 18, 0), (160.4, -25, 8, 128, 19, 0, "l"),
 (163.9, 18, 4, 278, 8, 0), (164.4, 18, 4, 276, 9, 0, "l"), (168.2, 14, 16, 134, 52, 0), (169.4, 14, 17, 128, 55, 0, "l")])
CORTES = [0, 26.9, 44.2, 49.5, 66, 89.3, 93.5, 104.9, 113, 119, 126.6, 135, 145, 149.8, 156, 162, 169.1]

# ---------- mapas de aire ----------
H = 17; CAL, PAL, FRI, SEC = (np.array(q, float) for q in ((1, .50, .16), (.86, .93, 1), (.38, .68, 1), (1, .62, .24)))
def mez(a, b, k): return [a[j] + (b[j] - a[j]) * k for j in range(3)]
def col_celda(u):
    a, b, c = mez(CAL, PAL, liso(.05, .3, u)), mez(PAL, FRI, liso(.35, .7, u)), mez(FRI, SEC, liso(.76, .97, u)); return [np.where(u < .3, a[j], np.where(u < .72, b[j], c[j])) for j in range(3)]
PIE = np.array([(-26, -65), (-20, -63.6), (-17, -65.4), (-15, -68.6), (-12, -71.8), (-8, -76), (-3, -77.5)]); pie = lambda la: np.interp(la, PIE[:, 0], PIE[:, 1])     # pie oriental de los Andes
def costa(la): c = li(-71.3, -81., liso(-20, -4, la)); return c + (-75 - c) * (1 - liso(-46, -30, la))
def merc(la): return geo.my(la)
def aire(f, t):
    A = f.aire; vol = lambda P, base, tam, **o: P and A.append(("volumen", P, dict(base=base, tam=tam, **o)))     # nubes: ver volumen.py
    onda = lambda i, u, q=1.: np.sin(u * 5.2 + azar(i + 40) * 6.3 + t * .35) * q
    # viento que barre el mapa: «la tiene el aire»
    a = v_(t, 24.3, 28.4, .9, 1.2)
    if a > 0:
        def cam(i, u):
            la = li(-58, 62, fila(i, 230, 3)); x = np.abs(la); s = np.where(x < 30, -1, 1); return -150 + azar(i + 2) * 330 + s * u * 74, la + s * np.sign(la) * np.where(x < 30, u * 7, u * 5) + onda(i, u, 2.2), 2.
        A.extend(corriente(t, 230, cam, lambda u, i: (.74, .88, 1, np.sin(u * np.pi) * .75), .13, .42, 3, a, K=26, pulsos=1, sombra=.2, hilo=0))
    # vapor que sube del ecuador
    a = v_(t, 31.2, 43.6, 1.8, 1.6)
    if a > 0:
        k = L(36.6, 38.6, t)
        def cam(i, u): q = azar(i + 5); return -36 + fila(i, 120, 2) * 100 + (np.sin(u * 7 + q * 6 + t * .5) * 1.1 + 1.6 * u) * u, (azar(i + 90) - .5) * 13 + np.cos(u * 7 + q * 6 + t * .5) * .8 * u, .1 + u ** 1.15 * 7.2 * (.7 + .5 * q)
        A.extend(corriente(t, 120, cam, lambda u, i: (*mez(CAL, FRI, liso(.25, .8, u) * k), liso(0, .12, u) * (1 - liso(.72, 1, u)) * .8), .15, .5, 4.4, a, sombra=.25, hilo=.06, aura=.16))
        V = []
        for i in range(90): q = (t * .10 + float(azar(i + 60))) % 1; V.append((-37 + float(azar(i)) * 102, (float(azar(i + 2)) - .5) * 13, .5 + 5.2 * q, 5 + 8 * q, a * .15 * math.sin(math.pi * q), 1, i % 23 + t * .004))
        A.append(("nubes", V, tuple(li(np.array([1., .80, .60]), np.array([.86, .92, 1.]), k))))
    # lluvia del ecuador
    a = v_(t, 40.4, 47, 1, 1.4)
    if a > 0: A.append(estelas(t, 900, 4, .8, .30, lambda i, u: (-35 + azar(i) * 98 - u * .8, (azar(i + 3) - .5) * 13, li(5.0, 0, u)), lambda u, i: (.56, .78, 1, .75 * (1 - liso(.92, 1, u))), 2., a))
    c = v_(t, 37.4, 45.2, .6, 1.7)
    if c > 0:     # torres de tormenta del ecuador: crecen hacia arriba
        P = []
        for i in range(110):
            k = L(0, 1, (t - 37.4) / 3.4 - float(azar(i + 9)) * .75); g = float(azar(i + 7)) ** 1.8; r = (3.6 + 5.6 * g) * (.4 + .6 * k); P.append((-40 + azar(i) * 108 + t * .10, (azar(i + 2) - .5) * 13, r, (2.8 + 7.2 * g) * k, k * c))
        vol(P, 3.2, 14., sig=3.0, ero=.98, som=.7, mov=(-t * .10, 0, -t * .13))
    c = v_(t, 79.8, 87, .8, 1.2)
    if c > 0:     # cúmulos que intentan crecer y se deshacen bajo la tapa
        P = []
        for i in range(34): q = ((t - 80) * .23 + float(azar(i + 20))) % 1; k = L(0, .45, q); P.append((-14 + azar(i) * 56, 18 + azar(i + 2) * 12, li(1.4, 3.6 + azar(i + 8), k), li(.5, 2.3, k), c * L(0, .15, q) * (1 - L(.5, .98, q))))
        vol(P, .9, 5., sig=2.2, ero=1.0, som=.6, mov=(0, 0, -t * .12))
    # celdas: sube, viaja, se desvía y baja
    g1, g2, g3 = v_(t, 48.9, 70.4, 1, 1.9), v_(t, 88.6, 93.4, 1.2, 1), L(164, 165.6, t)
    if max(g1, g2, g3) > 0:
        A1 = t < 75; cor = L(59.7, 62.8, t) if A1 else 1.; n = 64 if A1 else 190
        lim = 1.1 if not A1 else li(.06, .3, L(48.9, 51.2, t)) if t < 51.4 else li(.3, .62, L(51.6, 57.6, t)) if t < 57.8 else li(.62, .76, L(62, 66.5, t)) if t < 67.6 else li(.76, 1.02, L(67.7, 69.6, t))
        def cam(i, u):
            s = np.where(i % 2 == 1, 1, -1); hh = (H if A1 else H * 1.2) * (.86 + .22 * azar(i + 1)); la = 3 * (azar(i + 6) - .5) + s * 1.2 + s * 27.5 * liso(.18, .80, u) + onda(i, u, .5) * u; lo = (-24 + fila(i // 2, n // 2) * 66 if A1 else -140 + fila(i // 2, n // 2) * 312) + cor * 20 * liso(.25, .85, u) ** 1.6 + onda(i + 9, u, .4) * u
            return lo, la, hh * np.sin(np.pi / 2 * np.clip(u / .34, 0, 1)) ** 1.2 * (1 - liso(.70, 1, u)) + .3
        def col(u, i):
            q = liso(0, .05, u) * (1 - liso(lim - .06, lim, u)) * (1 - liso(.95, 1, u))
            if A1: q = q * np.where(u > .34, np.where(i % 2 == 1, L(54.6, 55.8, t), L(56, 57, t)), 1)
            return (*col_celda(u), q * .85)
        A.extend(corriente(t, n, cam, col, .105 if A1 else .15, .26, 6 if A1 else 3, max(g1, g2 * .8, g3 * .95), sombra=.34, hilo=.34 if A1 else .16, aura=.12))
    # aire que baja y se abre al tocar el suelo: Sáhara y Atacama
    def baja(cx, cy, lx, ly, n, alto, zb):
        def cam(i, u): x, y = fila(i, n, 1) - .5, ((i * .61803) % 1) - .5; k = li(1.22, .84, liso(0, .75, u)) + .42 * liso(.76, 1, u); return cx + x * lx * k + onda(i, u, .25), cy + y * ly * k, li(alto, zb, np.sin(np.pi / 2 * np.clip(u / .84, 0, 1)) ** 1.25)
        return cam
    cseco = lambda u, i: (*mez(FRI, SEC, liso(.3, .8, u)), liso(0, .14, u) * (1 - liso(.86, 1, u)) * .9)
    a = v_(t, 67.9, 88.6, 1.2, 1.4) * li(1, .6, L(81.5, 83, t))
    if a > 0: A.extend(corriente(t, 130, baja(13, 24, 54, 12, 130, H * 1.02, li(.35, 3.1, L(81.7, 82.8, t))), cseco, .17, .36, 5, a, sombra=.36, hilo=.13, aura=.14))
    a = v_(t, 100.0, 104.6, .7, .8)
    if a > 0: A.extend(corriente(t, 74, baja(-69.6, -23, 5.2, 12, 74, 9.5, .9), cseco, .26, .36, 5, a, sombra=.4, hilo=.13, aura=.14))
    a = v_(t, 81.8, 88.8, .8, .8)
    if a > 0: A.append(("tapa", (-19, 17.2, 47, 31.4, 3. + math.sin(t * 1.3) * .06), a))
    # humedad de la Amazonía contra los Andes: llega, trepa y se queda
    a = v_(t, 105.2, 112.4, 1.2, .7)
    if a > 0:
        fr = L(105.2, 107.8, t) * 1.1
        def cam(i, u): l0 = 1.5 - fila(i, 84) * 18; q = liso(0, 1, u); return li(-44, pie(l0 - 7) + .2, u ** .95), l0 - 7 * q + onda(i, u, .5) * np.sin(np.pi * u), .6 + 3.2 * liso(.76, 1, u) ** 1.5 + azar(i + 9) * .6
        A.extend(corriente(t, 84, cam, lambda u, i: (*mez((.44, .78, .88), (.80, .94, 1), liso(.6, 1, u)), liso(0, .10, u) * (1 - liso(.92, 1, u)) * (1 - liso(fr - .1, fr, u)) * .8), .15, .4, 4.6, a, sombra=.36, hilo=.16))
    a = v_(t, 109.0, 112.3, .8, .6)
    if a > 0: A.append(estelas(t, 700, 4, 1.0, .26, lambda i, u: (pie(-7 - azar(i + 3) * 16) - .6 + azar(i) * 4.4 - u * .2, -7 - azar(i + 3) * 16, li(3.8, .3, u)), lambda u, i: (.56, .78, 1, .75 * (1 - liso(.92, 1, u))), 2., a))
    c = v_(t, 106.6, 112.4, .5, .8)
    if c > 0:     # nubes retenidas en la ladera oriental
        P = []
        for i in range(95): la = -5.5 - float(azar(i)) * 17.5; k = L(0, 1, (t - 106.6) / 2.6 - float(azar(i + 9)) * .7); g = float(azar(i + 5)) ** 1.6; x = float(azar(i + 3)); P.append((float(pie(la)) + .3 + x * 4.2, la, (1.0 + 1.9 * g) * (.4 + .6 * k), (1.0 + 2.6 * g) * (1.1 - .5 * x) * k, k * c))
        vol(P, 1.7, 4.3, sig=2.4, ero=.92, som=.7, mov=(t * .16, 0, -t * .07))
    # corriente de Humboldt y niebla
    a = v_(t, 113.2, 125.8, 1.2, 1.2)
    if a > 0:
        fr = L(113.2, 116.4, t) * 1.15
        def cam(i, u): la = li(-50, -4, u); d = fila(i, 64) ** 1.25; return costa(la) - .7 - d * 7.5 * (.72 + .4 * np.sin(la * .12 + 1)) - 9 * liso(-13, -4, la) * (.4 + d) + np.sin(u * 17 + d * 9 - t * .5) * (.18 + .55 * d), la, .08
        A.extend(corriente(t, 64, cam, lambda u, i: (*mez((.42, .72, .88), (.24, .48, .70), fila(i, 64)), liso(0, .08, u) * (1 - liso(.86, 1, u)) * (1 - liso(fr - .12, fr, u)) * .55), .075, .24, 4.2, a, pulsos=3, sombra=0, hilo=.13, aura=.07))
    c = v_(t, 120.2, 125.9, 1.8, 1.2)
    if c > 0:     # camanchaca: manto bajo pegado a la costa
        P = [(li(-70.7, -81, float(liso(-20, -4, la))) - x ** 1.4 * 4.2, la, 1.5 + 1.3 * azar(i + 5), .8 + .35 * azar(i + 6), c * (1 - .45 * x)) for i in range(120) for la, x in [(-14 - float(azar(i)) * 20, float(azar(i + 3)))]]
        vol(P, .12, 9., sig=.34, ero=1.55, som=.15, mov=(-t * .22, -t * .10, -t * .04))
    # humedad que no llega al Gobi: el monzón choca con el Himalaya y se vuelve
    a = v_(t, 139.8, 144.6, .8, .8)
    if a > 0:
        fr = L(139.8, 142, t) * 1.15; tope = lambda x: 30.2 - np.clip((x - 76) / 14, 0, 1) * 3.2
        def cam(i, u): x = 70 + fila(i, 76) * 26; y = tope(x + 2); k = liso(.78, 1, u); return x + 5 * u - 2.5 * (1 - u) * onda(i, u, .4) + k * 1.5, li(4, y, np.clip(u / .82, 0, 1)) - 2.6 * k, .5 + 3.4 * np.sin(np.pi * np.clip((u - .66) / .40, 0, 1))
        A.extend(corriente(t, 76, cam, lambda u, i: (*mez((.44, .78, .88), (.80, .94, 1), liso(.6, .9, u)), liso(0, .10, u) * (1 - liso(.86, 1, u)) * (1 - liso(fr - .1, fr, u)) * .8), .15, .36, 4.2, a, sombra=.36, hilo=.16))
        def cam(i, u): y = 21 + fila(i, 34) * 22; return li(148, 119, u) + onda(i, u, .5), y + 4 * u + onda(i, u, .8), .8
        A.extend(corriente(t, 34, cam, lambda u, i: (.42, .84, .94, liso(0, .12, u) * (1 - liso(.45, .95, u)) * .7), .13, .36, 4.2, a, sombra=.3, hilo=.12))
    # polvo del Sáhara: pluma con volumen y granos finos
    a = v_(t, 147.2, 162.2, .8, 1.4)
    if a > 0:
        fr = li(0, 1.06, L(147.4, 154.2, t))
        def cam(i, u): return li(3 + azar(i + 2) * 26, -67 + azar(i + 3) * 14, u), li(20, -3.5, liso(.20, 1, u)) + (azar(i) - .5) * li(12, 15, u) + np.sin(u * 9 + i + t * .15) * (.5 + .9 * u) + 2.2 * np.sin(np.pi * u), .4 + 2.8 * np.sin(np.pi * np.clip(u * 1.05, 0, 1))
        P = []
        for i in range(210):
            q = (t * .030 + float(azar(i + 300))) % 1; lo, la, z = cam(np.array([[i]]), np.array([[q]])); b = liso(0, .10, q) * (1 - liso(.86, 1, q)) * (1 - liso(fr - .10, fr, q)); P.append((lo.item(), la.item(), 2.6 + 4.2 * float(azar(i + 71)), 1.6 + 2.2 * float(azar(i + 33)), a * float(b)))
        vol(P, .5, 26., sig=.13, ero=1.45, som=.14, tinte=(1.0, .72, .42), mov=(t * 1.9, t * .55, -t * .1))
        A.append(estelas(t, 1300, 12, .05, .05, cam, lambda u, i: (*mez((1, .66, .32), (1, .86, .60), azar(i + 4)), liso(0, .08, u) * (1 - liso(.90, 1, u)) * (1 - liso(fr - .08, fr, u)) * .62), 2.6, a))

# ---------- territorios y rótulos ----------
OTROS = "HOR IRA TUR TAK PCO GRA PAT MON".split(); TODOS = "SAH ARA GOB SON ATA KAL AUS".split() + OTROS
def pinta(f, t):
    e = f.e; W_ = f.v.w * 360; mundo = float(np.clip((W_ - 90) / 120, 0, 1)); f.borders = 0.; f.dim, f.desat = 1. - .05 * mundo, .04 * mundo; f.fade = L(-.25, .3, t) * (1 - L(168.1, 168.95, t)); Z = {}
    def pon(q, k, lift=0., col=ARENA, edge=None, w=3., luz=0., pot=1.):
        """varias capas pueden pedir la misma zona: manda la más alta"""
        for c in q.split() if isinstance(q, str) else q:
            n = dict(k=k, lift=lift, col=col, edge=k if edge is None else edge, wpx=w, on=min(1., k), luz=luz, pot=pot); o = Z.get(c); Z[c] = n if o is None else dict(n if k >= o["k"] else o, k=max(k, o["k"]), lift=max(lift, o["lift"]), edge=max(n["edge"], o["edge"]), on=max(n["on"], o["on"]), luz=max(luz, o["luz"]))
    # gancho: mapa a media luz; los desiertos se van encendiendo tenues y cada uno brilla más al nombrarlo. Después vuelve la luz de día
    ini = 1 - L(26.3, 28.6, t); dia = L(13.0, 16.4, t); f.noche = 1 - dia
    if ini > 0:
        NOM = dict(SAH=5.5, ARA=6.3, SON=7.2, KAL=10.15, ATA=10.87, AUS=11.56); baja = 1 - .30 * L(4.6, 5.5, t) * (1 - L(12.7, 13.6, t))
        for i, q in enumerate(("SON GRA", "ATA PCO", "PAT MON", "SAH", "KAL HOR", "ARA IRA", "TUR TAK GOB", "AUS")):
            a = .05 + .27 * i; e_ = L(a - .35, a + 1.15, t)
            for c in q.split():
                n = NOM.get(c, 99); d = L(n - .15, n + .45, t); luz = .46 * e_ * baja; luz += (1.0 - .18 * L(n + .6, n + 1.8, t) - luz) * d
                pon(c, e_ * ini * .9, (.0035 * e_ + .0065 * d * (1 - dia) + .0025 * dia) * ini, edge=ini * .9 * max(dia, .07 * e_ + .12 * d), w=1.7, luz=luz * (1 - dia), pot=1. if dia >= 1 else dict(ATA=2.6, SON=2., PCO=1.6).get(c, 1.))     # los desiertos estrechos alumbran algo más, para que se note en sus montañas
    k = v_(t, 86.1, 94.4, .9, 1.4); pon("SAH", k, .022 * pop(t, 86.1, .8) * (1 - L(88.6, 90.2, t) * .75) * (1 - L(93, 94.4, t)), AMBAR, w=2.8)
    k = v_(t, 88.6, 94.4, 1, 1.4); pon([c for c in TODOS if c != "SAH"], k * .9, .007 * k, w=1.7)
    k = v_(t, 94.4, 135.2, .8, .8); pon("ATA", k, .022 * pop(t, 95.2, .8) * (1 - .55 * L(112.4, 114, t)) * k, AMBAR, w=2.8); pon("PCO PAT MON", k * .28, 0, w=2, edge=k * .3)
    k = v_(t, 134.7, 145, .7, .8); pon("GOB", k, .022 * pop(t, 134.9, .8) * k, AMBAR, w=2.8); pon("TAK TUR IRA ARA AUS SAH HOR", k * .40, 0, w=2, edge=k * .35)
    k = v_(t, 144.6, 163, .8, 1.2); pon("SAH", k, .014 * k, AMBAR, w=2.6); pon("ARA HOR KAL ATA", k * .40, 0, w=2, edge=k * .35)
    k = L(161.4, 163, t); pon(TODOS, k * .95, .007 * k, w=1.8)
    # selvas
    for c, a in (("AMA", 43.3), ("CON", 43.6), ("IDN", 43.9)): k = v_(t, a, 51.4, .8, 1.6); pon(c, k * .9, .008 * k, VERDE, w=2.4)
    k = v_(t, 104.8, 112.6, .9, .8); pon("AMA", k * .55, 0, VERDE, edge=k * .35, w=2.4); k = L(154, 156.4, t) * (1 - L(162.6, 164.2, t)); pon("AMA", k, .014 * k, VERDE, w=3.6)
    f.groups = [g for g in f_agrupa({"z" + c: q for c, q in Z.items() if q["k"] > .004})]
    fin = L(161, 163.2, t); f.capa = [max(v_(t, 17.6, 26, .7, 1), v_(t, 88.8, 93.6, .8, 1), v_(t, 137.4, 143.4, .5, 1) * .8, fin * .8), max(v_(t, 18.2, 26, .7, 1), v_(t, 90.3, 93.6, .7, 1), v_(t, 100.5, 104.2, .6, .6) * .55, fin * .8), v_(t, 27.6, 38, 1.6, 3) * (.85 + .15 * math.sin(t * 2.2)), v_(t, 113.2, 125.6, 1.2, 1.2)]
    aire(f, t)
    R = lambda n, lo, la, s, a, b, wref=None, lift=.0, **o: f.pais(n, lo, la, s, vis(t, a, b, .6), lift, wref, **o)
    B = "barlow-condensed-latin-700-normal"
    for n, lo, la, a in (("SÁHARA", 6, 42.5, 5.4), ("ARABIA", 62, 11.5, 6.45), ("SONORA", -98, 40.5, 7.4), ("KALAHARI", 21, -41, 10.15), ("ATACAMA", -79, -40, 10.85), ("AUSTRALIA", 129, -44, 11.8)): R(n, lo, la, .040, a, 16.6)
    R("30° NORTE", -62, 39.5, .036, 19.2, 25); R("30° SUR", -20, -40.5, .036, 19.5, 25); R("ECUADOR", 14, 0, .060, 28.2, 31.8, 112)
    R("AMAZONÍA", -60, 16, .034, 46.05, 49.2); R("CONGO", 22, 13, .034, 46.95, 49.2); R("INDONESIA", 124, 23, .034, 47.4, 49.2)
    f.spr(e.text("MÁS DE 10 KM DE ALTURA", px=130, track=.06), 6, 4, 58, vis(t, 52, 56.6), 1, lift=H * 1.42 / W_)
    R("SÁHARA", 12, 23.5, .090, 86.5, 89.4, 66, .026)
    f.spr(e.text("ATACAMA", px=150, track=.08), -71.6, -23.3, 92, vis(t, 95.5, 99.9), 1, pivot=(1, .5))
    for n, a, b in (("1. EL AIRE QUE BAJA", 100.3, 103.9), ("2. LOS ANDES", 104.05, 111.9), ("3. EL MAR FRÍO", 112.2, 121.6)): f.cifra(n, 90, 330, 104, vis(t, a, b, .6), BLANCO, B, track=.02, pivot=(0, .5))
    f.spr(e.text("AMAZONÍA", px=130, track=.08), -57, 3.5, 60, vis(t, 105.2, 111.9), 1); f.spr(e.text("ATACAMA", px=130, track=.08), -71.8, -22.5, 58, vis(t, 107.4, 111.9), 1, pivot=(1, .5))
    f.agua("Corriente de Humboldt", -79.8, -31, .052, vis(t, 114.4, 119.2), rot=math.radians(-78), wref=48); f.agua("Océano Pacífico", -83, -17, .046, vis(t, 96.4, 104.6), wref=44)
    a = vis(t, 126.6, 133.6); q = pop(t, 126.6, .5); f.spr(e.img("punto", punto), -70.31, -18.48, 46 * max(q, 0), a, 1); f.spr(e.text("ARICA", px=150, track=.08), -70.75, -18.48, 88, a, 1, pivot=(1, .5))
    f.cifra("+14 AÑOS SIN LLUVIA", 540, 330, 128, vis(t, 127.6, 133.5, .6), BLANCO, B); f.cifra("Octubre de 1903 a enero de 1918", 540, 432, 56, vis(t, 128.0, 133.5, .6), (.86, .90, .94), "barlow-condensed-latin-500-normal")
    R("GOBI", 104, 50.5, .085, 135, 144.0, 98); R("HIMALAYA", 87, 33, .046, 141.5, 144.0, 88)
    R("SÁHARA", 10, 23.5, .080, 145, 149.6, 86, .017); R("AMAZONÍA", -62, -4.2, .044, 154.6, 160.9, 100); R("SÁHARA", 8, 39, .056, 157.2, 160.9, 126)
from engine import _agrupa as f_agrupa
