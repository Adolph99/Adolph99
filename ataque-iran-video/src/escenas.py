"""Todo el vídeo en una sola función de tiempo. Cada escena se ancla a una palabra de la voz (publicar/palabras.json): con otra voz, todo se recoloca solo."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo, capas, fx
from engine import *
from engine import _agrupa
from tiempos import A, DUR
from caida import GOLPES
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k; rec = lambda a, b, t: min(1., max(0., (t - a) / (b - a)))
mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
ORO, AZUL, ROJ = (1., .66, .14), (.16, .46, 1.), (.92, .18, .12)
BL, OR, CEL, SAL = (.97, .96, .93), (1., .80, .40), (.60, .84, 1.), (1., .50, .40)
g = type("T", (), dict(isla=A("esta isla"), casi=A("Casi diez"), lejos=A("Y a casi"), ahi=A("de ahí,"), otro=A("otro ataque"), hombre=A("hombre que"), iran0=A("Irán.", 1), nadie=A("nadie ha"), vivo=A("vivo."),
 noche=A("La noche"), trump=A("Trump había"), inmi=A("inminente."), sig=A("Al día"), b1=A("bombarderos"), ataca=A("atacaban"), vuelo=A("vuelo."), mar=A("Desde el"), tom=A("Tomahawk."), aire=A("En el aire,"), gro=A("aviones que"), cieg=A("ciegan"), isr=A("Israel lanzaba"), aveces=A("Y a la"),
 big=A("La bomba gigante"), salio=A("salió de"), segun=A("Según varios"), cayo=A("cayó en"), base=A("una base"), golfo=A("en medio"), dice=A("Irán dice"), golp=A("golpearon"), fordo=A("Fordo,"), ent=A("enterrada"), media=A("La Media"), prov=A("veintisiete"), muertos=A("y al menos"),
 mash=A("Y en Mashhad,"), punta=A("en la otra"), blanco=A("el blanco"), lider=A("el líder"), padre=A("A su"), mataron=A("lo mataron"), calc=A("Trump calcula"), p50=A("50-50,"), p70=A("70-30."), noac=A("no ha aclarado"),
 porq=A("¿Por qué"), aseg=A("Trump asegura"), quim=A("armas químicas"), ases=A("asesinar"), niega=A("Irán niega"), dem=A("Y un demócrata"), inf=A("informes"), nada=A("nada mostraba"),
 resp=A("Irán respondió"), cis=A("contra Israel"), cgo=A("contra países"), ara=A("Arabia"), cinco=A("cinco."), que=A("¿Qué viene"), eeuu=A("Estados Unidos habla"), ysen=A("Y Trump ya"), pick=A("la montaña"), sosp=A("donde se"), bajo=A("bajo tierra."),
 pero=A("Pero lo"), orm=A("el estrecho"), antes=A("Antes de"), quinta=A("quinta"), barril=A("El barril"), nov=A("noventa"), ysi=A("Y si"), cien=A("cien."), ult=A("Quedan tres"), q1=A("Si el líder"), q2=A("Si el petróleo"), q3=A("Y quién")))
I1, I2 = GOLPES
FA, MAS, TEH, FOR, NAT, PIC, CAP, FLO = capas.FARSI, (59.606, 36.297), (51.395, 35.700), (50.996, 34.885), (51.7285, 33.7245), (51.711, 33.7052), (-77.0091, 38.8899), (-80.037, 26.677)
def _suave(Q):
    Q = np.array(Q, float); Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]]); r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; r += [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in np.linspace(0, 1, 24, endpoint=False)]
    return np.array(r + [Q[-2]])
def _igual(Q, n=600):
    """la misma línea con puntos a distancias iguales: se recorre a velocidad constante"""
    P = capas.M(Q); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, d[-1], n); return np.c_[geo.inv(np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1]))]
def en(C, u):
    u = np.clip(u, 0, 1) * (len(C) - 1); i = np.minimum(u.astype(int), len(C) - 2); f = (u - i)[..., None]; return C[i] * (1 - f) + C[i + 1] * f
_n = lambda Q, u: en(Q, np.array([u]))[0]
# ruta esquemática del B-1: sale del centro de EE. UU. (la base no se ha dicho) y entra por el Mediterráneo
RB = _igual(_suave([(-98, 39.5), (-76, 43.5), (-50, 46), (-24, 43), (-5.6, 35.95), (12, 36.6), (28, 33.6), (40, 32.6), (50.5, 32.6)]))
T0B, T1B = g.b1 - .2, g.mar + .1
ub = lambda t: .02 + .96 * rec(T0B, T1B, t)
def _sigue():
    r = []
    for n, t in enumerate(np.linspace(T0B + .9, T1B - .9, 7)): q = _n(RB, ub(t) + .012); w = np.interp(ub(t), [0, .25, .7, 1], [54, 62, 50, 26]); r.append((float(t), float(q[0]), float(q[1]), float(w), 22, 0) + (("l",) if n else ()))
    return r
CAM_ = [
 (-1.2, FA[0] - .0005, FA[1] + .0016, .0185, 50, -24), (I1 + .6, FA[0], FA[1] + .0034, .0225, 53, -12, "l"), (g.casi + .5, FA[0], FA[1] + .0042, .0250, 54, -6, "l"),
 (g.ahi, 55.0, 32.1, 21, 0, 0), (g.otro + .2, 55.3, 32.4, 20, 0, 0, "l"), (g.iran0 + .1, MAS[0], MAS[1], .62, 30, 10), (g.vivo + .2, MAS[0], MAS[1], .47, 36, 18, "l"),
 (g.trump + .6, -81.5, 28.6, 13, 0, 0), (g.inmi + .2, -81.2, 28.4, 11.5, 0, 0, "l"), *_sigue(),
 (g.mar + 1.4, 59.6, 24.7, 9.5, 40, 0), (g.tom + .3, 59.2, 25.2, 9.2, 42, 4, "l"), (g.aire + 1.3, 53.6, 29.6, 12.5, 32, 8), (g.cieg + .7, 53.2, 30.1, 11.8, 32, 4, "l"), (g.isr + .3, 41.6, 31.6, 25.5, 0, 0), (g.big - .35, 41.9, 31.7, 24.5, 0, 0, "l"),
 (g.salio - .05, FA[0] - .003, FA[1] + .001, .036, 34, 38), (I2 + .9, FA[0], FA[1] + .003, .031, 46, 22, "l"), (g.base + .7, FA[0], FA[1] + .003, .034, 46, 16, "l"), (g.golfo + 1.1, 51.3, 27.6, 9.4, 0, 0), (g.dice + .2, 51.3, 27.9, 9.0, 0, 0, "l"),
 (g.golp + .6, FOR[0], FOR[1] + .018, .110, 54, 158), (g.media - .2, FOR[0], FOR[1] + .017, .096, 57, 172, "l"), (g.prov - .1, 53.9, 32.3, 22.5, 0, 0), (g.mash - .1, 53.9, 32.4, 21.3, 0, 0, "l"),
 (g.blanco - .1, MAS[0], MAS[1], .40, 32, -10), (g.padre - .2, MAS[0], MAS[1], .34, 37, 0, "l"), (g.mataron + .9, TEH[0], TEH[1], .42, 30, 0), (g.calc - .2, TEH[0], TEH[1], .37, 34, 8, "l"),
 (g.calc + 1.5, MAS[0], MAS[1], .78, 24, 0), (g.porq - .2, MAS[0], MAS[1], .68, 30, 10, "l"), (g.aseg + .6, -96.5, 33, 66, 0, 0), (g.niega - .9, -95.5, 33.4, 61, 0, 0, "l"), (g.niega + .9, 53.9, 32.3, 25, 0, 0), (g.dem + .5, 53.9, 32.4, 24, 0, 0, "l"), (g.dem + 2.3, CAP[0], CAP[1], .115, 42, 12), (g.resp - .5, CAP[0], CAP[1], .092, 47, 26, "l"),
 (g.resp + 1.2, 42.0, 30.2, 27.0, 0, 0), (g.cgo + .3, 42.2, 29.9, 26.3, 0, 0, "l"), (g.ara + .6, 48.4, 27.3, 13.5, 24, 0), (g.cinco + .5, 48.3, 27.0, 12.8, 27, 0, "l"), (g.eeuu + .1, 53.9, 32.3, 22.5, 0, 0), (g.ysen, 53.8, 32.4, 21.4, 0, 0, "l"),
 (g.pick + .5, PIC[0] + .004, PIC[1] + .005, .066, 44, -14), (g.bajo + .5, PIC[0] + .003, PIC[1] + .005, .056, 50, 2, "l"), (g.orm + .2, 56.35, 26.45, 3.1, 30, 0), (g.barril - .2, 56.40, 26.40, 2.7, 36, 10, "l"), (g.cien + .6, 56.45, 26.35, 2.45, 40, 16, "l"),
 (g.q1 - .2, 56.2, 33.6, 23.5, 0, 0), (g.q3 - .3, 56.0, 33.5, 22.5, 0, 0, "l"), (g.q3 + 1.5, 49.5, 29.5, 44, 0, 0), (DUR + .5, 49.0, 29.3, 48, 0, 0, "l")]
assert all(a[0] < b[0] for a, b in zip(CAM_, CAM_[1:])), [(round(a[0], 2), round(b[0], 2)) for a, b in zip(CAM_, CAM_[1:]) if a[0] >= b[0]]
CAM = Cam(CAM_)
def _cortes():
    """parte el recorrido en tomas cuyas texturas caben en memoria"""
    import hashlib; p = f"{geo.CACHE}/cortes_{hashlib.md5(repr((CAM.k, ESC, DUR)).encode()).hexdigest()[:10]}.json"
    if os.path.exists(p): return json.load(open(p))
    c = [0.]; t = 0.; Q = lambda a, b: sum((q[3] - q[1]) * (q[4] - q[2]) for q in plan(CAM, a, b)) / 1e6; tope = 26 if ESC < .7 else 90
    while t < DUR:
        d = 6.
        while d > .4 and Q(t, min(t + d, DUR + .5)) > tope: d *= .8
        t += d; c.append(round(min(t, DUR + .5), 2))
    json.dump(c, open(p + str(os.getpid()), "w")); os.replace(p + str(os.getpid()), p); return c
CORTES = _cortes(); Z = capas.zonas()

# ---------- rótulos ----------
FT = "barlow-condensed-latin-600-normal"; FD = HERE + f"/../public/fonts/{FT}.ttf"; TR = .035      # una sola letra para todo, con un poco de aire
def _duo(partes, px=150):
    """texto a varios colores con sombra suave: [(texto, rgb), …]"""
    def mk():
        f = ImageFont.truetype(FD, px); w = sum(f.getlength(c) + TR * px for s, _ in partes for c in s); a, d = f.getmetrics(); m = int(px * .35); k = np.zeros((a + d + 2 * m, int(w) + 2 * m), np.float32); C = np.ones((*k.shape, 3), np.float32); x = m
        for s, c in partes:
            x0 = x; u = Image.new("L", k.shape[::-1], 0); D = ImageDraw.Draw(u)
            for q in s: D.text((x, m), q, 255, f); x += f.getlength(q) + TR * px
            C[:, int(x0):int(x) + 1] = c; k = np.maximum(k, np.asarray(u, np.float32) / 255)
        b = np.clip(cv2.GaussianBlur(k, (0, 0), px * .10) * 1.7 + cv2.GaussianBlur(k, (0, 0), px * .022) * .6, 0, 1) * .86; al = k + b * (1 - k); return Image.fromarray((np.dstack([C * (k / np.maximum(al, 1e-4))[..., None], al]) * 255).astype(np.uint8), "RGBA")
    return mk
_f = ImageFont.truetype(FD, 100); an = lambda s: _f.getlength(s) / 100 + TR * len(s)
def _luz(): X, Y = np.meshgrid(np.linspace(-1, 1, 128), np.linspace(-1, 1, 128)); r = np.hypot(X, Y); q = np.exp(-(r / .10) ** 2) + .50 * np.exp(-(r / .34) ** 2) * np.clip(1.6 - 1.6 * r, 0, 1); c = np.exp(-(r / .13) ** 2)[..., None]; return Image.fromarray((np.dstack([.72 + .28 * np.repeat(c, 3, 2), np.clip(q, 0, 1)]) * 255).astype(np.uint8), "RGBA")
def _aro(): X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256)); r = np.hypot(X, Y); q = np.exp(-((r - .86) / .035) ** 2) + .25 * np.exp(-((r - .80) / .10) ** 2); return Image.fromarray((np.dstack([np.ones((256, 256, 3)), np.clip(q, 0, 1) * (r < .99)]) * 255).astype(np.uint8), "RGBA")
CAJAS = []      # rectángulos de los rótulos del último fotograma, para tools/revisa.py
# blancos: salvo Farsi, Mashhad, Teherán, Fordo y Bandar Abbas, los puntos son un esquema, no impactos confirmados
TOMA = [((61.15, 22.85), (56.25, 27.2), 0), ((61.15, 22.85), (57.8, 25.75), .25), ((59.25, 24.45), (57.1, 27.1), .5), ((61.15, 22.85), (60.4, 25.5), .75), ((59.25, 24.45), (55.9, 27.0), 1.0), ((61.15, 22.85), (58.6, 27.3), 1.25)]
RAD = [(52.2, 29.6), (54.6, 31.4), (51.6, 32.4), (56.2, 28.9)]
ISR_ = [((34.9, 31.6), b, n * .16) for n, b in enumerate([(47.1, 34.3), (48.5, 33.5), (46.2, 33.7), (49.7, 34.1), (51.4, 35.7), (51.6, 32.7), (48.3, 32.0), (46.3, 38.0)])]
RES1 = [(a, b, n * .13) for n, (a, b) in enumerate([((47.1, 34.4), (34.85, 32.1)), ((46.5, 33.8), (34.95, 31.5)), ((48.4, 33.5), (35.2, 31.8)), ((46.2, 37.9), (35.0, 32.8)), ((48.3, 32.4), (34.8, 31.9)), ((47.8, 34.8), (34.9, 32.5))])]
RES2 = [(a, b, n * .15) for n, (a, b) in enumerate([((51.5, 29.6), (47.3, 24.2)), ((50.9, 30.1), (47.55, 24.5)), ((52.4, 29.2), (47.8, 24.1)), ((51.9, 30.5), (47.1, 24.55)), ((53.0, 28.6), (47.9, 24.45))])]      # los cinco que Arabia Saudita dice haber derribado
RESK = [((49.8, 31.2), (47.9, 29.3), .1), ((49.2, 31.6), (47.7, 29.1), .35)]
AMP = [(51.4, 35.7), (59.5, 36.3), (51.0, 34.9), (51.7, 32.6), (56.3, 27.3), (46.3, 38.1), (48.3, 33.5), (52.5, 29.6), (54.3, 31.9), (47.1, 34.3)]
ORM_S = _igual(_suave([(53.6, 26.0), (54.9, 26.15), (55.75, 26.42), (56.25, 26.62), (56.62, 26.55), (56.80, 26.15), (56.95, 25.5), (57.5, 24.9)])); ORM_E = _igual(_suave([(57.7, 25.0), (57.12, 25.6), (56.95, 26.20), (56.70, 26.66), (56.25, 26.74), (55.65, 26.53), (54.8, 26.28), (53.6, 26.15)]))
DIRE = _igual([FA, MAS])

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .96, .02; f.fade = L(-.3, -.05, t) * (1 - L(DUR - .45, DUR - .02, t)); G = {}; CAJAS.clear(); v = f.v; wd = v.w * 360; f.marx = 1.; lj = L(2.9, 6.6, wd); f.desat = .02 if abs(v.x - float(geo.mx(FA[0]))) < .002 and wd < 3 else li(.32, .02, L(1, 8, wd)); fino = min(1., max(.27, (wd / 6) ** .32))
    def pon(who, k, col=ORO, edge=None, ecol=None, w=3.2):
        edge = k if edge is None else edge; ecol = ecol or mez(col, (1, 1, 1), .45); edge *= lj; k *= lj
        for c in who.split():
            if k > .004 or edge > .01:
                o = G.get(c); q_ = G[c] = dict(k=max(k, .003), lift=0., col=col, ecol=ecol, edge=edge, wpx=w * fino, on=min(1., max(k, .003)))
                if o: q = q_["k"] / (q_["k"] + o["k"]); q_.update(k=max(q_["k"], o["k"]), edge=max(q_["edge"], o["edge"]), on=max(q_["on"], o["on"]), col=mez(o["col"], q_["col"], q), ecol=mez(o["ecol"], q_["ecol"], q), wpx=li(o["wpx"], q_["wpx"], q))
    def xy(lo, la, lift=0.): p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); return (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H
    def duo(partes, x, y, px, k, geo_=True, dy=0., dx=0.):
        if k < .01: return
        X, Y = xy(x, y) if geo_ else (x, y); w = an("".join(s for s, _ in partes)) * px; X += dx * w; Y += dy * px; CAJAS.append(("".join(s for s, _ in partes), X - w / 2, Y - px * .40, X + w / 2, Y + px * .40, k)); f.spr(e.img(("duo", tuple(partes)), _duo(partes)), 0, 0, px * 1.9, k, 2, px=(X, Y))
    def pill(st, lo, la, px, a, b, col=BL, d=.4, dy=0., dx=0.): duo([(st, col)], lo, la, px, vis(t, a, b, d), dy=dy, dx=dx)
    def alto_(st, a, b, col=BL, y=430, px=84, d=.4): duo([(st, col)], 502, y + 10 * (1 - out(t, a, d)), px, vis(t, a, b, d), geo_=False)
    def raya(key, Q, a, ini=0., fin=1., w=5., col=ORO, dash=None, lift=.0015, halo=True):
        if a < .01 or fin <= ini + 1e-4: return
        halo and f.linea(key, Q, tuple(q * .9 for q in col), a, w=w, dash=None, ini=ini, fin=fin, halo=2, lift=lift); f.linea(key, Q, mez(col, (1, 1, 1), .30), a, w=w, dash=dash, duty=.58, ini=ini, fin=fin, halo=0, lift=lift)
    def luz(lo, la, a, px=150, col=(1., .93, .72), lift=0.): f.spr(e.img("luz", _luz), lo, la, px, a, 1, col, lift=lift)
    def aro(lo, la, a0, px=260, col=BL, d=1.1):
        u = (t - a0) / d
        if 0 < u < 1: f.spr(e.img("aro", _aro), lo, la, px * (.15 + .85 * (1 - (1 - u) ** 2)), (1 - u) ** 1.2 * .95, 1, col)
    def punto_(Q, a, col, px=26): luz(*Q, a, px * 5, col); f.spr(e.img("punto", punto), *Q, px, a, 1, mez(col, (1, 1, 1), .6))
    def mira_(Q, a, b, px=230, col=(1., .34, .24)):
        """blanco: dos aros que se cierran sobre el punto y laten"""
        k = v_(t, a, b, .35, .4)
        if k < .01: return
        c = 1 + 1.3 * (1 - out(t, a, .55)); luz(*Q, k * .55, px * .9, col); f.spr(e.img("aro", _aro), *Q, px * c * (1 + .03 * math.sin(t * 5)), k, 1, col); f.spr(e.img("aro", _aro), *Q, px * .42 * c, k * .9, 1, col); f.spr(e.img("punto", punto), *Q, 24, k, 1, mez(col, (1, 1, 1), .5))
    def nave_(tipo, lo, la, px, a, yaw=0., alto=0., **q):
        """modelo 3D; alto = altura sobre el mapa en anchos de cuadro; yaw = rumbo sobre el mapa"""
        if a > .01 and px > 4: f.naves.append(dict(tipo=tipo, x=float(geo.mx(lo)), y=float(geo.my(la)), px=px, a=a, yaw=yaw, sube=alto * 1080 / max(px, 1.), **q))
    def yaw_(p, q): return math.atan2(float(geo.mx(p[0]) - geo.mx(q[0])), float(geo.my(p[1]) - geo.my(q[1])))
    def rumbo(Q, u, d=.012): return yaw_(_n(Q, max(0, u - d)), _n(Q, min(1, u + d)))
    def estallido(Q, t0, px, a=1., onda=True, sem=3, dur=5.2, lift=0.):
        """fogonazo, onda y nube de humo de una explosión; px = alto de la nube"""
        d = t - t0; a *= 1 - L(.08, .5, wd)
        if not 0 <= d < dur or a < .01: return
        onda and d < 1.3 and f.spr(e.img("onda", fx.onda), *Q, px / 1080 * 3.0 * (1 - math.exp(-d * 2.6)) + .01, a * .55 * (1 - d / 1.3) ** 1.5, 0, (1., .96, .90))
        q = round(d * 30) / 30; f.spr(e.img(("hongo", sem, round(q * 30)), lambda: fx.hongo(q, semilla=sem)), *Q, px, a, 1, pivot=(.5, .08), lift=lift); k = math.exp(-d * 5.5); luz(*Q, a * min(1, k * 1.4), px * (1.5 + 2.2 * d), (1., .90, .66)); d < .12 and luz(*Q, a, px * 3.2, (1., .98, .92))
    def chispa(Q, t0, px=90, a=1.):
        """impacto visto de lejos: destello, aro y rescoldo"""
        d = t - t0
        if 0 <= d and a > .01: luz(*Q, a * (1.0 * math.exp(-d * 3.5) + .55 * math.exp(-d * .35)), px * (1 + 1.5 * math.exp(-d * 6)) * 1.5, mez((1., .46, .22), (1., .92, .70), math.exp(-d * 3))); aro(*Q, t0, px * 1.9, (1., .74, .50), .8)
    def arcos(T, t0, d, alto, col, a=1., corta=1., largo=.55, w=6.):
        """misiles en parábola: T = (salida, llegada, retraso); corta < 1: los derriban antes de llegar. alto en anchos de cuadro"""
        K = 34; A_ = np.array([q[0] for q in T], float); B_ = np.array([q[1] for q in T], float); r = np.array([q[2] for q in T], float); u = (t - t0 - r) / d; k = np.arange(K)[None] / (K - 1); U = u[:, None] - largo * k; V = np.clip(U, 0, corta); X = li(geo.mx(A_[:, :1]), geo.mx(B_[:, :1]), V); Y = li(geo.my(A_[:, 1:]), geo.my(B_[:, 1:]), V); lo, la = geo.inv(X, Y); h = alto * wd * 4 * V * (1 - V) * (.8 + .4 * ((np.arange(len(T)) * .37) % 1))[:, None]
        C = np.zeros((len(T), K, 4)); C[..., :3] = np.array(col) * (1 - k[..., None]) + np.array([.80, .76, .72]) * .5 * k[..., None]; C[..., 3] = a * ((U > 0) & (U <= corta)) * (1 - k) ** 1.25; g_ = np.broadcast_to(.35 + .65 * (1 - k), (len(T), K))
        if C[..., 3].max() < .01: return
        S = C.copy(); S[..., :3] = (0., .01, .02); S[..., 3] *= .45; f.aire.append(("estelas", [lo, la, np.full_like(h, .004 * wd)], S, w * 1.5, g_, True)); f.aire.append(("estelas", [lo, la, h], C, w, g_, False)); C2 = C.copy(); C2[..., 3] *= .22; f.aire.append(("estelas", [lo, la, h], C2, w * 4, g_, False))
        for n in range(len(T)):
            if 0 < u[n] < corta: luz(float(lo[n, 0]), float(la[n, 0]), a, 64, (1., .95, .80), lift=h[n, 0] / wd)
            d_ = t - t0 - r[n] - d * corta
            if corta < 1 and 0 <= d_ < .9: q = li(A_[n], B_[n], corta); j = math.exp(-d_ * 5); zz = alto * 4 * corta * (1 - corta) * (.8 + .4 * ((n * .37) % 1)); luz(*q, a * j, 250, (.80, .93, 1.), lift=zz); f.spr(e.img("aro", _aro), *q, 170 * (1 - math.exp(-d_ * 5)), a * (1 - d_ / .9), 1, (.85, .95, 1.), lift=zz)
        if corta >= 1:
            for n in range(len(T)): chispa(tuple(B_[n]), t0 + r[n] + d, 64, a)
    def isla(a=1.):
        if wd < 1.2: f.suelo.append((e.img("suelo", fx.suelo_farsi), float((math.floor(float(geo.mx(FA[0])) * (256 << 14))) / (256 << 14)), float((math.floor(float(geo.my(FA[1])) * (256 << 14))) / (256 << 14)), fx.ANCHO_SUELO, a * (1 - L(.5, 1.2, wd))))
    def lanza(ta, ti, p0, p1, px, alto=.30):
        """el avión de carga cruza de p0 a p1 (desplazamientos en anchos de cuadro), suelta la bomba y esta cae en la isla en ti"""
        u = (t - ta) / (ti - ta + 1.6); c = np.array([float(geo.mx(FA[0])), float(geo.my(FA[1]))]); W0 = .022 / 360 if ti < g.noche else .034 / 360; P = lambda q: c + np.array([q[0], -q[1]]) * W0; L_ = lambda q: tuple(float(x) for x in geo.inv(*P(q))); p0, p1 = np.array(p0, float), np.array(p1, float); y = math.atan2(-(p1 - p0)[0], (p1 - p0)[1])
        if -.05 < u < 1.3: nave_("c130", *L_(li(p0, p1, u)), px, v_(t, ta - .6, ti + 1.5, .3, .5) * (1 - L(.05, .16, wd)), y, alto, heel=.05 * math.sin(t * 1.3))
        ts = ti - 1.55; k = (t - ts) / 1.55
        if 0 < k < 1: q0 = li(p0, p1, (ts - ta) / (ti - ta + 1.6)); nave_("bomba", *L_(q0 * (1 - k) ** 1.15), px * .36, min(1, k * 9), y, (alto - .03) * (1 - k ** 1.9), pit=-1.25 * min(1, k * 1.5))

    # ---------- 1 · la isla y la bomba ----------
    if t < g.ahi:
        isla(); lanza(-1.9, I1, (-.95, -.30), (1.05, .42), 400); estallido((FA[0] + .0002, FA[1] + .0004), I1, 820); pill("GBU-43 MOAB", FA[0], FA[1], 74, g.casi - .1, g.lejos + .2, OR, dy=2.2)
    if g.lejos - .2 < t < g.noche + 1.2:
        z = 1 - L(g.noche - .1, g.noche + .7, t); u = L(g.lejos + .5, g.otro + .1, t); pon("IRN", .50 * L(g.hombre - .9, g.hombre, t) * z, ROJ, edge=.8 * L(g.lejos + .3, g.ahi, t) * z, ecol=(1., .80, .70)); punto_(FA, v_(t, g.lejos + .4, g.iran0 + .2, .3, .5), OR); raya("dire", DIRE, v_(t, g.lejos + .3, g.iran0 + .1, .3, .5), 0, max(.002, u), 6, BL, dash=.022); pill("ISLA FARSI", *FA, 62, g.lejos + .9, g.otro + .1, BL, dy=1.1)
        mira_(MAS, g.otro, g.noche + .6, 250); pill("MASHHAD", *MAS, 76, g.otro + .3, g.noche + .4, BL, dy=-2.25)
    # ---------- 2 · la noche anterior y el viaje de los B-1 ----------
    if g.noche < t < g.mar + 1.6:
        k = L(g.noche + .4, g.trump + .4, t); z = 1 - L(g.b1 + 1.6, g.b1 + 2.6, t); pon("USA", .16 * k * z, AZUL, edge=.8 * k * z, ecol=CEL, w=2.8); q = v_(t, g.trump, g.sig + .6); punto_(FLO, q, CEL, 28); aro(*FLO, g.trump + .5, 320, CEL); pill("FLORIDA", *FLO, 82, g.trump + .1, g.sig + .4, BL, dy=-1.1, dx=-.15)
        a = v_(t, T0B, T1B + .5, .5, .5); u = ub(t); raya("rb", RB, a * .75, max(0, u - .30), u, 4.5, OR, halo=True); raya("rb2", RB, a * .30, u, 1., 3., BL, dash=.014, halo=False); y = rumbo(RB, u)
        for n, (dx, dy) in enumerate([(0, 0), (-.165, -.15), (.165, -.15)]):
            q = _n(RB, u); cs, sn = math.cos(y), math.sin(y); ox, oy = dx * cs - dy * sn, dx * sn + dy * cs; s_ = min(1., 46 / wd + .1); lo, la = geo.inv(float(geo.mx(q[0])) + ox * v.w, float(geo.my(q[1])) - oy * v.w); nave_("b1", float(lo), float(la), (235, 185, 185)[n], a, y, .055 + .008 * math.sin(t * 1.1 + n), heel=.05 * math.sin(t * .9 + n * 2))
        pon("IRN", .50 * v_(t, g.ataca - .3, g.mar + 1.6, .6, .6), ROJ, ecol=(1., .80, .70)); [chispa(q, g.ataca + .5 + .22 * n, 70, 1 - L(g.mar, g.mar + .8, t)) for n, q in enumerate([(51.4, 35.7), (51.6, 32.7), (48.4, 33.5), (54.3, 31.9)])]
    # ---------- 3 · por mar, por aire y desde Israel ----------
    if g.mar < t < g.big + 1.:
        m = v_(t, g.mar + .3, g.aire + 1.1, .6, .6); pon("IRN", .22 * L(g.mar + 1, g.mar + 2, t) * (1 - L(g.big - .4, g.big + .5, t)), ROJ, edge=.6 * L(g.mar + .8, g.mar + 1.6, t) * (1 - L(g.big - .4, g.big + .5, t)), ecol=(1., .80, .70), w=2.6)
        for n, (lo, la, y) in enumerate([(61.25, 22.75, .95), (59.35, 24.35, 1.05)]): u = .10 * (t - g.mar); nave_("destructor", lo - .6 * u, la + .33 * u, (250, 225)[n], m, y)
        arcos(TOMA, g.mar + .7, 1.7, .19, (1., .74, .34), m, w=9.)
        w_ = v_(t, g.aire - .1, g.isr + .6, .5, .6); u = (t - g.aire) / (g.isr + .8 - g.aire); y = math.atan2(.22, 1.)
        for n, (dx, dy) in enumerate([(0, 0), (-.17, -.14), (.17, -.14), (-.34, -.28)]): lo, la = geo.inv(float(geo.mx(54.9 - 3.3 * u)) + dx * 12 / 360, float(geo.my(25.9 + 7.2 * u)) - dy * 12 / 360); nave_("f35", float(lo), float(la), 165, w_, y, .07 + .006 * math.sin(t * 1.4 + n), heel=.10 * math.sin(t + n))
        for n, q in enumerate(RAD):      # radares que barren y se apagan
            c = L(g.cieg - .1 + .16 * n, g.cieg + .25 + .16 * n, t); a = v_(t, g.aire + .5 + .1 * n, g.isr + .5, .4, .4)
            for j in (0, .5): k = ((t * .55 + j + n * .2) % 1); f.spr(e.img("aro", _aro), *q, .34 * k + .01, a * (1 - k) * (1 - c) * .9, 0, (.45, .95, .80))
            punto_(q, a * (1 - .55 * c), mez((.45, .95, .80), (1., .30, .22), c), 24)
        k = L(g.aveces, g.isr, t) * (1 - L(g.big - .7, g.big + .3, t)); pon("ISR", .9 * k, (.36, .66, 1.), ecol=(.85, .94, 1.)); arcos(ISR_, g.aveces + .6, 1.25, .10, (.62, .84, 1.), k, w=8.); pill("ISRAEL", 34.9, 31.4, 66, g.isr + .2, g.big - .5, BL, dy=1.5)
    # ---------- 4 · el avión de carga y Farsi ----------
    if g.big < t < g.golp + .6:
        isla(); lanza(g.big + .2, I2, (1.0, -.75), (-.85, .85), 420, .26); estallido((FA[0] + .0002, FA[1] + .0004), I2, 700, 1 - L(g.golfo - .2, g.golfo + .6, t)); z = 1 - L(g.golp - .6, g.golp + .2, t); pill("ISLA FARSI", *FA, 78, g.cayo + .5, g.golfo + .3, BL, dy=1.7); q = L(g.golfo + .2, g.golfo + .9, t) * z; punto_(FA, q, OR, 28); aro(*FA, g.golfo + .8, 330, OR); pon("IRN", .30 * q, ROJ, edge=.8 * q, ecol=(1., .80, .70)); pon("SAU KWT QAT BHR ARE", 0., ORO, edge=.45 * q, ecol=(.9, .9, .88), w=2.); pill("FARSI", *FA, 64, g.golfo + .7, g.dice + .1, BL, dy=-1.0); pill("IRÁN", 53.2, 29.6, 74, g.golfo + .9, g.dice + .1, BL); pill("ARABIA SAUDITA", 49.55, 25.2, 58, g.golfo + 1.0, g.dice - .1, BL)
    # ---------- 5 · Fordo, provincias y muertos ----------
    if g.dice + .2 < t < g.media + 1.:
        z = 1 - L(g.media - .1, g.media + .5, t); mira_(FOR, g.fordo - .2, g.media + .2, 240); pill("FORDO", *FOR, 92, g.fordo, g.media + .1, BL, dy=1.9)
        for n, (x, y, d_) in enumerate([(.0045, .0035, 0), (-.006, .001, .3), (.001, -.004, .62)]): estallido((FOR[0] + x, FOR[1] + y), g.golp + .55 + d_, 300 - 40 * n, z, False, 5 + n)
    if g.media < t < g.blanco + .6:
        z = 1 - L(g.mash + .2, g.mash + 1., t); k = L(g.media + .5, g.prov, t) * z; du = L(g.muertos, g.muertos + .8, t) * (1 - L(g.mash, g.mash + .9, t)); pon("IRN", .58 * k, ROJ, ecol=(1., .80, .70))
        for n, Q in enumerate(Z["_prov"]): raya(f"pr{n}", Q, .62 * k * L(g.media + .7 + .012 * n, g.media + 1.1 + .012 * n, t), 0, 1, 2.0, (1., .86, .78), halo=False)
        duo([("27", OR), (" DE 31 PROVINCIAS", BL)], 502, 408, 80, vis(t, g.prov - .1, g.mash + .3, .4), geo_=False); f.dim = li(f.dim, .62, du); f.desat = li(f.desat, .5, du)
    # ---------- 6 · Mashhad, Teherán y las probabilidades ----------
    if g.mash < t < g.calc + .9:
        mira_(MAS, g.punta, g.padre + .5, 270); pill("MASHHAD", *MAS, 80, g.punta + .2, g.padre + .2, BL, dy=-2.3); mira_(TEH, g.mataron - .1, g.calc + .5, 210, (.85, .88, .92)); pill("TEHERÁN", *TEH, 76, g.mataron + .4, g.calc + .2, BL, dy=-2.05); pill("28 FEB 2026", *TEH, 66, g.mataron + .4, g.calc + .2, OR, dy=2.3)
    if g.calc + .2 < t < g.porq + 1.:
        a = v_(t, g.calc + 1.0, g.porq + .5, .5, .5); p = 50 * L(g.calc + 1.2, g.p50 - .1, t) + 20 * L(g.p70 - .25, g.p70 + .5, t); du = L(g.noac - .1, g.noac + .6, t); f.dim = li(f.dim, .66, a); f.desat = li(f.desat, .36, a); P, D = round(p), round(du * 12) / 12
        if a > .01: f.spr(e.img(("med", P, D), lambda: fx.medidor(P, D)), 0, 0, 560 * (.94 + .06 * out(t, g.calc + 1.0, .5)), a, 2, px=(502, 760)); CAJAS.append(("MEDIDOR", 250, 510, 754, 1010, a))
        duo([("SEGÚN TRUMP", BL)], 502, 1080, 62, a * (1 - du), geo_=False)
    # ---------- 7 · por qué ahora ----------
    if g.porq < t < g.dem + 2.4:
        u_ = L(g.aseg - .2, g.aseg + .5, t) * (1 - L(g.niega - .3, g.niega + .5, t)); i_ = L(g.niega - .4, g.niega + .4, t) * (1 - L(g.dem + .6, g.dem + 1.4, t)); pon("USA", .34 * u_, AZUL, edge=.9 * u_, ecol=CEL, w=2.6); pon("IRN", .50 * i_, ROJ, edge=.9 * i_, ecol=(1., .80, .70))
        pill("TRUMP ACUSA", -97.5, 39.5, 92, g.aseg + .3, g.niega - .5, BL); pill("IRÁN NIEGA", 53.9, 32.6, 92, g.niega + .4, g.dem + .5, BL)
    if g.dem < t < g.resp + .6:
        alto_("CONGRESISTA JIM HIMES", g.dem + 1.5, g.resp - .1, BL, 424, 56); a = v_(t, g.inf + .5, g.resp + .1, .45, .45); u = round(rec(g.inf + .8, g.nada + 1.4, t) * 44) / 44
        if a > .01: f.dim = li(f.dim, .72, a); f.spr(e.img(("hoja", u), lambda: fx.hoja(u)), 0, 0, 700 * (.95 + .05 * out(t, g.inf + .5, .5)), a, 2, px=(502, 800), rot=-.035); CAJAS.append(("HOJA", 215, 470, 790, 1130, a))
    # ---------- 8 · la respuesta ----------
    if g.resp - .1 < t < g.que + 1.4:
        z = 1 - L(g.que + .1, g.que + .9, t); k = L(g.resp + .4, g.resp + 1.1, t) * z; pon("IRN", .50 * k, ROJ, edge=.85 * k, ecol=(1., .80, .70)); b = L(g.cis - .3, g.cis + .2, t) * z; pon("ISR", .9 * b, (.36, .66, 1.), ecol=(.85, .94, 1.)); c = L(g.cgo - .2, g.cgo + .4, t) * z; pon("SAU KWT", .40 * c, ORO, edge=.8 * c, ecol=OR, w=2.6); pon("ARE", .25 * c, ORO, edge=.6 * c, ecol=OR, w=2.4)
        arcos(RES1, g.resp + 1.0, 1.7, .13, (1., .52, .30), k, .93); pill("ISRAEL", 34.9, 30.9, 66, g.cis - .2, g.cgo + .5, BL, dy=1.2); arcos(RESK, g.cgo - .2, 1.3, .10, (1., .52, .30), k, .90); pill("KUWAIT", 47.6, 29.4, 54, g.cgo + .2, g.cinco + .6, BL, dx=-.68); arcos(RES2, g.ara - .1, 1.45, .15, (1., .52, .30), k, .86); pill("ARABIA SAUDITA", 47.0, 23.5, 66, g.ara, g.que + .2, BL, dy=.4)
    # ---------- 9 · qué viene ----------
    if g.que < t < g.pick + .9:
        z = 1 - L(g.pick - .5, g.pick + .2, t); k = L(g.que + .5, g.eeuu, t) * z; pon("IRN", .50 * k, ROJ, ecol=(1., .80, .70)); [chispa(q, g.eeuu + .35 + .27 * n, 74, z) for n, q in enumerate(AMP)]
    if g.pick - .6 < t < g.orm + .4:
        mira_(PIC, g.pick + .2, g.pero + .5, 230); pill("MONTAÑA PICKAXE", *PIC, 72, g.pick + .3, g.pero + .3, BL, dy=2.3); k = v_(t, g.sosp, g.pero + .4); punto_(NAT, k, CEL, 20); pill("NATANZ", *NAT, 52, g.sosp + .4, g.pero + .3, CEL, dy=-1.0)
    # ---------- 10 · Ormuz ----------
    if g.pero + .3 < t < g.q1 + .6:
        z = v_(t, g.pero + .6, g.ult + .5, .7, .7); al = L(g.ysi - .1, g.ysi + .7, t); zr = z * (1 - .7 * v_(t, g.barril - .1, g.ult + .2, .4, .5)); raya("os", ORM_S, .55 * zr, 0, 1, 3.4, mez(CEL, SAL, al), dash=.02, halo=False); raya("oe", ORM_E, .40 * zr, 0, 1, 3.0, mez(CEL, SAL, al), dash=.02, halo=False)
        for Q, N, s_ in ((ORM_S, 9, 0), (ORM_E, 8, 1)):
            for n in range(N): u = (n / N + .011 * (t - g.pero) * (1 - .0 * al) + .04 * s_) % 1; q = _n(Q, u); nave_("tanque", float(q[0]), float(q[1]), 112 * min(1.25, 2.9 / wd) * L(9, 4, wd), z * (1 - .72 * v_(t, g.barril - .1, g.ult + .2, .4, .5)) * v_(u, 0, 1, .06, .06), rumbo(Q, u))
        pill("ESTRECHO DE ORMUZ", 56.35, 26.0, 70, g.orm, g.barril - .1, BL, dy=-4.9); pill("IRÁN", 56.6, 27.75, 62, g.orm + .9, g.barril - .1, BL); pill("OMÁN", 56.28, 25.75, 54, g.orm + .6, g.barril - .1, BL, dy=.9)
        a = v_(t, g.barril - .1, g.ult + .2, .4, .5); k = round(L(g.barril + .1, g.nov + .2, t) * 30) / 30; u = round(L(g.ysi + .6, g.cien + .1, t) * 40) / 40; f.dim = li(f.dim, .40, a); f.desat = li(f.desat, .4, a)
        if a > .01: f.spr(e.img(("precio", k, u), lambda: fx.precio(k, u)), 0, 0, 560, a, 2, px=(502, 690)); CAJAS.append(("PRECIO", 115, 420, 890, 970, a)); duo([("BARRIL DE BRENT", BL)], 502, 1010, 56, a, geo_=False)
    # ---------- 11 · tres preguntas ----------
    if t > g.ult:
        z = 1 - L(g.q3 - .1, g.q3 + .8, t); k = L(g.ult + .5, g.q1, t); pon("IRN", .50 * k, ROJ, ecol=(1., .80, .70)); O = (56.45, 26.45)
        for Q, a0, st, dy in ((MAS, g.q1 - .1, "1", 0), (O, g.q2 - .1, "2", 0)): mira_(Q, a0, g.q3 + .7, 230); duo([(st, BL)], *Q, 120, vis(t, a0 + .1, g.q3 + .5, .4), dy=-1.55)
        b = L(g.q3 + .1, g.q3 + .9, t); pon("ISR", b, (.36, .66, 1.), ecol=(.85, .94, 1.), w=2.4); f.dim = li(f.dim, .62, b)
        for n, c in enumerate(("USA", "ISR", "IRN")):
            a0 = g.q3 + .35 + .28 * n; a = vis(t, a0, DUR + 1, .35); k = 1 + .07 * math.sin(max(0, t - a0 - .5) * 5 - n * 2.1) * L(a0 + .5, a0 + 1, t)
            if a > .01: f.spr(e.img(("ins", c), lambda c=c: fx.insignia(c)), 0, 0, 262 * k * (.7 + .3 * out(t, a0, .4)), a, 2, px=(502 + 262 * (n - 1), 800)); CAJAS.append((c, 502 + 262 * (n - 1) - 120, 680, 502 + 262 * (n - 1) + 120, 920, a))
    f.groups = _agrupa(G)
