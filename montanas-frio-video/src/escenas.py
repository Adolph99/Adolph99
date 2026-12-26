"""Todo el vídeo en función del segundo de la voz: cámara, luz, rótulos y dibujos. Los tiempos salen de tiempos.py (palabras)."""
import math, os, numpy as np, cv2
import geo
from engine import *
from engine import H as H_
from tiempos import P as PAL, FIN, cue, lineas
EV, KI, LL = (86.925, 27.988), (37.355, -3.076), (86.60, 26.40)      # Everest, Kilimanjaro, llanura
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k; v_ = lambda t, a, b, e=.6, s=.6: L(a, a + e, t) * (1 - L(b - s, b, t)); Dr = "l"
def H(w, y=.07):
    """inclinación que deja el horizonte de la Tierra a la altura «y» del cuadro (0 = arriba)"""
    R = 1 / (math.radians(w) * math.cos(math.radians(25))); a, b = 0., 85.
    for _ in range(40):
        p = (a + b) / 2; q = math.radians(p); X, Y = DIST * math.sin(q), R + DIST * math.cos(q); k = math.asin(R / math.hypot(X, Y)) - (q - math.atan2(X, Y)); a, b = (p, b) if .5 - math.tan(min(k, 1.4)) / (2 * math.tan(FOV / 2)) < y else (a, p)
    return p
S = {k: cue(k) for k in "gancho dist suelo sat sube nieve kili fin".split()}
T = dict(ene=cue("gancho", "treinta"), si=cue("gancho", "si"), si2=cue("gancho", "congela", fin=True), km=cue("dist", "ciento"), cancha=cue("dist", "cancha") - .5, sube=cue("dist", "subir"), pelo=cue("dist", "grosor") - .4, aire=cue("suelo", "lo", 0), luz=cue("suelo", "luz"), suelo=cue("suelo", "calienta", 1), abajo=cue("suelo", "y", 1),
         cuarenta=cue("sat", "más"), cima=cue("sat", "cima"), si_=cue("sube", "sí"), arriba=cue("sube", "arriba"), exp=cue("sube", "expande"), prom=cue("sube", "promedio"), quema=cue("nieve", "quema"), congela=cue("nieve", "mientras"), nieve=cue("nieve", "nieve"), dev=cue("nieve", "devuelve"), poco=cue("kili", "poco"), kili=cue("kili", "kilimanjaro"), aqui=cue("fin", "aquí"), oc=cue("fin", "fondo"))
s = S; F_ = FIN
CAM = Cam([
 (-.6, 86.93, 27.95, .74, H(.74, .16), -28), (T["si"] + .4, 86.93, 27.96, 1.05, H(1.05, .15), -8, Dr),
 (s["dist"] + 1.3, 80, 12, 300, 0, 0), (s["suelo"] + .1, 88, 12, 290, 0, 0, Dr),
 (T["luz"] + .5, 86.2, 26.3, 8.2, H(8.2, .10), -6), (s["sat"] - .5, 86.4, 26.5, 7.2, H(7.2, .10), 3, Dr),
 (s["sat"] + 1.2, 86.55, 27.15, 4.9, 12, 0), (s["sube"] - .2, 86.55, 27.2, 4.6, 16, 0, Dr),
 (T["si_"] - .1, 86.7, 26.75, 3.0, H(3.0, .16), 0), (T["arriba"], 86.75, 26.95, 2.7, H(2.7, .16), 1, Dr), (T["prom"] - .2, 86.86, 27.55, 1.7, H(1.7, .15), 4, Dr), (s["nieve"] - .3, 86.92, 27.90, 1.15, H(1.15, .15), 8, Dr),
 (s["nieve"] + .7, 86.925, 27.968, .56, 62, 14), (s["kili"] - .2, 86.925, 27.972, .50, 62, 26, Dr),
 (T["poco"] + 1.2, 37.3, -1.7, 7.0, 24, 0), (T["kili"] - .6, 37.33, -2.1, 6.0, 30, 0, Dr), (T["kili"] + 1.0, 37.355, -3.066, .30, 58, 8), (s["fin"] - .2, 37.355, -3.066, .26, 59, 20, Dr),
 (s["fin"] + 2.0, 83, 20, 62, H(62, .20), 0), (F_ + .5, 85, 23.5, 42, H(42, .18), 4, Dr)])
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
    aguja(f, "8.849 m", *EV, 8849, vis(t, cue("gancho", "nueve") - .2, T["ene"] - .5, .5), 92)
    aguja(f, "−36 °C", *EV, 8849, vis(t, T["ene"], T["si2"], .5), 128, (.80, .93, 1.)); f.kalt = .55 * v_(t, T["ene"] - .3, s["dist"] + .5, 1.4, .6); f.t0 = 21.5
    # ---------- la distancia ----------
    f.trazos.append(("espacio", v_(t, s["dist"] + .3, s["suelo"] + .1, 1., .6), vis(t, T["cancha"], T["pelo"] + .3, .6), vis(t, T["pelo"], s["suelo"] - .1, .5), L(T["km"] - .6, T["km"] + .8, t)))
    rot(f, "150 millones de km", 560, 628, 62, vis(t, T["km"], T["cancha"] + .1, .5), ORO, pivot=(0, .5)) if False else None
    q = vis(t, T["km"], T["cancha"] + .2, .5); rot(f, "150.000.000 km", CX + 32, 610, 68, q, HUESO, pivot=(0, .5)); q = vis(t, T["cancha"] + .3, T["pelo"], .5); rot(f, "100 m", CX + 108, 610, 68, q, HUESO, pivot=(0, .5))
    q = vis(t, T["pelo"] + .3, s["suelo"] - .1, .5); rot(f, "cabello", CX - 250, 585, 58, q, (.95, .78, .60), pivot=(1, .5)); rot(f, "Everest", CX + 250, 585, 58, q, ORO, pivot=(0, .5))
    # ---------- la luz baja, el suelo se calienta, el suelo calienta el aire ----------
    a = v_(t, T["luz"] - .3, s["sat"] + .3, .8, .8)
    if a > 0:
        g = v.w * 360; lon0 = 86.35; ab = T["abajo"]; sol = a * (1 - .55 * L(ab, ab + 1., t))
        cam = lambda i, u: (lon0 + g * (li(-.55, .55, fila(i, 30)) + .16 * (1 - u)), li(22.8, 28.2, azar(i * 3.1 + 5)) + 0 * u, g * .62 * (1 - u) + grados(v, 150))
        f.aire.extend(corriente(t, 30, cam, lambda u, i: (*ORO, liso(0, .25, u) * .95), .42, .34, 7., sol, sombra=0, hilo=.10))
        calor = lambda i, u: (lon0 + g * (li(-.55, .55, fila(i, 60)) + .007 * np.sin(u * 6.5 + i * 2.1 - t * 1.6)), li(21.6, 27.2, azar(i * 1.7 + 9)) + 0 * u, g * .17 * u + grados(v, 150))
        f.aire.extend(corriente(t, 60, calor, lambda u, i: (1., .80 - .10 * u, .52, liso(0, .15, u) * (1 - u) ** 1.1 * .85), .26, .62, 8., a * L(ab - .3, ab + .9, t), sombra=0, hilo=0, aura=.16))
    f.klst = L(T["suelo"] - .3, T["suelo"] + 1.6, t) * (1 - L(T["si_"] - .4, T["si_"] + 1.2, t))
    # ---------- lo que midió el satélite ----------
    aguja(f, "42 °C", *LL, 60, vis(t, T["cuarenta"] - .2, s["sube"] - .1, .5), 112, (1., .93, .80)); aguja(f, "−3 °C", *EV, 8849, vis(t, T["cima"], s["sube"] - .1, .5), 112, (.86, .96, 1.))
    # ---------- el aire que sube ----------
    a = v_(t, s["sube"] + .3, s["nieve"] + .2, .7, .7); u = L(T["si_"] + .1, s["nieve"] - .7, t); alt_ = 8849 * float(np.clip((t - T["si_"] - .1) / (s["nieve"] - .7 - T["si_"] - .1), 0, 1) * .55 + u * .45); T_ = 35 - 6.5 * alt_ / 1000
    if a > 0:
        f.trazos.append(("burbuja", a, alt_ / 8849, T_, t)); q = vis(t, T["si_"] - .2, s["nieve"], .5); rot(f, f"{min(8849, int(round(alt_ / 10) * 10)):,} m".replace(",", "."), CX, 1040, 84, q, BLANCO)
        rot(f, "−6,5 °C por km", CX, 1138, 84, vis(t, T["prom"] + .3, s["nieve"], .5), (.80, .93, 1.))
    f.kalt = max(f.kalt, .72 * v_(t, T["si_"], s["nieve"] + .8, 1.4, 1.0)); f.t0 = 35. if t > s["suelo"] else f.t0
    # ---------- sol que quema, nieve que devuelve la luz ----------
    a = v_(t, s["nieve"] + .5, s["kili"] + .2, .8, .6)
    if a > 0:
        g = v.w * 360; reb = L(T["dev"] - .4, T["dev"] + .4, t); N = 15; ex = lambda i: 86.925 + g * li(-.42, .42, fila(i, N)); ey = lambda i: 27.985 + g * .30 * (azar(i * 2.3 + 4) - .55)
        zt = {i: sum(c * c_ for c, c_ in ((1, 1),)) for i in range(1)}; base = np.array([f.e.altura(float(geo.mx(ex(i))), float(geo.my(ey(i)))) for i in range(N)])[:, None]
        f.aire.extend(corriente(t, N, lambda i, u: (ex(i) + g * .22 * (1 - u), ey(i) + 0 * u, grados(v, base) + g * .60 * (1 - u)), lambda u, i: (*ORO, liso(0, .2, u)), .48, .30, 5.5, a * .9, sombra=0, hilo=.10))
        f.aire.extend(corriente(t, N, lambda i, u: (ex(i) - g * .30 * u, ey(i) + 0 * u, grados(v, base) + g * .55 * u), lambda u, i: (.86, .95, 1., (1 - liso(.45, 1, u)) * (i % 5 != 2)), .48, .30, 5.5, a * reb, sombra=0, hilo=.14))
        aguja(f, "80 %", *EV, 8849, vis(t, T["dev"] + .5, s["kili"], .5), 120, (.92, .97, 1.))
    # ---------- Kilimanjaro ----------
    a = v_(t, T["poco"] - .1, T["kili"] + .2, .8, .7); f.linea("ecuador", [(x, 0.) for x in np.linspace(20, 60, 60)], ORO, a * .9, w=3.4, dash=None, halo=0); q = vis(t, T["poco"] + .5, T["kili"] - .2, .5)
    if q > .003: x, y = pantalla(f, 37.3, 0, 1200); rot(f, "ecuador", CX, y - 44, 60, q, ORO, MED)
    f.linea("dk", [(37.355, 0.), (37.355, -2.95)], HUESO, a, w=3.4, dash=.022, duty=.5, halo=0, fin=max(.01, L(T["poco"] + .6, T["poco"] + 1.6, t)))
    if q > .003: x, y = pantalla(f, 37.355, -1.5, 1000); rot(f, "340 km", x + 26, y, 66, vis(t, T["poco"] + 1.1, T["kili"] - .2, .5), HUESO, pivot=(0, .5))
    f.hielo = .55 * v_(t, T["kili"] + .8, s["fin"] + .3, .8, .6); aguja(f, "5.895 m", *KI, 5895, vis(t, T["kili"] + .9, s["fin"] - .1, .5), 92)
    subtitulo(f, t)
