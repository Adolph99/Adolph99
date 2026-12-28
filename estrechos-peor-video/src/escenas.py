"""Todo el vídeo en una sola función de tiempo; los instantes salen de las palabras de la voz (tiempos.py). Un color por actor: Irán y hutíes rojo, EE. UU. azul, China ámbar, Indonesia verde, Rusia violeta, Arabia Saudita turquesa."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo, capas, rutas, caida
from tiempos import A, DUR
from rutas import R as RU, ORMUZ, BAB, MALACA, SONDA, LOMBOK
from engine import *
from engine import _agrupa
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
ROJ, AZU, CHI, VER, RUSO, TUR, ORO, CREMA, IND_ = (.95, .16, .10), (.08, .36, 1.05), (1., .60, .08), (.12, .62, .24), (.46, .26, .92), (.06, .66, .60), (1., .80, .30), (.96, .90, .76), (.90, .32, .52)
PRO, PAZ, PCH, PVE, PRU, PTU, NEG, PIN = (.80, .13, .10), (.10, .36, .92), (.90, .50, .04), (.12, .54, .22), (.42, .26, .82), (.05, .52, .50), (.07, .12, .19), (.76, .24, .44)
# ---------- instantes ----------
PROV, HIST, NOP, ELP, DIEZ, MUE, SIG = A("provocó"), A("historia."), A("Y no es el peor"), A("El peor es"), A("diez veces"), A("mueve"), A("sigue abierto")
ES, CINCO, FEB, IRA, BAS, CER = A("Es Ormuz"), A("uno de cada cinco"), A("En febrero"), A("atacaron"), A("Y a Irán"), A("cerrar la puerta")
YSM = A("Y a casi"); MAR, FIL, EME, D45, DM = A("20.000 marineros"), A("Filipinas"), A("emergencia:"), A("45 días"), A("Diez meses")
SAL, TUB, ESP, BABT, LAG, AQ, GRU, HUT, MIS, ROD = A("¿La salida"), A("Un tubo"), A("donde espera"), A("Bab el-Mandeb"), A("la puerta de las"), A("Aquí la amenaza"), A("es un grupo"), A("hutíes."), A("Con misiles"), A("prefieran rodear")
AHO, MAL, MEN, BAR, ENT, CHN_, PEK, PES, MRN, CIE = A("Y ahora,"), A("Malaca."), A("Menos de tres"), A("Un barco"), A("Y por aquí"), A("China compra"), A("Pekín"), A("pesadilla:"), A("la marina"), A("le cierre")
IMA, TRES, GOL, ATR, EUR, RAF, CYJ, DEP, IND, DES = A("Ahora imagina"), A("tres cerrados"), A("El petróleo del Golfo"), A("atrapado."), A("Los barcos hacia"), A("rodeando África"), A("Y China y Japón"), A("dependiendo"), A("Indonesia,"), A("desvíos")
UNA, CE2, OTR, YLA, AB2, POR, CUAL = A("Una puerta"), A("cerró."), A("Otra vive"), A("Y la peor"), A("sigue abierta"), A("Por ahora."), A("¿Cuál crees")
GOLPES = [(PROV + .18, 1.5), (CER + .12, .8), (EME + .25, 1.0), (TRES, .8), (TRES + .45, .9), (TRES + .90, 1.1)]      # la cámara tiembla solo en estos
CAM = Cam([
 (-.6, 56.5, 26.55, 3.5, 30, -10), (PROV + .5, 56.5, 26.54, 3.1, 34, -4, "l"), (NOP - .5, 88, 18, 92, 0, 0), (NOP + .35, 89, 18, 88, 0, 0, "l"), (DIEZ + .55, 103.722, 1.150, .20, 14, 0), (MUE - .35, 103.722, 1.150, .165, 18, 0, "l"),
 (MUE + 1.0, 101.9, 2.6, 9.6, 14, 0), (SIG + .75, 101.9, 2.5, 8.6, 22, 0, "l"), (ES + .75, 54.4, 26.5, 15, 8, 0), (CINCO + 1.4, 54.7, 26.4, 13.4, 16, 0, "l"), (FEB + .55, 47.6, 29.6, 39, 0, 0), (BAS - .2, 47.6, 29.4, 37, 4, 0, "l"),
 (CER - .1, 56.45, 26.6, 4.4, 18, 0), (MAR - .1, 56.45, 26.58, 4.1, 22, 0, "l"), (MAR + .95, 53.4, 26.6, 12.2, 14, 0), (MAR + 1.9, 53.3, 26.6, 11.6, 18, 0, "l"), (FIL + .35, 121.9, 12.8, 31, 0, 0), (DM - .55, 121.9, 12.6, 26, 6, 0, "l"),
 (DM + .75, 84, 22, 92, 0, 0), (SAL - .35, 82, 22, 87, 0, 0, "l"), (TUB + .15, 44.6, 24.2, 22.5, 6, 0), (ESP - .75, 43.8, 23.8, 21, 14, 0, "l"), (BABT + .25, 43.36, 12.60, 2.6, 12, 0), (AQ - .35, 43.36, 12.59, 2.2, 22, 0, "l"),
 (AQ + 1.0, 44.2, 14.6, 13.5, 8, 0), (HUT + .4, 44.0, 14.4, 12.2, 16, 0, "l"), (MIS + .75, 42.9, 14.0, 9.4, 18, 0), (ROD - 1.0, 42.9, 13.9, 8.8, 22, 0, "l"), (ROD + .55, 36, 12, 144, 0, 0), (AHO - .1, 37, 12, 141, 0, 0, "l"),
 (MAL + .15, 102.6, 2.0, 9.5, 8, 0), (MEN - .15, 102.8, 1.9, 8.8, 10, 0, "l"), (MEN + 1.15, 103.722, 1.150, .135, 8, 0), (BAR - .45, 103.722, 1.150, .118, 14, 0, "l"), (BAR + .75, 102.1, 2.4, 8.6, 12, 0), (ENT - .4, 102.0, 2.4, 7.9, 18, 0, "l"),
 (ENT + 1.35, 104, 19, 68, 0, 0), (PES + .45, 104, 18.5, 60, 0, 0, "l"), (MRN + .2, 101.4, 3.0, 10, 10, 0), (CIE + .2, 101.4, 2.9, 8.8, 18, 0, "l"), (IMA + .55, 80, 13, 112, 0, 0), (GOL + .05, 79, 13, 109, 0, 0, "l"), (GOL + .95, 53, 26.4, 26, 0, 0), (EUR - .05, 53, 26.4, 24, 6, 0, "l"),
 (EUR + 1.1, 40, 12, 146, 0, 0), (RAF + .7, 42, 12, 144, 0, 0, "l"), (DEP + .5, 117, 12, 86, 0, 0), (DES + .6, 117, 9, 78, 0, 0, "l"), (UNA + .8, 81, 13, 112, 0, 0), (YLA - .1, 82, 13, 107, 0, 0, "l"), (AB2 + .3, 99, 6, 62, 4, 0), (DUR + .6, 101, 4, 44, 10, 0, "l")])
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
BAR_ = HERE + "/../public/fonts/barlow-condensed-latin-%d-normal.ttf"
def _pill(st, col, tinta=(255, 255, 255)):
    """nombre sobre el mapa: letra limpia con sombra y un filo del color del actor"""
    def mk():
        f = ImageFont.truetype(BAR_ % 600, 128); w = f.getlength(st); m = 44; h = 164; im = Image.new("RGBA", (int(w) + 2 * m, h + 2 * 26), (0, 0, 0, 0)); s = Image.new("L", im.size, 0); d = ImageDraw.Draw(s); y = im.size[1] / 2 - 8; d.text((m + w / 2, y), st, 255, f, anchor="mm")
        c = tuple(int(255 * min(1, .30 + .85 * q)) for q in col); b = np.asarray(s, np.float32) / 255; b = np.clip(cv2.GaussianBlur(b, (0, 0), 12) * 1.7 + cv2.GaussianBlur(b, (0, 0), 3.5) * .8, 0, 1) * .86; im = Image.fromarray((np.dstack([np.zeros((*b.shape, 3)) + .02, b]) * 255).astype(np.uint8), "RGBA")
        d = ImageDraw.Draw(im); d.text((m + w / 2, y), st, tinta, f, anchor="mm"); col != NEG and d.rounded_rectangle([m, y + 62, m + w, y + 70], 4, fill=(*c, 255)); return im
    return mk
def _luz(): X, Y = np.meshgrid(np.linspace(-1, 1, 128), np.linspace(-1, 1, 128)); r = np.hypot(X, Y); q = np.exp(-(r / .10) ** 2) + .50 * np.exp(-(r / .34) ** 2) * np.clip(1.6 - 1.6 * r, 0, 1); c = np.exp(-(r / .13) ** 2)[..., None]; return Image.fromarray((np.dstack([.72 + .28 * np.repeat(c, 3, 2), np.clip(q, 0, 1)]) * 255).astype(np.uint8), "RGBA")
def _aro(): X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256)); r = np.hypot(X, Y); q = np.exp(-((r - .86) / .035) ** 2) + .25 * np.exp(-((r - .80) / .10) ** 2); return Image.fromarray((np.dstack([np.ones((256, 256, 3)), np.clip(q, 0, 1) * (r < .99)]) * 255).astype(np.uint8), "RGBA")
CAJAS = []      # rectángulos de los rótulos del último fotograma, para tools/revisa.py
SEG = (92, 912, 352, 1150)      # zona segura menos la franja de los subtítulos

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .84, .12; f.fade = 1.; G = {}; CAJAS.clear(); v = f.v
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
    def alto_(st, a, b, col=BLANCO, y=400, px=104, d=.30, golpe=0.):
        """título: entra grande y se asienta si lleva golpe"""
        k = vis(t, a, b, d)
        if k < .01: return
        F = ImageFont.truetype(BAR_ % 700, 220); im = e.text(st, "barlow-condensed-latin-700-normal", px=220, shadow=.85); w = F.getlength(st) / 220; q = min(px, 800 / w) * (1 + golpe * (1 - out(t, a, .22))); wd = w * min(px, 800 / w); CAJAS.append((st, 502 - wd / 2, y - px * .4, 502 + wd / 2, y + px * .4, k)); f.spr(im, 0, 0, q * 1.2, k, 2, col, px=(502, y))
    def barra(x0, x1, y, h, k, col):
        if k > .01 and x1 - x0 > 1: tx, wh, _ = e.img("raya", lambda: Image.new("RGBA", (64, 64), (255, 255, 255, 255))); f.spr((tx, (x1 - x0, h), 1), 0, 0, h, k, 2, col, px=((x0 + x1) / 2, y))
    def compara(a, b, n1, v1, n2, v2, q, txt, d2=0., c1=(1., .42, .34), c2=ORO):
        """dos barras a la misma escala: Ormuz arriba, Malaca abajo"""
        k = vis(t, a, b, .3); X = 116; w = 610
        for i, (n, v, tx_, c, a0) in enumerate(((n1, v1, txt[0], c1, a), (n2, v2, txt[1], c2, a + d2))):
            y = 398 + 104 * i; kk = k * L(a0, a0 + .2, t); u = out(t, a0, .5); F = lambda s_, p: ImageFont.truetype(BAR_ % 600, 150).getlength(s_) / 150 * p
            f.spr(e.text(n, "barlow-condensed-latin-600-normal", px=150, shadow=.8), 0, 0, 44 * 1.2, kk, 2, tuple(li(1, q_, .35) for q_ in c), px=(X + F(n, 44) / 2, y - 20)); x1 = X + max(9, w * v / q * u); barra(X - 3, x1 + 3, y + 25, 26, kk * .75, (.02, .03, .05)); barra(X, x1, y + 25, 20, kk, c)
            f.spr(e.text(tx_, "barlow-condensed-latin-700-normal", px=150, shadow=.85), 0, 0, 58 * 1.2, kk, 2, BLANCO, px=(clamp(X + F(n, 44) + 30, 0, 900) + F(tx_, 58) / 2 * 1.04, y - 22))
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
    def muro(key, P, a, fin=1., col=ROJ, w=11.): raya(key, P, a, 0, fin, w, col, None)
    CIERRE, BABM = [(56.37, 26.98), (56.49, 26.36)], [(43.49, 12.72), (43.31, 12.44)]

    CMAL, CSON, CLOM = [(101.62, 3.02), (100.86, 2.36)], [(106.45, -5.95), (105.45, -5.75)], [(115.55, -8.75), (116.15, -8.75)]
    AZC, RJC = (.70, .88, 1.), (1., .42, .34)
    def golpe(P, a0, col=(1., .5, .4), px=440): [aro(*p, a0, px, col) for p in P]; aro(*[sum(q) / len(P) for q in zip(*P)], a0 + .06, px * 1.5, col)

    # ---------- 1 · gancho ----------
    if t < NOP:
        c = PROV + .18; q = L(c, c + .5, t); z = 1 - L(HIST - .1, NOP - .1, t); f.dim = .90 - .34 * q; P33 = [(56.36, 26.83), (56.51, 26.505)]; k3 = L(-.6, -.2, t) * (1 - L(c - .25, c - .05, t)); f.linea("39", P33, BLANCO, k3, w=13, dash=None, fin=max(.01, L(-.4, .35, t))); [f.spr(e.img("punto", punto), *P33[i], 44, k3 * (1 if i == 0 else L(.3, .4, t)), 1) for i in (0, 1)]; [ruta(n, (.95 - .72 * q) * z, 0, 1, tuple(li(a, b, q) for a, b in zip(ORO, RJC)), 6, None) for n in ("norte", "sur")]
        for n, N, ty, fa in (("norte", 7, 0, 0.), ("sur", 7, 2, .06)): barcos(n, N, .045 * (1 - .85 * q), .115, z, tipo=ty, fase=fa, tinte=(.75, .10, .06, .55 * q))
        muro("cierre", CIERRE, z, L(c - .16, c, t), w=15); golpe(CIERRE, c)
    if PROV + .9 < t < DIEZ + .6:
        a0 = A("mayor corte") + .1; z = v_(t, a0 - .1, ELP + .35, .5, .5); off = L(HIST - .2, HIST + .5, t); g = L(a0, HIST, t); f.dim = li(f.dim, .66, z); C = tuple(li(a, b, off) for a, b in zip(ORO, (.80, .14, .09)))
        [ruta(n, z, 0, g, C, 5.4, None) for n in ("china", "japon", "india")]; ruta("corea", z * L(HIST - .3, HIST, t), 0, L(HIST - .3, HIST + .1, t), C, 5, None); faro(ORMUZ, z, (1., .30, .22), 190, 1); [aro(*ORMUZ, HIST - .3 + .3 * i, 700, (1., .4, .3), 1.3) for i in range(3)]
        for i, (n, k0) in enumerate((("IND", .0), ("CHN", .10), ("KOR", .2), ("JPN", .28), ("PHL", .36))): pon(n, .85 * z * L(HIST - .35 + k0, HIST + .1 + k0, t), 0, ROJ)
    alto_("33 KM", -.5, PROV + .16, BLANCO, y=424, px=190, d=.12); alto_("EL MAYOR CORTE DE PETRÓLEO", PROV + .35, NOP - .02, BLANCO, y=404, px=92, golpe=.35); alto_("DE LA HISTORIA", HIST - .15, NOP - .02, (1., .42, .34), y=500, px=112, golpe=.45)
    alto_("Y NO ES EL PEOR", NOP + .1, ELP + .45, ORO, y=430, px=132, golpe=.4)
    if ELP - .2 < t < MUE + .5:
        z = v_(t, ELP + .1, MUE + .35, .5, .5); f.dim = li(f.dim, .90, z); a = v_(t, DIEZ + .2, MUE + .3, .3, .4); P = rutas.CANAL[2]; [raya(f"can{i}", rutas.CANAL[i], a, 0, 1, 6, ORO, None) for i in (0, 1)]
        f.linea("27", P, BLANCO, a, w=12, dash=None, fin=max(.01, L(DIEZ + .35, DIEZ + .8, t))); [f.spr(e.img("punto", punto), *P[i], 42, a * (1 if i == 0 else L(DIEZ + .7, DIEZ + .85, t)), 1) for i in (0, 1)]; barcos("malaca", 5, .035, .10, a, _u("malaca", (103.63, 1.17)), _u("malaca", (103.83, 1.17)), 2); luz(*MALACA, z * (1 - L(DIEZ + .1, DIEZ + .7, t)), 260, (1., .78, .30))
    compara(DIEZ - .05, MUE - .1, "ORMUZ", 33, "MALACA", 2.7, 33, ("33 km", "2,7 km"), .35)
    if MUE - .3 < t < ES + .6:
        z = v_(t, MUE + .1, ES + .45, .5, .5); s_ = L(SIG - .05, SIG + .5, t); f.dim = li(f.dim, .82, z); ruta("malaca", z, 0, 1, ORO, 8 + 3 * s_ * (.5 + .5 * math.sin((t - SIG) * 7)), None); barcos("malaca", 40, .012, .080, z, .05, .80, 2); puntos("malaca", 30, .02, z * s_, 90, .05, .85, ORO);
    compara(MUE + .15, SIG - .05, "ORMUZ, ANTES DE LA GUERRA", 20.9, "MALACA", 23.2, 23.2, ("21 M", "23 M"), .3); k = vis(t, MUE + .5, SIG - .05, .3); f.spr(e.text("millones de barriles al día", "barlow-condensed-latin-500-normal", px=150, shadow=.8), 0, 0, 40 * 1.2, k, 2, (.88, .92, .96), px=(290, 566))
    alto_("SIGUE ABIERTO", SIG + .02, ES + .1, ORO, y=420, px=140, golpe=.4)

    # ---------- 2 · Ormuz ----------
    if ES - .2 < t < FEB + .7:
        z = v_(t, ES + .2, FEB + .4, .5, .6); f.dim = li(f.dim, .82, L(ES, ES + .6, t)); pon("GOLFO", 1.7 * z, 0, (.10, .55, .85), edge=0); [raya(f"cg{i}", q, .8 * z, 0, 1, 3.4, (.62, .92, 1.)) for i, q in enumerate(COSTA)]; ruta("golfo", z, 0, 1, ORO, 6, None); barcos("golfo", 9, .035, .060, z); faro(ORMUZ, z, (1., .4, .3), 150, 1); pill("ORMUZ", *ORMUZ, 84, ES + .45, FEB + .1, PRO, dy=-1.3); alto_("1 DE CADA 5 BARRILES", CINCO, FEB + .05, ORO, y=404, px=100); alto_("DEL PETRÓLEO MUNDIAL", CINCO + .7, FEB + .05, BLANCO, y=488, px=60)
    if FEB - .2 < t < BAS + 1.0:
        f.dim = li(f.dim, .78, L(FEB, FEB + .5, t)); k = v_(t, FEB + .3, BAS + .9, .6, .7); pon("IRN", .78 * k, 0, ROJ); pill("IRÁN", 53.8, 32.2, 88, FEB + .5, BAS + .4, PRO); alto_("28 DE FEBRERO DE 2026", FEB + .15, BAS + .1, BLANCO, y=400, px=72)
        for i, (P, a0, st, dy) in enumerate((([(61.8, 21.8), (59.4, 26.2), (56.0, 30.4)], FEB + .75, "EE. UU.", 1.0), ([(35.0, 31.6), (42.5, 34.2), (50.6, 32.6)], FEB + 1.3, "ISRAEL", 1.0))):
            C = rutas.curva(P); h = IRA + .12 + .22 * i; raya(f"at{i}", C, v_(t, a0, BAS + .5, .3, .5), 0, L(a0 + .3, h, t), 7, (.35, .62, 1.05), None); pill(st, *P[0], 62, a0, BAS - .15, PAZ, dy=dy); [aro(*P[2], h + .25 * j, 380, (.7, .85, 1.)) for j in range(2)]
    if BAS + .1 < t < MAR + .9:
        z = v_(t, BAS + .4, MAR + .7, .5, .6); c = CER + .12; q = L(c, c + .4, t); f.dim = li(f.dim, .80, z); pon("IRN", .55 * z, 0, ROJ); [ruta(n, z * (.9 - .6 * q), 0, 1, tuple(li(a, b, q) for a, b in zip(ORO, RJC)), 5, None) for n in ("norte", "sur")]; [barcos(n, 8, .045 * (1 - .8 * q), .070, z, tipo=2 * i, fase=.1 * i, tinte=(.75, .10, .06, .5 * q)) for i, n in enumerate(("norte", "sur"))]; muro("cierre", CIERRE, z, L(c - .18, c, t), w=14); golpe(CIERRE, c)
    if MAR - .1 < t < FIL + .5:
        z = v_(t, MAR + .15, FIL + .3, .5, .6); f.dim = li(f.dim, .72, z); pon("GOLFO", 1.5 * z, 0, (.75, .16, .08), edge=0); muro("cierre", CIERRE, z, w=9); g = np.array(_atrapados()); p_ = .55 + .45 * math.sin(t * 5)
        for i, (lo, la, r) in enumerate(g): a = z * L(MAR + .2 + .012 * i, MAR + .4 + .012 * i, t); f.naves.append((lo, la, r + .06 * math.sin(t * .8 + i), .050, a, 10 + i % 2, (.75, .10, .06, .25))); luz(lo, la, a * (.35 + .3 * p_), 70, (1., .36, .24))
        alto_("20.000 MARINEROS", MAR + .05, YSM + .1, BLANCO, y=400, px=110, golpe=.25); alto_("ATRAPADOS", A("atrapados."), YSM + .1, RJC, y=498, px=110, golpe=.35)
    if FIL - 1.4 < t < DM + .6:
        ARC = [(56.5, 26.5), (68, 29), (82, 29.6), (97, 27.2), (110, 21.5), (120.98, 14.6)]; raya("arco", rutas.curva(ARC), v_(t, FIL - 1.2, EME + .4, .3, .5), 0, L(FIL - 1.1, FIL + .35, t), 7, CREMA, None); up = .014 * L(FIL - .1, FIL + .45, t) * (caida.cae(t, EME + .25) if t < EME + .25 else 0.); k = v_(t, FIL - .1, DM + .4, .4, .7); f.dim = li(f.dim, .74, k)
        pon("PHL", 1.5 * k, up, (1.25, .16, .10), edge=k, ecol=(1., .62, .55), w=4); caida.polvo(f, t, EME + .25, ("PHL",)); pill("FILIPINAS", 122.4, 9.6, 78, FIL + .3, D45 + .1, PRO); alto_("EMERGENCIA NACIONAL", EME, D45 - .08, RJC, y=404, px=98, golpe=.35)
        if t > D45 - .1: n = 45; alto_(f"{n} DÍAS", D45, DM + .1, BLANCO, y=424, px=170, golpe=.35); alto_("DE COMBUSTIBLE", A("combustible."), DM + .1, RJC, y=545, px=72)
    if DM - .3 < t < TUB + .4:
        z = v_(t, DM + .1, TUB + .2, .6, .7); f.dim = li(f.dim, .66, z); [ruta(n, .75 * z, 0, 1, (.80, .14, .09), 4.6, None) for n in ("china", "japon", "india", "corea")]; [pon(c, .62 * z, 0, ROJ) for c in ("CHN", "IND", "KOR", "JPN", "PHL")]; faro(ORMUZ, z, (1., .30, .22), 200, 1); [aro(*ORMUZ, DM + .7 + .75 * i, 560, (1., .4, .3), 1.3) for i in range(3)]; alto_("10 MESES DESPUÉS", DM + .1, SAL + .1, BLANCO, y=404, px=104)

    # ---------- 3 · la otra trampa ----------
    if TUB - .8 < t < BABT + .5:
        f.dim = li(f.dim, .82, L(TUB - .7, TUB, t)); k = v_(t, TUB - .4, BABT + .1, .5, .7); pon("SAU", .62 * k, 0, TUR); pill("ARABIA SAUDITA", 45.4, 21.6, 58, TUB - .1, ESP, PTU); raya("tubo", rutas.TUBO, v_(t, TUB, BABT + .1, .3, .6), 0, L(TUB + .1, ESP - .7, t), 11, ORO, None); u = L(TUB + .1, ESP - .7, t); t < ESP and luz(*[float(np.interp(u, np.linspace(0, 1, len(rutas.TUBO)), rutas.TUBO[:, i])) for i in (0, 1)], v_(t, TUB, ESP, .2, .3), 190)
        a = v_(t, ESP - .8, BABT + .5, .3, .5); ruta("rojo", a, 0, L(ESP - .75, ESP + .9, t), ORO, 7, None); pill("MAR ROJO", 38.4, 20.6, 54, ESP - .7, BABT - .1, NEG)
    if ESP < t < AQ + .5:
        z = v_(t, BABT - .4, AQ + .3, .6, .7); f.dim = li(f.dim, .82, z); ruta("rojo", z, 0, 1, ORO, 6, None); barcos("rojo", 60, .006, .068, z, .15, .50, 2); faro(BAB, v_(t, ESP + .3, BABT + .3, .3, .5), (1., .30, .22), 200, 1); pill("YEMEN", 43.80, 13.05, 58, BABT + .3, AQ, PRO); pill("ÁFRICA", 42.85, 12.35, 58, BABT + .5, AQ, NEG); alto_("LA PUERTA", LAG - .02, AQ + .05, BLANCO, y=396, px=104); alto_("DE LAS LÁGRIMAS", LAG + .35, AQ + .05, RJC, y=494, px=112, golpe=.25)
    if AQ - .1 < t < ROD + .8:
        z = v_(t, AQ + .2, ROD + .6, .6, .7); f.dim = li(f.dim, .74, z); ruta("rojo", z, 0, 1, ORO, 5.5, None); barcos("rojo", 34, .008, .052, z, .10, .55, 2); faro(BAB, z, (1., .30, .22), 150, 1); h = L(GRU, GRU + .8, t); pon("YEM", .85 * z * h, 0, ROJ, w=4); pill("HUTÍES, EN YEMEN", 45.3, 15.7, 78, HUT - .1, ROD + .1, PRO)
        for i, (p, q, a0) in enumerate((((43.4, 15.3), (41.6, 15.6), 0.), ((43.6, 14.2), (42.5, 13.7), .35), ((44.0, 14.6), (43.3, 12.6), .7), ((43.3, 14.9), (42.0, 14.6), 1.1), ((43.7, 14.0), (42.9, 13.1), 1.5))):
            a0 += MIS - .05; C = rutas.curva([p, ((p[0] + q[0]) / 2 + .15, (p[1] + q[1]) / 2 + .35), q]); u = L(a0, a0 + .6, t); raya(f"mi{i}", C, v_(t, a0, a0 + 1.3, .1, .5), max(0, u - .5), u, 7, (1., .45, .20)); [aro(*q, a0 + .55 + .12 * j, 300 - 90 * j, (1., .6, .3)) for j in range(2)]; luz(*q, v_(t, a0 + .5, a0 + 1.5, .08, .8), 190, (1., .5, .25))
    if ROD - .4 < t < MAL + .3:
        z = v_(t, ROD - .1, MAL + .1, .5, .6); f.dim = li(f.dim, .76, z); ruta("suez", .6 * z, 0, 1, (.80, .16, .10), 5, None); ruta("cabo", z, 0, L(ROD + .1, ROD + 1.45, t), ORO, 8, None); puntos("cabo", 12, .07, z * L(ROD + 1.2, ROD + 1.6, t), 70); faro(BAB, z, (1., .30, .22), 130, 1); alto_("Y AHORA, EL PEOR", AHO + .1, MAL + .1, BLANCO, y=404, px=112, golpe=.2)

    # ---------- 4 · Malaca ----------
    if MAL - .5 < t < MEN + 1.0:
        z = v_(t, MAL - .3, MEN + .8, .5, .6); f.dim = li(f.dim, .84, z); ruta("malaca", z, 0, 1, ORO, 8, None); barcos("malaca", 40, .010, .078, z, .05, .80, 2); alto_("MALACA", MAL, MEN + .15, ORO, y=430, px=190, golpe=.4)
    if MEN + .2 < t < BAR + .6:
        z = v_(t, MEN + .5, BAR + .35, .5, .5); f.dim = li(f.dim, .92, z); [raya(f"can{i}", rutas.CANAL[i], z, 0, 1, 6, ORO, None) for i in (0, 1)]; barcos("malaca", 6, .035, .085, z, _u("malaca", (103.63, 1.17)), _u("malaca", (103.83, 1.17)), 2); P = rutas.CANAL[2]
        f.linea("27", P, BLANCO, z, w=12, dash=None, fin=max(.01, L(MEN + .95, MEN + 1.4, t))); [f.spr(e.img("punto", punto), *P[i], 42, z * (1 if i == 0 else L(MEN + 1.3, MEN + 1.45, t)), 1) for i in (0, 1)]; alto_("2,7 km", MEN + .8, BAR + .1, BLANCO, y=424, px=170, golpe=.3); pill("SINGAPUR", 103.70, 1.172, 50, MEN + 1.1, BAR + .1, NEG)
    if BAR - .1 < t < ENT + .7:
        z = v_(t, BAR + .2, ENT + .5, .5, .6); f.dim = li(f.dim, .84, z); ruta("malaca", z, 0, 1, ORO, 7, None); barcos("malaca", 44, .012, .078, z, .05, .80, 2); alto_("102.500 BARCOS AL AÑO", BAR + .2, ENT + .1, BLANCO, y=404, px=100)
    if ENT < t < MRN + .4:
        z = v_(t, ENT + .3, MRN + .3, .6, .6); f.dim = li(f.dim, .74, z); off = L(PES + .1, PES + 1.0, t); k = L(CHN_ - .4, CHN_ + .2, t); fl = 1 - .38 * off * (.5 + .5 * math.sin(t * 9)); pon("CHN", .92 * z * k * fl, 0, tuple(li(a, b, .8 * off) for a, b in zip(CHI, ROJ)), w=4); ruta("china", z, .30, li(.30, 1, L(ENT + .5, CHN_ + .1, t)), ORO, 9, None); puntos("china", 16, .06, z * L(CHN_ - .2, CHN_ + .4, t), 80, .30); faro(MALACA, z, (1., .78, .30), 190, 1); pill("CHINA", 104, 32, 92, CHN_ - .1, PES + .25, PCH); pill("MALACA", *MALACA, 60, ENT + .6, MRN - .2, NEG, dy=1.5)
        alto_("EL DILEMA DE MALACA", PES - .05, MRN - .1, ORO, y=404, px=104)
    if MRN - .4 < t < IMA + .5:
        z = v_(t, MRN - .1, IMA + .3, .5, .6); q = L(CIE, CIE + .3, t); f.dim = li(f.dim, .80, z); ruta("malaca", z, 0, 1, tuple(li(a, b, q) for a, b in zip(ORO, RJC)), 6, None); barcos("malaca", 40, .010, .072, z, .05, .80, 0); muro("malus", CMAL, z, L(MRN + .3, CIE + .05, t), (.25, .52, 1.05), 20); golpe(CMAL, CIE + .05, (.6, .8, 1.)); pill("MARINA DE EE. UU.", 101.2, 2.6, 70, MRN + .15, IMA + .1, PAZ, dy=-2.2)

    # ---------- 5 · los tres a la vez ----------
    if IMA - .1 < t < UNA + .5:
        z = v_(t, IMA + .15, UNA + .3, .5, .6); f.dim = li(f.dim, .66, z); T3 = (TRES, TRES + .45, TRES + .90)
        for P, a0 in zip((ORMUZ, BAB, MALACA), T3): q = L(a0 - .05, a0 + .15, t); faro(P, z * L(IMA + .2, IMA + .6, t), tuple(li(a, b, q) for a, b in zip((1., .80, .36), (1., .24, .16))), 170 + 60 * q, q); [aro(*P, a0 + .12 * j, 420 - 120 * j, (1., .5, .4)) for j in range(2)]
        o_ = v_(t, IMA + .3, GOL + .2, .4, .5); q = L(TRES + .9, TRES + 1.2, t); [ruta(n, o_ * (1 - .3 * q), 0, 1, tuple(li(a, b, q) for a, b in zip(ORO, (.80, .14, .09))), 5.4, None) for n in ("china", "japon", "suez")]; None
        k = v_(t, GOL + .1, EUR + .5, .5, .6); pon("GOLFO", 2.2 * k, 0, (.95, .30, .10), edge=k, ecol=(1., .65, .4), w=4); pill("PETRÓLEO ATRAPADO", 51.5, 28, 66, ATR - .1, EUR + .2, PRO, dy=-1.7)
        c = v_(t, EUR + .3, DEP + .6, .4, .6); ruta("cabo", c, 0, L(EUR + .5, RAF + .8, t), ORO, 8, None); puntos("cabo", 12, .07, c * L(RAF + .5, RAF + .9, t), 70); None
        k = v_(t, CYJ, UNA + .2, .5, .7); pon("CHN JPN", .75 * k, 0, CHI); pill("CHINA", 104, 34.5, 74, DEP - .1, UNA - .1, PCH); pill("JAPÓN", 138, 37, 66, DEP + .1, UNA - .1, PCH); g = v_(t, IND - .15, UNA + .3, .4, .7); pon("IDN", 1.5 * g, 0, (.16, 1.0, .36), edge=g, ecol=(.6, 1., .65), w=4); pill("INDONESIA", 118, -1.5, 92, IND, UNA, PVE)
        a = v_(t, DEP + .2, UNA + .2, .4, .6); ruta("sonda", a, 0, L(DES - .9, DES + .3, t), (.75, .95, .80), 6, None); ruta("lombok", a, 0, L(DES - .7, DES + .6, t), ORO, 7, None); [puntos(n, N, .06, a * L(DES + .3, DES + .8, t), 70) for n, N in (("lombok", 9), ("sonda", 8))]

    # ---------- 6 · cierre: vuelve al gancho ----------
    if t > UNA - .2:
        z = L(UNA, UNA + .5, t); f.dim = li(f.dim, .62 - .16 * L(POR, POR + .3, t), z); r1, r2, r3 = L(CE2 - .1, CE2 + .2, t), L(OTR, OTR + .3, t), L(YLA, YLA + .5, t); fin = L(POR - .05, POR + .25, t); late = .5 + .5 * math.sin((t - AB2) * 6.5); vivo = 1 - .85 * fin * (1 if int((t - POR) * 9) % 2 or t > POR + .75 else .2)
        [ruta(n, .55 * z, 0, 1, (.80, .14, .09), 4.5, None) for n in ("india", "suez")]; ruta("china", z * vivo, .30, 1, ORO, 7 + 3 * r3 * late, None); puntos("china", 16, .06, z * vivo, 74, .30)
        faro(ORMUZ, z, (1., .24, .16), 150 + 70 * r1 * (1 - r2), 1); faro(BAB, z, tuple(li(a, b, r2) for a, b in zip((1., .8, .5), (1., .50, .14))), 130 + 80 * r2 * (1 - r3), 1); faro(MALACA, z * vivo, (1., .80, .34), 150 + 150 * r3, 1); [aro(*P, a0, 460, c) for P, a0, c in ((ORMUZ, CE2 - .05, (1., .4, .3)), (BAB, OTR + .1, (1., .65, .3)), (MALACA, YLA + .1, ORO), (MALACA, AB2 + .1, ORO), (MALACA, POR + .05, (1., .4, .3)))]
        pill("CERRADA", *ORMUZ, 66, CE2 - .1, YLA + .3, PRO, dy=-1.9); pill("BAJO AMENAZA", *BAB, 62, A("bajo amenaza."), YLA + .3, (.9, .45, .08), dy=1.9); pill("MALACA", *MALACA, 84, YLA + .2, DUR + 1, PCH, dy=1.9)
        alto_("SIGUE ABIERTA", AB2, POR + .05, ORO, y=410, px=132, golpe=.3); alto_("POR AHORA", POR, CUAL + .2, RJC, y=410, px=150, golpe=.4); alto_("¿CUÁL SERÁ LA SIGUIENTE?", CUAL + .25, DUR + 1, BLANCO, y=410, px=104)
    f.groups = _agrupa(G)
from functools import lru_cache
@lru_cache(None)
def _atrapados():
    """barcos detenidos repartidos por el agua del golfo Pérsico"""
    import shapely; g = capas.zonas()["GOLFO"][0].buffer(-6e-4); r = np.random.default_rng(4); o = []
    while len(o) < 46:
        lo, la = r.uniform(49.2, 56.2), r.uniform(24.4, 29.6); x, y = float(geo.mx(lo)), float(geo.my(la))
        if g.contains(shapely.Point(x, y)) and all(math.hypot(lo - q[0], la - q[1]) > .42 for q in o): o.append((lo, la, r.uniform(-.9, .3)))
    return o
