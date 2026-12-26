"""Todo el vídeo en función del segundo de la voz: cámara, luz, rótulos y dibujos. Los tiempos salen de tiempos.py (palabras)."""
import math, os, numpy as np, cv2
import geo
from engine import *
from engine import H as H_
from tiempos import P as PAL, FIN, cue, lineas
CH, HU, LL, MH = (-78.8175, -1.4692), (-77.604, -9.1215), (-78.105, -9.615), 6768      # Chimborazo, Huascarán (y su altura), desierto
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k; v_ = lambda t, a, b, e=.6, s=.6: L(a, a + e, t) * (1 - L(b - s, b, t)); Dr = "l"
def H(w, y=.07):
    """inclinación que deja el horizonte de la Tierra a la altura «y» del cuadro (0 = arriba)"""
    R = 1 / (math.radians(w) * math.cos(math.radians(25))); a, b = 0., 85.
    for _ in range(40):
        p = (a + b) / 2; q = math.radians(p); X, Y = DIST * math.sin(q), R + DIST * math.cos(q); k = math.asin(R / math.hypot(X, Y)) - (q - math.atan2(X, Y)); a, b = (p, b) if .5 - math.tan(min(k, 1.4)) / (2 * math.tan(FOV / 2)) < y else (a, p)
    return p
S = {k: cue(k) for k in "gancho dist suelo sat sube nieve tropico fin".split()}
T = dict(chim=cue("gancho", "chimborazo"), si=cue("gancho", "si"), si2=cue("gancho", "congela", fin=True), km=cue("dist", "ciento"), cancha=cue("dist", "cancha") - .5, pelo=cue("dist", "grosor") - .4, luz=cue("suelo", "luz"), suelo=cue("suelo", "calienta", 1), abajo=cue("suelo", "y", 1),
         casi=cue("sat", "casi"), cima=cue("sat", "cima"), si_=cue("sube", "sí"), arriba=cue("sube", "arriba"), prom=cue("sube", "promedio"), dev=cue("nieve", "devuelve"), peru=cue("tropico", "perú"), cerca=cue("tropico", "setenta"))
s = S; F_ = FIN
CAM = Cam([
 (-.6, -78.815, -1.4685, .165, H(.165, .17), 38), (T["si"] + .4, -78.8165, -1.469, .20, H(.20, .17), 66, Dr),
 (s["dist"] + 1.3, -74, -12, 300, 0, 0), (s["suelo"] + .1, -78, -12, 290, 0, 0, Dr),
 (T["luz"] + .5, -77.9, -9.7, 5.4, H(5.4, .11), 44), (s["sat"] - .5, -77.9, -9.65, 4.8, H(4.8, .11), 54, Dr),
 (s["sat"] + 1.3, -77.86, -9.40, 1.75, 14, 24), (s["sube"] - .2, -77.86, -9.39, 1.62, 18, 28, Dr),
 (T["si_"] - .1, -78.02, -9.52, 1.5, H(1.5, .16), 42), (T["arriba"], -77.96, -9.46, 1.4, H(1.4, .16), 44, Dr), (T["prom"] - .2, -77.76, -9.27, .95, H(.95, .15), 47, Dr), (s["nieve"] - .3, -77.64, -9.155, .62, H(.62, .15), 50, Dr),
 (s["nieve"] + .8, -77.612, -9.125, .30, 60, 58), (s["tropico"] - .2, -77.608, -9.122, .26, 61, 72, Dr),
 (T["peru"] - .1, -75.2, -9.9, 21, 14, 0), (s["fin"] - .2, -75.0, -10.2, 19.5, 18, 0, Dr),
 (s["fin"] + 2.0, -68, -20, 62, H(62, .20), 0), (F_ + .5, -70, -17, 42, H(42, .18), 4, Dr)])
def cortes():
    """dónde se cambian las texturas: cada tramo lento va entero; en los viajes, un corte cada vez que el encuadre se dobla"""
    r = [0.]; w0 = CAM.at(0).w; k = 0.
    for t in np.arange(0, F_, .1):
        w = CAM.at(t).w; v = CAM.at(t); u = CAM.at(r[-1]); k = max(k, abs(math.log(w / w0)), math.hypot(v.x - u.x, v.y - u.y) / max(v.w, u.w))
        if k > .62: r.append(round(float(t), 1)); w0 = w; k = 0.
    return [c for i, c in enumerate(r) if i == 0 or c - r[i - 1] > .01] + [F_ + .1]
CORTES = cortes()
SEM, MED = "barlow-condensed-latin-600-normal", "barlow-condensed-latin-500-normal"; CX = 502; Y_SUB = 1262
ORO, HUESO, CIELO, BRASA = (1., .78, .34), (.96, .94, .88), (.56, .84, 1.), (1., .50, .20)
RAMPA = np.array([[-42, .22, .45, .95], [-20, .45, .74, 1.], [0, .80, .93, 1.], [14, .98, .92, .74], [28, 1., .68, .28], [44, 1., .38, .14]])
def color(c): return tuple(float(np.interp(c, RAMPA[:, 0], RAMPA[:, i])) for i in (1, 2, 3))
def grados(v, m): return m * v.kz * v.w * 360
def pantalla(f, lon, lat, m=0.):
    v = f.v; q = v.esf([[(float(geo.mx(lon)) - v.x) / v.w, -(float(geo.my(lat)) - v.y) / v.w, (m - f.h0) * v.kz]])[0]; P = v.vp @ np.r_[q, 1.]; return (P[0] / P[3] * .5 + .5) * W, (1 - (P[1] / P[3] * .5 + .5)) * H_
MARCAS = []      # (texto, x0, y0, x1, y1) de cada rótulo del fotograma: para comprobar la zona segura
def suelo_(v, x, y):
    """lon/lat del punto que está a (x, y) anchos de cuadro del centro, en los ejes de la cámara"""
    x, y = np.asarray(x, float), np.asarray(y, float); c, k = math.cos(v.b), math.sin(v.b); return geo.inv(v.x + (x * c + y * k) * v.w, v.y - (-x * k + y * c) * v.w)
HIELOS = [(-77.62, -9.05), (-76.90, -10.27), (-76.05, -11.88), (-73.13, -13.18), (-72.10, -13.22), (-71.10, -13.80), (-70.88, -13.93), (-69.80, -14.45), (-72.60, -15.52), (-71.88, -15.79)]      # Blanca, Huayhuash, Central, Vilcabamba, Urubamba, Vilcanota, Quelccaya, Apolobamba, Coropuna, Ampato
_PE = None
def peru():
    global _PE
    if _PE is None: g = geo.countries()["PER"][2]; g = max(getattr(g, "geoms", [g]), key=lambda q: q.area); c = np.array(g.exterior.coords); _PE = np.c_[geo.inv(c[:, 0], c[:, 1])]
    return _PE
def rot(f, st, x, y, size, a, col=BLANCO, font=SEM, pivot=(.5, .5)):
    if a <= .003: return
    tx, wh, ex = f.e.text(st, font, px=220 if size > 100 else 130, track=.01, shadow=.62); w = size / ex * (wh[0] / wh[1]) - size * .6; f.spr((tx, wh, ex), 0, 0, size, a, 2, col, pivot, px=(x, y)); a > .05 and MARCAS.append((st, x - pivot[0] * w, y - size * .5, x + (1 - pivot[0]) * w, y + size * .5))
def aguja(f, st, lon, lat, m, a, size=92, col=BLANCO, largo=105):
    """número sobre una línea fina que señala su sitio exacto"""
    if a <= .003: return
    x, y = pantalla(f, lon, lat, m); f.trazos.append(("aguja", x, y, largo * min(1, a * 1.3), a, col)); rot(f, st, x, y - largo - size * .52, size, a, col)

SUB = None
def subtitulo(f, t):
    global SUB
    if SUB is None:
        from PIL import ImageFont; ft = ImageFont.truetype(f"{HERE}/../public/fonts/{SEM}.ttf", 200); SUB = lineas(lambda s: ft.getlength(s) / 200 * 74 * 1.02, 770)
    for st, a, b in SUB:
        if a <= t < b: rot(f, st, CX, Y_SUB, 74 * 1.2, min(1, (t - a) / .10 + .25), HUESO)

def pinta(f, t):
    MARCAS.clear(); f.trazos = []; v = f.v; f.borders = 0.; f.dim, f.desat = 1., 0.; f.fade = L(-.3, .5, t) * (1 - L(F_ - .8, F_ - .1, t)); f.nube = .8 * L(12., 60., v.w * 360) * (1 - v_(t, s["suelo"], s["sube"], .5, .5)); f.t0 = 28.
    # ---------- gancho ----------
    aguja(f, "6.263 m", *CH, 6263, vis(t, T["chim"], T["si2"], .5), 100); f.kalt = .55 * v_(t, cue("gancho", "hielo") - .6, s["dist"] + .5, 1.6, .6); f.t0 = 18.
    # ---------- la distancia ----------
    f.trazos.append(("espacio", v_(t, s["dist"] + .3, s["suelo"] + .1, 1., .6), vis(t, T["cancha"], T["pelo"] + .3, .6), vis(t, T["pelo"], s["suelo"] - .1, .5), L(T["km"] - .6, T["km"] + .8, t)))
    q = vis(t, T["km"], T["cancha"] + .2, .5); rot(f, "150.000.000 km", CX + 32, 610, 68, q, HUESO, pivot=(0, .5)); q = vis(t, T["cancha"] + .3, T["pelo"], .5); rot(f, "100 m", CX + 108, 610, 68, q, HUESO, pivot=(0, .5))
    q = vis(t, T["pelo"] + .3, s["suelo"] - .1, .5); rot(f, "cabello", CX - 250, 585, 58, q, (.95, .78, .60), pivot=(1, .5)); rot(f, "la cima", CX + 250, 585, 58, q, ORO, pivot=(0, .5))
    # ---------- la luz baja, el suelo se calienta, el suelo calienta el aire ----------
    a = v_(t, T["luz"] - .3, s["sat"] + .3, .8, .8)
    if a > 0:
        g = v.w * 360; ab = T["abajo"]; sol = a * (1 - .55 * L(ab, ab + 1., t))
        cam = lambda i, u: (*suelo_(v, li(-.55, .55, fila(i, 30)) + .16 * (1 - u), li(-.42, .16, azar(i * 3.1 + 5))), g * .62 * (1 - u) + grados(v, 150))
        f.aire.extend(corriente(t, 30, cam, lambda u, i: (*ORO, liso(0, .25, u) * .95), .42, .34, 7., sol, sombra=0, hilo=.10))
        calor = lambda i, u: (*suelo_(v, li(-.55, .55, fila(i, 60)) + .007 * np.sin(u * 6.5 + i * 2.1 - t * 1.6), li(-.45, .08, azar(i * 1.7 + 9))), g * .17 * u + grados(v, 150))
        f.aire.extend(corriente(t, 60, calor, lambda u, i: (1., .80 - .10 * u, .52, liso(0, .15, u) * (1 - u) ** 1.1 * .85), .26, .62, 8., a * L(ab - .3, ab + .9, t), sombra=0, hilo=0, aura=.16))
    f.klst = L(T["suelo"] - .3, T["suelo"] + 1.6, t) * (1 - L(T["si_"] - .4, T["si_"] + 1.2, t))
    # ---------- lo que midió el satélite ----------
    aguja(f, "49 °C", *LL, 700, vis(t, T["casi"] - .2, s["sube"] - .1, .5), 112, (1., .93, .80)); aguja(f, "−5 °C", *HU, MH, vis(t, T["cima"], s["sube"] - .1, .5), 112, (.86, .96, 1.))
    # ---------- el aire que sube ----------
    a = v_(t, s["sube"] + .3, s["nieve"] + .2, .7, .7); u = L(T["si_"] + .1, s["nieve"] - .7, t); alt_ = MH * float(np.clip((t - T["si_"] - .1) / (s["nieve"] - .7 - T["si_"] - .1), 0, 1) * .55 + u * .45); T_ = 33 - 6.5 * alt_ / 1000
    if a > 0:
        f.trazos.append(("burbuja", a, alt_ / MH, T_, t)); q = vis(t, T["si_"] - .2, s["nieve"], .5); rot(f, f"{min(MH, int(round(alt_ / 10) * 10)):,} m".replace(",", "."), CX, 1040, 84, q, BLANCO)
        rot(f, "−6,5 °C por km", CX, 1138, 84, vis(t, T["prom"] + .3, s["nieve"], .5), (.80, .93, 1.))
    f.kalt = max(f.kalt, .72 * v_(t, T["si_"], s["nieve"] + .8, 1.4, 1.0)); f.t0 = 33. if t > s["suelo"] else f.t0
    # ---------- sol que quema, nieve que devuelve la luz ----------
    a = v_(t, s["nieve"] + .5, s["tropico"] + .2, .8, .6)
    if a > 0:
        g = v.w * 360; reb = L(T["dev"] - .4, T["dev"] + .4, t); N = 15; X, Y = li(-.42, .42, fila(np.arange(N), N)), li(-.17, .15, azar(np.arange(N) * 2.3 + 4)); lo, la = suelo_(v, X, Y); base = grados(v, np.array([f.e.altura(float(geo.mx(p)), float(geo.my(q))) for p, q in zip(lo, la)]))[:, None]
        f.aire.extend(corriente(t, N, lambda i, u: (*suelo_(v, X[i] + .22 * (1 - u), Y[i]), base + g * .60 * (1 - u)), lambda u, i: (*ORO, liso(0, .2, u)), .48, .30, 5.5, a * .9, sombra=0, hilo=.10))
        f.aire.extend(corriente(t, N, lambda i, u: (*suelo_(v, X[i] - .30 * u, Y[i]), base + g * .55 * u), lambda u, i: (.86, .95, 1., (1 - liso(.45, 1, u)) * (i % 5 != 2)), .48, .30, 5.5, a * reb, sombra=0, hilo=.14))
        aguja(f, "80 %", *HU, MH, vis(t, T["dev"] + .5, s["tropico"], .5), 120, (.92, .97, 1.))
    # ---------- los glaciares tropicales del Perú ----------
    a = v_(t, T["peru"] - .5, s["fin"] + .5, .9, .8)
    if a > .003:
        f.linea("peru", peru(), ORO, a * .9, w=2.4, dash=None, halo=0)
        for i, (lo, la) in enumerate(HIELOS): x, y = pantalla(f, lo, la, 5200); f.trazos.append(("hielo", x, y, a * L(T["peru"] + .2 + i * .13, T["peru"] + .8 + i * .13, t), 1 + .12 * math.sin(t * 2.2 + i)))
        x, y = pantalla(f, -74.6, -7.2, 200); rot(f, "68 %", x, y, 130, vis(t, T["cerca"] - .4, s["fin"] + .1, .5), (.86, .96, 1.))
    subtitulo(f, t)
