"""Todo el vídeo en una sola función de tiempo; los instantes salen de las palabras de la voz (tiempos.py). Un color por cosa: oro dorado, dólares verde, petróleo naranja; EE. UU. azul, Francia violeta, Arabia Saudita y vecinos turquesa, Irán e Irak rojo."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo, capas, rutas, caida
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
GOLPES = [(ROM + .15, 1.3), (NIU + .12, 1.1), (PET + .22, 1.3)]      # la cámara tiembla solo en estos tres
EU = (-96, 38.4); osc = lambda c, k=.62: tuple(q * k for q in c)
ARA = A("y Arabia Saudita")
# viajes cortos (1 a 1,4 s) que arrancan rápido y frenan largo; entre uno y otro la cámara sigue acercándose y girando: nunca se para
CAM = Cam([
 (-.6, *EU, 76, 18, -7), (ROM + .1, *EU, 66, 26, -3, "l"), (YLO - .1, *EU, 62, 32, 2, "l"), (YLO + 1.4, -38, 36, 150, 0, -3), (AQUI - 1.2, -30, 35, 138, 0, 2, "l"), (AQUI + .2, 47.0, 27.6, 38, 12, -8), (PRM - .2, 47.0, 27.5, 32, 20, -3, "l"),
 (PRM + 1.1, *EU, 74, 22, 6), (ONZ - .3, *EU, 68, 28, 2, "l"), (ONZ + .8, *EU, 61, 33, -3), (PORE - .2, *EU, 59, 35, -5, "l"), (PORE + 1.2, -46, 43, 134, 0, 3), (FRAN - .2, -40, 43, 122, 0, -2, "l"), (FRAN + 1.1, 2.4, 46.9, 20, 12, 8), (HAB - .2, 2.4, 46.8, 16.5, 22, 2, "l"),
 (HAB + 1.2, -44, 41, 138, 0, -3), (D65 - .2, -40, 41, 129, 0, 2, "l"), (D65 + 1.0, 2.4, 47, 23, 10, -8), (CAMB - .4, 2.4, 47, 20, 17, -3, "l"), (CAMB + .7, 1.6, 47.3, 15, 27, 3), (ESO - .1, 1.2, 47.3, 14, 30, 6, "l"),
 (ESO + 1.3, -36, 45, 102, 10, -5), (DSD - .2, -36, 45, 92, 16, 0, "l"), (DSD + .9, -60, 42.5, 64, 22, 5), (BARC - .2, -56, 43, 60, 24, 3, "l"), (BARC + 1.1, -24, 46.5, 84, 18, -4), (LUE - .2, -21, 46.5, 78, 20, -6, "l"),
 (LUE + 1.0, -43, 43, 132, 4, 4), (POC + .4, -38, 43, 120, 8, -1, "l"), (POC + 1.7, *EU, 72, 26, -7), (Q15 - .2, *EU, 64, 33, -1, "l"), (Q15 + .9, *EU, 77, 20, 5), (NIX - .1, *EU, 73, 24, 3, "l"), (NIX + 1.0, -96, 38.2, 63, 32, -4), (NIU - .2, -96, 38.2, 58, 36, 0, "l"), (DIJ - .1, -96, 38.2, 57, 37, 1, "l"), (DIJ + 1.1, -96, 38.2, 70, 27, 6), (DEG - .2, -96, 38.2, 63, 32, 9, "l"),
 (DEG + 1.3, -36, 36, 150, 0, -3), (HAC - .2, -33, 36, 138, 0, 2, "l"), (HAC + 1.2, 14, 27, 170, 0, 4), (ALGO - .2, 17, 27, 158, 0, 0, "l"), (ALGO + 1.1, 22, 25, 172, 0, -3), (PET - .9, 24, 25, 162, 0, -1, "l"), (PET + .3, 46.5, 25.2, 37, 18, -9), (D74 - .2, 46.5, 25.0, 31, 27, -4, "l"),
 (D74 + 1.0, -94, 38.4, 78, 20, 6), (ARA - .2, -94, 38.4, 72, 24, 3, "l"), (ARA + 1.3, -25, 37, 178, 0, -3), (DET - .1, -23, 37, 168, 0, 1, "l"), (DET + 1.2, 44.5, 25, 46, 12, 7), (SAUD - .2, 44.5, 25, 40, 18, 2, "l"), (SAUD + 1.2, -25, 37, 178, 0, 3), (VEC - .2, -21, 36.5, 160, 0, -3, "l"),
 (VEC + 1.1, 50.5, 26.2, 28, 10, -8), (REG, 50.5, 26.2, 25, 15, -4, "l"), (ASI - .2, 50.5, 26.2, 20.5, 23, 3, "l"), (ASI + 1.3, 70, 24, 172, 0, 4), (IND - .3, 71, 24, 162, 0, 1, "l"), (IND + .5, 73, 24, 128, 0, -3), (ALE - .1, 73, 24, 125, 0, -3, "l"), (ALE + 1.0, 70, 26, 170, 0, 2), (MUN + .6, 68, 25, 158, 0, -1, "l"), (PDL + .3, 62, 24, 122, 0, -5), (DESP - .2, 60, 24, 110, 0, -1, "l"),
 (DESP + 1.1, 46.3, 30.2, 28, 8, 8), (INV - .5, 46.3, 30.2, 24, 13, 3, "l"), (INV + .6, 46.7, 30.0, 18, 20, -4), (MED - .6, 46.8, 29.9, 16.5, 23, -6, "l"), (MED + .6, 46.5, 27.4, 43, 8, 6), (EST - .2, 46.5, 27.5, 36, 16, -1, "l"), (EST + 1.0, 46.3, 27.8, 42, 10, -6), (PIR - .2, 46.3, 28, 38, 14, -3, "l"), (PIR + .9, 47.5, 29.3, 45, 10, 4), (PERO - .3, 47.3, 29.2, 41, 15, 0, "l"),
 (PERO + 1.1, 50.3, 26.9, 17, 18, -8), (TAM - .2, 50.4, 26.9, 14, 27, -3, "l"), (TAM + 1.0, 62, 22, 138, 0, 3), (AHO - .2, 61, 22, 129, 0, 0, "l"), (AHO + 1.3, 56.35, 26.5, 8.4, 10, -9), (PEA - .4, 56.37, 26.5, 6.6, 21, -1, "l"), (PEA + .7, 56.42, 26.56, 5.2, 27, 5), (YUA - .4, 56.42, 26.54, 4.9, 29, 9, "l"), (YUA + .7, 56.38, 26.5, 6.2, 22, 3), (YFR - .2, 56.38, 26.5, 5.9, 24, 1, "l"),
 (YFR + 1.4, -36, 45, 106, 10, 5), (ULT - .2, -34, 45, 97, 14, 0, "l"), (ULT + .2, -33, 45, 95, 15, -1, "l"), (CASA + .9, -2, 46, 62, 18, -7), (PAH - .2, -1, 46, 56, 22, -3, "l"), (PAH + 1.3, 62, 24, 152, 0, 3), (DIM - .2, 58, 24, 140, 0, -1, "l"), (DIM + 1.4, *EU, 78, 20, -7), (ENQ + .6, *EU, 70, 27, -2, "l"), (DUR + .6, *EU, 61, 34, 6, "l")])
ELENCO = (("USA", AZU, -9), ("FRA", VIO, -9), ("SAU", TUR, -9), ("KWT QAT ARE BHR OMN", TUR, VEC + .8), ("IRN", (.62, .10, .09), PIR))      # color propio todo el vídeo, desde el segundo en que entran en la historia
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
    e = f.e; f.borders = 0.; f.dim, f.desat = .84, .12; f.fade = 1.; f.marron, f.solido = 1., .80; G = {}; CAJAS.clear(); v = f.v
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2, ban=1., luzb=1.):
        for c in who.split():
            if c == "GOLFO": k *= .42
            if k > .004: G[c] = dict(k=k, lift=lift, col=col, ecol=ecol or tuple(li(q, 1., .72) for q in col), edge=k if edge is None else edge, wpx=w, on=min(1., k), ban=0. if c == "GOLFO" else ban, luzb=luzb)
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
    def raya(key, P, a, ini=0., fin=1., w=6., col=ORO, dash=None, lift=0., halo=True):
        if a < .01 or fin <= ini + 1e-4: return
        hc = tuple(q * .9 for q in col); halo and f.linea(key, P, hc, a, w=w, dash=None, ini=ini, fin=fin, halo=2, lift=lift); f.linea(key, P, (.03, .04, .06), a * .8, w=w + 4, dash=dash, duty=.58, ini=ini, fin=fin, halo=0, lift=lift); f.linea(key, P, col, a, w=w, dash=dash, duty=.58, ini=ini, fin=fin, halo=0, lift=lift); f.linea(key, P, tuple(li(q, 1, .75) for q in col), a * .85, w=w * .36, dash=dash, duty=.58, ini=ini, fin=fin, halo=0, lift=lift)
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
    def puntos(n, N, vel, a, px=34, ini=0., fin=1., col=(1., .93, .72)):
        for i in range(N): u = ini + (fin - ini) * ((i / N + t * vel) % 1); k = min(1, (u - ini) * 25, (fin - u) * 25); lo, la, _ = en(n, max(0, min(1, u))); luz(lo, la, a * max(0, k), px, col)
    def oro(lo, la, tam, fr, a, lift=0., giro=.35):
        f.pilas.append((lo, la, tam, fr, 0, a, giro, lift)); n = 5      # y destellos que se encienden por turnos en las aristas
        for i in range(n if fr > .1 and a > .05 else 0):
            u = t * .62 + i / n + .37 * i; j = math.floor(u); u -= j; h_ = lambda q: (math.sin(j * 12.9 + i * 78.2 + q) * 43758.5) % 1; k = math.sin(math.pi * min(1, u / .42)) ** 2 if u < .42 else 0.
            if k < .02: continue
            x, y = (h_(1.) - .5) * .74, (h_(2.) - .5) * .74; x, y = x * math.cos(giro) - y * math.sin(giro), x * math.sin(giro) + y * math.cos(giro); m = tam * v.w; lo2, la2 = geo.inv(float(geo.mx(lo)) + x * m, float(geo.my(la)) - y * m)
            f.spr(e.img("destello", _destello), float(lo2), float(la2), W * tam * (.55 + .35 * h_(3.)) * (.5 + .5 * k), a * k * min(1., fr * 2), 1, (1., .96, .82), lift=lift + tam * .34 * min(1., fr + .2), rot=.12 + u * .5)
    def barril(lo, la, tam, a, lift=0.): a > .01 and f.pilas.append((lo, la, tam, 1., 1, a, .25, lift))
    def flujo(key, P, a, col, N=7, vel=.16, w=4.2, fin=1., px=62, inv=False, fondo=.55):
        """intercambio: línea tenue con luces que la recorren"""
        if a < .01: return
        raya(key, P, a, 0, fin, w, osc(col, fondo + .1), None); P = np.asarray(P)
        for i in range(N):
            u = (i / N + t * vel) % 1; u = 1 - u if inv else u; k = min(1, u * 9, (fin - u) * 9); x = u * (len(P) - 1); j = int(x); q = P[j] + (P[min(j + 1, len(P) - 1)] - P[j]) * (x - j); k > 0 and luz(*q, a * k, px, tuple(li(c, 1, .25) for c in col))
    def base(P, a0, b, col=(.35, .62, 1.05), px=130):
        k = v_(t, a0, b, .25, .5); k > .01 and (luz(*P, k, px * (1 + .12 * math.sin(t * 4 + P[0])), col), f.spr(e.img("punto", punto), *P, 26, k, 1, (.55, .78, 1.))); aro(*P, a0, 300, (.6, .8, 1.))
    EURO = {"GBR": (-1.2, 52.2), "FRA": (2.4, 47.2), "DEU": (10.2, 51), "CHE": (8.2, 46.8)}; FK = (-93, 38.6)
    BASES = [(48.1, 28.95), (47.58, 24.06), (51.31, 25.12), (36.79, 31.83), (54.55, 24.25)]

    # ---------- 1 · la promesa rota ----------
    if t < YLO + 1.2:
        c = ROM + .15; z = 1 - L(YLO + .3, YLO + 1.1, t); up = .016 * (caida.cae(t, c) if t < c else 0.) * (1. if t < c else 0.); up = .016 * (1 - min(1., max(0., (t - c + .2) / .2)) ** 2.4) if t < c else 0.; q = L(c, c + .35, t); f.dim = li(.84, .66, z)
        pon("USA", 1.15 * z, up, tuple(li(a, b, q) for a, b in zip(AZU, (.10, .22, .60))), edge=z, ecol=tuple(li(a, b, q) for a, b in zip((1., .85, .45), (1., .36, .28))), w=4, luzb=1 - .42 * q); oro(*FK, .33, 1 - 1.02 * L(c, c + .95, t), z, up); caida.polvo(f, t, c, ("USA",))
        alto_("LA PROMESA ROTA", -.5, YLO + .25, BLANCO, y=404, px=124)
    if YLO < t < AQUI + .2:
        z = v_(t, YLO + .5, AQUI + .1, .5, .6); f.dim = li(f.dim, .74 + .16, z); pon("USA", .9 * z, 0, AZU)
        for i, P in enumerate((EURO["GBR"], EURO["FRA"], EURO["DEU"], (-47, -16), (-99, 21), (46, 24), (3.5, 8))): flujo(f"g{i}", arco((-85, 38), P, -.16 if P[1] > 20 else .12), z, DOL, 6, .22, fin=L(YLO + .6 + .1 * i, YLO + 1.7 + .1 * i, t))
    if HOY < t < PRM + .7:
        z = v_(t, AQUI - .5, PRM + .5, .5, .6); f.dim = li(f.dim, .70 + .16, z); pon("SAU KWT QAT ARE BHR OMN JOR IRQ", .30 * z, 0, (.30, .46, .70), edge=.35 * z); pon("GOLFO", 1.5 * z, 0, (.10, .50, .85), edge=0); [base(P, AQUI - .1 + .09 * i, PRM + .5, px=190) for i, P in enumerate(BASES)]; alto_("¿POR QUÉ AQUÍ?", AQUI + .05, PRM + .15, BLANCO, y=404, px=124, golpe=.3)

    # ---------- 2 · qué se prometió ----------
    if PRM < t < FRAN + .7:
        z = v_(t, PRM + .4, FRAN + .5, .6, .6); f.dim = li(f.dim, .72 + .16, z); pon("USA", 1.0 * z, 0, AZU); oro(*FK, li(.33, .20, L(PORE, PORE + 1, t)), 1, z)
        k35 = ONZ + .1; alto_("35 DÓLARES", T35 - .05, PORE - .05, DOL, y=400, px=128, golpe=.25); alto_("= 1 ONZA DE ORO", k35, PORE - .05, ORO, y=512, px=112, golpe=.25)
        g = v_(t, PORE, FRAN + .4, .6, .6)
        for i, (c, P) in enumerate((("GBR", EURO["GBR"]), ("FRA", EURO["FRA"]), ("DEU", EURO["DEU"]), ("ITA", (12.5, 42.8)), ("ESP", (-3.7, 40.2)), ("BRA", (-50, -12)), ("MEX", (-102, 23.5)))): a0 = PORE + .25 + .12 * i; pon(c, .55 * g * L(a0 + .5, a0 + 1, t), 0, DOL); flujo(f"g{i}", arco((-85, 38), P, -.14 if P[1] > 25 else .12), g, DOL, 6, .2, fin=L(a0, a0 + .9, t))

    # ---------- 3 · Francia saca la cuenta ----------
    if FRAN - .1 < t < HAB + .8:
        z = v_(t, FRAN + .2, HAB + .6, .6, .6); f.dim = li(f.dim, .72 + .16, z); pon("FRA", 1.15 * z, 0, VIO); pill("FRANCIA", 2.5, 46.6, 92, FRAN + .45, HAB + .2, PVI)
        r = np.random.default_rng(5)
        for i in range(26): x, y = r.normal(2.5, 1.9), r.normal(47.0, 1.3); luz(x, y, z * L(FRAN + .5 + .035 * i, FRAN + .8 + .035 * i, t) * .8, 60, DOL)
    if HAB < t < D65 + .7:
        z = v_(t, HAB + .3, D65 + .5, .6, .6); f.dim = li(f.dim, .66 + .16, z); pon("USA", .95 * z, 0, AZU); pon("FRA", 1.0 * z, 0, VIO); pon("GBR DEU ITA ESP BEL NLD CHE SWE", .62 * z, 0, DOL); pon("BRA MEX VEN", .5 * z, 0, DOL); oro(*FK, .20, .6, z)
        for i, P in enumerate((EURO["GBR"], (-3.7, 40.2), EURO["DEU"], (12.5, 42.8), (-50, -12), (-66, 7))): flujo(f"h{i}", arco((-85, 38), P, -.14 if P[1] > 25 else .12), z, DOL, 9, .2)
        f.velo(480, 1080, 420, vis(t, HAB + .15, D65 + .15, .3) * .9); compara(HAB + .15, D65 + .15, (("DÓLARES FUERA DE EE. UU.", 14, "14.000 M", DOL, 0.), ("ORO LIBRE PARA PAGARLOS", 3.2, "3.200 M", ORO, QOR - HAB - .15)), 14); k = vis(t, QOR + .3, D65 + .15, .3); f.spr(e.text("en manos de bancos centrales, año 1966, en dólares", "barlow-condensed-latin-500-normal", px=150, shadow=.85), 0, 0, 36 * 1.2, k, 2, (.88, .92, .96), px=(404, 574))
    if D65 - .1 < t < ESO + .7:
        z = v_(t, D65 + .2, ESO + .6, .6, .6); f.dim = li(f.dim, .72 + .16, z); pon("FRA", 1.25 * z, 0, VIO); alto_("1965", D65, ESO - .05, BLANCO, y=424, px=170, golpe=.25); pill("PARÍS", 2.35, 48.86, 70, D65 + .3, ESO + .1, PVI, dy=1.1); f.spr(e.img("punto", punto), 2.35, 48.86, 34, z, 1); luz(2.35, 48.86, z, 200, (.75, .6, 1.)); flujo("sal", arco((2.35, 48.86), (-14, 47.6), .10), v_(t, CAMB - .2, ESO + .6, .4, .6), DOL, 9, .30, 6, L(CAMB - .1, CAMB + .9, t), 90)
    if ESO < t < LUE + .8:
        z = v_(t, ESO + .4, LUE + .5, .6, .6); f.dim = li(f.dim, .70 + .16, z); u = L(ESO + .8, LUE - .2, t); pon("USA", .95 * z, 0, AZU); pon("FRA", 1.2 * z, 0, VIO); pon("GBR", .5 * z, 0, (.30, .46, .70)); oro(-82, 40, .20, li(1, .62, u), z); oro(2.4, 46.9, .17, .04 + .80 * u, z * L(ESO + .8, ESO + 1.2, t))
        ruta("oro", .8 * z, 0, L(ESO + .7, DSD + .2, t), ORO, 4, None); a_ = z * L(ESO + 1.0, ESO + 1.6, t)
        for i in range(3):
            x = (i / 3 + t * .040 + .1) % 1
            if .03 < x < .97: lo, la, r_ = en("oro", x); f.naves.append((lo, la, r_, .135, a_ * min(1, x * 12, (1 - x) * 12), 3, (0, 0, 0, 0)))
        puntos("londres", 4, .25, z * L(DSD + .6, DSD + 1, t), 70, col=ORO); ruta("londres", z, 0, L(DSD + .5, DSD + 1, t), ORO, 5, None); k = v_(t, AVI - .5, LUE + .5, .4, .5); ruta("vuelo", k * .75, 0, 1, (.80, .88, 1.), 3.4)
        for i in range(3): x = (i / 3 + (t - AVI) * .07 + .2) % 1; lo, la, r_ = en("vuelo", x); f.naves.append((lo, la, r_, .085, k * min(1, x * 10, (1 - x) * 10), 14, (0, 0, 0, 0)))
        alto_("3.000 TONELADAS", TM, LUE - .05, ORO, y=404, px=120, velo=.65, golpe=.25); pill("NUEVA YORK", -73.9, 40.6, 54, DSD + .1, LUE, NEG, dy=1.2, dx=.6); pill("LONDRES", -.1, 51.5, 54, DSD + .7, LUE, NEG, dy=-1.1, dx=-1.2)
    if LUE - .1 < t < POC + 1.9:
        z = v_(t, LUE + .3, POC + 1.7, .6, .8); f.dim = li(f.dim, .70 + .16, z); pon("USA", .95 * z, 0, AZU); oro(-88, 39.5, .20, .60 - .10 * L(LUE, POC, t), z * (1 - L(POC + .9, POC + 1.4, t)))
        for i, (c, st, dx, dy) in enumerate((("FRA", "", 0, 0), ("GBR", "R. UNIDO", -1.0, -1.0), ("CHE", "SUIZA", .4, 1.5))): a0 = LUE + .25 + .4 * i; pon(c, 1.1 * z * L(a0, a0 + .5, t), 0, VIO if i == 0 else ORO); flujo(f"q{i}", arco((-80, 39), EURO[c], (-.10, -.18, -.02)[i]), z, ORO, 8, .22, fin=L(a0, a0 + .9, t)); st and pill(st, *EURO[c], 56, a0 + .6, POC + .8, NEG, dx=dx, dy=dy)
    if POC + .6 < t < NIX + .2:
        u = L(POC + 1.3, PERD + 1.1, t); z = v_(t, POC + 1.0, NIX + .4, .6, .1); f.dim = li(f.dim, .68 + .16, z); k = v_(t, POC + 1.2, Q15 - .05, .3, .3); n = int(round(li(21800, 9100, u), -2)); st = f"{n // 1000}.{n % 1000:03d} t"
        if k > .01: f.spr(e.text("ORO DE ESTADOS UNIDOS", "barlow-condensed-latin-600-normal", px=150, shadow=.85), 0, 0, 52 * 1.2, k, 2, (1., .90, .66), px=(502, 384)); f.spr(e.text(st, "barlow-condensed-latin-700-normal", px=220, shadow=.85), 0, 0, 150 * 1.2, k, 2, BLANCO, px=(502, 482)); f.spr(e.text(str(int(round(li(1949, 1971, u)))), "barlow-condensed-latin-600-normal", px=150, shadow=.85), 0, 0, 60 * 1.2, k, 2, (.80, .86, .94), px=(502, 590)); CAJAS.append(("reserva", 200, 350, 800, 620, k))

    # ---------- 4 · Nixon cierra la ventanilla ----------
    if POC + .9 < t < DEG + 1.1:
        z = v_(t, POC + 1.0, DEG + .9, .6, .7); c = NIU + .12; up = .018 * L(CIE - .1, CIE + .5, t) * (1 - min(1., max(0., (t - c + .2) / .2)) ** 2.4) if t < c else 0.; q = L(c, c + .25, t); f.dim = li(f.dim, .66 + .16, z); pon("USA", 1.15 * z, up, tuple(li(a, b, q) for a, b in zip(AZU, (.12, .20, .50))), edge=z, ecol=tuple(li(a, b, q) for a, b in zip((.55, .75, 1.), (1., .24, .16))), w=4 + 4 * q, luzb=1 - .45 * q)
        fr = li(1, .42, L(POC + 1.3, PERD + 1.1, t)); oro(*FK, .30, fr, z * (1 - .0 * q), up); caida.polvo(f, t, c, ("USA",)); s_ = v_(t, Q15, c, .4, .12)
        for i, P in enumerate(((-50, 46), (-52, 37), (-60, 29))): flujo(f"n{i}", arco((-90, 39), P, -.06), s_, ORO, 5, .4, fin=1.)
        q < 1 or [aro(*FK, c + .15 * j, 900, (1., .4, .3), 1.2) for j in range(2)]
    alto_("15 DE AGOSTO DE 1971", Q15, CIE - .1, BLANCO, y=404, px=104, golpe=.2); alto_("VENTANILLA CERRADA", NIU + .02, DIJ + .1, (1., .46, .36), y=404, px=124, golpe=.35)
    if DEG < t < HAC + .9:
        z = v_(t, DEG + .5, HAC + .7, .6, .6); q = L(CAE, CAE + .9, t); f.dim = li(f.dim, li(.70, .56, q) + .16, z); G_ = tuple(li(a, b, q) for a, b in zip(DOL, (.42, .30, .26))); pon("USA", .85 * z, 0, tuple(li(a, b, q) for a, b in zip(AZU, (.16, .22, .42))), edge=z, ecol=(1., .34, .24), luzb=.55)
        pon("GBR DEU ITA ESP FRA CHE", .6 * z * (1 - .5 * q), 0, G_); pon("BRA MEX VEN", .5 * z * (1 - .5 * q), 0, G_)
        for i, P in enumerate((EURO["GBR"], (-3.7, 40.2), EURO["DEU"], (12.5, 42.8), (-50, -12), (-66, 7))): flujo(f"h{i}", arco((-85, 38), P, -.14 if P[1] > 25 else .12), z, G_, 7, .2 * 1., w=4.2 - 1.6 * q, px=62 - 40 * q)
        alto_("LO LLAMARON «NIXON SHOCK»", DEG + .5, HAC + .1, BLANCO, y=404, px=92, velo=.65)

    # ---------- 5 · el relevo del oro ----------
    if HAC - .1 < t < PET + .1:
        z = v_(t, HAC + .3, PET - .1, .6, .7); f.dim = li(f.dim, .60 + .16, z); pon("USA", .8 * z, 0, AZU); k = L(ALGO, ALGO + .5, t)
        for i, c in enumerate(("FRA DEU GBR", "ITA ESP POL", "BRA ARG", "IND PAK", "ZAF KEN", "TUR EGY", "MEX", "NGA MAR")): pon(c, .62 * z * L(ALGO + .1 + .13 * i, ALGO + .5 + .13 * i, t), 0, PETR)
        alto_("¿QUÉ PODÍA REEMPLAZAR AL ORO?", HAC + .5, PET - .35, BLANCO, y=404, px=84, velo=.65)
    if PET - .7 < t < D74 + .9:
        c = PET + .22; z = v_(t, PET - .6, D74 + .7, .4, .6); up = .024 * L(PET - .55, PET - .05, t) * (1 - min(1., max(0., (t - c + .2) / .2)) ** 2.4) if t < c else 0.; f.dim = li(f.dim, .66 + .16, z); pon("SAU", 1.2 * z, up, TUR, edge=z, ecol=(1., .80, .50), w=4); pon("GOLFO", 2.0 * z * L(c, c + .4, t), 0, PETR, edge=0); caida.polvo(f, t, c, ("SAU",)); barril(46.6, 21.4, .30, z * L(PET - .2, PET, t), up); [aro(46.6, 21.4, c + .12 * j, 900, (1., .7, .35), 1.2) for j in range(2)]
        alto_("PETRÓLEO", PET, D74 + .05, PETR, y=420, px=180, golpe=.4)

    # ---------- 6 · el trato ----------
    if D74 < t < VEC + .8:
        z = v_(t, D74 + .5, VEC + .6, .6, .6); f.dim = li(f.dim, .62 + .16, z); pon("USA", 1.0 * z, 0, AZU); pon("SAU", 1.2 * z, 0, TUR); raya("trato", arco((-78, 39), (43.5, 25), -.13), v_(t, FIR - .2, SAUD + .5, .4, .5), 0, L(FIR - .1, FIR + .9, t), 7, CREMA, None); luz(44.5, 24.3, z, 200, (.5, .95, 1.))
        d = v_(t, SAUD, VEC + .5, .4, .5); flujo("td", arco((-78, 39), (43.5, 25), -.20), d, DOL, 9, .26, 5.5, L(SAUD + .1, SAUD + 1.3, t), 84); m = v_(t, ARM, VEC + .5, .3, .5); flujo("ta", arco((-78, 37), (43.5, 23), -.02), m, (.35, .62, 1.05), 9, .26, 5.5, L(ARM + .05, ARM + 1.0, t), 84)
        pill("EE. UU.", -95, 39.5, 70, D74 + .5, VEC + .1, PAZ, dy=-1.25); pill("ARABIA SAUDITA", 42, 20, 58, D74 + .7, VEC + .1, PTU, dy=1.75); alto_("1974", D74 + .05, DET - .05, BLANCO, y=424, px=170, velo=.65, golpe=.25); alto_("SIN DOCUMENTO PÚBLICO", NING - .2, SAUD - .02, CREMA, y=404, px=100, velo=.65); alto_("DÓLARES POR PETRÓLEO", SAUD + .1, VEC + .05, DOL, y=392, px=88, velo=.65); alto_("ARMAS Y PROTECCIÓN", ARM + .1, VEC + .05, (.55, .78, 1.), y=480, px=88)
    if VEC < t < ASI + .9:
        z = v_(t, VEC + .4, ASI + .7, .6, .6); f.dim = li(f.dim, .66 + .16, z); pon("SAU", 1.1 * z, 0, TUR)
        for i, c in enumerate(("KWT", "QAT", "ARE BHR", "OMN")): k = L(VEC + .5 + .25 * i, VEC + .9 + .25 * i, t); pon(c, 1.3 * z * k, 0, (.05, .74, .62), ecol=(.6, 1., .9)); [aro(*P, VEC + .5 + .25 * i, 260, (.6, 1., .9)) for P in (((47.6, 29.3),), ((51.2, 25.3),), ((54.3, 23.8),), ((57, 21.5),))[i]]
        g = L(REG, REG + .5, t); pon("GOLFO", 2.0 * z * g, 0, PETR, edge=0); [raya(f"cg{i}", q, .7 * z * g, 0, 1, 3.2, (1., .72, .36)) for i, q in enumerate(COSTA)]; pill("KUWAIT", 47.6, 29.4, 52, VEC + .7, REG + .1, PTU, dy=-1.1); pill("CATAR", 51.2, 25.4, 50, VEC + .95, REG + .1, PTU, dy=1.1); pill("EMIRATOS", 54.4, 23.6, 52, VEC + 1.2, REG + .1, PTU, dy=.9)
        alto_("4 DE CADA 10 BARRILES", C4, ASI + .05, PETR, y=404, px=112, golpe=.25); k = vis(t, C4 + .6, ASI + .05, .3); f.spr(e.text("de todo el mundo, en 1973", "barlow-condensed-latin-500-normal", px=150, shadow=.85), 0, 0, 50 * 1.2, k, 2, (.88, .92, .96), px=(502, 496))
    if ASI < t < DESP + .8:
        z = v_(t, ASI + .4, DESP + .6, .6, .6); f.dim = li(f.dim, .60 + .16, z); pon("SAU KWT QAT ARE BHR OMN", 1.1 * z, 0, TUR); faro((50.5, 26.6), z, PETR, 190, 1); w_ = 1 + .5 * L(PDL, PDL + .3, t)
        for n, c, a0 in (("india", "IND", IND), ("japon", "JPN", JAP), ("cabo", "DEU", ALE)): x = L(ASI + .8, ASI + 2.0, t); ruta(n, z, 0, x, osc(PETR), 4.6 * w_, None); puntos(n, {"india": 3, "japon": 9, "cabo": 11}[n], .09, z * L(ASI + 1.8, ASI + 2.2, t), 60, col=(1., .72, .36))
        for c, a0, st, P, dx, dy in (("IND", IND, "INDIA", (79, 22), 0, 0), ("DEU", ALE, "ALEMANIA", (10.2, 51), .9, -1.1), ("JPN", JAP, "JAPÓN", (138.2, 36.5), -.6, -1.3), ("FRA", HFR, "FRANCIA", (2.4, 46.8), .6, 1.2)): k = L(a0 - .05, a0 + .3, t); pon(c, 1.15 * z * k, 0, DOL if c != "FRA" else VIO); flujo("c" + c, arco(P, (50.5, 26.6), .12), z * k, DOL, 6, .3, 4, L(a0, a0 + .6, t), 60); pill(st, *P, 62, a0, MUN + .1, PVE if c != "FRA" else PVI, dx=dx, dy=dy)
        alto_("PETRODÓLAR", PDL, DESP + .1, DOL, y=420, px=168, velo=.65, golpe=.45)

    # ---------- 7 · las guerras ----------
    if DESP < t < MAY - 1.2 + 1.9:
        z = v_(t, DESP + .4, MED + .6, .6, .7); f.dim = li(f.dim, .66 + .16, z); q = L(D90 + .6, INV, t); pon("IRQ", 1.1 * z * L(D90 - .1, D90 + .5, t), 0, ROJ); pon("KWT", 1.3 * z, 0, tuple(li(a, b, L(INV + .15, INV + .6, t)) for a, b in zip(TUR, ROJ))); raya("inv", rutas.curva([(44.6, 32.6), (46.4, 31.0), (47.5, 29.5)]), z, 0, L(INV - .3, INV + .3, t), 12, (1., .42, .30), None); [aro(47.6, 29.3, INV + .28 + .12 * j, 420, (1., .5, .4)) for j in range(2)]
        pill("IRAK", 44.0, 31.25, 84, D90 + .2, MED, PRO); pill("KUWAIT", 47.7, 29.3, 62, INV - .1, MED, PTU if t < INV + .3 else PRO, dy=1.5, dx=.8); alto_("1990", D90, MED - .1, BLANCO, y=424, px=170, golpe=.25)
    TODAS = BASES + [(50.6, 26.1), (46.0, 28.4), (45.5, 27.2), (49.6, 25.4), (47.0, 26.0), (44.2, 29.6), (43.6, 26.0), (50.1, 26.9), (41.8, 28.2), (46.9, 27.3), (48.9, 27.3), (39.8, 30.2), (45.0, 25.0), (52.6, 23.9), (47.3, 28.3)]
    if MED - .5 < t < PERO + .9:
        z = v_(t, MED - .2, PERO + .7, .5, .6); f.dim = li(f.dim, .66 + .16, z); pon("SAU QAT ARE BHR OMN JOR", .45 * z, 0, (.20, .44, .80), edge=.5 * z); pon("KWT", .9 * z, 0, (.20, .44, .80))
        for i, P in enumerate(TODAS): a0 = MED + .05 + .055 * i; base(P, a0, PERO + .7 if i < 5 else MAY + .5 + .06 * i, px=130 if i >= 5 else 130 + 70 * L(BAS, BAS + .4, t)); i < 5 and [aro(*P, BAS + .1 * i + .0, 330, (.6, .8, 1.))]
        k = L(PIR - .1, PIR + .3, t); pon("IRN", .95 * z * k, 0, ROJ); pill("IRÁN", 53.5, 32.4, 74, PIR, PERO + .2, PRO); k = L(PIS - .1, PIS + .3, t); pon("ISR", 1.6 * z * k, 0, (.45, .80, 1.)); pill("ISRAEL", 35.0, 31.6, 58, PIS, PERO + .2, NEG, dy=-1.3, dx=.6); k = L(PPE, PPE + .4, t); pon("GOLFO", 2.1 * z * k, 0, PETR, edge=0)
        alto_("500.000 SOLDADOS", MED + .02, MAY - .05, BLANCO, y=404, px=122, golpe=.3); alto_("¿SOLO POR EL DÓLAR?", EST + .05, PIR - .05, DOL, y=404, px=112)
    if PERO - .1 < t < AHO + .9:
        z = v_(t, PERO + .3, AHO + .7, .6, .6); q = L(TAM, TAM + .7, t); f.dim = li(f.dim, .64 + .16, z); pon("SAU KWT QAT ARE BHR OMN", .8 * z, 0, TUR); pon("GOLFO", 1.9 * z, 0, PETR, edge=0); k = z * (1 - L(TAM + .1, TAM + .6, t)); barril(49.6, 23.0, .20, k); [base(P, PERO + .3, TAM + .7, px=170) for P in BASES[:3] + BASES[4:]]; C = tuple(li(a, b, q) for a, b in zip(PETR, DOL))
        for n, N in (("india", 3), ("china", 9), ("japon", 9), ("europa", 11)): ruta(n, z, 0, 1, osc(C), 5, None); puntos(n, N, .08, z, 64, col=tuple(li(c, 1, .25) for c in C))
        pon("USA CHN JPN IND FRA DEU GBR ITA KOR", .55 * z * q, 0, DOL); [barcos(n, 3, .05, .10, k, .0, .25, 0, fase=.1) for n in ("india",)]

    # ---------- 8 · la grieta ----------
    if AHO + .2 < t < YFR + .9:
        z = v_(t, AHO + .7, YFR + .7, .6, .6); f.dim = li(f.dim, .74 + .16, z); q = L(PEA - .1, PEA + .3, t); y_ = L(YUA - .2, YUA + .4, t); YU = (1., .30, .16); pon("IRN", .55 * z, 0, ROJ); pill("IRÁN", 56.0, 27.55, 80, AHO + 1.0, YFR, PRO)
        C = tuple(li(li(a, b, q), c, y_) for a, b, c in zip(PETR, (1., .72, .2), YU))
        for i, n in enumerate(("norte", "sur")): ruta(n, z * (.8 if i == 0 else .5 - .4 * q), 0, 1, C if i == 0 else PETR, 4, None); barcos(n, 3 - i, .030 if i == 0 else .030 * (1 - .9 * q), .100, z * (1 if i == 0 else 1 - .9 * q), tipo=2 * i, fase=.10 + .12 * i)
        muro_ = [(56.28, 26.98), (56.62, 26.46)]; raya("peaje", muro_, z * q, 0, L(PEA - .1, PEA + .2, t), 11, C, None); [aro(56.47, 26.77, PEA + .1 + .12 * j, 460, (1., .8, .5)) for j in range(2)]; [aro(56.47, 26.77, YUA + .1 + .12 * j, 560, (1., .5, .35)) for j in range(2)]; faro((56.47, 26.77), z * q, C, 130, 1)
        alto_("2026", D26, PEA - .12, BLANCO, y=424, px=170, golpe=.25); alto_("PEAJE EN ORMUZ", PEA - .02, SEG_ + .1, ORO, y=404, px=120, golpe=.25); alto_("YUANES, NO DÓLARES", YUA - .05, YFR + .05, BLANCO, y=404, px=108, golpe=.3)
    if YFR < t < PAH + .8:
        z = v_(t, YFR + .5, PAH + .6, .6, .6); u = L(ULT, ULT + 1.0, t); f.dim = li(f.dim, .66 + .16, z); pon("FRA", 1.25 * z, 0, VIO); pon("USA", .8 * z, 0, AZU); oro(-76, 41.2, .15, .12 * (1 - u), z * (1 - L(ULT + .8, ULT + 1.1, t))); oro(2.4, 46.9, .15 + .05 * L(CASA, CASA + .4, t), .90 + .10 * L(CASA - .4, CASA + .2, t), z); pill("NUEVA YORK", -73.9, 40.6, 58, DESH, PAH, NEG, dy=1.4, dx=.5); pill("PARÍS", 2.4, 46.9, 66, CASA - .05, PAH, PVI, dy=1.9); [aro(2.4, 46.9, CASA + .1 + .15 * j, 560, ORO, 1.2) for j in range(2)]; ruta("oro", z, 0, 1, osc(ORO), 3.4)
        alto_("129 TONELADAS", ULT, PAH + .05, ORO, y=404, px=122, velo=.65, golpe=.25)

    # ---------- 9 · y tú ----------
    if PAH < t < DIM + 1.1:
        z = v_(t, PAH + .5, DIM + .9, .6, .7); f.dim = li(f.dim, .62 + .16, z); pon("SAU KWT QAT ARE BHR OMN", 1.0 * z, 0, TUR); faro((50.5, 26.6), z, PETR, 190, 1); pon("IND JPN CHN KOR FRA DEU GBR ITA USA", .62 * z, 0, DOL)
        for n, N in (("india", 3), ("china", 9), ("japon", 9), ("europa", 11)): ruta(n, z, 0, 1, osc(DOL), 4.6, None); puntos(n, N, .08, z, 60, col=(.55, 1., .68))
    if t > DIM:
        z = L(DIM + .5, DIM + 1.2, t); d, g = L(DOLF, DOLF + .35, t), L(OROF, OROF + .35, t); f.dim = li(f.dim, .60 + .16, z); late = 1 + .10 * math.sin(t * 5); C = tuple(li(li(a, b, d), c, g) for a, b, c in zip(AZU, DOL, ORO)); pon("USA", z * (1.0 + .3 * max(d * (1 - g), g) * late), 0, C, ecol=tuple(li(c, 1, .45) for c in C), w=4)
        oro(*FK, .33, li(.0, 1, L(OROF - .1, OROF + .75, t)), z); d * (1 - g) > .02 and [flujo(f"f{i}", arco((-95, 39), P, .12), z * d * (1 - g), DOL, 6, .4) for i, P in enumerate(((-58, 46), (-60, 31), (-92, 12)))]
        alto_("¿EL DÓLAR…", DOLF, DUR + 1, DOL, y=404, px=140, golpe=.3); alto_("…O EL ORO?", OROF, DUR + 1, ORO, y=530, px=140, golpe=.3)
    for who, col, t0 in ELENCO:      # los protagonistas conservan su color entre escena y escena; los demás solo lo tienen cuando se les nombra
        b = .74 * L(t0, t0 + .6, t)
        for c in who.split():
            if b < .004: continue
            g = G.get(c); w = clamp(g["k"] / .6) if g else 0.; g = g or dict(k=0., lift=0., col=col, ecol=col, edge=0., wpx=3.2, on=0., ban=1., luzb=1.); e_ = tuple(li(q, 1., .72) for q in col); G[c] = dict(g, k=max(g["k"], b), col=tuple(li(x, y, w) for x, y in zip(col, g["col"])), ecol=tuple(li(x, y, w) for x, y in zip(e_, g["ecol"])), edge=max(g["edge"], .55 * b), on=1.)
    z = .52 * v_(t, AHO + .7, YFR + .7, .6, .6)      # en Ormuz la orilla sur se apaga: manda Irán y los subtítulos se leen
    for c in "SAU ARE OMN QAT BHR KWT".split():
        if c in G and z > .004: G[c] = dict(G[c], luzb=G[c].get("luzb", 1.) * (1 - z))
    f.groups = _agrupa(G)
