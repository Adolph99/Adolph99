"""Todo el vídeo en función del segundo de la voz: cámara, luz, rótulos y dibujos. Los tiempos salen de tiempos.py (palabras)."""
import math, os, numpy as np, cv2
import geo
from engine import *
from engine import H as H_
from tiempos import P as PAL, FIN, cue, lineas
PO, LL, MH = (-97.2685, 19.0303), (-96.23, 19.17), 5605      # Pico de Orizaba (y su altura) y costa de Veracruz
VOLCANES = [(-97.2685, 19.0303, 5605, "orizaba"), (-98.6225, 19.0235, 5419, "popocatépetl"), (-98.6417, 19.1789, 5220, "iztaccíhuatl"), (-99.7575, 19.1020, 4680, "toluca")]
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k; v_ = lambda t, a, b, e=.6, s=.6: L(a, a + e, t) * (1 - L(b - s, b, t)); Dr = "l"
def H(w, y=.07):
    """inclinación que deja el horizonte de la Tierra a la altura «y» del cuadro (0 = arriba)"""
    R = 1 / (math.radians(w) * math.cos(math.radians(25))); a, b = 0., 85.
    for _ in range(40):
        p = (a + b) / 2; q = math.radians(p); X, Y = DIST * math.sin(q), R + DIST * math.cos(q); k = math.asin(R / math.hypot(X, Y)) - (q - math.atan2(X, Y)); a, b = (p, b) if .5 - math.tan(min(k, 1.4)) / (2 * math.tan(FOV / 2)) < y else (a, p)
    return p
S = {k: cue(k) for k in "gancho dist suelo sat sube nieve tropico fin".split()}
T = dict(ciento=cue("gancho", "ciento"), nieva=cue("gancho", "nieva"), cima0=cue("gancho", "cima"), si2=cue("gancho", "no", fin=True) + .3, km=cue("dist", "ciento"), cancha=cue("dist", "cancha") - .5, pelo=cue("dist", "grosor") - .4, luz=cue("suelo", "luz"), suelo=cue("suelo", "calienta", 1), abajo=cue("suelo", "y", 1),
         noche=cue("sat", "noches"), quince=cue("sat", "quince"), ori0=cue("sat", "orizaba"), seis=cue("sat", "seis"), si_=cue("sube", "sí"), arriba=cue("sube", "arriba"), prom=cue("sube", "promedio"), hum=cue("nieve", "húmedo"), choca=cue("nieve", "choca"), nubes=cue("nieve", "forma"), cae=cue("nieve", "cae"), nie=cue("nieve", "nieve"), sur=cue("tropico", "sur"), ori=cue("tropico", "orizaba"), tol=cue("tropico", "toluca"), pop=cue("tropico", "popocatépetl"), izt=cue("tropico", "iztaccíhuatl"))
s = S; F_ = FIN
CAM = Cam([
 (-.6, -96.180, 19.203, .115, H(.115, .17), -99), (T["ciento"] - .3, -96.198, 19.20, .14, H(.15, .17), -98, Dr), (T["nieva"] + .1, -97.255, 19.032, .22, H(.22, .17), -92), (s["dist"] - 1.0, -97.262, 19.031, .245, H(.245, .17), -78, Dr),
 (s["dist"] + 1.3, -97, 14, 300, 0, 0), (s["suelo"] + .1, -99, 14, 290, 0, 0, Dr),
 (T["luz"] + .5, -97.35, 19.25, 4.2, H(4.2, .11), -78), (s["sat"] - .5, -97.25, 19.2, 3.7, H(3.7, .11), -84, Dr),
 (s["sat"] + 1.3, -96.68, 19.06, 1.95, 16, -74), (s["sube"] - .2, -96.71, 19.06, 1.80, 20, -78, Dr),
 (T["si_"] - .1, -96.45, 19.14, 1.3, H(1.3, .16), -92), (T["arriba"], -96.55, 19.13, 1.2, H(1.2, .16), -94, Dr), (T["prom"] - .2, -97.02, 19.06, .75, H(.75, .15), -96, Dr), (s["nieve"] - .3, -97.17, 19.045, .56, H(.56, .15), -98, Dr),
 (s["nieve"] + 1.2, -97.20, 19.04, .42, H(.42, .16), -100), (T["nubes"], -97.225, 19.036, .33, H(.33, .16), -93, Dr), (T["cae"] + .2, -97.252, 19.032, .21, H(.21, .15), -84), (s["tropico"] - .2, -97.256, 19.031, .19, H(.19, .15), -78, Dr),
 (s["tropico"] + 1.9, -100.2, 19.6, 21, 12, -6), (T["sur"] + .7, -100.1, 19.5, 20, 13, -8, Dr), (T["ori"] - .1, -97.30, 19.035, .60, H(.60, .16), -89), *[(tt, lo, la, .60, H(.60, .16), b, Dr) for tt, lo, la, b in ((T["ori"] + .4, -97.36, 19.04, -89), (li(T["ori"], T["pop"], .52), -97.72, 19.06, -88), (li(T["ori"], T["pop"], .82), -98.12, 19.08, -88), (T["pop"] + .2, -98.46, 19.09, -87), (T["izt"] + .3, -98.68, 19.10, -86), (li(T["izt"], T["tol"], .62), -99.05, 19.10, -86), (li(T["izt"], T["tol"], .88), -99.42, 19.10, -85), (T["tol"] + .4, -99.68, 19.102, -84), (s["fin"] - .1, -99.76, 19.102, -83))],
 (s["fin"] + 2.2, -100, 16, 60, H(60, .20), 0), (F_ + .5, -101.5, 20, 38, H(38, .18), 4, Dr)])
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
def rot(f, st, x, y, size, a, col=BLANCO, font=SEM, pivot=(.5, .5)):
    if a <= .003: return
    tx, wh, ex = f.e.text(st, font, px=220 if size > 100 else 130, track=.01, shadow=.62); w = size / ex * (wh[0] / wh[1]) - size * .6; f.spr((tx, wh, ex), 0, 0, size, a, 2, col, pivot, px=(x, y)); a > .05 and MARCAS.append((st, x - pivot[0] * w, y - size * .5, x + (1 - pivot[0]) * w, y + size * .5))
def aguja(f, st, lon, lat, m, a, size=92, col=BLANCO, largo=105):
    """número sobre una línea fina que señala su sitio exacto"""
    if a <= .003: return
    x, y = pantalla(f, lon, lat, m); f.trazos.append(("aguja", x, y, largo * min(1, a * 1.3), a, col, size, len(st))); rot(f, st, x, y - largo - size * .52, size, a, col)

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
    nieva = v_(t, T["nieva"] - .5, s["suelo"], .8, .5); f.nev = max(nieva, v_(t, T["cae"] - .3, s["fin"] + 2.4, 1., .8)); f.cota = li(5500, 4000, L(T["nieva"] - .4, T["nieva"] + 2.4, t)) if t < s["suelo"] else li(5500, 3900, L(T["cae"] - .2, T["nie"] + 1.2, t))
    x, y = pantalla(f, *PO, MH); f.trazos.append(("copos", x, y, vis(t, T["nieva"], s["dist"] - .3, .7), t)); aguja(f, "5.605 m", *PO, MH, vis(t, T["cima0"], T["si2"], .5), 100)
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
        n_ = np.arange(110); cx, cy = li(-.55, .55, fila(n_, 110)), li(-.45, .10, azar(n_ * 1.7 + 9)); clo, cla = suelo_(v, cx, cy); hs = np.array([f.e.altura(float(geo.mx(p)), float(geo.my(q))) for p, q in zip(clo, cla)]); tierra = np.clip((hs - 8) / 40, 0, 1)[:, None]      # el calor solo sale de tierra firme
        calor = lambda i, u: (*suelo_(v, cx[i] + .007 * np.sin(u * 6.5 + i * 2.1 - t * 1.6), cy[i]), g * .17 * u + grados(v, hs[i] + 60))
        f.aire.extend(corriente(t, 110, calor, lambda u, i: (1., .80 - .10 * u, .52, liso(0, .15, u) * (1 - u) ** 1.1 * .85 * tierra[i[:, 0]]), .26, .62, 8., a * L(ab - .3, ab + .9, t), sombra=0, hilo=0, aura=.16))
    f.klst = L(T["suelo"] - .3, T["suelo"] + 1.6, t) * (1 - L(T["si_"] - .4, T["si_"] + 1.2, t))
    # ---------- lo que midió el satélite ----------
    f.lnoc = L(s["sat"] - .1, s["sat"] + 2., t); fin_ = s["sube"] - .1
    aguja(f, "15 °C", *LL, 30, vis(t, T["quince"] - .2, fin_, .5), 112, (1., .93, .80)); aguja(f, "−6 °C", *PO, MH, vis(t, T["seis"] - .2, fin_, .5), 112, (.86, .96, 1.))
    # ---------- el aire que sube ----------
    a = v_(t, s["sube"] + .3, s["nieve"] + .2, .7, .7); u = L(T["si_"] + .1, s["nieve"] - .7, t); alt_ = MH * float(np.clip((t - T["si_"] - .1) / (s["nieve"] - .7 - T["si_"] - .1), 0, 1) * .55 + u * .45); T_ = 30 - 6.5 * alt_ / 1000
    if a > 0:
        f.trazos.append(("burbuja", a, alt_ / MH, T_, t)); q = vis(t, T["si_"] - .2, s["nieve"], .5); rot(f, f"{min(MH, int(round(alt_ / 10) * 10)):,} m".replace(",", "."), CX, 1040, 84, q, BLANCO)
        rot(f, "−6,5 °C por km", CX, 1138, 84, vis(t, T["prom"] + .3, s["nieve"], .5), (.80, .93, 1.))
    f.kalt = max(f.kalt, .72 * v_(t, T["si_"], s["nieve"] + .8, 1.4, 1.0)); f.t0 = 30. if t > s["suelo"] else f.t0
    # ---------- el aire húmedo del Golfo sube por la montaña, forma nubes y nieva ----------
    a = v_(t, T["hum"] - .4, s["tropico"] + .1, .9, .6)
    if a > 0:
        N, K = 26, 14; n_ = np.arange(N); q = np.linspace(0, 1, K); ex = li(-.075, .075, fila(n_, N)); lo = li(-96.62, -97.262, q)[None] + 0 * ex[:, None]; la = li(19.13, 19.031, q)[None] + ex[:, None] * li(1., .42, q ** 1.6)[None]
        hs = np.array([[f.e.altura(float(geo.mx(p)), float(geo.my(k))) for p, k in zip(A_, B_)] for A_, B_ in zip(lo, la)]); hs = np.maximum.accumulate(cv2.GaussianBlur(hs.astype(np.float32), (5, 1), 1.1), 1) + li(140, 620, azar(n_ * 2.7 + 1))[:, None]
        def hum(i, u): i = np.broadcast_to(i, np.shape(u)); p = np.clip(u, 0, 1) * (K - 1); j = np.minimum(p.astype(int), K - 2); w = p - j; e = lambda M: M[i, j] * (1 - w) + M[i, j + 1] * w; return e(lo), e(la) + .0045 * np.sin(u * 7 + i * 1.9 - t * .5), grados(v, e(hs))
        frio = lambda u: liso(.35, .92, u); f.aire.extend(corriente(t, N, hum, lambda u, i: (li(1., .80, frio(u)), li(.84, .93, frio(u)), li(.60, 1., frio(u)), liso(0, .12, u) * (1 - liso(.93, 1, u))), .20, .30, 6., a, sombra=.30, hilo=.10))
        x, y = pantalla(f, *PO, MH); f.trazos.append(("nube", x, y, a * L(T["nubes"] - .5, T["nubes"] + 1.2, t), t, 1.)); f.trazos.append(("copos", x, y, a * L(T["cae"] - .1, T["nie"] + .4, t), t))
    # ---------- México al sur del trópico de Cáncer: los cuatro volcanes ----------
    f.capa[0] = .9 * v_(t, T["sur"] - .5, T["ori"] + 1.2, .9, .9)
    for i, (lo, la, m, w) in enumerate(VOLCANES): c = cue("tropico", w); x, y = pantalla(f, lo, la, m); f.trazos.append(("hielo", x, y, vis(t, c - .1, s["fin"] + .6, .6), 1 + 1.1 * math.exp(-max(0, t - c) * 2.2) + .10 * math.sin(t * 2.2 + i)))
    subtitulo(f, t)
