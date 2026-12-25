"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav). Un color por actor: Irán y hutíes rojo, EE. UU. azul, China ámbar, Indonesia verde, Rusia violeta, Arabia Saudita turquesa."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo, capas, rutas
from rutas import R as RU, ORMUZ, BAB, MALACA, SONDA, LOMBOK
from engine import *
from engine import _agrupa
DUR = 178.8
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
ROJ, AZU, CHI, VER, RUSO, TUR, ORO, CREMA, IND_ = (.95, .16, .10), (.08, .36, 1.05), (1., .60, .08), (.12, .62, .24), (.46, .26, .92), (.06, .66, .60), (1., .80, .30), (.96, .90, .76), (.90, .32, .52)
PRO, PAZ, PCH, PVE, PRU, PTU, NEG, PIN = (.80, .13, .10), (.10, .36, .92), (.90, .50, .04), (.12, .54, .22), (.42, .26, .82), (.05, .52, .50), (.07, .12, .19), (.76, .24, .44)
CAM = Cam([
 (-.6, 56.5, 26.52, 4.4, 14, 0), (1.9, 56.5, 26.52, 4.0, 16, 0, "l"), (4.4, 121.9, 12.8, 31, 0, 0), (6.1, 121.9, 12.6, 28, 4, 0, "l"), (7.9, 77, 14, 100, 0, 0), (8.7, 78, 14, 98, 0, 0, "l"), (10.0, 97, 17, 86, 0, 0), (11.6, 98, 17, 82, 0, 0, "l"),
 (13.6, 52.7, 27.2, 15.5, 6, 0), (16.5, 52.9, 27.1, 14, 12, 0, "l"), (18.2, 56.45, 26.62, 2.9, 10, 0), (20.4, 56.45, 26.62, 2.7, 14, 0, "l"), (22.0, 54.8, 26.2, 13.5, 14, 0), (24.4, 55.1, 26.1, 12.5, 18, 0, "l"),
 (26.2, 93, 20, 90, 0, 0), (27.8, 94, 20, 88, 0, 0, "l"), (29.4, 51.5, 30, 33, 0, 0), (31.7, 51.5, 29.8, 31, 4, 0, "l"), (33.3, 56.45, 26.6, 4.6, 14, 0), (35.0, 56.45, 26.55, 4.2, 18, 0, "l"),
 (37.1, 83, 24, 84, 0, 0), (40.0, 84, 24, 82, 0, 0, "l"), (41.5, 56.4, 26.7, 6.6, 16, 0), (42.5, 56.5, 26.6, 6.3, 18, 0, "l"), (44.0, 57.6, 25.7, 13.5, 8, 0), (46.2, 57.8, 25.5, 12.8, 12, 0, "l"), (47.6, 56.35, 26.52, 3.7, 14, 0), (52.8, 56.4, 26.48, 3.4, 20, 0, "l"),
 (55.2, 121.9, 12.8, 31, 0, 0), (59.2, 121.9, 12.6, 28.5, 4, 0, "l"), (60.5, 137.5, 36.8, 34, 0, 0), (61.5, 137.5, 36.7, 33, 0, 0, "l"), (63.3, 92, 45, 136, 0, 0), (65.2, 92, 45, 132, 0, 0, "l"),
 (66.8, 44.6, 24.2, 22, 6, 0), (70.1, 44.2, 24.1, 20.5, 14, 0, "l"), (72.4, 41.4, 18.4, 20, 10, 0), (73.3, 41.8, 17.6, 19, 10, 0, "l"), (75.0, 44.2, 13.8, 12.5, 10, 0), (77.2, 44.1, 13.7, 11.6, 16, 0, "l"),
 (78.8, 43.36, 12.60, 1.70, 12, 0), (82.4, 43.36, 12.59, 1.52, 20, 0, "l"), (84.3, 48, 26, 122, 0, 0), (85.1, 48, 26, 120, 0, 0, "l"), (86.5, 42.8, 14.5, 13, 14, 0), (87.7, 42.8, 14.4, 12.5, 18, 0, "l"), (89.4, 36, 12, 144, 0, 0), (90.7, 36, 12, 141, 0, 0, "l"),
 (92.3, 43.1, 13.1, 7.4, 12, 0), (94.7, 43.1, 13.0, 6.8, 18, 0, "l"), (96.2, 42.8, 11.9, 4.6, 6, 0), (97.9, 42.8, 11.85, 4.3, 8, 0, "l"), (99.2, 43.10, 11.568, .36, 8, 0), (104.7, 43.10, 11.568, .33, 14, 0, "l"),
 (106.8, 103.1, 1.9, 7, 6, 0), (107.95, 103.722, 1.150, .125, 6, 0), (109.5, 103.722, 1.150, .115, 10, 0, "l"), (110.4, 102.1, 2.4, 8.4, 10, 0), (111.4, 102.0, 2.4, 8, 12, 0, "l"),
 (113.1, 104, 19, 68, 0, 0), (115.4, 104, 18.5, 65, 0, 0, "l"), (117.1, 101.6, 3.4, 15, 8, 0), (118.7, 101.6, 3.3, 14, 12, 0, "l"), (120.3, 105, 14, 62, 0, 0), (121.6, 105, 14, 60, 0, 0, "l"), (123.4, 109, 36, 80, 0, 0), (125.4, 109, 36, 78, 0, 0, "l"), (127.1, 91.5, 11.5, 34, 0, 0), (130.3, 92, 10, 27, 6, 0, "l"),
 (131.9, 106, -1.5, 33, 0, 0), (133.0, 106, -1.6, 32, 0, 0, "l"), (134.2, 105.75, -5.95, 5.6, 8, 0), (136.0, 105.75, -5.95, 5.2, 12, 0, "l"), (137.5, 115.8, -8.6, 7, 8, 0), (139.3, 115.8, -8.6, 6.5, 12, 0, "l"), (140.9, 117, -2.4, 52, 0, 0), (142.5, 117, -2.4, 51, 0, 0, "l"),
 (144.6, 103.4, 1.8, 20, 4, 0), (151.2, 103.4, 1.8, 18, 8, 0, "l"), (153.2, 81, 13, 110, 0, 0), (155.9, 81, 13, 107, 0, 0, "l"), (157.6, 38, 12, 146, 0, 0), (158.2, 40, 12, 145, 0, 0, "l"), (160.2, 117, 13, 84, 0, 0), (161.7, 117, 12, 82, 0, 0, "l"),
 (163.9, 81.5, 15, 112, 0, 0), (167.9, 81.5, 15, 109, 0, 0, "l"), (170.0, 86, 24, 124, 0, 0), (170.7, 86, 24, 123, 0, 0, "l"), (172.8, 81, 13, 113, 0, 0), (179.4, 81, 13, 107, 0, 0, "l")])
COSTA = capas.costa_golfo()
def _u(n, P): D = np.hypot(*(RU[n] - P).T); m = np.c_[geo.mx(RU[n][:, 0]), geo.my(RU[n][:, 1])]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(m, axis=0).T))]; return float(d[D.argmin()] / d[-1])
UBAB = _u("rojo", BAB)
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
FD = HERE + "/../public/fonts/montserrat-%d.ttf"
def _pill(st, col, tinta=(255, 255, 255)):
    def mk():
        f = ImageFont.truetype(FD % 800, 96); w = f.getlength(st) + 2 * 58; h = 164; m = 26; im = Image.new("RGBA", (int(w) + 2 * m, h + 2 * m), (0, 0, 0, 0)); s = Image.new("L", im.size, 0); ImageDraw.Draw(s).rounded_rectangle([m, m + 8, m + w, m + h + 8], h / 2, fill=170); s = s.filter(ImageFilter.GaussianBlur(9)); im.putalpha(s); c = tuple(int(255 * min(1, q)) for q in col)
        p = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle([m, m, m + w, m + h], h / 2, fill=(*c, 255), outline=(255, 255, 255, 235), width=6); d.text((m + w / 2, m + h / 2 - 1), st, tinta, f, anchor="mm"); return Image.alpha_composite(im, p)
    return mk
def barril():
    im = Image.new("L", (280, 380), 0); d = ImageDraw.Draw(im); d.rounded_rectangle([30, 24, 250, 356], 26, fill=255)
    for y in (24, 124, 228, 332): d.rounded_rectangle([18, y - 4, 262, y + 24], 14, fill=255)
    for y in (152, 256): d.rectangle([30, y, 250, y + 7], fill=110)
    a = np.asarray(im, np.float32) / 255; b = np.clip(cv2.GaussianBlur((a > .1).astype(np.float32), (0, 0), 9) * 1.3, 0, 1) * .7; al = np.maximum((a > .1) * 1., b); return Image.fromarray((np.dstack([np.repeat(a[..., None], 3, 2), al]) * 255).astype(np.uint8), "RGBA")
def _luz(): X, Y = np.meshgrid(np.linspace(-1, 1, 128), np.linspace(-1, 1, 128)); r = np.hypot(X, Y); q = np.exp(-(r / .10) ** 2) + .50 * np.exp(-(r / .34) ** 2) * np.clip(1.6 - 1.6 * r, 0, 1); c = np.exp(-(r / .13) ** 2)[..., None]; return Image.fromarray((np.dstack([.72 + .28 * np.repeat(c, 3, 2), np.clip(q, 0, 1)]) * 255).astype(np.uint8), "RGBA")
def _aro(): X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256)); r = np.hypot(X, Y); q = np.exp(-((r - .86) / .035) ** 2) + .25 * np.exp(-((r - .80) / .10) ** 2); return Image.fromarray((np.dstack([np.ones((256, 256, 3)), np.clip(q, 0, 1) * (r < .99)]) * 255).astype(np.uint8), "RGBA")
CAJAS = []      # rectángulos de los rótulos del último fotograma, para tools/revisa.py
SEG = (92, 912, 352, 1150)      # zona segura menos la franja de los subtítulos

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .84, .12; f.fade = L(-.2, .25, t) * (1 - L(178.0, 178.7, t)); G = {}; CAJAS.clear(); v = f.v
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2):
        for c in who.split():
            if k > .004: G[c] = dict(k=k, lift=lift, col=col, ecol=ecol or tuple(li(q, 1., .45) for q in col), edge=k if edge is None else edge, wpx=w, on=min(1., k))
    def xy(lo, la, lift=0.): P = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); return (P[0] / P[3] * .5 + .5) * W, (.5 - P[1] / P[3] * .5) * H
    def rot(st, x, y, tam, k, col, esc=1.):
        im = e.img(("pill", st, col), _pill(st, col)); h = tam * 1.31; w = h * im[1][0] / im[1][1]; q = min(1., (SEG[1] - SEG[0]) / w); h, w = h * q, w * q; x = clamp(x, SEG[0] + w / 2, SEG[1] - w / 2); y = clamp(y, SEG[2] + h / 2, SEG[3] - h / 2)
        CAJAS.append((st, x - w * .46, y - h * .38, x + w * .46, y + h * .38, k)); f.spr(im, 0, 0, h * esc, k, 2, px=(x, y))
    def pill(st, lo, la, tam, a, b, col=NEG, dx=0, dy=0., lift=0., d=.4):
        """rótulo junto a un punto del mapa (dx, dy en alturas de rótulo), siempre dentro de la zona segura"""
        k = vis(t, a, b, d)
        if k < .01: return
        x, y = xy(lo, la, lift); k *= 1 - L(120, 420, max(SEG[0] - x, x - SEG[1], SEG[2] - y, y - SEG[3])); k > .01 and rot(st, x + dx * tam, y + dy * tam, tam, k, col, li(.75, 1, min(1.1, pop(t, a, d))))
    def alto_(st, a, b, col=BLANCO, y=396, px=70):
        k = vis(t, a, b, .45)
        if k < .01: return
        im = e.text(st, "montserrat-800", px=150, shadow=.8); w = ImageFont.truetype(FD % 800, 150).getlength(st) / ImageFont.truetype(FD % 800, 150).getmetrics()[0] / 1.262; q = min(px, 790 / w); wd = w * q; CAJAS.append((st, 502 - wd / 2, y - q / 2, 502 + wd / 2, y + q / 2, k)); f.spr(im, 0, 0, q, k, 2, col, px=(502, y + 14 * (1 - out(t, a, .45))))
    def nom(st, lo, la, px, a, b, lift=0.): f.spr(e.text(st, "montserrat-700", px=110, shadow=.9), lo, la, px, vis(t, a, b, .4), 1, lift=lift)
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
    def muro(key, P, a, fin=1., col=ROJ, w=11.): raya(key, P, a, 0, fin, w, col, None)
    def barriles(n, lleno, a, b, y=505, h=104, col=ORO, t1=None):
        t1 = a + .3 if t1 is None else t1; s = min(h * .80, 780 / n)
        for i in range(n):
            k = vis(t, a + .05 * i, b, .35); u = clamp(lleno - i) * L(t1 + .05 * i, t1 + .3 + .05 * i, t)
            if k > .01: f.spr(e.img("barril", barril), 0, 0, h * li(.7, 1, min(1.08, pop(t, a + .05 * i, .4))), k, 2, tuple(li(p, q, u) for p, q in zip((.30, .34, .40), col)), px=(502 + (i - (n - 1) / 2) * s, y))
        if vis(t, a, b, .35) > .05: CAJAS.append(("barriles", 502 - n * s / 2, y - h / 2, 502 + n * s / 2, y + h / 2, 1))
    CIERRE, BABM = [(56.37, 26.98), (56.49, 26.36)], [(43.49, 12.72), (43.31, 12.44)]

    # ---------- 1 · gancho ----------
    if t < 4.2:
        f.dim = .74; a = 1 - L(.55, 1.15, t); z = 1 - L(2.4, 3.4, t); [ruta(n, .75 * (a * .8 + .2) * z, col=(.70, .88, 1.)) for n in ("norte", "sur")]; barcos("norte", 5, .05, .072, z * (a * .75 + .25)); barcos("sur", 5, .05, .072, z * (a * .75 + .25), tipo=2, fase=.1)
        muro("cierre", CIERRE, z, L(.45, .85, t)); aro(*CIERRE[1], .85, 420, (1., .5, .4)); aro(*CIERRE[0], .85, 420, (1., .5, .4))
    if 2.2 < t < 6.9:
        ARC = [(56.5, 26.5), (68, 29), (82, 29.6), (97, 27.2), (110, 21.5), (120.98, 14.6)]; raya("arco", rutas.curva(ARC), v_(t, 2.5, 5.0, .3, .5), 0, L(2.6, 4.1, t), 7, CREMA, .022); alto_("A 6.800 km", 2.9, 4.9)
        k = v_(t, 3.7, 7.0, .8, .7); q = .5 + .5 * math.sin((t - 4.9) * 6.3) if t > 4.9 else 0; pon("PHL", k * li(.55, 1., L(4.9, 5.4, t)) * (1 - .18 * q), .012 * pop(t, 4.0, .8) * (1 - L(6.1, 6.9, t)), ROJ, w=4); alto_("PAÍS EN EMERGENCIA", 5.1, 6.6, (1., .52, .44))
    if 6.2 < t < 12.6:
        f.dim = .66; z = 1 - L(11.5, 12.4, t); k = v_(t, 9.3, 12.2, .8, .7); pon("CHN", .85 * k, .010 * pop(t, 9.6, .8) * (1 - L(11.4, 12.1, t)), CHI)
        o = 1 - .55 * L(9.2, 10, t); faro(ORMUZ, L(6.4, 6.9, t) * z * o, (1., .30, .22), 120); faro(BAB, L(6.95, 7.4, t) * z * o, (1., .85, .55), 130); faro(MALACA, L(7.4, 7.9, t) * z, (1., .78, .30), li(130, 200, L(9.8, 10.6, t)), L(9.8, 10.6, t)); aro(*BAB, 7.0, 240); aro(*MALACA, 7.45, 240); aro(*MALACA, 10.55, 360, (1., .8, .4)); aro(*MALACA, 11.1, 360, (1., .8, .4))
        pill("CHINA", 104, 34.5, 66, 9.8, 11.6, PCH)

    # ---------- 2 · Ormuz ----------
    if 11.8 < t < 25.6:
        f.dim = max(.66, .84 * L(12, 13.4, t)); z = 1 - L(16.8, 17.6, t); pon("GOLFO", 1.9 * v_(t, 13.4, 17.6, .8, .7), 0, (.10, .55, .85), edge=0); [raya(f"cg{i}", q, v_(t, 13.4, 17.6, .8, .7), 0, 1, 4.5, (.62, .92, 1.)) for i, q in enumerate(COSTA)]
        pill("ORMUZ", *ORMUZ, 74, 12.7, 14.6, PRO, dy=-1.3); aro(*ORMUZ, 12.8, 320, (1., .6, .5)); pill("GOLFO PÉRSICO", 51.2, 27.1, 62, 14.2, 16.9, NEG); pill("ÚNICA SALIDA", *ORMUZ, 62, 15.8, 17.2, PRO, dy=1.5, dx=-1); faro(ORMUZ, v_(t, 13.0, 17.6, .5, .5), (1., .4, .3), 130, 1)
        P = [(56.36, 26.83), (56.51, 26.505)]; a = vis(t, 17.6, 20.8, .4); f.linea("39", P, BLANCO, a, w=9, dash=None, fin=max(.01, L(17.7, 18.4, t))); [f.spr(e.img("punto", punto), *P[i], 34, a * (1 if i == 0 else L(18.2, 18.5, t)), 1) for i in (0, 1)]; pill("MENOS DE 40 km", 56.46, 26.62, 64, 17.95, 20.7, NEG, dy=1.7, dx=2.4)
        k = v_(t, 18.8, 21.4, .6, .7); pon("IRN", .75 * k, .010 * k, ROJ); pill("IRÁN", 56.55, 27.16, 74, 19.1, 20.9, PRO, lift=.01, dy=-.6)
        a = v_(t, 20.8, 25.4, .7, .8); ruta("golfo", a, col=(.70, .88, 1.)); barcos("golfo", 7, .035, .058, a); alto_("1 DE CADA 5 BARRILES", 21.3, 24.5); barriles(5, 1, 21.4, 24.5, h=128, y=515, t1=21.9)
    if 24.4 < t < 28.9:
        f.dim = .74; k = v_(t, 25.9, 28.8, .7, .8); z = v_(t, 25.0, 28.6, .5, .7); g = L(25.1, 27.2, t); [ruta(n, z, 0, g, ORO, 4.6, None) for n in ("china", "japon", "india")]; ruta("corea", z * L(26.6, 27, t), 0, L(26.7, 27.3, t), ORO, 4.6, None); puntos("china", 9, .10, z * g, 60, .0, 1.); puntos("india", 3, .2, z * g, 60)
        pon("CHN IND JPN KOR", .8 * k, .010 * pop(t, 26.2, .8) * (1 - L(27.9, 28.6, t)), CHI); alto_("MÁS DE 8 DE CADA 10, A ASIA", 24.9, 27.9); barriles(10, 8.4, 24.9, 27.9, h=92, y=500, t1=25.2)
    if 27.9 < t < 34.2:
        f.dim = max(f.dim, .80); k = v_(t, 28.6, 34.0, .7, 1.2); pon("IRN", .72 * k, .010 * pop(t, 28.8, .8) * (1 - L(32.2, 33, t)), ROJ); pill("IRÁN", 53.8, 34.3, 74, 28.9, 32.2, PRO, lift=.01); alto_("FEBRERO DE 2026", 28.1, 31.4)
        for i, (P, a0, st, dy) in enumerate((([(61.8, 21.8), (59.4, 26.2), (56.0, 30.4)], 30.0, "EE. UU.", 1.0), ([(35.0, 31.6), (42.5, 34.2), (50.6, 32.6)], 30.35, "ISRAEL", 1.0))):
            C = rutas.curva(P); raya(f"at{i}", C, v_(t, a0, 32.4, .3, .5), 0, L(a0 + .5, a0 + 1.4, t), 6, AZU, .016); pill(st, *P[0], 60, a0, 32.0, PAZ, dy=dy); aro(*P[2], a0 + 1.3, 330, (.6, .8, 1.)); aro(*P[2], a0 + 1.65, 330, (.6, .8, 1.))
    if 32.0 < t < 36.6:
        z = v_(t, 32.4, 36.4, .7, .8); a = 1 - .75 * L(33.9, 34.6, t); [ruta(n, z * a, col=(.70, .88, 1.)) for n in ("norte", "sur")]; [barcos(n, 5, .05, .060, z * a, tipo=2 * i, fase=.1 * i) for i, n in enumerate(("norte", "sur"))]; muro("cierre", CIERRE, z, L(33.75, 34.25, t)); [aro(*p, 34.25, 420, (1., .5, .4)) for p in CIERRE]; alto_("PASO CERRADO", 34.2, 35.9, (1., .52, .44))

    # ---------- 3 · no se cerró para todos ----------
    if 35.6 < t < 41.6:
        f.dim = max(.74, 1 - L(35, 36.4, t)); z = v_(t, 36.2, 41.2, .7, .8); luz(*ORMUZ, z, 240, (1., .30, .22)); f.spr(e.img("punto", punto), *ORMUZ, 30, z, 1, (1., .6, .55))
        for c, n, a0, x, y, st, col, pc, dy in (("CHN", "china", 37.4, 104, 35, "CHINA", CHI, PCH, 0), ("IND", "india", 37.95, 78.5, 22.5, "INDIA", IND_, PIN, 0), ("PAK", "pakistan", 38.45, 69.5, 30.6, "PAKISTÁN", TUR, PTU, -.7)):
            k = v_(t, a0, 41.1, .6, .8); pon(c, .85 * k, .010 * pop(t, a0, .7) * (1 - L(40.3, 41, t)), col); ruta(n, z * L(a0 - .3, a0, t), 0, L(a0 - .3, a0 + (1.2 if n == "china" else .7), t), col, 5.5, None); puntos(n, 5 if n == "china" else 2, .12, k * L(a0 + .9, a0 + 1.4, t), 60); pill(st, x, y, 60, a0 + .1, 40.7, pc, dy=dy, lift=.01)
    if 40.2 < t < 43.8:
        z = v_(t, 40.6, 43.7, .6, .8); pon("IRN", .7 * z, .010 * z, ROJ); q = .55 + .45 * math.cos((t - 41.3) * 4.2); muro("cierre", CIERRE, z * max(.18, q)); [ruta(n, .7 * z, col=(.70, .88, 1.)) for n in ("norte", "sur")]; [barcos(n, 5, .05, .046, z, tipo=2 * i, fase=.1 * i) for i, n in enumerate(("norte", "sur"))]; alto_("¿QUIÉN PASA?", 41.1, 43.0); pill("IRÁN", 56.6, 27.75, 70, 41.0, 43.0, PRO, lift=.01)
    if 42.6 < t < 47.3:
        z = v_(t, 43.0, 47.1, .6, .8); pon("IRN", .45 * z, 0, ROJ); BL = rutas.curva([(61.75, 25.0), (61.2, 23.9), (60.4, 23.0), (59.75, 22.5)]); raya("bloqueo", BL, z, 0, L(44.0, 45.0, t), 11, AZU); pill("BLOQUEO DE EE. UU.", 60.9, 23.5, 56, 44.3, 46.7, PAZ, dy=1.9)
        for i, P in enumerate(((56.27, 27.18), (50.84, 28.97), (60.62, 25.35), (57.77, 25.64))): faro(P, z * L(44.4 + .1 * i, 44.8 + .1 * i, t), (1., .35, .25), 90)
        pill("PUERTOS IRANÍES", 55.6, 28.2, 54, 44.6, 46.7, PRO); a = z * L(45.3, 45.9, t); ruta("golfo", a, .2, 1, (.70, .88, 1.)); barcos("golfo", 6, .035, .052, a, .2, .95); barcos("golfo", 6, .035, .034, a, .2, .95, 0, (*AZU, .9), .07)
    if 46.4 < t < 54.2:
        z = v_(t, 47.0, 54.0, .6, .9); ruta("norte", z, col=(1., .42, .34), w=5.5); ruta("sur", z, col=(.42, .68, 1.), w=5.5); m = 1 - L(49.2, 50, t); barcos("norte", 6, .045, .062, z); barcos("sur", 6, .045, .062, z, tipo=2, fase=.08); pon("IRN", .40 * z, 0, ROJ); pon("OMN", .40 * z, 0, AZU)
        pill("RUTA DE IRÁN", 56.4, 26.98, 58, 47.2, 49.3, PRO); pill("RUTA DE OMÁN Y EE. UU.", 56.4, 26.18, 54, 47.6, 49.3, PAZ); alto_("−40 % DE PETRÓLEO", 50.5, 53.2, (1., .80, .42)); barriles(10, 6, 49.3, 53.2, h=92, y=500, t1=49.4); 
        pill("NOVIEMBRE DE 2026", 56.4, 26.1, 50, 49.4, 53.0, NEG)
    if 53.0 < t < 60.4:
        f.dim = max(.74, f.dim * .9); k = v_(t, 53.7, 60.2, .7, .8); q = .5 + .5 * math.cos((t - 55.6) * 5.5) if 55.4 < t < 57 else 1; pon("PHL", .9 * k * li(.75, 1, q), .012 * pop(t, 54.1, .8) * (1 - L(59.3, 60, t)), ROJ, w=4); pill("FILIPINAS", 122.4, 12.2, 66, 54.2, 57.0, PRO, lift=.012, dy=-1.6); alto_("98 % DE SU CRUDO", 57.0, 59.3); alto_("VENÍA DE MEDIO ORIENTE", 57.3, 59.3, (1., .80, .42), y=470, px=50)
    if 58.9 < t < 62.9: k = v_(t, 59.4, 62.7, .7, .8); f.dim = .76; pon("JPN", .9 * k, .012 * pop(t, 59.7, .8) * (1 - L(61.7, 62.4, t)), CREMA); pill("JAPÓN", 138, 36.4, 68, 59.9, 61.9, NEG, lift=.012, dy=2.4); alto_("94 % DE SU CRUDO", 60.0, 62.0); alto_("VENÍA DE MEDIO ORIENTE EN 2025", 60.15, 62.0, (1., .80, .42), y=470, px=48)
    if 61.3 < t < 66.6:
        f.dim = .74; z = 1 - L(65.2, 66.2, t); pon("RUS", .9 * L(62.0, 62.8, t) * z, .011 * pop(t, 62.4, .8) * z, RUSO); pon("CHN", .8 * L(63.9, 64.5, t) * z, 0, CHI); pon("IND", .8 * L(64.5, 65.1, t) * z, 0, IND_); pill("RUSIA", 97, 61, 72, 62.5, 65.4, PRU, lift=.011); pill("CHINA", 104, 34, 58, 64.3, 65.5, PCH); pill("INDIA", 78.5, 21, 58, 64.8, 65.6, PIN)
        raya("rc", rutas.curva([(100, 56), (108, 49), (107, 40)]), z * L(63.3, 63.6, t), 0, L(63.4, 64.3, t), 8, (.72, .56, 1.)); raya("ri", rutas.curva([(68, 56), (64, 42), (70, 30), (76, 25)]), z * L(63.6, 63.9, t), 0, L(63.8, 64.9, t), 8, (.72, .56, 1.)); alto_("VENTAS RÉCORD", 63.4, 65.4)

    # ---------- 4 · la trampa saudí ----------
    if 65.0 < t < 78.0:
        f.dim = max(.80, 1 - L(65, 66.2, t)); k = v_(t, 65.6, 75.0, .8, .9) * (1 - .5 * L(70.6, 71.6, t)); pon("SAU", .80 * k, .012 * pop(t, 66.0, .8) * (1 - L(70.4, 71.3, t)), TUR); up = .012 * pop(t, 66.0, .8) * (1 - L(70.4, 71.3, t))
        pill("ARABIA SAUDITA", 45.2, 21.4, 60, 65.9, 69.6, PTU, lift=.012); alto_("PLAN B", 66.7, 70.0, ORO, px=92); raya("tubo", rutas.TUBO, v_(t, 67.3, 74.0, .3, .8), 0, L(67.4, 69.9, t), 10, ORO, None, up * 1.02); t < 70.3 and luz(*[float(np.interp(L(67.4, 69.9, t), np.linspace(0, 1, len(rutas.TUBO)), rutas.TUBO[:, i])) for i in (0, 1)], v_(t, 67.4, 70.3, .2, .3), 170)
        pill("1.200 km", 44.2, 24.5, 66, 67.9, 70.6, NEG, lift=.012, dy=-1.4); pill("YANBU", 38.06, 24.09, 56, 69.9, 72.6, NEG, dy=1.3, dx=.6)
        a = v_(t, 70.6, 78, .6, .8); ruta("rojo", a, 0, L(70.9, 74.6, t), (.70, .90, 1.), 5); barcos("rojo", 26, .012, .046, a * L(71.2, 72.2, t), 0, .60, 0, (*TUR, .55)); nom("MAR ROJO", 38.9, 20.7, 40, 71.0, 73.6)
        faro(BAB, v_(t, 73.4, 77.9, .5, .7), (1., .75, .35), 150, 1); aro(*BAB, 73.7, 340); k = v_(t, 74.9, 78.2, .6, .9); pon("YEM", .85 * k, .012 * pop(t, 75.2, .8) * (1 - L(77, 77.8, t)), ROJ); pill("HUTÍES", 44.6, 15.6, 70, 75.3, 77.5, PRO, lift=.012)

    # ---------- 5 · Bab el-Mandeb ----------
    if 77.4 < t < 84.0:
        z = v_(t, 77.8, 83.6, .7, .9); pon("YEM", .42 * z, 0, ROJ); alto_("BAB EL-MANDEB", 77.9, 80.9, BLANCO, px=76); alto_("LA PUERTA DE LAS LÁGRIMAS", 78.9, 80.9, (1., .80, .42), y=470, px=50); ruta("rojo", z * .85, 0, 1, (.70, .90, 1.)); barcos("rojo", 60, .006, .064, z, .15, .50, 2)
        P = [(43.472, 12.695), (43.325, 12.475)]; a = vis(t, 80.5, 83.0, .4); f.linea("30", P, BLANCO, a, w=9, dash=None, fin=max(.01, L(80.6, 81.3, t))); [f.spr(e.img("punto", punto), *P[i], 34, a * (1 if i == 0 else L(81.2, 81.4, t)), 1) for i in (0, 1)]; pill("UNOS 30 km", 43.4, 12.58, 70, 80.9, 83.0, NEG, dx=2.6, dy=.9); pill("YEMEN", 43.72, 12.98, 58, 81.6, 83.0, PRO); pill("ÁFRICA", 43.0, 12.42, 58, 82.1, 83.0, NEG)
    if 82.8 < t < 92.6:
        f.dim = min(f.dim, .76); z = v_(t, 83.1, 91.6, .6, .8); c = L(88.0, 89.0, t); m = 1 - v_(t, 85.3, 88.4, .8, .8) * .3; ruta("suez", z * (1 - .72 * c), 0, L(83.2, 84.8, t), tuple(li(p, q, c) for p, q in zip((.70, .90, 1.), (.95, .35, .28))), 6, None); puntos("suez", 12, .07, z * L(84.4, 85, t) * (1 - c), 60); pill("ASIA", 100, 22, 64, 83.5, 85.3, PCH); pill("EUROPA", 6, 47, 64, 84.0, 85.4, PAZ)
        k = v_(t, 85.3, 88.8, .7, .9); pon("YEM", .7 * k, 0, ROJ)
        for i, (p, q, a0) in enumerate((((43.4, 15.3), (41.6, 15.6), 86.5), ((43.6, 14.2), (42.5, 13.7), 86.8), ((44.0, 14.6), (43.3, 12.6), 87.15))):
            C = rutas.curva([p, ((p[0] + q[0]) / 2 + .15, (p[1] + q[1]) / 2 + .35), q]); u = L(a0, a0 + .7, t); raya(f"mi{i}", C, v_(t, a0, a0 + 1.6, .1, .6), max(0, u - .5), u, 6, (1., .45, .20)); aro(*q, a0 + .65, 260, (1., .6, .3))
        a = v_(t, 85.6, 88.6, .6, .8); barcos("rojo", 40, .008, .050, a, 0, .55, 2)
        ruta("cabo", v_(t, 88.0, 91.7, .4, .8), 0, L(88.1, 90.1, t), ORO, 7, None); t > 89.6 and puntos("cabo", 10, .07, L(89.7, 90.2, t) * (1 - L(91, 91.6, t)), 60); alto_("RODEAR ÁFRICA", 88.9, 91.0, ORO)
    if 91.0 < t < 95.9:
        z = v_(t, 91.5, 95.7, .7, .8); f.dim = max(f.dim, .80); pon("YEM", .72 * z, .008 * z, ROJ); ruta("rojo", z, 0, 1, (.70, .90, 1.)); muro("babm", BABM, z, L(92.6, 93.2, t)); [aro(*p, 93.2, 380, (1., .5, .4)) for p in BABM]
        for i in range(4): u = min(UBAB - .010 - .013 * i, UBAB - .085 - .013 * i + .03 * (t - 91.6)); lo, la, r = en("rojo", u); f.naves.append((lo, la, r, .070, z, 0, (*TUR, .75)))
        alto_("JULIO DE 2026", 91.3, 94.8); pill("CERRADO A BARCOS SAUDÍES", 43.2, 12.2, 50, 93.4, 95.0, PRO, dy=1.6)
    if 94.8 < t < 107.4:
        f.dim = .92 if t > 98 else .84; k = v_(t, 95.3, 99.4, .7, .9); pon("DJI", .85 * k, .014 * pop(t, 95.7, .8) * (1 - L(98, 98.9, t)), CREMA); pill("YIBUTI", 42.6, 11.75, 74, 96.2, 98.3, NEG, lift=.014)
        US, CN = (43.1486, 11.5436), (43.0602, 11.5915); z = 105.6; alto_("5 BASES EXTRANJERAS", 98.6, 103.4)
        for st, P, a0, col, dx, dy, lz in (("EE. UU.", US, 99.4, PAZ, 1.4, 1.6, (.45, .70, 1.)), ("CHINA", CN, 100.25, PCH, -.4, -1.3, (1., .75, .30)), ("FRANCIA", (43.153, 11.552), 100.7, NEG, 2.2, -2.9, CREMA), ("JAPÓN", (43.143, 11.548), 101.15, NEG, 2.2, -1.45, CREMA), ("ITALIA", (43.139, 11.541), 101.75, NEG, 1.4, 3.1, CREMA)):
            q = 1. if st in ("EE. UU.", "CHINA") else 1 - L(102.3, 102.9, t); faro(P, vis(t, a0, z, .3) * li(.25, 1, q), lz, 110); pill(st, *P, 54, a0, z if q == 1. and st in ("EE. UU.", "CHINA") else 102.9, col, dx=dx, dy=dy)
        a = vis(t, 103.5, z, .4); f.linea("10", [CN, US], BLANCO, a, w=9, dash=None, fin=max(.01, L(103.6, 104.2, t))); pill("UNOS 10 km", 43.104, 11.567, 62, 104.2, 105.25, NEG, dy=1.5, dx=-1.6)

    # ---------- 6 · Malaca ----------
    if 105.4 < t < 112.4:
        f.dim = .84; z = v_(t, 106, 112.2, .8, .9); a = z * (1 - .0 * t); ruta("malaca", a * .9, 0, 1, (.70, .90, 1.)); lejos = L(.5, 1.6, v.w * 360); barcos("malaca", 40, .010, .060, z * lejos, .05, .80, 2); barcos("malaca", 5, .035, .085, z * (1 - lejos), _u("malaca", (103.63, 1.17)), _u("malaca", (103.83, 1.17)), 2); P = rutas.CANAL[2]; [raya(f"can{i}", rutas.CANAL[i], z * (1 - lejos), 0, 1, 5, (1., .62, .30), .030) for i in (0, 1)]
        a = vis(t, 107.5, 109.8, .4); f.linea("27", P, BLANCO, a, w=9, dash=None, fin=max(.01, L(107.6, 108.2, t))); [f.spr(e.img("punto", punto), *P[i], 34, a * (1 if i == 0 else L(108.1, 108.3, t)), 1) for i in (0, 1)]; pill("2,7 km NAVEGABLES", *P[1], 66, 107.9, 109.7, NEG, dy=1.5); pill("MALACA", 101.8, 2.7, 72, 105.9, 107.6, PCH); pill("SINGAPUR", 103.735, 1.1935, 52, 107.7, 109.6, NEG); alto_("100.000 BARCOS AL AÑO", 109.7, 111.7)
    if 111.2 < t < 122.6:
        f.dim = .76; z = v_(t, 111.6, 116.4, .7, .9) + v_(t, 118.9, 122.4, .7, .9); k = min(1, z); pon("CHN", .88 * k, .011 * (pop(t, 112.2, .8) * (1 - L(115.6, 116.4, t)) + pop(t, 119.4, .8) * (1 - L(121.7, 122.4, t))), CHI); a = v_(t, 111.6, 122.6, .6, .8); ruta("china", a, .30, li(.30, 1, L(111.8, 113.4, t)), ORO, 8, None); puntos("china", 14, .06, a * L(113.2, 113.9, t) * (1 - .6 * L(118.0, 118.5, t)), 66, .30); faro(MALACA, k, (1., .78, .30), 150, 1); pill("CHINA", 104, 34.5, 68, 112.4, 115.5, PCH, lift=.011); pill("MALACA", *MALACA, 56, 112.0, 115.4, NEG, dy=1.4, dx=.6)
        a = v_(t, 116.4, 119.4, .5, .8); MU = [(101.62, 3.02), (100.86, 2.36)]; muro("malus", MU, a, L(117.6, 118.1, t), AZU, 12); [aro(*p, 118.1, 420, (.6, .8, 1.)) for p in MU]; barcos("malaca", 34, .010, .046, a, .05, .80, 0); pill("MARINA DE EE. UU.", 101.2, 2.6, 58, 117.1, 119.2, PAZ, dy=-2.0)
        muro("malus", MU, v_(t, 119.4, 122.3, .6, .8), 1, AZU, 9); alto_("EL DILEMA DE MALACA", 120.0, 122.0, ORO)
    if 121.6 < t < 131.6:
        f.dim = .78; z = v_(t, 122.2, 126.6, .7, .9); pon("CHN", .80 * z, 0, CHI); ruta("china", z * .9, .30, 1, ORO, 9, None); raya("my", rutas.MYAN, z, 0, L(123.6, 124.4, t), 5, (1., .95, .80)); raya("es", rutas.ESPO, z, 0, L(124.4, 125.0, t), 5, (1., .95, .80)); pill("MYANMAR", 93.9, 20, 56, 123.8, 126.1, NEG, dy=1.1, dx=-.4); pill("RUSIA", 124.3, 50.5, 56, 124.5, 125.95, PRU, dy=.9, dx=-.6); alto_("POR TUBO: NO ALCANZA", 124.9, 126.3, (1., .80, .42))
        k = v_(t, 126.4, 131.2, .8, .9); pon("IND", .88 * k, .011 * pop(t, 127.3, .8) * (1 - L(130.2, 131, t)), IND_); ruta("china", k, .1, 1, ORO, 6, None); barcos("china", 46, .010, .040, k, .1, .6, 0); faro((93.85, 7.02), vis(t, 128.4, 131.2, .4), (1., .55, .75), 170, 1); aro(93.85, 7.02, 128.6, 380, (1., .7, .85)); pill("INDIA", 79, 18.5, 66, 127.7, 130.6, PIN, lift=.011); pill("PUERTO EN GRAN NICOBAR", 93.85, 7.0, 50, 128.9, 130.7, PIN, dy=1.7)

    # ---------- 7 · la carta de Indonesia ----------
    if 130.2 < t < 143.4:
        f.dim = .80; z = v_(t, 130.8, 143.2, .7, .9); MU = [(101.62, 3.02), (100.86, 2.36)]; muro("mal", MU, z, L(131.2, 131.8, t)); [aro(*p, 131.8, 380, (1., .5, .4)) for p in MU]; ruta("malaca", z * .35, 0, 1, (.70, .90, 1.)); pill("MALACA", 101.2, 2.6, 60, 131.0, 133.2, PRO, dy=-1.5)
        s = v_(t, 132.8, 143.2, .5, .9); ruta("sonda", s * (1 - .55 * L(135, 135.8, t)), 0, L(132.9, 134.2, t), (.70, .90, 1.), 5.5); barcos("sonda", 40, .012, .055, v_(t, 133.4, 137, .5, .8), .2, .75, 1); pill("SONDA", *SONDA, 70, 133.6, 136.4, PVE, dy=-1.8); pill("POCO PROFUNDO", *SONDA, 58, 134.5, 136.2, NEG, dy=2.0)
        lo_ = v_(t, 136.0, 143.2, .5, .9); ruta("lombok", lo_, 0, L(136.1, 138, t), ORO, 7, None); barcos("lombok", 40, .010, .055, v_(t, 136.4, 141, .5, .9), .1, .75, 0); pill("LOMBOK", *LOMBOK, 70, 136.7, 139.7, PVE, dy=-2.0); pill("BALI", 115.1, -8.35, 46, 137.0, 139.4, NEG, dy=-.3, dx=-1.4); pill("+3 A 5 DÍAS", *LOMBOK, 62, 137.8, 139.6, NEG, dy=2.0)
        k = v_(t, 139.6, 143.4, .7, .9); pon("IDN", .92 * k, .012 * pop(t, 140.3, .8) * (1 - L(142.4, 143.2, t)), VER); pill("INDONESIA", 118, -1.5, 72, 141.2, 142.9, PVE, lift=.012, dy=-3.0); faro(SONDA, k, (.8, 1., .8), 120, 1); faro(LOMBOK, k, (.8, 1., .8), 120, 1)
    if 142.2 < t < 152.6:
        f.dim = .80; z = v_(t, 142.8, 152.4, .8, .9); pon("IDN", .72 * z, 0, VER); q = 1 - L(150.6, 151.2, t); ruta("malaca", z, 0, 1, (.70, .90, 1.)); barcos("malaca", 34, .010, .044, z, .05, .80, 2); alto_("ABRIL DE 2026", 142.9, 145.3); MU = [(101.62, 3.02), (100.86, 2.36)]; a = vis(t, 145.3, 151.4, .4) * q; muro("peaje", MU, a, L(145.4, 146, t), ORO, 10); pill("¿PEAJE?", 101.2, 2.6, 76, 145.55, 151.0, (.80, .55, .04), dy=-1.7); pill("INDONESIA", 102.2, -2.2, 58, 143.4, 151.2, PVE)
        pon("SGP", v_(t, 148.1, 152.2, .4, .8), 0, CREMA, w=6); pon("MYS", .80 * v_(t, 148.9, 152.2, .5, .8), 0, CREMA); faro((103.82, 1.35), v_(t, 148.1, 152, .3, .7), CREMA, 120); pill("SINGAPUR", 103.82, 1.35, 52, 148.2, 151.2, NEG, dx=2.6, dy=.9); pill("MALASIA", 102.6, 4.4, 56, 149.0, 151.2, NEG, dx=3.4, dy=.2)

    # ---------- 8 · los tres a la vez ----------
    if 151.4 < t < 168.9:
        f.dim = .70; z = v_(t, 151.8, 168.8, .7, .9); ab = L(166.6, 167.4, t); C3 = tuple(li(p, q, ab) for p, q in zip((1., .24, .16), (1., .78, .35))); a3 = [L(a0, a0 + .3, t) for a0 in (152.0, 152.4, 152.8)]
        for P, a, a0 in zip((ORMUZ, BAB, MALACA), a3, (152.0, 152.4, 152.8)): faro(P, z * a, C3, 170, 1 if t > 166 else .4); aro(*P, a0, 320, (1., .5, .4)); aro(*P, 167.2, 320, (1., .85, .5))
        k = v_(t, 153.4, 157.2, .6, .8); pon("GOLFO", 2.2 * k, 0, (.95, .30, .10), edge=k, ecol=(1., .65, .4), w=4); pill("PETRÓLEO ATRAPADO", 51.5, 28, 54, 154.2, 156.2, PRO, dy=-1.5)
        c = z * L(156.2, 156.5, t); ruta("cabo", c * (1 - .45 * L(158.4, 159.4, t)), 0, L(156.3, 158.2, t), ORO, 6.5, None); pill("RODEAR ÁFRICA", 25, -30, 56, 157.2, 158.6, (.70, .48, .04), dy=-1.6)
        k = v_(t, 158.4, 164.4, .5, .9); pon("CHN", .8 * k * L(158.4, 158.9, t), 0, CHI); pon("JPN", .8 * k * L(158.8, 159.3, t), 0, CHI); pon("KOR", .8 * k * L(159.2, 159.7, t), 0, CHI); g = v_(t, 160.3, 166.0, .5, .9); pon("IDN", .92 * g, .011 * pop(t, 160.7, .8) * (1 - L(162.4, 163.2, t)), VER); pill("INDONESIA", 117, -2, 62, 160.9, 162.5, PVE, dy=1.8, lift=.011)
        a = z * L(159.8, 160.2, t); ruta("sonda", a * .9, 0, L(159.9, 161.4, t), (.75, .95, .80), 5.5, None); ruta("lombok", a, 0, L(159.9, 161.6, t), ORO, 6, None); q = z * L(162, 162.6, t); [puntos(n, N, .06, q, 60) for n, N in (("cabo", 9), ("lombok", 8), ("sonda", 7))]
        alto_("MÁS CARO PARA TODOS", 162.4, 165.0, (1., .80, .42)); alto_("LA AMENAZA PESA MÁS QUE EL CIERRE", 166.2, 168.3)

    # ---------- 9 · cierre ----------
    if t > 167.6:
        f.dim = .70; k = v_(t, 168.7, 171.4, .7, .8); up = .010 * pop(t, 169.6, .8) * (1 - L(170.7, 171.3, t)); pon("RUS", .62 * k, up, RUSO); pon("CHN", .85 * k, up, CHI); pon("IND", .75 * k, up, IND_); z = L(168.6, 169.4, t)
        for P, cs, a0, a1, col, lz in ((ORMUZ, "IRN", 171.6, 175.0, ROJ, (1., .40, .30)), (BAB, "YEM", 171.8, 175.7, ROJ, (1., .40, .30)), (MALACA, "IDN", 172.0, 176.5, VER, (.6, 1., .65))):
            q = L(a0, a0 + .6, t); u = v_(t, a1, a1 + 1.0, .2, .6); pon(cs, .85 * q * (.8 + .35 * u), .010 * pop(t, a0, .8) * q + .010 * u, col, w=3.2 + 2 * u); faro(P, z, tuple(li(1., c, q) for c in lz), 130 + 60 * u, q); aro(*P, a1, 300, lz)
        pill("IRÁN", 54, 34, 62, 175.0, 180, PRO, lift=.01, dy=-.2); pill("HUTÍES", 45, 15.5, 62, 175.75, 180, PRO, lift=.01, dy=1.6); pill("INDONESIA", 113, -2, 62, 176.45, 180, PVE, lift=.01, dy=1.2); alto_("¿QUIÉN TIENE LA LLAVE?", 173.1, 180, BLANCO, px=66)
    f.groups = _agrupa(G)
