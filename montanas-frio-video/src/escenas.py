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
 (-.6, -96.180, 19.203, .115, H(.115, .17), -99), (T["ciento"] - .3, -96.198, 19.20, .14, H(.15, .17), -98, Dr), (T["nieva"] + .1, -97.255, 19.032, .22, H(.22, .17), -92), (s["dist"] - 1.2, -97.262, 19.031, .245, H(.245, .17), -78, Dr),
 (s["dist"] + 1.6, -97, 14, 300, 0, 0), (s["suelo"] + .1, -99, 14, 290, 0, 0, Dr),
 (T["luz"] + .5, -97.35, 19.25, 4.2, H(4.2, .11), -78), (s["sat"] - .5, -97.25, 19.2, 3.7, H(3.7, .11), -84, Dr),
 (s["sat"] + 1.3, -96.68, 19.06, 1.95, 16, -74), (s["sube"] - .2, -96.71, 19.06, 1.80, 20, -78, Dr),
 (T["si_"] - .1, -96.45, 19.14, 1.3, H(1.3, .16), -92), (T["arriba"], -96.55, 19.13, 1.2, H(1.2, .16), -94, Dr), (T["prom"] - .2, -97.02, 19.06, .75, H(.75, .15), -96, Dr), (s["nieve"] - .3, -97.17, 19.045, .56, H(.56, .15), -98, Dr),
 (s["nieve"] + 1.2, -97.20, 19.04, .42, H(.42, .16), -100), (T["nubes"], -97.225, 19.036, .33, H(.33, .16), -93, Dr), (T["cae"] + .2, -97.252, 19.032, .21, H(.21, .15), -84), (s["tropico"] - .2, -97.256, 19.031, .19, H(.19, .15), -78, Dr),
 (s["tropico"] + 1.9, -100.2, 19.6, 21, 12, -6), (T["sur"] + .7, -100.1, 19.5, 20, 13, -8, Dr), (T["ori"] - .5, -97.36, 19.04, .74, H(.74, .16), -89), *[(tt, lo, la, .74, H(.74, .16), b, Dr) for tt, lo, la, b in ((T["ori"] + .1, -97.45, 19.045, -89), (li(T["ori"], T["pop"], .62), -97.78, 19.06, -88), (T["pop"] + .25, -98.18, 19.08, -88), (li(T["pop"], T["izt"], .8), -98.45, 19.09, -87), (T["izt"] + .35, -98.70, 19.10, -86), (li(T["izt"], T["tol"], .62), -99.08, 19.10, -86), (T["tol"], -99.48, 19.10, -85), (T["tol"] + .5, -99.62, 19.102, -84), (s["fin"] + .15, -99.68, 19.102, -83))],
 (s["fin"] + 3.0, -100, 16, 60, H(60, .20), 0), (F_ + .5, -101.5, 20, 38, H(38, .18), 4, Dr)])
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
def lejos(f, lon, lat, m=0.):
    """distancia de la cámara a un punto del mapa (la misma medida que usa el enfoque)"""
    v = f.v; q = v.esf([[(float(geo.mx(lon)) - v.x) / v.w, -(float(geo.my(lat)) - v.y) / v.w, (m - f.h0) * v.kz]])[0]; return float((v.vp @ np.r_[q, 1.])[3])
RC = np.random.default_rng(11); NC = 1700; CO = np.stack([RC.normal(0, .19, NC), RC.normal(0, .24, NC), RC.random(NC), .42 + .75 * RC.random(NC) ** 2.2, RC.uniform(0, 6.28, NC)], 1); NB = 26; CB = np.stack([RC.uniform(-60, 1140, NB), RC.random(NB), RC.uniform(9, 26, NB), RC.uniform(.6, 1.2, NB), RC.uniform(0, 6.28, NB)], 1)
def nevada(f, a, t, techo=.30):
    """copos en 3D alrededor de la cima: caen, los lleva el viento y se desenfocan según su distancia; unos pocos pasan muy cerca de la cámara"""
    if a <= .003: return
    v = f.v; x0, y0 = (float(geo.mx(PO[0])) - v.x) / v.w, -(float(geo.my(PO[1])) - v.y) / v.w; z0 = (MH - f.h0) * v.kz; k = (CO[:, 2] + t * .105 * CO[:, 3]) % 1.; w = CO[:, 4]
    q = v.esf(np.stack([x0 + CO[:, 0] + .030 * np.sin(t * 1.1 * CO[:, 3] + w) - .05 * k, y0 + CO[:, 1] + .024 * np.cos(t * .9 * CO[:, 3] + w * 2), z0 + techo - (techo + .22) * k], -1)); P = np.c_[q, np.ones(NC)] @ v.vp.T; Z = np.maximum(P[:, 3], .1); X, Y = (P[:, 0] / Z * .5 + .5) * W, (1 - (P[:, 1] / Z * .5 + .5)) * H_
    zf, ab = f.foco; cc = np.abs(np.clip(1 - zf / Z, -.85, 1)) * max(ab, 5.) * 2.2; r = 3.3 * CO[:, 3] * DIST / Z; al = a * np.sin(np.pi * k) ** .6 * np.exp(-(CO[:, 0] ** 2 + CO[:, 1] ** 2) / .22) * .95 * (r / (r + cc * .55)) ** 1.2; f.puntos.append(np.c_[X, Y, r, cc, np.tile([1.25, 1.32, 1.42], (NC, 1)), al])
    k = (CB[:, 1] + t * .10 * CB[:, 3]) % 1.; f.puntos.append(np.c_[CB[:, 0] + 60 * np.sin(t * .5 + CB[:, 4]) - 90 * k, -60 + 2040 * k, CB[:, 2], CB[:, 2] * .55, np.tile([.85, .95, 1.1], (NB, 1)), a * .15 * np.sin(np.pi * k) ** .5])
GN = np.random.default_rng(4); BUL = np.stack([GN.normal(0, 1, 16), GN.normal(0, 1, 16), GN.uniform(.65, 1.2, 16), GN.uniform(0, 1, 16)], 1)
def nubarron(f, a, t):
    """nube con volumen que crece sobre la cima y le da sombra"""
    if a <= .003: return
    e = .195; k = np.clip(a * 1.9 - BUL[:, 3] * .9, 0, 1); k = k * k * (3 - 2 * k); f.aire.append(("volumen", np.c_[PO[0] + BUL[:, 0] * e * .115 - .006, PO[1] + BUL[:, 1] * e * .10 + .004, e * .26 * BUL[:, 2] * (.45 + .55 * k), e * .115 * BUL[:, 2] * (.4 + .6 * k), k * .95], dict(base=grados(f.v, MH) + e * .05, tam=e * .44, sig=1.5, ero=.92, som=.38, tinte=(.90, .97, 1.10), ancla=PO, mov=(.031 + (t - T["nubes"]) * .0010, .017, .05 - (t - T["nubes"]) * .0016))))
R_ = np.random.default_rng(5); NM = 26; DIR = R_.normal(0, 1, (NM, 3)); DIR *= (R_.uniform(.25, .86, NM) / np.linalg.norm(DIR, axis=1))[:, None]; FA = R_.uniform(0, 6.28, (NM, 3)); _F = None
def fase(t):
    """integral de la velocidad de las moléculas (para que al frenar no salten)"""
    global _F
    if _F is None: x = np.arange(0, 200, .02); k = np.clip((x - T["si_"]) / (s["nieve"] - .7 - T["si_"]), 0, 1); _F = x, np.cumsum(1.0 - .72 * k) * .02
    return float(np.interp(t, *_F))
def burbuja(f, a, u, T_, t):
    """una porción de aire en cristal: las mismas moléculas en cada vez más sitio, más lentas y con escarcha según se enfría"""
    if a <= .003: return
    r = li(92, 178, u); x, y = CX + 6 * math.sin(t * .9), li(850, 770, u) + 5 * math.sin(t * 1.3); p = DIR + .11 * np.sin(FA + fase(t) * np.array([5.1, 4.3, 3.7]) * (1 + .25 * np.sin(FA))); g = t * .22; c, s_ = math.cos(g), math.sin(g); p = np.c_[p[:, 0] * c + p[:, 2] * s_, p[:, 1], -p[:, 0] * s_ + p[:, 2] * c]; p *= np.minimum(1, .90 / np.linalg.norm(p, axis=1))[:, None]
    f.objetos.append(("burbuja", dict(rec=(x - r * 1.75, y - r * 1.6, x + r * 1.75, y + r * 1.8), cen=(x, y, r), tem=color(T_), frio=float(np.clip((6 - T_) / 14, 0, 1)), mol=[tuple(q) for q in p[np.argsort(p[:, 2])]], a=a)))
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
    x, y = pantalla(f, lon, lat, m); f.puntos.append(np.array([[x, y, 5.5, 0, *(np.array(col) * 2.2), a], [x, y, 5, 24, *(np.array(col) * .55), a * .6]])); f.trazos.append(("aguja", x, y, largo * min(1, a * 1.3), a, col, size, len(st))); rot(f, st, x, y - largo - size * .52, size, a, col)

SUB = None
def subtitulo(f, t):
    global SUB
    if SUB is None:
        from PIL import ImageFont; ft = ImageFont.truetype(f"{HERE}/../public/fonts/{SEM}.ttf", 200); SUB = lineas(lambda s: ft.getlength(s) / 200 * 74 * 1.02, 770)
    for st, a, b in SUB:
        if a <= t < b: rot(f, st, CX, Y_SUB, 74 * 1.2, min(1, (t - a) / .10 + .25), HUESO)

def pinta(f, t):
    MARCAS.clear(); f.trazos = []; v = f.v; f.borders = 0.; f.foco = enfoque(v, t, f); f.dim, f.desat = 1., 0.; f.fade = L(-.3, .5, t) * (1 - L(F_ - .8, F_ - .1, t)); f.nube = .8 * L(12., 60., v.w * 360) * (1 - v_(t, s["suelo"], s["sube"], .5, .5)); f.t0 = 28.
    # ---------- gancho ----------
    nieva = v_(t, T["nieva"] - .5, s["suelo"], .8, .5); f.nev = max(nieva, v_(t, T["cae"] - .3, s["fin"] + 2.4, 1., .8)); f.cota = li(5500, 4000, L(T["nieva"] - .4, T["nieva"] + 2.4, t)) if t < s["suelo"] else li(5500, 3900, L(T["cae"] - .2, T["nie"] + 1.2, t))
    nevada(f, vis(t, T["nieva"], s["dist"] - .3, .7), t); aguja(f, "5.605 m", *PO, MH, vis(t, T["cima0"], T["si2"], .5), 100)
    # ---------- la distancia ----------
    a = v_(t, s["dist"] + .3, s["suelo"] + .1, 1., .6); ca, pe, y0, y1 = vis(t, T["cancha"], T["pelo"] + .3, .6), vis(t, T["pelo"], s["suelo"] - .1, .5), 513, 755
    if a > 0:
        f.objetos.append(("sol", dict(rec=(CX - 400, 30, CX + 400, 830), sol=(CX, 425, 62, 1 - .82 * pe), lin=(li(y1, y0, L(T["km"] - .6, T["km"] + .8, t)), y1, (1 - ca) * (1 - pe) * L(T["km"] - .6, T["km"] - .4, t)), a=a)))
        f.objetos.append(("cancha", dict(rec=(CX - 150, y0 - 45, CX + 150, y1 + 45), caja=(CX, (y0 + y1) / 2, 84., (y1 - y0) / 2 * 1.02), a=a * ca)))
        f.objetos.append(("lupa", dict(rec=(CX - 310, 585 - 310, CX + 310, 585 + 310), cen=(CX, 585, 232 * (.86 + .14 * pe)), a=a * pe)))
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
        burbuja(f, a, alt_ / MH, T_, t); q = vis(t, T["si_"] - .2, s["nieve"], .5); rot(f, f"{min(MH, int(round(alt_ / 10) * 10)):,} m".replace(",", "."), CX, 1040, 84, q, BLANCO)
        rot(f, "−6,5 °C por km", CX, 1138, 84, vis(t, T["prom"] + .3, s["nieve"], .5), (.80, .93, 1.))
    f.kalt = max(f.kalt, .72 * v_(t, T["si_"], s["nieve"] + .8, 1.4, 1.0)); f.t0 = 30. if t > s["suelo"] else f.t0
    # ---------- el aire húmedo del Golfo sube por la montaña, forma nubes y nieva ----------
    a = v_(t, T["hum"] - .4, s["tropico"] + .1, .9, .6)
    if a > 0:
        N, K = 26, 14; n_ = np.arange(N); q = np.linspace(0, 1, K); ex = li(-.075, .075, fila(n_, N)); lo = li(-96.62, -97.262, q)[None] + 0 * ex[:, None]; la = li(19.13, 19.031, q)[None] + ex[:, None] * li(1., .42, q ** 1.6)[None]
        hs = np.array([[f.e.altura(float(geo.mx(p)), float(geo.my(k))) for p, k in zip(A_, B_)] for A_, B_ in zip(lo, la)]); hs = np.maximum.accumulate(cv2.GaussianBlur(hs.astype(np.float32), (5, 1), 1.1), 1) + li(140, 620, azar(n_ * 2.7 + 1))[:, None]
        def hum(i, u): i = np.broadcast_to(i, np.shape(u)); p = np.clip(u, 0, 1) * (K - 1); j = np.minimum(p.astype(int), K - 2); w = p - j; e = lambda M: M[i, j] * (1 - w) + M[i, j + 1] * w; return e(lo), e(la) + .0045 * np.sin(u * 7 + i * 1.9 - t * .5), grados(v, e(hs))
        frio = lambda u: liso(.35, .92, u); f.aire.extend(corriente(t, N, hum, lambda u, i: (li(1., .80, frio(u)), li(.84, .93, frio(u)), li(.60, 1., frio(u)), liso(0, .12, u) * (1 - liso(.86, 1, u)) * .52), .20, .34, 9., a, sombra=.22, hilo=.06, aura=.20))
        nubarron(f, a * L(T["nubes"] - .5, T["nubes"] + 1.2, t), t); nevada(f, a * L(T["cae"] - .1, T["nie"] + .4, t), t, .13)
    # ---------- México al sur del trópico de Cáncer: los cuatro volcanes ----------
    f.capa[0] = .9 * v_(t, T["sur"] - 1.3, T["ori"] + 1.2, .9, .9)
    for i, (lo, la, m, w) in enumerate(VOLCANES): c = cue("tropico", w); x, y = pantalla(f, lo, la, m); q = vis(t, c - .1, s["fin"] + .6, .6); g = math.exp(-max(0, t - c) * 2.2); f.puntos.append(np.array([[x, y, 6, 52 + 50 * g, .55, .80, 1.1, q * (.16 + .42 * g)], [x, y, 2, 10, 1.6, 1.9, 2.2, q * (.12 + .38 * g)]]))
    subtitulo(f, t)
def enfoque(v, t, f):
    """profundidad de campo: solo en las vistas rasantes; el foco pasa de la playa a la cima y luego a cada volcán según se nombra"""
    ab = 6.5 * L(math.radians(48), math.radians(64), v.p) * (1 - L(1.4, 5., v.w * 360)); zf = DIST
    if T["ori"] - 1.2 < t < s["fin"] + 1.5: x = [T["ori"] - 1.2, T["ori"], T["pop"], T["izt"], T["tol"]]; d = [DIST, lejos(f, *VOLCANES[0][:3]), lejos(f, *VOLCANES[1][:3]), lejos(f, *VOLCANES[2][:3]), lejos(f, *VOLCANES[3][:3])]; zf = float(np.interp(t, x, np.maximum(d, 1.2))); ab *= .75
    elif t < s["dist"] or s["nieve"] < t < s["tropico"]: zf = li(DIST, max(1.2, lejos(f, *PO, MH)), L(T["ciento"] - .5, T["ciento"] + .8, t) if t < s["dist"] else 1.)
    return zf, ab
