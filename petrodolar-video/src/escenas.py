"""Todo el vídeo en una sola función de tiempo; los instantes salen de las palabras de la voz (tiempos.py). Un color por cosa: oro dorado, dólares verde, petróleo naranja; EE. UU. azul, Francia violeta, Arabia Saudita y vecinos turquesa, Irán e Irak rojo."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo, capas, rutas, caida
import tablas as TB
from tiempos import A, DUR
from rutas import R as RU, ORMUZ, arco
from engine import *
from engine import _agrupa
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
ROJ, AZU, VIO, TUR, ORO, DOL, PETR, CREMA = (.95, .16, .10), (.08, .36, 1.05), (.44, .24, .95), (.05, .62, .70), (1., .78, .26), (.26, .95, .46), (1., .50, .10), (.96, .90, .76)
PRO, PAZ, PVI, PTU, NEG, PVE = (.80, .13, .10), (.10, .36, .92), (.46, .28, .92), (.05, .55, .62), (.07, .12, .19), (.14, .62, .30)
# ---------- instantes ----------
ROM, YLO, HOY, AQUI = A("rompió"), A("Y lo que"), A("hoy tiene"), A("aquí.")
PRM, T35, ONZ, PORE, VAL = A("La promesa era"), A("35 dólares"), A("una onza de"), A("Por eso los"), A("valían")
FRAN, HAB, QOR, D65, CAMB, ESO, TM, DSD, BARC, AVI = A("Hasta que Francia"), A("Había más"), A("que oro"), A("En 1965,"), A("cambiaría"), A("En esos años,"), A("3.000 toneladas"), A("desde Nueva"), A("en barcos"), A("en aviones.")
LUE, FILA, POC, PERD = A("Luego,"), A("hicieron fila."), A("En poco más"), A("perdió más")
Q15, NIX, CIE, NIU, DIJ, NUN = A("15 de agosto"), A("El presidente"), A("cierra"), A("Ni una onza"), A("Dijo"), A("Nunca")
DEG, YAN, CAE = A("De golpe,"), A("ya no había"), A("Y empezó a caer.")
HAC, ALGO, PET = A("Hacía falta"), A("Algo que"), A("Petróleo.")
D74, FIR, DET, NING, SAUD, ARM = A("En 1974,"), A("firmaron"), A("Y detrás,"), A("ningún papel"), A("los saudíes"), A("y Estados Unidos los")
VEC, REG, C4, ASI, NEC, IND, ALE, JAP, HFR, MUN, PDL = A("Los vecinos"), A("Y de esta región"), A("cuatro de cada"), A("Así que,"), A("primero necesitabas"), A("La India."), A("Alemania."), A("Japón."), A("Hasta Francia."), A("El mundo le"), A("petrodólar.")
DESP, D90, INV, MED, MAY, BAS = A("Después vinieron"), A("En 1990,"), A("invadió"), A("medio millón"), A("La mayoría"), A("Las bases")
EST, NO, PIR, PIS, PPE, PERO, TAM = A("¿Están"), A("No."), A("por Irán,"), A("por Israel"), A("por el petróleo mismo."), A("Pero quien"), A("también cuida")
AHO, D26, PEA, SEG_, YUA, YFR, DESH, ULT, CASA = A("Y ahora aparece"), A("En 2026,"), A("peaje"), A("Y según"), A("en yuanes"), A("Y Francia,"), A("se deshizo"), A("último oro"), A("Ahora lo tiene")
PAH, DIM, ENQ, DOLF, OROF = A("Por ahora,"), A("Pero dime:"), A("¿en qué confiarías"), A("¿En el dólar…"), A("o en el oro?")
GOLPES = [(ROM + .15, 2.1), (NIU + .12, 1.5), (PET + .22, 1.8)]      # la cámara tiembla solo en estos tres
EU = (-96, 38.4); osc = lambda c, k=.62: tuple(q * k for q in c)
ARA = A("y Arabia Saudita")
# viajes cortos (1 a 1,4 s) que arrancan rápido y frenan largo; entre uno y otro la cámara sigue acercándose y girando: nunca se para
CAM = Cam([
 (-.6, *EU, 76, 31, -7), (ROM + .1, *EU, 67, 36, -3, "l"), (YLO - .1, *EU, 62, 35, 2, "l"), (YLO + 1.4, -38, 36, 150, 0, -3), (AQUI - 1.2, -30, 35, 138, 0, 2, "l"), (AQUI + .2, 47.0, 27.6, 38, 12, -8), (PRM - .2, 47.0, 27.5, 32, 20, -3, "l"),
 (PRM + 1.1, *EU, 74, 22, 6), (ONZ - .3, *EU, 68, 28, 2, "l"), (ONZ + .8, *EU, 61, 33, -3), (PORE - .2, *EU, 59, 35, -5, "l"), (PORE + 1.2, -46, 43, 134, 0, 3), (FRAN - .2, -40, 43, 122, 0, -2, "l"), (FRAN + 1.1, 2.4, 46.9, 20, 12, 8), (HAB - .2, 2.4, 46.8, 16.5, 22, 2, "l"),
 (HAB + 1.2, -44, 41, 138, 0, -3), (D65 - .2, -40, 41, 129, 0, 2, "l"), (D65 + 1.0, 2.4, 47, 23, 10, -8), (CAMB - .4, 2.4, 47, 20, 17, -3, "l"), (CAMB + .7, 1.6, 47.3, 15, 27, 3), (ESO - .1, 1.2, 47.3, 14, 30, 6, "l"),
 (ESO + .25, -3.5, 46.6, 34, 16, 5), (ESO + 1.55, -70.5, 40.9, 27, 14, -6), (DSD - .15, -70.6, 40.9, 20, 22, 1, "l"), (DSD + 1.3, -31, 46.0, 50, 14, -4), (BARC - .1, -14, 47.6, 48, 16, -2, "l"), (BARC + 1.0, -22, 47.5, 78, 16, 4), (LUE - .1, -24, 47.5, 72, 18, 2, "l"),
 (LUE + 1.25, -58, 43.2, 62, 12, -5), (POC - .1, -60, 42.8, 50, 20, 0, "l"), (POC + 1.2, -55, 42, 60, 18, 4), (Q15 - .5, *EU, 92, 10, -4, "l"), (Q15 + .9, *EU, 77, 20, 5), (NIX - .1, *EU, 73, 24, 3, "l"), (NIX + 1.0, -96, 38.2, 63, 32, -4), (NIU - .2, -96, 38.2, 58, 36, 0, "l"), (DIJ - .1, -96, 38.2, 57, 37, 1, "l"), (DIJ + 1.1, -96, 38.2, 70, 27, 6), (DEG - .2, -96, 38.2, 63, 32, 9, "l"),
 (DEG + 1.3, -36, 36, 150, 0, -3), (HAC - .2, -33, 36, 138, 0, 2, "l"), (HAC + 1.2, 14, 27, 170, 0, 4), (ALGO - .2, 17, 27, 158, 0, 0, "l"), (ALGO + 1.1, 22, 25, 172, 0, -3), (PET - .9, 24, 25, 162, 0, -1, "l"), (PET + .3, 46.5, 25.2, 37, 18, -9), (D74 - .2, 46.5, 25.0, 31, 27, -4, "l"),
 (D74 + 1.0, -94, 38.4, 78, 20, 6), (ARA - .2, -94, 38.4, 72, 24, 3, "l"), (ARA + 1.3, -25, 37, 178, 0, -3), (DET - .1, -23, 37, 168, 0, 1, "l"), (DET + 1.2, 44.5, 25, 46, 12, 7), (SAUD - .2, 44.5, 25, 40, 18, 2, "l"), (SAUD + 1.2, -25, 37, 178, 0, 3), (VEC - .2, -21, 36.5, 160, 0, -3, "l"),
 (VEC + 1.1, 50.5, 26.2, 28, 10, -8), (REG, 50.5, 26.2, 25, 15, -4, "l"), (ASI - .2, 50.5, 26.2, 20.5, 23, 3, "l"), (ASI + 1.3, 70, 24, 172, 0, 4), (IND - .3, 71, 24, 162, 0, 1, "l"), (IND + .5, 73, 24, 128, 0, -3), (ALE - .1, 73, 24, 125, 0, -3, "l"), (ALE + 1.0, 70, 26, 170, 0, 2), (MUN + .6, 68, 25, 158, 0, -1, "l"), (PDL + .3, 62, 24, 122, 0, -5), (DESP - .2, 60, 24, 110, 0, -1, "l"),
 (DESP + 1.1, 46.3, 30.2, 28, 8, 8), (INV - .5, 46.3, 30.2, 24, 13, 3, "l"), (INV + .6, 46.7, 30.0, 18, 20, -4), (MED - .6, 46.8, 29.9, 16.5, 23, -6, "l"), (MED + .6, 46.5, 27.4, 43, 8, 6), (EST - .2, 46.5, 27.5, 36, 16, -1, "l"), (EST + 1.0, 46.3, 27.8, 42, 10, -6), (PIR - .2, 46.3, 28, 38, 14, -3, "l"), (PIR + .9, 47.5, 29.3, 45, 10, 4), (PERO - .3, 47.3, 29.2, 41, 15, 0, "l"),
 (PERO + 1.1, 50.3, 26.9, 17, 18, -8), (TAM - .2, 50.4, 26.9, 14, 27, -3, "l"), (TAM + 1.0, 62, 22, 138, 0, 3), (AHO - .2, 61, 22, 129, 0, 0, "l"), (AHO + 1.3, 56.35, 26.5, 8.4, 10, -9), (PEA - .4, 56.37, 26.5, 6.6, 21, -1, "l"), (PEA + .7, 56.42, 26.56, 5.2, 27, 5), (YUA - .4, 56.42, 26.54, 4.9, 29, 9, "l"), (YUA + .7, 56.38, 26.5, 6.2, 22, 3), (YFR - .2, 56.38, 26.5, 5.9, 24, 1, "l"),
 (YFR + 1.4, -36, 45, 106, 10, 5), (ULT - .2, -34, 45, 97, 14, 0, "l"), (ULT + .2, -33, 45, 95, 15, -1, "l"), (CASA + .9, -2, 46, 62, 18, -7), (PAH - .2, -1, 46, 56, 22, -3, "l"), (PAH + 1.3, 62, 24, 152, 0, 3), (DIM - .2, 58, 24, 140, 0, -1, "l"), (DIM + 1.4, *EU, 78, 20, -7), (ENQ + .6, *EU, 70, 27, -2, "l"), (DUR + .6, *EU, 61, 34, 6, "l")])
ELENCO = (("USA FRA SAU GBR SUN CHN JPN AUS BRA ZAF TUR EGY SYR IRQ JOR ISR IRN YEM OMN ARE QAT KWT BHR", -9, MAY), ("USA FRA SAU GBR RUS CHN JPN AUS BRA ZAF TUR EGY SYR IRQ JOR ISR IRN YEM OMN ARE QAT KWT BHR", MAY, 1e9), ("DEU", ALE, 1e9), ("IND", IND, 1e9), ("BEL NLD", LUE, DEG))      # los mismos países que lleva con color el vídeo de referencia: aquí con su bandera, todo el vídeo (la URSS hasta 1991, después Rusia)
CREMB = (.93, .97, 1.)      # filo blanco de las fronteras con color
COSTA = capas.costa_golfo()
def _cortes():
    """parte el recorrido en tomas cuyas texturas caben en memoria"""
    import hashlib; p = f"{geo.CACHE}/cortes_{hashlib.md5(repr((CAM.k, ESC)).encode()).hexdigest()[:10]}.json"
    if os.path.exists(p): return json.load(open(p))
    c = [0.]; t = 0.; P = lambda a, b: sum((q[3] - q[1]) * (q[4] - q[2]) for q in plan(CAM, a, b)) / 1e6; tope = 26 if ESC < .7 else 90
    while t < DUR:
        d = 6.
        while d > .4 and P(t, min(t + d, DUR + .5)) > tope: d *= .8
        t += d; c.append(round(min(t, DUR + .5), 2))
    json.dump(c, open(p + str(os.getpid()), "w")); os.replace(p + str(os.getpid()), p); return c
CORTES = _cortes()

CAJ, CIANO_ = (-32, 14), (.38, .92, .88)      # punto del Atlántico donde se juntan los dólares
# ---------- rótulos ----------
BAR_ = HERE + "/../public/fonts/barlow-condensed-latin-%d-normal.ttf"
def _pill(st, col, tinta=(255, 255, 255)):
    """nombre sobre el mapa: letra limpia con sombra y un filo del color del actor"""
    def mk():
        f = ImageFont.truetype(BAR_ % 600, 128); w = f.getlength(st); m = 44; h = 164; im = Image.new("RGBA", (int(w) + 2 * m, h + 2 * 26), (0, 0, 0, 0)); s = Image.new("L", im.size, 0); d = ImageDraw.Draw(s); y = im.size[1] / 2 - 8; d.text((m + w / 2, y), st, 255, f, anchor="mm")
        c = tuple(int(255 * min(1, .30 + .85 * q)) for q in col); b = np.asarray(s, np.float32) / 255; b = np.clip(cv2.GaussianBlur(b, (0, 0), 12) * 1.7 + cv2.GaussianBlur(b, (0, 0), 3.5) * .8, 0, 1) * .86; im = Image.fromarray((np.dstack([np.zeros((*b.shape, 3)) + .02, b]) * 255).astype(np.uint8), "RGBA")
        d = ImageDraw.Draw(im); d.text((m + w / 2, y), st, tinta, f, anchor="mm"); col != NEG and d.rounded_rectangle([m, y + 62, m + w, y + 70], 4, fill=(*c, 255)); return im
    return mk
def _luz(): X, Y = np.meshgrid(np.linspace(-1, 1, 128), np.linspace(-1, 1, 128)); r = np.hypot(X, Y); q = np.exp(-(r / .10) ** 2) + .50 * np.exp(-(r / .34) ** 2) * np.clip(1.6 - 1.6 * r, 0, 1); c = np.exp(-(r / .13) ** 2)[..., None]; return Image.fromarray((np.dstack([.72 + .28 * np.repeat(c, 3, 2), np.clip(q, 0, 1)]) * 255).astype(np.uint8), "RGBA")
def _destello():
    """estrella de cuatro puntas, como el brillo de un metal pulido"""
    X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256)); r = np.hypot(X, Y); q = np.exp(-(r / .07) ** 2) + .9 * np.exp(-np.abs(Y) / .012) * np.exp(-np.abs(X) / .26) + .9 * np.exp(-np.abs(X) / .012) * np.exp(-np.abs(Y) / .26) + .30 * np.exp(-(r / .20) ** 2); return Image.fromarray((np.dstack([np.ones((256, 256, 3)), np.clip(q * np.clip(1.25 - 1.25 * r, 0, 1), 0, 1)]) * 255).astype(np.uint8), "RGBA")
def _aro(): X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256)); r = np.hypot(X, Y); q = np.exp(-((r - .86) / .035) ** 2) + .25 * np.exp(-((r - .80) / .10) ** 2); return Image.fromarray((np.dstack([np.ones((256, 256, 3)), np.clip(q, 0, 1) * (r < .99)]) * 255).astype(np.uint8), "RGBA")
CAJAS = []      # rectángulos de los rótulos del último fotograma, para tools/revisa.py
SEG = (92, 912, 352, 1150)      # zona segura menos la franja de los subtítulos

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = 1.04, .12; f.fade = 1.; f.marron, f.solido = 1., .80; G = {}; CAJAS.clear(); v = f.v
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2, ban=1., luzb=1.):
        for c in who.split():
            if c == "GOLFO": k *= .42
            if k > .004: G[c] = dict(k=k, lift=lift, col=col, ecol=ecol or CREMB, edge=k if edge is None else edge, wpx=w, on=min(1., k), ban=0. if c == "GOLFO" else ban, luzb=luzb)
    def xy(lo, la, lift=0.): P = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); return (P[0] / P[3] * .5 + .5) * W, (.5 - P[1] / P[3] * .5) * H
    def rot(st, x, y, tam, k, col, esc=1.):
        im = e.img(("pill", st, col), _pill(st, col)); h = tam * 1.31; w = h * im[1][0] / im[1][1]; q = min(1., (SEG[1] - SEG[0]) / w); h, w = h * q, w * q; x = clamp(x, SEG[0] + w / 2, SEG[1] - w / 2); y = clamp(y, SEG[2] + h / 2, SEG[3] - h / 2)
        CAJAS.append((st, x - w * .46, y - h * .38, x + w * .46, y + h * .38, k)); f.spr(im, 0, 0, h * esc, k, 2, px=(x, y))
    def pill(st, lo, la, tam, a, b, col=NEG, dx=0, dy=0., lift=0., d=.4):
        """rótulo junto a un punto del mapa (dx, dy en alturas de rótulo), siempre dentro de la zona segura"""
        k = vis(t, a, b, d)
        if k < .01: return
        x, y = xy(lo, la, lift); k *= 1 - L(120, 420, max(SEG[0] - x, x - SEG[1], SEG[2] - y, y - SEG[3])); k > .01 and rot(st, x + dx * tam, y + dy * tam, tam, k, col, li(.75, 1, min(1.1, pop(t, a, d))))
    def alto_(st, a, b, col=BLANCO, y=400, px=104, d=.30, golpe=0., velo=0.):
        """título: entra grande y se asienta si lleva golpe"""
        k = vis(t, a, b, d)
        if k < .01: return
        if velo: f.velo(y, 1080, px * 3.2, k * velo)   # sombra suave: sobre el hielo la letra clara se pierde
        F = ImageFont.truetype(BAR_ % 700, 220); im = e.text(st, "barlow-condensed-latin-700-normal", px=220, shadow=.85); w = F.getlength(st) / 220; q = min(px, 800 / w) * (1 + golpe * (1 - out(t, a, .22))); wd = w * min(px, 800 / w); CAJAS.append((st, 502 - wd / 2, y - px * .4, 502 + wd / 2, y + px * .4, k)); f.spr(im, 0, 0, q * 1.2, k, 2, col, px=(502, y))
    def barra(x0, x1, y, h, k, col):
        if k > .01 and x1 - x0 > 1: tx, wh, _ = e.img("raya", lambda: Image.new("RGBA", (64, 64), (255, 255, 255, 255))); f.spr((tx, (x1 - x0, h), 1), 0, 0, h, k, 2, col, px=((x0 + x1) / 2, y))
    def compara(a, b, filas, q):
        """barras a la misma escala"""
        k = vis(t, a, b, .3); X = 116; w = 600; F = lambda s_, p: ImageFont.truetype(BAR_ % 600, 150).getlength(s_) / 150 * p
        for i, (n, v_i, tx_, c, d2) in enumerate(filas):
            a0 = a + d2; y = 398 + 108 * i; kk = k * L(a0, a0 + .2, t); u = out(t, a0, .6)
            f.spr(e.text(n, "barlow-condensed-latin-600-normal", px=150, shadow=.85), 0, 0, 42 * 1.2, kk, 2, tuple(li(1, q_, .35) for q_ in c), px=(X + F(n, 42) / 2, y - 20)); x1 = X + max(9, w * v_i / q * u); barra(X - 3, x1 + 3, y + 25, 26, kk * .75, (.02, .03, .05)); barra(X, x1, y + 25, 20, kk, c)
            f.spr(e.text(tx_, "barlow-condensed-latin-700-normal", px=150, shadow=.85), 0, 0, 58 * 1.2, kk, 2, BLANCO, px=(X + F(n, 42) + 28 + F(tx_, 58) / 2 * 1.04, y - 22))
        if k > .3: CAJAS.append(("comparación", X, 350, X + w, 540, k))
    def nom(st, lo, la, px, a, b, lift=0.): f.spr(e.text(st, "barlow-condensed-latin-600-normal", px=110, shadow=.9), lo, la, px, vis(t, a, b, .4), 1, lift=lift)
    def raya(key, P, a, ini=0., fin=1., w=6., col=ORO, dash=None, lift=0., halo=True, ph=0.):
        if a < .01 or fin <= ini + 1e-4: return
        hc = tuple(q * .9 for q in col); halo and f.linea(key, P, hc, a, w=w, dash=None, ini=ini, fin=fin, halo=2, lift=lift); f.linea(key, P, (.03, .04, .06), a * .8, w=w + 4, dash=dash, duty=.58, ph=ph, ini=ini, fin=fin, halo=0, lift=lift); f.linea(key, P, col, a, w=w, dash=dash, duty=.58, ph=ph, ini=ini, fin=fin, halo=0, lift=lift); f.linea(key, P, tuple(li(q, 1, .75) for q in col), a * .85, w=w * .36, dash=dash, duty=.58, ph=ph, ini=ini, fin=fin, halo=0, lift=lift)
    def ruta(n, a, ini=0., fin=1., col=CREMA, w=4.2, dash=.020): raya(n, RU[n], a, ini, fin, w, col, dash)
    def luz(lo, la, a, px=150, col=(1., .93, .72)): f.spr(e.img("luz", _luz), lo, la, px, a, 1, col)
    def aro(lo, la, a0, px=260, col=BLANCO, d=1.1):
        u = (t - a0) / d
        if 0 < u < 1: f.spr(e.img("aro", _aro), lo, la, px * (.15 + .85 * (1 - (1 - u) ** 2)), (1 - u) ** 1.2 * .95, 1, col)
    def faro(P, a, col, px=150, late=0.): q = 1 + .16 * late * math.sin(t * 5.2); luz(*P, a, px * 1.5 * q, col); f.spr(e.img("punto", punto), *P, 30 * q, a, 1, tuple(li(1, c, .25) for c in col))
    def en(n, u):
        P = RU[n]; m = np.c_[geo.mx(P[:, 0]), geo.my(P[:, 1])]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(m, axis=0).T))]; q = lambda x: np.array([np.interp(x * d[-1], d, m[:, i]) for i in (0, 1)]); e_ = .004; p, g = q(u), q(min(1, u + e_)) - q(max(0, u - e_)); lo, la = geo.inv(*p); return float(lo), float(la), math.atan2(-g[1], g[0])
    def barcos(n, N, vel, tam, a, ini=0., fin=1., tipo=0, tinte=(0, 0, 0, 0), fase=0., para=None):
        """barcos en fila por la ruta; para = (instante, u) detiene la fila ahí"""
        if a < .01: return
        for i in range(N):
            u = ini + (fin - ini) * ((i / N + fase + t * vel) % 1); k = min(1, (u - ini) / (fin - ini) * 12, (fin - u) / (fin - ini) * 12); lo, la, r = en(n, u); ty = tipo if tipo < 2 else i % 2; f.naves.append((lo, la, r, tam, a * max(0, k), ty, tinte))
    def mercante(n, u, tam, a, iso=None, sentido=1, tipo=1, tinte=(0, 0, 0, 0), fijo=False):
        """un barco en el punto u de la ruta, con la insignia de su país siempre derecha"""
        if a < .01: return
        tam = tam if fijo else clamp(tam * (62 / (v.w * 360)) ** .8, .17, .62); lo, la, r_ = en(n, clamp(u, .002, .998)); f.naves.append((lo, la, r_ + (math.pi if sentido < 0 else 0), tam, a, tipo, tinte)); iso and f.spr(e.img(("tab", ("placa", iso)), TB._placa(iso)), lo, la, W * tam * .37, a, 1, lift=.01 * tam)
    def puntos(n, N, vel, a, px=34, ini=0., fin=1., col=(1., .93, .72)):
        for i in range(N): u = ini + (fin - ini) * ((i / N + t * vel) % 1); k = min(1, (u - ini) * 25, (fin - u) * 25); lo, la, _ = en(n, max(0, min(1, u))); luz(lo, la, a * max(0, k), px, col)
    def oro(lo, la, tam, fr, a, lift=0., giro=.35):
        f.pilas.append((lo, la, tam, fr, 0, a, giro, lift)); n = 2      # y destellos que se encienden por turnos en las aristas
        for i in range(n if fr > .1 and a > .05 else 0):
            u = t * .50 + i / n + .37 * i; j = math.floor(u); u -= j; h_ = lambda q: (math.sin(j * 12.9 + i * 78.2 + q) * 43758.5) % 1; k = math.sin(math.pi * min(1, u / .42)) ** 2 if u < .42 else 0.
            if k < .02: continue
            x, y = (h_(1.) - .5) * .74, (h_(2.) - .5) * .74; x, y = x * math.cos(giro) - y * math.sin(giro), x * math.sin(giro) + y * math.cos(giro); m = tam * v.w; lo2, la2 = geo.inv(float(geo.mx(lo)) + x * m, float(geo.my(la)) - y * m)
            f.spr(e.img("destello", _destello), float(lo2), float(la2), W * tam * (.20 + .10 * h_(3.)) * (.5 + .5 * k), .85 * a * k * min(1., fr * 2), 1, (1., .96, .82), lift=lift + tam * .34 * min(1., fr + .2), rot=.12 + u * .5)
    def barril(lo, la, tam, a, lift=0.): a > .01 and f.pilas.append((lo, la, tam, 1., 1, a, .25, lift))
    def flujo(key, P, a, col, N=7, vel=.16, w=4.2, fin=1., px=62, inv=False, fondo=.55):
        """intercambio: línea tenue con luces que la recorren"""
        if a < .01: return
        raya(key, P, a, 0, fin, w + .6, tuple(li(c, 1, .12) for c in col), .024, ph=t * .055 * (-1 if inv else 1)); P = np.asarray(P); N = (N + 1) // 2
        for i in range(N):
            u = (i / N + t * vel) % 1; u = 1 - u if inv else u; k = min(1, u * 9, (fin - u) * 9); x = u * (len(P) - 1); j = int(x); q = P[j] + (P[min(j + 1, len(P) - 1)] - P[j]) * (x - j); k > 0 and luz(*q, a * k, px, tuple(li(c, 1, .25) for c in col))
    def base(P, a0, b, col=(.35, .62, 1.05), px=130):
        k = v_(t, a0, b, .25, .5); k > .01 and (luz(*P, k, px * (1 + .12 * math.sin(t * 4 + P[0])), col), f.spr(e.img("punto", punto), *P, 26, k, 1, (.55, .78, 1.))); aro(*P, a0, 300, (.6, .8, 1.))
    EURO = {"GBR": (-1.2, 52.2), "FRA": (2.4, 47.2), "DEU": (10.2, 51), "CHE": (8.2, 46.8)}; FK = (-93, 38.6)
    BASES = [(48.1, 28.95), (47.58, 24.06), (51.31, 25.12), (36.79, 31.83), (54.55, 24.25)]

    # ---------- 1 · la promesa rota ----------
    if t < YLO + 1.2:
        c = ROM + .15; z = 1 - L(YLO + .3, YLO + 1.1, t); up = .060 * (.25 + .75 * L(0., ROM - .30, t)) * caida.cae(t, c, .22); q = L(c, c + .35, t); f.dim = li(1.04, .98, z)
        pon("USA", 1.15 * z, up, tuple(li(a, b, q) for a, b in zip(AZU, (.10, .22, .60))), edge=z, ecol=tuple(li(a, b, q) for a, b in zip((1., .85, .45), (1., .36, .28))), w=4, luzb=1 - .25 * q); oro(*FK, .33, 1 - 1.02 * L(c, c + .95, t), z, up); caida.polvo(f, t, c, ("USA",))
    if YLO < t < AQUI + .2:
        z = v_(t, YLO + .5, AQUI + .1, .5, .6); f.dim = li(f.dim, .74 + .36, z); pon("USA", .9 * z, 0, AZU)
        for i, P in enumerate(((-95, 39), EURO["GBR"], EURO["FRA"], (-50, -12), (45, 24), (24, -29), (60, 58), (100, 34), (32, 27), (53, 32))): flujo(f"w{i}", arco(P, CAJ, (.05, .10, .08, -.10, -.06, -.12, .10, .08, -.05, .05)[i]), z, CIANO_, 4, .22, 3.6, fin=L(YLO + .5 + .06 * i, YLO + 1.5 + .06 * i, t), px=44)
    if HOY < t < PRM + .7:
        z = v_(t, AQUI - .5, PRM + .5, .5, .6); f.dim = li(f.dim, .70 + .36, z); pon("SAU KWT QAT ARE BHR OMN JOR IRQ", .30 * z, 0, (.30, .46, .70), edge=.35 * z); pon("GOLFO", 1.5 * z, 0, (.10, .50, .85), edge=0); [base(P, AQUI - .1 + .09 * i, PRM + .5, px=190) for i, P in enumerate(BASES)]

    # ---------- 2 · qué se prometió ----------
    if PRM < t < FRAN + .7:
        z = v_(t, PRM + .4, FRAN + .5, .6, .6); f.dim = li(f.dim, .72 + .36, z); pon("USA", 1.0 * z, 0, AZU); oro(*FK, li(.33, .20, L(PORE, PORE + 1, t)), 1, z)
        pass
        g = v_(t, PORE, FRAN + .4, .6, .6)
        for i, (c, P) in enumerate((("GBR", EURO["GBR"]), ("FRA", EURO["FRA"]), ("DEU", EURO["DEU"]), ("ITA", (12.5, 42.8)), ("ESP", (-3.7, 40.2)), ("BRA", (-50, -12)), ("MEX", (-102, 23.5)))): a0 = PORE + .25 + .12 * i; pon(c, .55 * g * L(a0 + .5, a0 + 1, t), 0, DOL); flujo(f"g{i}", arco((-85, 38), P, -.14 if P[1] > 25 else .12), g, DOL, 6, .2, fin=L(a0, a0 + .9, t))

    # ---------- 3 · Francia saca la cuenta ----------
    if FRAN - .1 < t < HAB + .8:
        z = v_(t, FRAN + .2, HAB + .6, .6, .6); f.dim = li(f.dim, .72 + .36, z); pon("FRA", 1.15 * z, 0, VIO)
    if HAB < t < D65 + .7:
        z = v_(t, HAB + .3, D65 + .5, .6, .6); f.dim = li(f.dim, .66 + .36, z); pon("USA", .95 * z, 0, AZU); pon("FRA", 1.0 * z, 0, VIO); pon("GBR DEU ITA ESP BEL NLD CHE SWE", .62 * z, 0, DOL); pon("BRA MEX VEN", .5 * z, 0, DOL); oro(*FK, .20, .6, z)
        for i, P in enumerate((EURO["GBR"], (-3.7, 40.2), EURO["DEU"], (12.5, 42.8), (-50, -12), (-66, 7))): flujo(f"h{i}", arco((-85, 38), P, -.14 if P[1] > 25 else .12), z, DOL, 9, .2)
    if D65 - .1 < t < ESO + .7:
        z = v_(t, D65 + .2, ESO + .6, .6, .6); f.dim = li(f.dim, .72 + .36, z); pon("FRA", 1.25 * z, 0, VIO); f.spr(e.img("punto", punto), 2.35, 48.86, 34, z, 1); luz(2.35, 48.86, z, 200, (.75, .6, 1.)); flujo("sal", arco((2.35, 48.86), (-14, 47.6), .10), v_(t, CAMB - .2, ESO + .6, .4, .6), DOL, 9, .30, 6, L(CAMB - .1, CAMB + .9, t), 90)
    if ESO - .6 < t < LUE + .8:      # el barco sale de Francia, atraca en Nueva York, cambia dólares por oro y vuelve: la cámara va con él
        z = v_(t, ESO - .2, LUE + .5, .5, .6); u = L(ESO + 1.2, LUE - .2, t); f.dim = li(f.dim, 1.06, z); pon("USA", .95 * z, 0, AZU); pon("FRA", 1.2 * z, 0, VIO); oro(-83.5, 39.2, .17, li(1, .62, u), z); oro(3.4, 46.4, .15, .04 + .80 * u, z * L(DSD + .2, DSD + .6, t))
        ua = li(.90, .085, TB.L(ESO - .1, ESO + 1.5, t) ** .85); ub = li(.085, .93, L(DSD - .1, BARC + .9, t)); ida = t < DSD - .1; mercante("oro", ua if ida else ub, .27, z * L(ESO - .2, ESO + .15, t), "FRA", -1 if ida else 1)
        ruta("oro", .55 * z, 0, 1, (.55, .62, .58), 3.)
        k = z * L(DSD + .5, DSD + 1, t); flujo("londres", RU["londres"], k, ORO, 6, .3, 5, L(DSD + .5, DSD + 1, t), 70)
        for i in range(2): mercante("oro", li(.16, .70, clamp((t - BARC + .3) / 2.6)) - .34 * i * (1 - .0 * i) + .0, .20, z * L(BARC - .2 + .15 * i, BARC + .2 + .15 * i, t) * (1 if i else 1) * (0 if i == 1 and ub > .55 and False else 1), "FRA") if li(.16, .70, clamp((t - BARC + .3) / 2.6)) - .34 * i > .03 else None
        k = v_(t, AVI - .5, LUE + .5, .4, .5); ruta("vuelo", k * .75, 0, 1, (.80, .88, 1.), 3.4)
        for i in range(3): x = (i / 3 + (t - AVI) * .07 + .2) % 1; lo, la, r_ = en("vuelo", x); f.naves.append((lo, la, r_, .11, k * min(1, x * 10, (1 - x) * 10), 14, (0, 0, 0, 0)))
    if LUE - .1 < t < POC + 1.2:      # y los demás, en fila
        z = v_(t, LUE + .3, POC + 1.0, .6, .6); f.dim = li(f.dim, 1.06, z); pon("USA", .95 * z, 0, AZU); oro(-82, 40, .18, .60, z)
        for i, c in enumerate(("GBR", "BEL", "NLD")): mercante("oro", li(.80 + .07 * i, .105 + .185 * i, TB.frena((t - LUE - .0 - .16 * i) / 2.0)), .27, z * L(LUE + .1, LUE + .5, t), c, -1); pon(c, .9 * z, 0, VIO)
    if POC + .6 < t < NIX + .2: z = v_(t, POC + 1.0, NIX + .4, .6, .1); f.dim = li(f.dim, 1.04, z)

    # ---------- 4 · Nixon cierra la ventanilla ----------
    if POC + .9 < t < DEG + 1.1:
        z = v_(t, POC + 1.0, DEG + .9, .6, .7); c = NIU + .12; up = .045 * L(CIE - .1, CIE + .5, t) * (1 - min(1., max(0., (t - c + .2) / .2)) ** 2.4) if t < c else 0.; q = L(c, c + .25, t); f.dim = li(f.dim, .66 + .36, z); pon("USA", 1.15 * z, up, tuple(li(a, b, q) for a, b in zip(AZU, (.12, .20, .50))), edge=z, ecol=tuple(li(a, b, q) for a, b in zip((.55, .75, 1.), (1., .24, .16))), w=4 + 4 * q, luzb=1 - .28 * q)
        fr = li(1, .42, L(POC + 1.3, PERD + 1.1, t)); oro(*FK, .30, fr, z * (1 - .0 * q), up); caida.polvo(f, t, c, ("USA",)); s_ = v_(t, Q15, c, .4, .12)
        for i, P in enumerate(((-50, 46), (-52, 37), (-60, 29))): flujo(f"n{i}", arco((-90, 39), P, -.06), s_, ORO, 5, .4, fin=1.)
        q < 1 or [aro(*FK, c + .15 * j, 900, (1., .4, .3), 1.2) for j in range(2)]
    if DEG < t < HAC + .9:
        z = v_(t, DEG + .5, HAC + .7, .6, .6); q = L(CAE, CAE + .9, t); f.dim = li(f.dim, li(.70, .56, q) + .36, z); G_ = tuple(li(a, b, q) for a, b in zip(DOL, (.42, .30, .26))); pon("USA", .85 * z, 0, tuple(li(a, b, q) for a, b in zip(AZU, (.16, .22, .42))), edge=z, ecol=(1., .34, .24), luzb=.74)
        pon("GBR DEU ITA ESP FRA CHE", .6 * z * (1 - .5 * q), 0, G_); pon("BRA MEX VEN", .5 * z * (1 - .5 * q), 0, G_)
        for i, P in enumerate((EURO["GBR"], (-3.7, 40.2), EURO["DEU"], (12.5, 42.8), (-50, -12), (-66, 7))): flujo(f"h{i}", arco((-85, 38), P, -.14 if P[1] > 25 else .12), z, G_, 7, .2 * 1., w=4.2 - 1.6 * q, px=62 - 40 * q)

    # ---------- 5 · el relevo del oro ----------
    if HAC - .1 < t < PET + .1:
        z = v_(t, HAC + .3, PET - .1, .6, .7); f.dim = li(f.dim, .60 + .36, z); pon("USA", .8 * z, 0, AZU); k = L(ALGO, ALGO + .5, t)
        for i, c in enumerate(("FRA DEU GBR", "ITA ESP POL", "BRA ARG", "IND PAK", "ZAF KEN", "TUR EGY", "MEX", "NGA MAR")): pon(c, .62 * z * L(ALGO + .1 + .13 * i, ALGO + .5 + .13 * i, t), 0, PETR)
    if PET - .7 < t < D74 + .9:
        c = PET + .22; z = v_(t, PET - .6, D74 + .7, .4, .6); up = .050 * L(PET - .55, PET - .05, t) * (1 - min(1., max(0., (t - c + .2) / .2)) ** 2.4) if t < c else 0.; f.dim = li(f.dim, .66 + .36, z); pon("SAU", 1.2 * z, up, TUR, edge=z, ecol=(1., .80, .50), w=4); pon("GOLFO", 2.0 * z * L(c, c + .4, t), 0, PETR, edge=0); caida.polvo(f, t, c, ("SAU",), .85); barril(46.6, 21.4, .30, z * L(PET - .2, PET, t), up); [aro(46.6, 21.4, c + .12 * j, 900, (1., .7, .35), 1.2) for j in range(2)]

    # ---------- 6 · el trato ----------
    if D74 < t < VEC + .8:
        z = v_(t, D74 + .5, VEC + .6, .6, .6); f.dim = li(f.dim, .62 + .36, z); pon("USA", 1.0 * z, 0, AZU); pon("SAU", 1.2 * z, 0, TUR); raya("trato", arco((-78, 39), (43.5, 25), -.13), v_(t, FIR - .2, SAUD + .5, .4, .5), 0, L(FIR - .1, FIR + .9, t), 7, CREMA, None); luz(44.5, 24.3, z, 200, (.5, .95, 1.))
        d = v_(t, SAUD, VEC + .5, .4, .5); flujo("td", arco((-78, 39), (43.5, 25), -.20), d, DOL, 9, .26, 5.5, L(SAUD + .1, SAUD + 1.3, t), 84); m = v_(t, ARM, VEC + .5, .3, .5); flujo("ta", arco((-78, 37), (43.5, 23), -.02), m, (.35, .62, 1.05), 9, .26, 5.5, L(ARM + .05, ARM + 1.0, t), 84)
        pill("ARABIA SAUDITA", 42, 20, 58, D74 + .7, SAUD, PTU, dy=1.75)
    if VEC < t < ASI + .9:
        z = v_(t, VEC + .4, ASI + .7, .6, .6); f.dim = li(f.dim, .66 + .36, z); pon("SAU", 1.1 * z, 0, TUR)
        for i, c in enumerate(("KWT", "QAT", "ARE BHR", "OMN")): k = L(VEC + .5 + .25 * i, VEC + .9 + .25 * i, t); pon(c, 1.3 * z * k, 0, (.05, .74, .62), ecol=(.6, 1., .9)); [aro(*P, VEC + .5 + .25 * i, 260, (.6, 1., .9)) for P in (((47.6, 29.3),), ((51.2, 25.3),), ((54.3, 23.8),), ((57, 21.5),))[i]]
        g = L(REG, REG + .5, t); pon("GOLFO", 2.0 * z * g, 0, PETR, edge=0); [raya(f"cg{i}", q, .7 * z * g, 0, 1, 3.2, (1., .72, .36)) for i, q in enumerate(COSTA)]; pill("KUWAIT", 47.6, 29.4, 52, VEC + .7, REG + .1, PTU, dy=-1.1); pill("CATAR", 51.2, 25.4, 50, VEC + .95, REG + .1, PTU, dy=1.1); pill("EMIRATOS", 54.4, 23.6, 52, VEC + 1.2, REG + .1, PTU, dy=.9)
    if ASI < t < DESP + .8:
        z = v_(t, ASI + .4, DESP + .6, .6, .6); f.dim = li(f.dim, .60 + .36, z); pon("SAU KWT QAT ARE BHR OMN", 1.1 * z, 0, TUR); faro((50.5, 26.6), z, PETR, 190, 1); w_ = 1 + .5 * L(PDL, PDL + .3, t)
        for n, c, a0 in (("india", "IND", IND), ("japon", "JPN", JAP), ("cabo", "DEU", ALE)): x = L(ASI + .8, ASI + 2.0, t); ruta(n, z, 0, x, osc(PETR), 4.6 * w_, None); puntos(n, {"india": 3, "japon": 9, "cabo": 11}[n], .09, z * L(ASI + 1.8, ASI + 2.2, t), 60, col=(1., .72, .36))
        for c, a0, st, P, dx, dy in (("IND", IND, "INDIA", (79, 22), 0, 0), ("DEU", ALE, "ALEMANIA", (10.2, 51), .9, -1.1), ("JPN", JAP, "JAPÓN", (138.2, 36.5), -.6, -1.3), ("FRA", HFR, "FRANCIA", (2.4, 46.8), .6, 1.2)): k = L(a0 - .05, a0 + .3, t); pon(c, 1.15 * z * k, 0, DOL if c != "FRA" else VIO); flujo("c" + c, arco(P, (50.5, 26.6), .12), z * k, DOL, 6, .3, 4, L(a0, a0 + .6, t), 60)

    # ---------- 7 · las guerras ----------
    if DESP < t < MAY - 1.2 + 1.9:
        z = v_(t, DESP + .4, MED + .6, .6, .7); f.dim = li(f.dim, .66 + .36, z); q = L(D90 + .6, INV, t); pon("IRQ", 1.1 * z * L(D90 - .1, D90 + .5, t), 0, ROJ); pon("KWT", 1.3 * z, 0, tuple(li(a, b, L(INV + .15, INV + .6, t)) for a, b in zip(TUR, ROJ))); raya("inv", rutas.curva([(44.6, 32.6), (46.4, 31.0), (47.5, 29.5)]), z, 0, L(INV - .3, INV + .3, t), 12, (1., .42, .30), None); [aro(47.6, 29.3, INV + .28 + .12 * j, 420, (1., .5, .4)) for j in range(2)]
        pill("IRAK", 44.0, 31.25, 84, D90 + .2, MED, PRO); pill("KUWAIT", 47.7, 29.3, 62, INV - .1, MED, PTU if t < INV + .3 else PRO, dy=1.5, dx=.8)
    TODAS = BASES + [(50.6, 26.1), (46.0, 28.4), (45.5, 27.2), (49.6, 25.4), (47.0, 26.0), (44.2, 29.6), (43.6, 26.0), (50.1, 26.9), (41.8, 28.2), (46.9, 27.3), (48.9, 27.3), (39.8, 30.2), (45.0, 25.0), (52.6, 23.9), (47.3, 28.3)]
    if MED - .5 < t < PERO + .9:
        z = v_(t, MED - .2, PERO + .7, .5, .6); f.dim = li(f.dim, .66 + .36, z); pon("SAU QAT ARE BHR OMN JOR", .45 * z, 0, (.20, .44, .80), edge=.5 * z); pon("KWT", .9 * z, 0, (.20, .44, .80))
        for i, P in enumerate(TODAS): a0 = MED + .05 + .055 * i; base(P, a0, PERO + .7 if i < 5 else MAY + .5 + .06 * i, px=130 if i >= 5 else 130 + 70 * L(BAS, BAS + .4, t)); i < 5 and [aro(*P, BAS + .1 * i + .0, 330, (.6, .8, 1.))]
        k = L(PIR - .1, PIR + .3, t); pon("IRN", .95 * z * k, 0, ROJ); pill("IRÁN", 54.6, 29.4, 74, PIR, PERO + .2, PRO); k = L(PIS - .1, PIS + .3, t); pon("ISR", 1.6 * z * k, 0, (.45, .80, 1.)); pill("ISRAEL", 35.0, 31.6, 58, PIS, PERO + .2, NEG, dy=-1.3, dx=.6); k = L(PPE, PPE + .4, t); pon("GOLFO", 2.1 * z * k, 0, PETR, edge=0)
    if PERO - .1 < t < AHO + .9:
        z = v_(t, PERO + .3, AHO + .7, .6, .6); q = L(TAM, TAM + .7, t); f.dim = li(f.dim, .64 + .36, z); pon("SAU KWT QAT ARE BHR OMN", .8 * z, 0, TUR); pon("GOLFO", 1.9 * z, 0, PETR, edge=0); k = z * (1 - L(TAM + .1, TAM + .6, t)); barril(49.6, 23.0, .20, k); [base(P, PERO + .3, TAM + .7, px=170) for P in BASES[:3] + BASES[4:]]; C = tuple(li(a, b, q) for a, b in zip(PETR, DOL))
        for n, N in (("india", 3), ("china", 9), ("japon", 9), ("europa", 11)): ruta(n, z, 0, 1, osc(C), 5, None); puntos(n, N, .08, z, 64, col=tuple(li(c, 1, .25) for c in C))
        pon("USA CHN JPN IND FRA DEU GBR ITA KOR", .55 * z * q, 0, DOL); [barcos(n, 3, .05, .10, k, .0, .25, 0, fase=.1) for n in ("india",)]

    # ---------- 8 · la grieta ----------
    if AHO + .2 < t < YFR + .9:
        z = v_(t, AHO + .7, YFR + .7, .6, .6); f.dim = li(f.dim, .74 + .36, z); q = L(PEA - .1, PEA + .3, t); y_ = L(YUA - .2, YUA + .4, t); YU = (1., .30, .16); pon("IRN", .55 * z, 0, ROJ); pill("IRÁN", 54.9, 27.75, 80, AHO + 1.0, YFR, PRO)
        C = tuple(li(li(a, b, q), c, y_) for a, b, c in zip(PETR, (1., .72, .2), YU))
        for i, n in enumerate(("norte", "sur")): ruta(n, z * (.8 if i == 0 else .5 - .4 * q), 0, 1, C if i == 0 else PETR, 4, None); None
        paga = L(YUA + .9, YUA + 1.9, t); [mercante("norte", x, .205, al, None, tipo=0, fijo=True) for x, al in ((li(.20, .470, TB.frena((t - AHO - .3) / 5.2)) + .46 * paga, z), (li(-.02, .255, TB.frena((t - AHO - .6) / 5.6)) + .20 * paga, z * L(AHO + 1.2, AHO + 2.0, t)), (.66 + .07 * (t - AHO), z * (1 - L(AHO + 3.0, AHO + 4.0, t))))]
        [aro(56.47, 26.77, PEA + .1 + .12 * j, 460, (1., .8, .5)) for j in range(2)]; [aro(56.47, 26.77, YUA + .1 + .12 * j, 560, (1., .5, .35)) for j in range(2)]; faro((56.47, 26.77), z * q, C, 130, 1)
    if YFR < t < PAH + .8:
        z = v_(t, YFR + .5, PAH + .6, .6, .6); u = L(ULT, ULT + 1.0, t); f.dim = li(f.dim, .66 + .36, z); pon("FRA", 1.25 * z, 0, VIO); pon("USA", .8 * z, 0, AZU); oro(-76, 41.2, .15, .12 * (1 - u), z * (1 - L(ULT + .8, ULT + 1.1, t))); oro(2.4, 46.9, .15 + .05 * L(CASA, CASA + .4, t), .90 + .10 * L(CASA - .4, CASA + .2, t), z); [aro(2.4, 46.9, CASA + .1 + .15 * j, 560, ORO, 1.2) for j in range(2)]; ruta("oro", z, 0, 1, osc(ORO), 3.4)
        alto_("129 TONELADAS", ULT, PAH - .1, ORO, y=404, px=96, velo=.35, golpe=.25)

    # ---------- 9 · y tú ----------
    if PAH < t < DIM + 1.1:
        z = v_(t, PAH + .5, DIM + .9, .6, .7); f.dim = li(f.dim, .62 + .36, z); pon("SAU KWT QAT ARE BHR OMN", 1.0 * z, 0, TUR); faro((50.5, 26.6), z, PETR, 190, 1); pon("IND JPN CHN KOR FRA DEU GBR ITA USA", .62 * z, 0, DOL)
        for n, N in (("india", 3), ("china", 9), ("japon", 9), ("europa", 11)): ruta(n, z, 0, 1, osc(DOL), 4.6, None); puntos(n, N, .08, z, 60, col=(.55, 1., .68))
    if t > DIM:
        z = L(DIM + .5, DIM + 1.2, t); d, g = L(DOLF, DOLF + .35, t), L(OROF, OROF + .35, t); f.dim = li(f.dim, .60 + .36, z); late = 1 + .10 * math.sin(t * 5); C = tuple(li(li(a, b, d), c, g) for a, b, c in zip(AZU, DOL, ORO)); pon("USA", z * (1.0 + .3 * max(d * (1 - g), g) * late), 0, C, ecol=tuple(li(c, 1, .45) for c in C), w=4)
        oro(*FK, .33, li(.0, 1, L(OROF - .1, OROF + .75, t)), z); d * (1 - g) > .02 and [flujo(f"f{i}", arco((-95, 39), P, .12), z * d * (1 - g), DOL, 6, .4) for i, P in enumerate(((-58, 46), (-60, 31), (-92, 12)))]
    for who, t0, t1 in ELENCO:
        b = .80 * (L(t0 - .3, t0 + .3, t) if t0 > 0 else 1.) * (1 - (L(t1 - .3, t1 + .3, t) if t1 < 1e8 else 0.))
        for c in who.split():
            if b < .004: continue
            g = G.get(c); w = clamp(g["k"] / .6) if g else 0.; g = g or dict(k=0., lift=0., col=CREMB, ecol=CREMB, edge=0., wpx=3., on=0., ban=1., luzb=1.); G[c] = dict(g, k=max(g["k"], b), col=tuple(li(x, y, w) for x, y in zip(CREMB, g["col"])), ecol=CREMB if g["ecol"] is None else tuple(li(x, y, w) for x, y in zip(CREMB, g["ecol"])), edge=max(g["edge"], b), on=1.)
    z = .42 * v_(t, AHO + .7, YFR + .7, .6, .6)      # en Ormuz la orilla sur se apaga: manda Irán y los subtítulos se leen
    for c in "SAU ARE OMN QAT BHR KWT".split():
        if c in G and z > .004: G[c] = dict(G[c], luzb=G[c].get("luzb", 1.) * (1 - z))
    f.groups = _agrupa(G); TB_(f, t, xy)


# ---------- fuera del mapa ----------
def TB_(f, t, xy):
    """tablas que tapan el mapa y gráficos en pantalla; cada una cuenta lo que la voz dice en ese momento"""
    M = lambda *a, **k: TB.Mesa(f, t, *a, **k); S = M(); X, Y = TB.CX, TB.CY
    # el dinero del mundo se junta
    if YLO < t < AQUI - .3: x, y = xy(*CAJ); k = 1 - L(AQUI - 1.1, AQUI - .5, t); S.disco("dolar", x, y, 250 * k, YLO + .9, k)
    # 2 · la balanza del patrón oro
    b = T35 - .30, PORE + .05
    if b[0] < t < b[1]:
        m = M(*b, "oscuro", 1); a0, a1 = T35 + .62, ONZ + .72; ang = TB.rebote(t, a0, 0, .30) if t < a1 else TB.rebote(t, a1, TB.rebote(a1, a0, 0, .30), 0.)
        def cae(n, a, h): return lambda x, y: (t > a - .25) and m.s(m.icono(n), x, y - h * .40 - 420 * (1 - min(1., max(0., (t - a + .25) / .25)) ** 2), h, min(1., (t - a + .25) * 8))
        m.brillo(X, Y - 60, 1100, .16, (.9, 1., .9)); TB.balanza(m, ang, cae("dolar", a0, 210), cae("onza", a1, 190)); k = pop(t, a0 + .05, .35); m.txt("35 $", X - 255, 1108, 92 * k, min(1., k), (.62, 1., .70)); k = pop(t, a1 + .05, .35); m.txt("1 ONZA", X + 255, 1108, 92 * k, min(1., k), (1., .84, .42))
    k = v_(t, FRAN + .7, HAB + .1, .25, .3)
    if k > .01:      # Francia echa la cuenta: ¿hay oro para tantos dólares?
        x, y = xy(2.4, 47.4); q = pop(t, FRAN + .75, .4); S.s(S.tex("globo", _globo), x + 95 * q, y - 250 * q, 360 * q, k * min(1., q)); q2 = pop(t, FRAN + 1.05, .35); S.s(S.icono("dolar"), x - 10, y - 290, 120 * max(.01, q2), k * min(1., q2)); q2 = pop(t, FRAN + 1.3, .35); S.s(S.icono("lingote"), x + 200, y - 280, 88 * max(.01, q2), k * min(1., q2)); S.s(f.e.text("?", TB.B7, px=220, shadow=0.), x + 104, y - 286, 190 * max(.01, q2), k * min(1., q2), (.70, .07, .05))
    k = v_(t, CAMB - .15, ESO + .2, .3, .3)
    if k > .01: P, Q = xy(1.2, 47.6), xy(-9.5, 46.2); S.viaja("dolar", P, (Q[0], Q[1]), -.12, CAMB - .1, 170, 3, .55, k)
    # 3 · catorce contra tres
    b = HAB - .15, D65 - .05
    if b[0] < t < b[1]:
        m = M(*b, "oscuro", -1); xa, xb, y0, p = X - 205, X + 205, 1030, 46; im, lg = m.icono("fajo"), m.icono("lingote"); m.brillo(xa, 720, 900, .16, (.3, 1., .5))
        for x in (xa, xb): m.sombra(x, y0 + 44, 460, 90); m.rect(x, y0 + 50, 350, 6, (.55, .62, .56), .8)
        for i in range(14):
            a = HAB + .28 + .085 * i; q = (t - a) / .22
            if q > 0: m.s(im, xa + 7 * (TB._h(i) - .5) * 2, y0 - p * i - 380 * (1 - min(1., q)) ** 2, 124, min(1., q * 3), rot=.02 * (TB._h(i, 1) - .5))
        for i in range(4):
            a = QOR + .05 + .10 * i; q = (t - a) / .22
            if q > 0: m.s(lg, xb, y0 - p * i - 380 * (1 - min(1., q)) ** 2 + (10 if i == 3 else 0), 118 if i < 3 else 118 * .45, min(1., q * 3))
        k = L(QOR + .55, QOR + .95, t) * (.55 + .35 * math.sin(t * 6)); [m.linea((xb + sx * 150, y0 - p * 3.4 - 60 - 24 * j), (xb + sx * 150, y0 - p * 3.4 - 74 - 24 * j), 6, (1., .30, .22), k) for sx in (-1, 1) for j in range(17)]; [m.linea((xb - 150 + 25 * j, y0 - p * 13 - 62), (xb - 136 + 25 * j, y0 - p * 13 - 62), 6, (1., .30, .22), k) for j in range(13)]
        m.txt("14.000 M $", xa, 1120, 76, L(HAB + .5, HAB + .8, t), (.62, 1., .70)); m.txt("3.200 M $", xb, 1120, 76, L(QOR + .2, QOR + .5, t), (1., .84, .42))
    # el trueque en el muelle
    k = v_(t, ESO + 1.5, DSD + .3, .2, .4)
    if k > .01:
        A_, B_ = xy(-78.5, 41.0), xy(*geo_ruta("oro", .085)); A_ = (max(150, A_[0]), A_[1]); B_ = (B_[0] - 110, B_[1] + 10); A_ = (min(A_[0], B_[0] - 300), A_[1] - 20); S.senda(B_, A_, .20, TB.VERDE, ESO + 1.5, .4, k); S.senda(A_, B_, .20, TB.AMAR, ESO + 1.8, .4, k); S.viaja("dolar", B_, A_, .20, ESO + 1.6, 128, 2, .55, k); S.viaja("oro", A_, B_, .20, ESO + 1.9, 128, 2, .55, k)
    k = v_(t, FILA - .5, POC + .2, .3, .3)
    if k > .01:
        for i, u in enumerate((.105, .29, .475)):
            x, y = xy(*geo_ruta("oro", u)); q = pop(t, FILA - .35 + .16 * i, .35); S.s(S.tex("globo", _globo), x + 30, y - 150, 150 * q, k * min(1., q)); S.s(S.icono("lingote"), x + 30, y - 166, 62 * q, k * min(1., q))
    # la cámara acorazada se vacía
    b = POC + .10, Q15 - .25; u = L(POC + 1.0, PERD + 1.25, t); ano = 1949 + 22 * u + .62 * L(Q15 - .55, Q15 + .15, t)
    if b[0] < t < b[1]:
        m = M(*b, "oscuro", 1); im = m.icono("lingote"); m.brillo(X, 620, 1100, .20 * (1 - .6 * u), (1., .8, .35)); fuera = u * 12.9
        for i in range(22):
            c, f_ = i % 4, i // 4; x, y = X - 282 + 188 * c + (94 if f_ == 5 else 0) * 1, 410 + 92 * f_; q = pop(t, POC + .28 + .018 * i, .3); o = 21 - i; w = clamp(fuera - o, 0, 1.6)
            if w >= 1.55: m.rect(x, y + 6, 120, 5, (.5, .46, .36), .35); continue
            w > 0 and m.rect(x, y + 6, 120, 5, (.5, .46, .36), .35 * min(1., w)); g = (o % 2 * 2 - 1); m.s(im, x + g * 760 * w ** 2.2, y - 240 * w ** 1.5 + 60 * w, 104 * q * (1 + .25 * w), min(1., q) * (1 - L(1.1, 1.5, w)), rot=-g * .5 * w)
        n = int(round(li(21800, 9100, u), -2)); m.txt(f"{n // 1000}.{n % 1000:03d} t", X, 1000, 120, L(POC + .4, POC + .7, t), mez3((1., .86, .50), (1., .40, .30), u)); TB.tiempo(m, t, 1092, 110, 894, ano)
    if Q15 - .7 < t < NIX + .15:
        k = L(Q15 - .2, Q15 + .1, t) * (1 - L(NIX - .2, NIX + .1, t)); TB.tiempo(S, t, 1060, 110, 894, ano, k); q = pop(t, Q15 + .25, .35) * k; S.rect(X, 985, 430 * q, 74, TB.GRANA, min(1., q)); S.linea((X, 1022), (X, 1060), 5, (1., .25, .2), min(1., q)); S.txt("15 AGOSTO 1971", X, 984, 58 * max(.01, q), min(1., q))
    # 4 · la televisión
    b = NIX - .05, NIU - .22
    if b[0] < t < b[1]:
        m = M(*b, "oscuro", -1, zoom=.16); k = pop(t, NIX + .05, .45); m.sombra(X, 1140, 900, 120); Z = .84; x0, y0 = X, 760; en_ = lambda x, y: (x0 + (x - 500) * Z, y0 + (y - 450) * Z); sx, sy = en_(413, 514)
        m.brillo(sx, sy, 1500, .22 + .05 * math.sin(t * 31) * math.sin(t * 17), (.75, .9, 1.)); TB.HORNO or TB.HORNO.update(pila=_foto(m.icono("pila"))); j = int(round(24 * min(1., max(0., (t - CIE - .05) / .30)) ** 1.6)); m.rect(sx, sy, 640 * Z, 490 * Z, (.02, .03, .03)); on = L(NIX + .35, NIX + .55, t); m.s(m.tex(("reja", j), lambda: TB._reja(j / 24)), sx, sy, 470 * Z * li(.02, 1, TB.frena((t - NIX - .35) / .3)), on, w=620 * Z)
        0 < t - CIE - .35 < .5 and m.brillo(sx, sy + 120, 700, .5 * (1 - (t - CIE - .35) / .5)); q = (t * .55) % 1; m.rect(sx, sy - 200 + 400 * q, 612 * Z, 26, (1, 1, 1), .07 * on); m.s(m.tex("cristal", TB._cristal), sx, sy, 476 * Z); m.s(m.tex("tele", TB._tele), x0, y0, 900 * Z)
    # detrás del dólar ya no hay oro, y cae
    b = DEG + .75, HAC + .55
    if b[0] < t < b[1]:
        m = M(*b, "oscuro", 1); q = L(YAN - .1, YAN + .7, t); c = L(CAE - .05, CAE + .25, t); m.brillo(X, 690, 1000, .5 * (1 - q), (1., .8, .35)); m.s(m.icono("pila"), X, 540 + 120 * q, 430, 1 - q, mez3((1, 1, 1), (.35, .33, .30), q)); D = (1., .887, .617, .370, .230); P = [(150 + 176 * i, 470 + 520 * (1 - d) / .77) for i, d in enumerate(D)]; w = TB.frena((t - CAE - .10) / 1.25) * 4
        for i in range(5): m.rect(P[i][0], 730, 2, 560, (.55, .65, .58), .30 * c); i in (0, 4) and m.txt(str(1970 + i), P[i][0] + (10 if i == 0 else -10), 1055, 50, c, (.80, .84, .80), 6)
        m.rect(X, 1012, 740, 4, (.55, .65, .58), .7 * c)
        for i in range(4):
            x = clamp(w - i)
            if x > 0: p, r = P[i], P[i + 1]; r = (li(p[0], r[0], x), li(p[1], r[1], x)); [m.linea(p, r, g, (1., .22, .14), a * c) for g, a in ((26, .18), (16, .30), (9, 1.))]; m.s(m.tex("bola", TB._bola), *p, 22, c, (1., .30, .2))
        i = min(3, int(w)); x = w - i; cab = (li(P[i][0], P[i + 1][0], x), li(P[i][1], P[i + 1][1], x)); bx, by = li(X, cab[0], c), li(690, cab[1] - 60, c); m.s(m.icono("billete"), bx, by, li(250, 110, c) * (1 + .03 * math.sin(t * 9) * q * (1 - c)), 1., rot=c * (-.30 + .16 * math.sin(t * 7)) + .05 * q * math.sin(t * 16) * (1 - c)); k = pop(t, CAE + 1.05, .3); m.txt("−77 %", X + 165, 480, 130 * max(.01, k), min(1., k), (1., .42, .32))
    # 5 · ¿qué necesitan todos?
    k = 1 - L(PET - .35, PET - .05, t)
    if ALGO - .1 < t < PET and k > 0: q = 1 + 1.6 * (1 - k); S.disco("barriles", X, Y, 520 * q, ALGO + .15, k, mez3((.03, .035, .05), (.10, .10, .12), .5 + .5 * math.sin(t * 5)), .62); S.txt("?", X, Y, 300 * max(.01, pop(t, ALGO + .5, .4)) * q, k * L(ALGO + .5, ALGO + .7, t), caja=False)
    # 6 · el trato
    b = DET - .05, VEC + .12
    if b[0] < t < b[1]:
        m = M(*b, "mostaza", 1); A_, B_ = (X, 462), (X, 1040); ab = 1 - L(SAUD - .25, SAUD + .15, t); m.sombra(X, 730, 300, 300, .5 * ab)
        if ab > .01: q = pop(t, DET + .25, .4); h = 400 * q * (1 - .5 * (1 - ab)); m.s(m.icono("papel"), X + 30 * math.sin(t * 1.2), 735, h, ab * min(1., q), rot=.06 + .03 * math.sin(t * 1.7))
        if t > SAUD - .2:
            m.senda((X - 150, 1010), (X - 150, 490), -.27, TB.GRANA, SAUD + .0, .5, r=19, paso=34); m.viaja("barriles", (X - 150, 1010), (X - 150, 490), -.27, SAUD + .25, 190, 2, .30); k = A("en dólares,") - .1; m.senda((X - 78, 590), (X - 78, 915), .03, TB.VERDE, k, .5, r=19, paso=34); m.viaja("dolar", (X - 78, 590), (X - 78, 915), .03, k + .2, 150, 1, .42)
            m.senda((X + 150, 490), (X + 150, 1010), -.27, TB.AMAR, ARM, .5, r=19, paso=34); m.viaja("avion", (X + 150, 490), (X + 150, 1010), -.27, ARM + .15, 190, 2, .30); k = A("protegería.") - .1; m.senda((X + 78, 590), (X + 78, 915), -.03, (.55, .80, 1.), k, .4, r=19, paso=34); m.viaja("escudo", (X + 78, 590), (X + 78, 915), -.03, k, 156, 1, .5, icono=.66)
        m.placa("USA", *A_, 270, DET + .05); m.placa("SAU", *B_, 270, DET + .20)
    # cuatro de cada diez
    k = v_(t, REG - .05, ASI + .25, .2, .3)
    if k > .01: TB.anillo(S, t, C4 - .75, 4, "40 %", a=k, R=285, d=150)
    # 7 · todos pagan en dólares
    b = IND - .25, D90 - 1.0
    if b[0] < t < b[1]:
        m = M(*b, "mostaza", -1); C_ = (X, 730); fin = L(MUN + .2, PDL + .1, t); m.brillo(*C_, 760, .30, (1., .85, .4))
        for iso, a, P in (("IND", IND, (X - 282, 430)), ("DEU", ALE, (X + 282, 430)), ("JPN", JAP, (X - 282, 1040)), ("FRA", HFR, (X + 282, 1040))):
            if t < a - .1: continue
            m.senda(P, C_, .16, TB.VERDE, a + .05, .4); m.senda(C_, P, .16, TB.GRANA, a + .2, .4); m.viaja("dolar", P, C_, .16, a + .15, 112, 1, .5); m.viaja("barril", C_, P, .16, a + .3, 112, 1, .5); m.placa(iso, *P, 200, a - .05)
        m.disco("barriles", *C_, 270 * (1 + .03 * math.sin(t * 5)), IND - .1)
        if t > PDL - .1:
            k = L(PDL - .1, PDL + .2, t); m.sombra(X, 730, 1400, 560, k); q = 1 + .35 * (1 - TB.frena((t - PDL + .05) / .3)); m.brillo(X, 730, 900, .35 * k, (.4, 1., .6)); m.txt("PETRODÓLAR", X, 730, 158 * q, k, (.90, 1., .92))
    # 8 · medio millón
    b = MED - .25, BAS + .02
    if b[0] < t < b[1]:
        m = M(*b, "oscuro", 1); im = m.icono("casco"); se = L(MAY + .15, MAY + .95, t); n = int(round(500 * clamp((t - MED - .02) / .85))) * 1000
        for i in range(500):
            o = TB._h(i, 2); a = MED - .02 + .80 * o; q = clamp((t - a) / .16)
            if q <= 0: continue
            x, y = X - 380 + 40 * (i % 20), 385 + 22.5 * (i // 20); z = 0.
            if TB._h(i, 5) > .04 : z = clamp((t - MAY - .10 - .55 * TB._h(i, 4)) / .45)
            z < 1 and m.s(im, x + 500 * z * z, y - 60 * (1 - q) - 200 * z * z, 32, q * (1 - z), (1.25, 1.25, 1.2))
        k = L(MED, MED + .2, t); m.txt(f"{n // 1000}.000" if n else "0", X, 1030, 150, k * (1 - se), (.95, .97, .88))
    # 9 · el peaje
    k = v_(t, PEA - .5, YFR + .3, .3, .4)
    if k > .01:
        x, y = xy(56.44, 26.80); sube = L(YUA + .75, YUA + 1.1, t); g = TB.rebote(t, PEA, 1.25, 0., 9, .25) * (t >= PEA) + 1.25 * (t < PEA); g = li(g, 1.25, sube); px, py = x - 150, y - 200; S.sombra(px + 10, py + 70, 190, 70, k); S.rect(px, py + 30, 44, 110, (.20, .22, .24), k); S.rect(px, py - 12, 60, 26, TB_ORO, k); S.s(S.tex("barrera", TB._barrera), px, py + 10, 44, k, rot=g - 1.10, piv=(.05, .5), w=430); S.brillo(px, py - 30, 120 + 30 * math.sin(t * 9), k * .9, mez3((1., .15, .1), (.2, 1., .4), sube))
    k = v_(t, SEG_ + .1, YFR + .15, .25, .3)
    if k > .01:
        g = TB.frena((t - YUA + .05) / .55) * 3; c = math.cos(g * math.pi); n = "yuan" if (g % 2 > .5 and g % 2 < 1.5) else "mdolar"; no = L(NOE - .1, NOE + .2, t) * (1 - L(YUA - .2, YUA - .05, t)); d = 300 * pop(t, SEG_ + .15, .4); x, y = X + 175, 500; S.disco(None, x, y, d * 1.35, a=k); im = S.icono(n); S.s(im, x, y, d * .92, k, w=max(6, abs(c) * d * .92)); [S.linea((x - s_ * 120, y - 120), (x - s_ * 120 + s_ * 240 * no, y - 120 + 240 * no), 24, (1., .16, .10), k * min(1., no * 3)) for s_ in (1,)]
    # la mayor parte sigue en dólares
    k = v_(t, PAH + .15, DIM + .35, .3, .4)
    if k > .01: TB.anillo(S, t, PAH + .5, 8, "80 %", a=k, R=285, d=150, moneda="mdolar")
    k = v_(t, DIM + .5, ENQ - .1, .3, .3)
    if k > .01: u = round(clamp((t - DIM - .6) / 2.1) * 30) / 30; S.disco(None, X, 700, 430, DIM + .5, k); S.s(S.tex(("arena", u), lambda: TB._reloj_arena(u)), X, 700, 300 * max(.01, pop(t, DIM + .5, .4)), k, rot=.03 * math.sin(t * 3))
    # ¿dólar u oro?
    b = ENQ - .25, 1e9
    if b[0] < t:
        m = M(b[0], DUR + 9, "oscuro", 1, zoom=.10); d, g = L(DOLF, DOLF + .3, t), L(OROF, OROF + .3, t); ang = .05 * math.sin((t - ENQ) * 2.4) * (1 - d); ang = ang + .24 * d if t < OROF else TB.rebote(t, OROF, .24, -.20, 6, .42) if t < OROF + .75 else li(TB.rebote(t, OROF, .24, -.20, 6, .42), .10 * math.sin((t - OROF - .75) * 2.6), L(OROF + .75, OROF + 1.4, t))
        m.brillo(X - 255, 800, 760, .45 * d * (1 - g), (.3, 1., .5)); m.brillo(X + 255, 800, 760, .45 * g, (1., .8, .35)); q1, q2 = pop(t, ENQ + .15, .4), pop(t, ENQ + .30, .4)
        TB.balanza(m, ang, lambda x, y: m.s(m.icono("dolar"), x, y - 92, 230 * max(.01, q1), min(1., q1), mez3((.75, .78, .76), (1.06, 1.1, 1.06), d * (1 - g))), lambda x, y: m.s(m.icono("pila"), x, y - 84, 220 * max(.01, q2), min(1., q2), mez3((.92, .90, .88), (1.1, 1.08, 1.04), g)))
NOE = A("no en dólares:"); TB_ORO = tuple(q / 255 for q in TB.PLACA); mez3 = TB.mez
def geo_ruta(n, u):
    P = RU[n]; m = np.c_[geo.mx(P[:, 0]), geo.my(P[:, 1])]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(m, axis=0).T))]; lo, la = geo.inv(*[np.interp(u * d[-1], d, m[:, i]) for i in (0, 1)]); return float(lo), float(la)
def _globo(): w, h = 320, 230; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = [(22, 26), (300, 12), (292, 168), (150, 172), (118, 214), (106, 173), (30, 176)]; d.polygon([(x + 6, y + 8) for x, y in P], fill=(0, 0, 0, 120)); im = im.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(im); d.polygon(P, fill=(246, 245, 240, 255)); d.line(P + P[:2], fill=(16, 16, 16, 255), width=7, joint="curve"); return im
def _foto(im): a = np.frombuffer(im[0].read(alignment=1), np.uint8).reshape(im[0].height, im[0].width, 4) if hasattr(im[0], "read") else np.zeros((40, 40, 4), np.uint8); return Image.fromarray(a.copy(), "RGBA")
