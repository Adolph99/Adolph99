"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav)."""
import math, os, numpy as np
from PIL import Image
import geo, capas
from capas import L93, L94
from engine import *
from engine import _agrupa
DUR = 113.0
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
Y = lambda la: float(geo.my(la))

# cámara: (t, lon, lat, ancho°, inclinación°, rumbo°[, "l" = deriva uniforme])
CAM = Cam([
 (-.6, -57, -10, 21, 0, 0), (2.7, -57, -20, 67, 0, 0), (6.5, -56.5, -19.5, 64.5, 0, 0, "l"),
 (8.9, -36, -6, 78, 0, 0), (11.3, -35, -5, 75, 0, 0, "l"),
 (13.5, 23, 9, 158, 0, 0), (16.1, 22, 9, 153, 0, 0, "l"), (17.7, -46, 6, 168, 0, 0), (18.4, -47, 6, 166, 0, 0, "l"),
 (19.9, -5, 37, 34, 10, 0), (20.8, -5, 37, 32.5, 12, 0, "l"), (22.7, 62, 14, 150, 0, 0), (23.3, 61, 13.5, 148, 0, 0, "l"),
 (24.4, 30, -3, 134, 0, 0), (25.6, 29, -3, 131, 0, 0, "l"),
 (27.8, -36, 16, 124, 0, 0), (28.6, -39, 16, 126, 0, 0, "l"), (30.5, -66, 14, 150, 0, 0), (32.0, -67, 14, 147, 0, 0, "l"),
 (33.9, -70, 8, 118, 0, 0), (35.2, -69, 8, 114, 0, 0, "l"), (36.5, -45, 10, 138, 0, 0), (37.4, -44, 10, 136, 0, 0, "l"),
 (39.1, 11.5, 38, 27, 22, 0), (39.8, 11.5, 38.2, 26, 24, 0, "l"),
 (42.0, -31, -2, 122, 0, 0), (48.4, -31, -1, 114, 0, 0, "l"),
 (50.6, -13, -3, 92, 16, 0), (53.4, -12, -3, 88, 20, 0, "l"),
 (56.4, -36, -4, 98, 0, 0), (61.1, -37, -4, 92, 0, 0, "l"),
 (64.6, -51, -17, 66, 24, -3), (67.1, -51, -17, 62, 28, -5, "l"),
 (69.3, -22, 2, 98, 6, 0), (70.6, -24, 1, 95, 8, 0, "l"), (73.2, -44, -18, 50, 30, 3), (76.2, -44, -18, 47, 34, 5, "l"),
 (78.4, -39, -8, 62, 14, 0), (80.7, -39, -8, 60, 16, 0, "l"),
 (82.6, -45, -20, 44, 32, -4), (83.6, -45.4, -20, 44, 33, -5, "l"), (87.0, -55, -20, 61, 16, -2), (96.4, -55, -19.5, 57, 22, 1, "l"),
 (99.0, -60, -26, 74, 0, 0), (107.3, -60, -25.5, 71, 0, 0, "l"), (109.9, -40, -6, 92, 0, 0), (113.4, -39, -5, 88, 0, 0, "l")])
CORTES = [0, 7.6, 12.2, 17.0, 19.2, 21.7, 26.6, 32.6, 38.2, 40.6, 49.4, 55, 62.6, 68.2, 71.8, 81.6, 85, 97.6, 108.4, 113.5]

# rutas (lon, lat); las curvas se suavizan con Catmull-Rom
def curva(P, n=26):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(r + [P[-1]])
AFR = curva([(-9.6, 38.4), (-14, 31), (-19.5, 20), (-19, 11), (-9, 1), (2, -12), (11, -27), (18, -36.6), (27, -36), (36, -27), (43.5, -14), (50, -2), (62, 7), (75, 11)])
COL = curva([(-6.9, 36.9), (-12, 32), (-17.5, 27.8), (-30, 27.6), (-45, 27.2), (-60, 25.8), (-73.8, 24.2)])
SUE = curva([(-73.8, 24.2), (-80, 25.5), (-85.5, 27.6)])      # lo que Colón creía que le faltaba
VOL = curva([(-9.6, 38.4), (-15, 30), (-24, 19), (-27.6, 7), (-27.8, -6), (-24, -19), (-12, -30), (3, -36), (17.5, -37.2), (28, -35)])
CAB = curva([(-9.6, 38.4), (-15.5, 29), (-23, 18.5), (-27, 8), (-31, -3), (-35, -12), (-37.3, -16.9)])
IND = curva([(-37.3, -16.9), (-33, -25), (-18, -33), (0, -37), (17, -37), (30, -33)])
def nao(f, R, u, tam, a):
    P = np.c_[geo.mx(R[:, 0]), geo.my(R[:, 1])]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = lambda x: np.array([np.interp(x * d[-1], d, P[:, i]) for i in (0, 1)]); p, g = q(u), q(min(1, u + .03)) - q(max(0, u - .03)); lo, la = geo.inv(*p); f.naves.append((float(lo), float(la), math.atan2(-g[1], g[0]), tam, a))

ASIA = "IND CHN JPN IDN LKA MYS THA VNM KHM MMR LAO PHL KOR PRK TWN BGD BRN SGP TLS".split(); HISP = "ARG BOL CHL COL ECU PER PRY URY VEN".split()
ORO, HUESO = (1., .74, .24), (.94, .90, .80)
def antiguo():
    im = Image.open(HERE + "/../public/mapa_antiguo.jpg").convert("RGB")
    a = np.asarray(im, np.float32) / 255; x = np.clip(np.arange(im.width) / im.width / .115, 0, 1); return Image.fromarray((np.dstack([a * .74, np.broadcast_to((x * x * (3 - 2 * x))[None], a.shape[:2])]) * 255).astype(np.uint8), "RGBA")

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = 1., 0.; f.fade = 1 - L(112.55, 113., t); G = {}
    def pon(who, k, lift=0., col=VERDE_, edge=None, ecol=None, w=3.2, crec=0.):
        if k > .004: G[who if isinstance(who, str) else " ".join(who)] = dict(k=k, lift=lift, col=col, ecol=ecol or col, edge=k if edge is None else edge, wpx=w, on=min(1., k), crec=crec, orden=len(G))
    R = lambda n, lo, la, s, a, b, wref=None, lift=.0, **o: f.pais(n, lo, la, s, vis(t, a, b, .55), lift, wref, **o)
    BOL = "barlow-condensed-latin-700-normal"; MED = "barlow-condensed-latin-500-normal"
    ruta = lambda k, P, col, a, ini, fin, w=6.5, **o: f.linea(k, P, col, a, w=w, dash=.026, duty=.60, ini=ini, fin=fin, **o)

    # ---------- América: ausente en el mapa europeo, aparece cuando Colón la encuentra y vuelve a borrarse al final ----------
    f.amer = max(L(17.15, 18.5, t) * (1 - L(32.7, 34.9, t)), L(109.5, 111.7, t))

    # ---------- gancho ----------
    k = v_(t, .7, 10.2, .9, 1.6); pon("BRA", k * .95, .020 * pop(t, .8, .9) * (1 - L(6.8, 8.4, t)), ecol=AMARILLO, w=5)
    R("BRASIL", -53, -10, .105, 1.2, 7.6, 66, .022)
    f.cifra("5.º PAÍS MÁS GRANDE DEL MUNDO", 540, 330, 92, vis(t, 2.7, 6.2, .5), BLANCO, BOL); f.cifra("8,5 millones de km²", 540, 420, 62, vis(t, 3.1, 6.2, .5), HUESO, MED)

    # ---------- meridianos ----------
    M = []; bajar = lambda a, b: li(-.01, 1.01, L(a, b, t))
    a = vis(t, 7.6, 12.6, .5)
    if a > .01: M.append((L93, -.01, li(Y(48), 1.01, L(7.9, 10.6, t)), a, ORO, 6.5))
    f.agua("Océano Atlántico", -23, -21, .060, vis(t, 9.4, 12.1), wref=75)
    mov = ss(t, 57.6, 60.9)     # de 1493 a 1494
    if 41 < t < 63.5:
        M.append((li(L93, L94, mov), -.01, bajar(41.5, 44.6), 1 - L(62.4, 63.4, t) if t > 63.4 else 1., ORO, 6.5))
        if t > 57.6: M.append((L93, -.01, 1.01, L(57.7, 58.6, t) * (1 - L(61.8, 63.2, t)) * .8, BLANCO, -3.4))
    a = 1. if 63.5 <= t < 66 else 1 - L(107.2, 108.6, t) if t >= 66 else 0.
    if a > 0:
        fl = v_(t, 65.6, 67.4, .5, 1.0); M.append((L94, -.01, 1.01, a * (1 - .45 * L(97, 99.5, t)), ORO, 6.5 + 4 * fl))
    a = L(107.5, 108.4, t)
    if a > 0: M.append((L93, -.01, li(Y(48), 1.01, L(107.6, 110., t)), a, ORO, 6.5))
    f.mer = M

    # ---------- el mapa europeo ----------
    a = vis(t, 12.5, 17.05, .75)
    if a > .003: f.spr(e.img("antiguo", antiguo), 17, 0, 190 * 4522 / 2600 / (f.v.w * 360), a, 0)     # calcado sobre el mapa real: al quitarlo aparece lo que faltaba

    # ---------- España y Portugal, y las riquezas de Asia ----------
    k = v_(t, 18.7, 27.0, .6, .8); q = max(k, v_(t, 26.0, 38.4, .6, .8), v_(t, 40.6, 62.0, .8, 1.)); lif = v_(t, 18.8, 21.8, .6, .9)
    pon("ESP", q * .95, .022 * lif, NARANJA, ecol=(1, .74, .36), w=2.6 + 1.4 * lif); pon("PRT", max(q, v_(t, 67.6, 73, .6, .8)) * .95, .022 * lif, VERDE_, ecol=(.55, 1., .55), w=2.6 + 1.4 * lif)
    R("ESPAÑA", -3.5, 39.7, .072, 18.85, 21.5, 33, .024); f.pais("PORTUGAL", -14.6, 39.4, .070, vis(t, 19.4, 21.5, .5), .024, 33)
    k = v_(t, 21.4, 26.2, .8, .8); pon(ASIA, k * .85, .006 * k, ORO, w=2.); R("ASIA", 98, 32, .085, 21.9, 24.2, 150)
    # Portugal rodea África
    a = vis(t, 23.4, 27.2, .5); u = L(23.5, 26.0, t); ruta("afr", AFR, (.55, 1., .55), a, 0, u); a > .01 and nao(f, AFR, u, .085, a); R("ÁFRICA", 20, 8, .075, 24.0, 26.6, 130)
    # Colón hacia el oeste, y lo que esperaba encontrar
    a = vis(t, 26.9, 37.9, .6); u = li(.02, 1, L(27.2, 33.1, t)); ruta("col", COL, (1., .72, .34), a, 0, u); a > .01 and nao(f, COL, u, .080, a * (1 - L(35.6, 36.6, t)))
    k = v_(t, 30.3, 34.9, .7, 1.1); pon("gJPN", k * .8, 0, HUESO, edge=k * .9, w=2.6); k2 = v_(t, 30.9, 34.9, .7, 1.1); pon("gCHN", k2 * .8, 0, HUESO, edge=k2 * .9, w=2.6)
    f.pais("JAPÓN", -66, 42, .044, vis(t, 30.5, 34.4, .5), 0, 148, col=HUESO); f.pais("CHINA", -116, 34, .070, vis(t, 31.0, 34.4, .5), 0, 148, col=HUESO)
    ruta("sue", SUE, HUESO, vis(t, 31.2, 33.4, .4) * .8, 0, L(31.2, 32.4, t), w=4.5)
    f.cifra("12 DE OCTUBRE DE 1492", 540, 330, 92, vis(t, 32.6, 35.2, .5), BLANCO, BOL)
    # los dos la quieren
    a = v_(t, 35.3, 38.0, .7, .7)
    if a > 0:
        def cam(i, u, s=0): r = azar(i + 4 + s); y0, x0 = (39.5, -9) if s else (36.8, -6.5); y1 = li(44, -30, fila(i, 60, 1)); x1 = np.interp(y1, [-34, -8, 0, 8, 12, 25, 45], [-52, -35, -49, -60, -72, -80, -65]); return li(x0, x1, u), li(y0, y1, u) + 9 * np.sin(np.pi * u) * (1 if s else .3), .4 + 2.5 * np.sin(np.pi * u)
        for s, c in ((0, NARANJA), (50, VERDE_)): f.aire.extend(corriente(t, 60, lambda i, u, s=s: cam(i, u, s), lambda u, i, c=c: (*c, liso(0, .06, u) * (1 - liso(.9, 1, u)) * (1 - liso(L(35.4, 37, t) * 1.12 - .12, L(35.4, 37, t) * 1.12, u)) * .9), .30, .36, 5, a, sombra=.3, hilo=.22))
    # el papa
    k = v_(t, 37.9, 40.8, .6, .8); pon("ITA VAT SMR", k * .55, .012 * k, HUESO, w=2.4)
    a = vis(t, 38.5, 40.4, .5); f.spr(e.img("punto", punto), 12.48, 41.9, 44 * pop(t, 38.5, .5), a, 1); f.spr(e.text("ROMA", px=150, track=.08), 13.1, 41.9, 96, a, 1, pivot=(0, .5)); f.cifra("ALEJANDRO VI", 540, 330, 110, vis(t, 38.95, 40.6, .45), BLANCO, BOL)

    # ---------- 1493: la línea del papa ----------
    W1, E1 = L(44.7, 46.3, t), L(46.5, 48.1, t); k = 1 - L(49.0, 50.4, t) * .55; f.lado = (li(L93, L94, mov), W1 * k * (1 - L(61.6, 64, t)), E1 * k * (1 - L(61.6, 64, t)), 0)
    f.cifra("1493", 275, 330, 150, vis(t, 40.2, 48.6, .5), BLANCO, BOL)
    f.pais("ESPAÑA", -62, 17, .080, vis(t, 45.3, 49.3, .55), 0, 116); f.pais("PORTUGAL", -9, -17, .074, vis(t, 47.0, 49.3, .55), 0, 116)
    # la vuelta por el Atlántico
    a = vis(t, 49.9, 55.6, .6); u = L(50.1, 53.6, t); ruta("vol", VOL, (.55, 1., .55), a, 0, u); a > .01 and nao(f, VOL, u, .092, a)
    # ---------- 1494: Tordesillas ----------
    f.velo(365, 1000, 300, vis(t, 55.8, 61.4, .5)); f.cifra("TRATADO DE TORDESILLAS", 540, 320, 104, vis(t, 55.9, 61.4, .5), BLANCO, BOL); f.cifra("1494", 540, 420, 84, vis(t, 56.3, 61.4, .5), ORO, BOL)
    a = vis(t, 58.0, 62.2, .5); x = li(L93, L94, mov)
    if a > .01 and mov > .03: P = [(L93, 24), (x, 24)]; f.linea("med%.3f" % x, P, BLANCO, a, w=5, dash=None); f.pais("%s km" % f"{int(round(1500 * mov / 50) * 50):,}".replace(",", "."), -22.2, 24, .050, a * L(.25, .5, mov), 0, 94)
    f.pais("ESPAÑA", -72, 17, .070, vis(t, 60.6, 62.6, .5), 0, 92); f.pais("PORTUGAL", -11, -16, .070, vis(t, 60.6, 62.6, .5), 0, 92)

    # ---------- la línea corta Sudamérica ----------
    k = v_(t, 65.7, 69.4, .7, 1.); pon("BR_E", k * .5, 0, VERDE_, edge=0)
    # Cabral
    a = vis(t, 67.8, 76.6, .7); u = L(68.2, 73.0, t); ruta("cab", CAB, (.55, 1., .55), a, 0, u); a > .01 and nao(f, CAB, u, .088, a); ruta("ind", IND, HUESO, vis(t, 69.9, 73.4, .5) * .75, 0, L(70, 71.6, t), w=4.5)
    f.cifra("1500", 540, 330, 150, vis(t, 67.8, 72.6, .5), BLANCO, BOL)
    f.pais("A la India", -8, -30.5, .046, vis(t, 70.5, 72.8, .4), 0, 96, col=HUESO, track=.03)
    # la punta que cae de su lado, y se queda como semilla del avance
    ek = v_(t, 74.0, 97.2, .8, 1.2); up = .020 * pop(t, 74.6, .8) * (1 - L(80.6, 82, t)); es = L(91.4, 93.0, t); fin = L(96.6, 98.2, t)
    lf = .020 * es * (1 - fin); pon("BR_E", max(k * .5, ek * .95), max(up, lf), VERDE_, ecol=AMARILLO, edge=ek * (1 - .75 * L(83.4, 85, t) + .75 * es) * .95, w=4) if ek > .004 else None
    # 370 leguas desde Cabo Verde
    a = vis(t, 78.0, 81.2, .6); f.linea("leg", [(-25.2, 17), (L94, 17)], BLANCO, a, w=5, dash=None, fin=max(.01, L(78.1, 79.4, t))); f.pais("370 leguas", -36, 20.3, .062, vis(t, 78.7, 81.2, .5), 0, 61, track=.04); f.spr(e.img("punto", punto), -25.2, 17, 30, a, 1); f.pais("Cabo Verde", -22.5, 12.9, .040, a, 0, 61, track=.03)
    # primeros asentamientos en la costa
    for i, (lo, la) in enumerate(((-46.39, -23.97), (-34.86, -8.01), (-38.51, -12.97), (-43.18, -22.91), (-40.29, -20.32), (-39.06, -14.79))): s = 81.6 + i * .22; f.spr(e.img("punto", punto), lo, la, 34 * max(0, pop(t, s, .5)), vis(t, s, 87, .5), 1)
    # ---------- el avance ----------
    av = L(83.6, 90.6, t) * .35 + float(np.clip((t - 83.8) / 6.6, 0, 1)) * .65
    g = v_(t, 83.5, 92.6, .3, 1.3); pon("BRA", g * .95, 0, VERDE_, edge=0, crec=max(.001, av * 1.06)) if 83.5 < t < 93 else None
    # si se hubiera respetado
    w = es * (1 - fin); pon("BR_O", w * .95, .020 * w, NARANJA, ecol=(1, .74, .36), w=3.4)
    f.pais("75 %", -57.5, -7.5, .100, vis(t, 93.0, 96.9, .5), .022, 58, track=.02); f.pais("25 %", -41.6, -11, .052, vis(t, 93.4, 96.9, .5), .022, 58, track=.02)
    # ---------- independencias y mapa de hoy ----------
    if t > 96.4:
        s_ = 1 - L(107.4, 109.4, t); b = L(96.7, 98.3, t) * s_; hab = L(103.0, 103.9, t); pon("BRA", b * .95, (.012 * b + .012 * pop(t, 103.2, .8)) * s_, VERDE_, ecol=AMARILLO, w=4.4)
        for i, c in enumerate("VEN COL ECU PER BOL PRY URY ARG CHL".split()):
            q = L(97.9 + i * .32, 98.8 + i * .32, t) * s_; h = L(105.0, 106.6, t); pon(c, q * li(.55, .95, h), (.006 * q + .006 * h) * s_, NARANJA, ecol=(1, .74, .36), w=1.5 if c == "CHL" else 2.2, edge=q * (.22 if c == "CHL" else .8))
    R("PORTUGUÉS", -53, -10, .068, 103.4, 108.0, 71, .026); f.pais("ESPAÑOL", -64.3, -33, .056, vis(t, 106.1, 108.0, .5), .016, 71)
    f.groups = _agrupa(dict(sorted(expande(G).items())))
def expande(G):
    r = {}
    for w, g in G.items():
        for c in w.split(): r[c] = {k: v for k, v in g.items() if k != "orden"}
    return r
