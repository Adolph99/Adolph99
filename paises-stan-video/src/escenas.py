"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav). El final «STÁN» va siempre en oro."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo, capas
from engine import *
from engine import _agrupa
DUR = 109.4
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
ORO, AZUL, NARA, VERD, TURQ, ROSA, ROJ, MORA, NEG = (1., .74, .20), (.10, .38, .93), (1., .47, .07), (.16, .62, .25), (.08, .66, .66), (.93, .30, .52), (.80, .13, .12), (.52, .32, .88), (.08, .13, .20)
LUZ = (1., .80, .34)
STAN = capas.STAN; CINCO = capas.CINCO
COL = dict(KAZ=(.08, .62, .74), UZB=(.16, .60, .28), TKM=(.93, .55, .12), KGZ=(.86, .22, .26), TJK=(.52, .32, .88))
# rótulo de cada país: lon, lat en vista de los siete
NOM = dict(PAK=("PAKI", 69.6, 29.2), UZB=("UZBEKI", 61.2, 42.9), KAZ=("KAZAJI", 67.5, 48.3), AFG=("AFGANI", 65.2, 33.7), KGZ=("KIRGUI", 77.4, 41.9), TJK=("TAYIKI", 74.6, 38.0), TKM=("TURKMENI", 57.6, 38.9))
REG = dict(P_PUN=("P", 72.0, 30.6, NARA), P_KPK=("A", 71.2, 33.6, VERD), P_CAS=("K", 76.2, 34.9, AZUL), P_SIN=("S", 68.7, 26.2, ROSA), P_BAL=("TÁN", 65.3, 28.2, MORA))

# cámara: (t, lon, lat, ancho°, inclinación°, rumbo°[, "l" = deriva uniforme])
CAM = Cam([
 (-.6, 69.8, 31.6, 27, 14, 0), (4.9, 70.0, 31.2, 25.5, 16, 0, "l"),
 (6.9, 67.2, 40.2, 56, 0, 0), (13.1, 67.0, 40.4, 53.5, 0, 0, "l"),
 (14.9, 54.5, 33.0, 40, 8, 0), (17.6, 55, 33.2, 38, 10, 0, "l"),
 (18.9, 67.2, 47.4, 60, 8, 0), (20.1, 67.0, 47.5, 58, 10, 0, "l"), (21.3, 64.2, 41.6, 29, 12, 0), (22.8, 64.2, 41.6, 28, 14, 0, "l"),
 (25.4, 27, 43.5, 108, 0, 0), (31.3, 26.5, 43.5, 103, 0, 0, "l"),
 (33.6, 54.0, 32.8, 36, 12, 0), (40.4, 54.2, 32.9, 33, 16, 0, "l"),
 (42.6, 65, 40.6, 72, 0, 0), (50.3, 65, 41.2, 67, 0, 0, "l"),
 (52.4, 66.5, 46, 88, 0, 0), (54.6, 66.5, 45.8, 85, 0, 0, "l"), (56.0, 66.8, 48.0, 60, 6, 0), (61.6, 67.0, 47.8, 57, 9, 0, "l"),
 (63.6, 69.8, 32.0, 28.5, 8, 0), (85.2, 70.3, 32.2, 25.5, 16, 0, "l"),
 (87.4, 67.0, 49.4, 58, 8, 0), (91.4, 67.0, 49.0, 58, 6, 0, "l"), (93.0, 67.0, 44.8, 62, 0, 0), (97.1, 66, 44.6, 60, 0, 0, "l"),
 (99.0, 45.0, 40.2, 11.5, 16, 0), (100.0, 45.0, 40.2, 10.8, 20, 0, "l"),
 (101.4, 24.0, 40.6, 19, 10, 0), (103.6, 24.2, 41.0, 17.5, 14, 0, "l"),
 (106.0, 54, 40.2, 92, 0, 0), (110.0, 54, 40.2, 87, 0, 0, "l")])
CORTES = [0, 5.2, 7.2, 13.4, 15.2, 17.9, 19.2, 20.4, 21.6, 23.1, 25.6, 31.5, 34, 40.7, 42.9, 50.6, 54.8, 56.4, 61.8, 64, 85.4, 87.8, 91.8, 93.4, 97.3, 98.2, 99.2, 100.2, 101.7, 103.8, 106.2, 109.5]

# ---------- rótulos ----------
FD = HERE + "/../public/fonts/montserrat-%d.ttf"
def _pill(st, col, tinta):
    def mk():
        f = ImageFont.truetype(FD % 800, 96); w = f.getlength(st) + 2 * 62; h = 168; m = 26; im = Image.new("RGBA", (int(w) + 2 * m, h + 2 * m), (0, 0, 0, 0)); s = Image.new("L", im.size, 0); ImageDraw.Draw(s).rounded_rectangle([m, m + 8, m + w, m + h + 8], h / 2, fill=170); s = s.filter(ImageFilter.GaussianBlur(9)); im.putalpha(s); c = tuple(int(255 * min(1, q)) for q in col)
        p = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle([m, m, m + w, m + h], h / 2, fill=(*c, 255), outline=(255, 255, 255, 235), width=6); d.text((m + w / 2, m + h / 2 - 1), st, tinta, f, anchor="mm"); return Image.alpha_composite(im, p)
    return mk
def _duo(partes, px=150):
    """texto a varios colores con sombra: [(texto, rgb), …]. Devuelve imagen y el alto de letra que usa el motor"""
    def mk():
        f = ImageFont.truetype(FD % 800, px); w = sum(f.getlength(s) for s, _ in partes); a, d = f.getmetrics(); m = int(px * .35); k = np.zeros((a + d + 2 * m, int(w) + 2 * m), np.float32); C = np.ones((*k.shape, 3), np.float32); x = m
        for s, c in partes:
            u = Image.new("L", k.shape[::-1], 0); ImageDraw.Draw(u).text((x, m), s, 255, f); u = np.asarray(u, np.float32) / 255; C[:, int(x):int(x + f.getlength(s)) + 1] = c; k = np.maximum(k, u); x += f.getlength(s)
        b = np.clip(cv2.GaussianBlur(k, (0, 0), px * .085) * 1.5 + cv2.GaussianBlur(k, (0, 0), px * .02) * .6, 0, 1) * .85; al = k + b * (1 - k); return Image.fromarray((np.dstack([C * (k / np.maximum(al, 1e-4))[..., None], al]) * 255).astype(np.uint8), "RGBA")
    return mk
def _ficha(st, col):
    """ficha cuadrada con una letra"""
    def mk():
        f = ImageFont.truetype(FD % 800, 170); w = max(210, f.getlength(st) + 70); h = 230; m = 24; im = Image.new("RGBA", (int(w) + 2 * m, h + 2 * m), (0, 0, 0, 0)); s = Image.new("L", im.size, 0); ImageDraw.Draw(s).rounded_rectangle([m, m + 9, m + w, m + h + 9], 40, fill=180); im.putalpha(s.filter(ImageFilter.GaussianBlur(9)))
        p = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle([m, m, m + w, m + h], 40, fill=(*(int(255 * min(1, c)) for c in col), 255), outline=(255, 255, 255, 240), width=8); d.text((m + w / 2, m + h / 2), st, (255, 255, 255), f, anchor="mm"); return Image.alpha_composite(im, p)
    return mk
def rosa():
    n = 360; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2
    for r, w, q, col in ((104, 62, 0, (190, 28, 62)), (74, 54, .5, (216, 44, 82)), (44, 44, 0, (236, 74, 108)), (18, 32, .5, (250, 120, 145))):
        for i in range(6): a = (i + q) * math.pi / 3; x, y = c + r * math.cos(a), c + r * math.sin(a); d.ellipse([x - w, y - w, x + w, y + w], fill=(*col, 255), outline=(120, 10, 36, 255), width=5)
    d.ellipse([c - 20, c - 20, c + 20, c + 20], fill=(255, 176, 190, 255)); return im.resize((n // 2, n // 2), Image.LANCZOS)
def hospital():
    n = 360; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([24, 24, n - 24, n - 24], 58, fill=(24, 104, 214, 255), outline=(255, 255, 255, 255), width=12); [d.rectangle(q, fill=(255, 255, 255, 255)) for q in ([112, 92, 152, 268], [208, 92, 248, 268], [150, 160, 210, 200])]; return im.resize((n // 2, n // 2), Image.LANCZOS)
# ---------- la mancha del persa: crece desde Irán, con los bordes difuminados ----------
MX0, MX1, MY0, MY1 = float(geo.mx(36)), float(geo.mx(96)), float(geo.my(54)), float(geo.my(10)); NX = 200; NY = int(NX * (MY1 - MY0) / (MX1 - MX0))
def mancha(k):
    k = round(k * 40) / 40
    def mk():
        X, Y = np.meshgrid(np.linspace(MX0, MX1, NX), np.linspace(MY0, MY1, NY)); lo, la = geo.inv(X, Y); a = np.zeros_like(lo)
        for x, y, rx, ry, k0 in ((53.5, 33, 9.5, 7, 0.), (62.5, 37, 10, 7, .16), (66, 41, 10, 6, .32), (71, 33, 8, 7, .36), (77.5, 27.5, 9.5, 6, .55)):
            u = np.clip((k - k0) / .45, 0, 1); u = u * u * (3 - 2 * u)
            if u > 0: a = 1 - (1 - a) * (1 - .92 * u * np.exp(-((lo - x) / (rx * (.45 + .55 * u))) ** 2 - ((la - y) / (ry * (.45 + .55 * u))) ** 2))
        return Image.fromarray((np.dstack([np.full_like(a, 1.), np.full_like(a, .72), np.full_like(a, .22), np.clip(a, 0, 1) * .46]) * 255).astype(np.uint8), "RGBA")
    return ("mancha", k), mk
ARCO = [(li(52.5, -3.5, u), li(33.5, 40.2, u) + 13.5 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 60)]
_f = ImageFont.truetype(FD % 800, 100); an = lambda s: _f.getlength(s) / 100

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .80, .12; f.fade = L(-.2, .0, t) * (1 - L(108.75, 109.35, t)); G = {}
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2, luz=0., pot=1.):
        if k > .004 or luz > .004: G[who] = dict(k=k, lift=lift, col=col, ecol=ecol or tuple(li(q, 1., .45) for q in col), edge=k if edge is None else edge, wpx=w, on=min(1., k), luz=luz, pot=pot)
    def pill(st, lo, la, tam, a, b, col=NEG, tinta=(255, 255, 255), lift=0., d=.45, dy=0., px=0):
        k = vis(t, a, b, d)
        if k > .01: f.spr(e.img(("pill", st, col), _pill(st, col, tinta)), lo, la, tam * li(.75, 1, min(1.1, pop(t, a, d))) * 1.31, k, 2 if px else 1, lift=lift, pivot=(.5, .5 - dy), px=(lo, la) if px else None)
    def duo(partes, x, y, px, k, lift=0., geo_=True, dy=0.):
        """rótulo a dos colores; px = alto de letra"""
        if k > .01: f.spr(e.img(("duo", tuple(partes)), _duo(partes)), x, y, px * 1.9, k, 1 if geo_ else 2, lift=lift, pivot=(.5, .5 - dy), px=None if geo_ else (x, y))
    def alto_(st, a, b, col=BLANCO, y=430, px=66, d=.45):
        k = vis(t, a, b, d)
        if k > .01: f.spr(e.text(st, "montserrat-800", px=150, shadow=.85), 0, 0, px, k, 2, col, px=(502, y + 14 * (1 - out(t, a, d))))
    def ficha(i, x, y, tam, k, geo_=False, lift=0.):
        st, _, _, c = REG[i]; k > .01 and f.spr(e.img(("ficha", st), _ficha(st, c)), x, y, tam * 1.21, k, 1 if geo_ else 2, lift=lift, px=None if geo_ else (x, y))
    def pantalla(lo, la, lift=0.):
        v = f.v; p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); return (p[0] / p[3] * .5 + .5) * W, (1 - (p[1] / p[3] * .5 + .5)) * H
    BL, OR = (1., 1., 1.), LUZ
    def pais_(c, k, px=36, lift=0., oro=1., lo=None, la=None):
        st, x, y = NOM[c]; duo([(st, BL), ("STÁN", tuple(li(1., q, 1. if oro > .5 else 0.) for q in OR))], x if lo is None else lo, y if la is None else la, px, k, lift)

    # ---------- 1 · siglas ----------
    if t < 14.6:
        noc = 1 - L(12.9, 14.3, t); f.noche = noc; f.dim = .74
        se = L(2.0, 2.9, t); fin = 1 - L(5.1, 6.0, t)
        k = (1 - L(12.9, 14.2, t)) * (1 - .55 * v_(t, 9.4, 14.6, .8, .2)); p = 1 - .55 * se * fin
        for i in REG:
            q = se * fin; pon(i, .30 * q, .004 * q, REG[i][3], edge=0. if i == "P_CAS" else .95 * q, w=2.6)
        f.linea("cas", BORDE, tuple(li(c, 1., .45) for c in AZUL), se * fin * .95, w=4, dash=.014, duty=.55, halo=0, lift=.0041)
        pon("PAK", .10 * k, 0, LUZ, edge=.75 * k * (1 - se * fin), w=3.0, luz=.60 * k * p)
        for n, c in enumerate(("AFG", "UZB", "KAZ", "KGZ", "TJK", "TKM")):
            q = L(5.75 + .27 * n, 6.35 + .27 * n, t) * k; pon(c, .10 * q, 0, LUZ, edge=.75 * q, w=2.4, luz=(.34 + .26 * v_(t, 5.75 + .27 * n, 7.4 + .27 * n, .5, .9)) * q)
        # la palabra se parte en piezas y cada una va a su región
        P = [("P", "P_PUN"), ("A", "P_KPK"), ("K", "P_CAS"), ("I", None), ("S", "P_SIN"), ("TÁN", "P_BAL")]; T = 128; tot = an("PAKISTÁN") * T; x = 502 - tot / 2; Y0 = 470
        junta = 1 - L(1.95, 2.35, t); junta > .01 and duo([("PAKISTÁN", BL)], 502, Y0, T, junta, geo_=False)
        if t > 1.9:
            for n, (s, r) in enumerate(P):
                w = an(s) * T; cx = x + w / 2; x += w; ab = L(1.95, 2.5, t); cx = li(cx, 502 + (cx - 502) * 1.16, ab)
                if r is None: duo([(s, BL)], cx, Y0, T, ab * (1 - L(2.9, 3.3, t)), geo_=False); continue
                o = dict(P_SIN=0, P_BAL=1, P_CAS=2, P_KPK=3, P_PUN=4)[r]; u = float(ss(t, 2.95 + .24 * o, 3.95 + .24 * o)); X, Y = pantalla(REG[r][1], REG[r][2], .004); a = ab * fin      # primero baja y luego se aparta: así no se cruzan
                ficha(r, li(cx, X, u ** 1.5), li(Y0, Y, u ** .75), li(108, 84, u), a)
        for n, c in enumerate(("AFG", "UZB", "KAZ", "KGZ", "TJK", "TKM", "PAK")):
            a = 5.95 + .27 * n; o = t > 8.05; b = 1 - L(9.35, 9.95, t); pais_(c, out(t, a, .45) * b, 36 + 4 * v_(t, 8.05, 8.9, .25, .5), oro=float(o))
        q = vis(t, 9.7, 13.5, .5); duo([("-STÁN", OR)], 502, 560, 150 * li(.8, 1, min(1.05, pop(t, 9.7, .6))), q, geo_=False)
        # cinco huecos: la palabra que ya dijiste hoy
        for i in range(5):
            q = vis(t, 10.85 + .09 * i, 13.5, .35)
            if q > .01: f.spr(e.img("hueco", hueco), 0, 0, 118 * li(.6, 1, min(1.08, pop(t, 10.85 + .09 * i, .4))), q, 2, px=(502 + (i - 2) * 122, 760))
        q = vis(t, 11.6, 13.5, .4); q > .01 and duo([("?", OR)], 502, 760, 84, q * (.6 + .4 * math.sin(t * 7)), geo_=False)

    # ---------- 2 · tierra de ----------
    if 13.3 < t < 24.6:
        k = v_(t, 14.0, 18.7, .8, .8); pon("IRN", .62 * k, .008 * pop(t, 14.3, .8) * (1 - L(17.7, 18.6, t)), ORO); pill("PERSA", 54.0, 32.6, 70, 14.75, 18.2, NEG, lift=.009)
        alto_("LUGAR DE…", 16.2, 17.25, px=78); alto_("TIERRA DE…", 17.2, 22.9, OR, px=78)
        for c, a, b, x, y, g in (("KAZ", 18.1, 20.75, 67.5, 48.6, "KAZAJOS"), ("UZB", 20.6, 23.5, 63.6, 42.0, "UZBEKOS")):
            k = v_(t, a, b, .6, .7); up = .013 * pop(t, a + .1, .8) * (1 - L(b - .8, b, t)); pon(c, .9 * k, up, COL[c]); pais_(c, vis(t, a + .15, b - .1, .4), 54, up + .003, lo=x, la=y); pill("LOS " + g, x, y, 56, a + 1.35, b - .1, COL[c], lift=up + .003, dy=1.35)
    # ---------- la raíz: de Persia a España ----------
    if 22.8 < t < 33.0:
        z = 1 - L(31.6, 32.7, t); k = L(24.0, 25.2, t) * z; pon("IRN", .55 * k, 0, ORO, edge=.8 * k, w=2.4); s = L(30.3, 31.0, t) * z; pon("ESP", .60 * s, 0, ORO, edge=.9 * s, w=2.4)
        alto_("RAÍZ ANTIQUÍSIMA", 24.2, 28.4, px=62, y=420); alto_("«ESTAR DE PIE»", 26.4, 31.7, OR, px=80, y=520)
        duo([("-", BL), ("STÁN", OR)], 53, 27.2, 74, vis(t, 25.0, 32.0, .5))
        a = vis(t, 28.5, 32.1, .4); u = float(ss(t, 28.6, 30.5)); f.linea("arco", ARCO, LUZ, a, w=8, dash=None, fin=max(.004, u), halo=2); f.linea("arco", ARCO, LUZ, a, w=7, dash=None, fin=max(.004, u), halo=0)
        q = vis(t, 30.45, 32.0, .35); duo([("E", BL), ("STA", OR), ("R", BL)], 7.5, 32.4, 100 * li(.7, 1, min(1.1, pop(t, 30.45, .5))), q)

    # ---------- 3 · no solo países ----------
    if 31.8 < t < 42.6:
        k = v_(t, 32.6, 41.9, .8, .8); pon("IRN", .55 * k, .008 * pop(t, 32.8, .8) * (1 - L(40.9, 41.8, t)), ORO)
        alto_("NO SOLO PAÍSES", 32.4, 34.5, px=66)
        for st, a, b, im, mk, y, txt, a2 in (("GOLE", 34.6, 37.1, "rosa", rosa, 640, "JARDÍN DE ROSAS", 35.7), ("BIMARE", 37.1, 40.7, "hosp", hospital, 640, None, 0)):
            q = vis(t, a, b, .35); duo([(st, BL), ("STÁN", OR)], 502, y + 180, 88, q, geo_=False); i = out(t, (a2 or 39.6), .4) * (1 - ss(t, b - .35, b)); f.spr(e.img(im, mk), 0, 0, 210 * li(.6, 1, min(1.1, pop(t, a2 or 39.6, .5))), i, 2, px=(502, y - 20))
        pill("JARDÍN DE ROSAS", 502, 950, 62, 35.65, 37.1, ROSA, px=1); pill("LUGAR DE ENFERMOS", 502, 950, 62, 38.3, 39.65, NEG, px=1); pill("HOSPITAL", 502, 950, 66, 39.7, 40.75, AZUL, px=1)

    # ---------- 4 · por qué tantos juntos ----------
    if 40.8 < t < 63.6:
        if t < 51.6:
            k = v_(t, 41.2, 51.3, .8, .9)
            for c in STAN: pon(c, .30 * k * (1 - .75 * L(43.0, 44.2, t)), 0, ORO, edge=.8 * k, w=2.4)
            alto_("¿POR QUÉ TANTOS JUNTOS?", 41.3, 43.0, px=52)
            m = L(43.0, 43.3, t) * (1 - L(50.4, 51.4, t))
            if m > .01: key, mk = mancha(float(np.clip((t - 43.0) / 3.6, 0, 1))); f.spr(e.img(key, mk), float(geo.inv((MX0 + MX1) / 2, .5)[0]), float(geo.inv(.5, (MY0 + MY1) / 2)[1]), (MY1 - MY0) / f.v.w, m, 0)
            pon("IRN", .5 * v_(t, 42.9, 48.0, .5, 1.2), 0, ORO, edge=.8 * v_(t, 42.9, 48.0, .5, 1.2), w=2.4)
            alto_("EL PERSA", 44.0, 47.9, OR, px=78, y=420); alto_("CULTURA Y GOBIERNO", 45.2, 47.9, px=52, y=505)
            alto_("OTRA LENGUA EN CASA", 48.1, 50.9, px=54, y=430)
            for n, (st, x, y) in enumerate((("KAZAJO", 67.5, 48.3), ("UZBEKO", 62.0, 42.6), ("KIRGUÍS", 76.2, 41.6), ("TURCOMANO", 58.2, 38.6))): pill(st, x, y, 48, 48.6 + .3 * n, 50.9, NEG)
        if t > 50.4:
            u = v_(t, 51.0, 56.0, .8, .9)
            for c in ("RUS", "UKR", "BLR", "GEO", "ARM", "AZE"): pon(c, .55 * u, 0, ROJ, edge=0)
            alto_("UNIÓN SOVIÉTICA", 51.6, 53.6, (1., .62, .55), px=68); alto_("1924 – 1936", 52.95, 58.3, BLANCO, px=92, y=440 if t > 53.4 else 540)
            for n, c in enumerate(("KAZ", "UZB", "TKM", "KGZ", "TJK")):
                a = 55.6 + .32 * n; s = L(a, a + .5, t); z = 1 - L(62.0, 63.0, t); col = tuple(li(p, q, s) for p, q in zip(ROJ, COL[c])); up = (.011 * pop(t, a, .7) + .008 * pop(t, 59.9 + .12 * n, .6)) * z
                pon(c, li(.55, .88, s) * L(51.0, 51.9, t) * z, up, col, edge=s * z, ecol=(1, 1, 1), w=2.8); pais_(c, vis(t, a + .15, 62.4, .4), 38, up + .003, lo=dict(TKM=58.6, KGZ=76.6, TJK=72.6).get(c), la=dict(TJK=37.6, KGZ=42.2).get(c))
            alto_("1991", 58.7, 62.2, OR, px=100, y=425); alto_("5 PAÍSES NUEVOS", 59.95, 62.2, px=54, y=525)

    # ---------- 5 · Pakistán ----------
    if 61.8 < t < 87.0:
        z = 1 - L(85.5, 86.6, t); k = L(62.3, 63.5, t) * z; reg = L(69.6, 70.5, t); f.dim = .78
        pon("PAK", .80 * k * (1 - reg), .008 * pop(t, 63.0, .8) * k * (1 - reg), TURQ, edge=k * (1 - reg), ecol=(1, 1, 1))
        alto_("¿Y LAS SIGLAS?", 62.2, 63.8, px=72); q = vis(t, 63.75, 69.5, .4) * (1 - .0); duo([("PAKI", BL), ("STÁN", OR)], 69.0, 29.4, 74, q, .010)
        alto_("SIN NOMBRE DE PUEBLO", 65.4, 67.2, px=54); alto_("RAHMAT ALI", 67.4, 69.7, px=74, y=420); alto_("1933", 68.4, 69.7, OR, px=100, y=530)
        IN = dict(P_PUN=71.75, P_KPK=73.1, P_CAS=75.55, P_SIN=77.7, P_BAL=79.0); SLOT = (("P_PUN", "P"), ("P_KPK", "A"), ("P_CAS", "K"), (None, "I"), ("P_SIN", "S"), ("P_BAL", "TÁN"))
        for r in REG:
            a = IN[r]; s = L(a - .1, a + .4, t); base = reg * z; act = v_(t, a - .1, a + 2.0, .4, .7); up = .010 * pop(t, a, .6) * (1 - .55 * L(a + 1.4, a + 2.2, t)) * z
            pon(r, (.16 + .72 * s) * base, up, REG[r][3] if s > .02 else (.45, .52, .60), edge=base * (.55 + .45 * s) * (0. if r == "P_CAS" else 1.), ecol=(1, 1, 1), w=2.6 + act)
        k = reg * z; f.linea("cas", BORDE, BLANCO, k * .95, w=4, dash=.014, duty=.55, halo=0, lift=.0101 * pop(t, 75.55, .6) * (1 - .55 * L(76.95, 77.75, t)) * z)
        for r, st, a, b in (("P_PUN", "PUNYAB", 72.2, 80.3), ("P_KPK", "AFGANIA", 73.45, 80.3), ("P_CAS", "CACHEMIRA", 76.6, 80.3), ("P_SIN", "SIND", 78.15, 80.3), ("P_BAL", "BALUCHISTÁN", 79.4, 80.6)): pill(st, REG[r][1], REG[r][2], 42, a, b, REG[r][3], lift=.008, d=.35)
        pill("EN DISPUTA", REG["P_CAS"][1], REG["P_CAS"][2], 34, 76.9, 80.3, NEG, lift=.008, d=.35, dy=-1.3)
        # la palabra se arma arriba, letra a letra
        T = 96; w = [max(112, an(s) * 78 + 34) for _, s in SLOT]; gap = 10; x = 502 - (sum(w) + gap * 5) / 2; Y0 = 424; jun = L(80.55, 81.2, t); viva = z * (1 - jun)
        for (r, s), q in zip(SLOT, w):
            cx = x + q / 2; x += q + gap; b = L(70.1, 70.7, t) * viva
            if b > .01: f.spr(e.img(("raya", int(q)), lambda q=q: guion(q)), 0, 0, 12, b * .9, 2, px=(cx, Y0 + 72))
            if r is None: duo([("I", BL)], cx, Y0, 84, out(t, 80.0, .4) * viva * .85, geo_=False); continue
            a = IN[r]; u = float(ss(t, a + .25, a + 1.0)); X, Y = pantalla(REG[r][1], REG[r][2] + 1.0, .01); ficha(r, li(X, cx, u), li(Y, Y0, u) - 40 * math.sin(math.pi * u), li(92, T, u) * li(.6, 1, min(1.08, pop(t, a, .4))), out(t, a, .3) * viva)
        q = jun * (1 - ss(t, 85.5, 86.1)); pk = L(81.2, 81.6, t); st = L(83.5, 84.0, t); duo([("PAK", tuple(li(1., c, round(pk)) for c in (.45, 1., .62))), ("I", BL), ("STÁN", OR if st > .5 else BL)], 502, Y0, 112, q, geo_=False)
        alto_("«PAK» = PURO", 82.0, 84.3, (.55, 1., .70), px=60, y=540); alto_("TIERRA DE LOS PUROS", 84.3, 86.1, OR, px=56, y=540)

    # ---------- 6 · Kazajistán ----------
    if 85.8 < t < 97.4:
        z = 1 - L(95.4, 96.4, t); k = L(86.3, 87.3, t) * z; up = .012 * pop(t, 86.6, .8) * (1 - L(92.2, 93.2, t)); pon("KAZ", .88 * k, up, COL["KAZ"], ecol=(1, 1, 1))
        a = vis(t, 86.7, 90.9, .4); cae = float(ss(t, 87.65, 88.4)); X, Y = pantalla(67.5, 48.3, up + .003); T = 74; w1, w2 = an("KAZAJI") * T, an("STÁN") * T; x0 = X - (w1 + w2) / 2
        duo([("KAZAJI", BL)], x0 + w1 / 2, Y, T, a, geo_=False); duo([("STÁN", OR)], x0 + w1 + w2 / 2, Y + 150 * cae ** 2, T, a * (1 - cae), geo_=False)
        alto_("2014", 88.35, 91.0, OR, px=104, y=440); alto_("UNA PROPUESTA", 90.0, 94.0, px=54, y=525)
        q = vis(t, 91.25, 94.55, .4); duo([("KAZAK YELI", BL)], 67.5, 48.3, 72, q, up + .003)
        for n, c in enumerate(("UZB", "TKM", "KGZ", "TJK", "AFG", "PAK")):
            q = v_(t, 92.45 + .1 * n, 96.2, .5, .7); pon(c, .55 * q, 0, ORO, edge=.8 * q, w=2.2); pais_(c, vis(t, 92.5 + .1 * n, 96.0, .4), 34)
        f.linea("tacha", [(55.5, 48.2), (79.5, 48.2)], (1., .28, .22), vis(t, 94.0, 94.7, .3), w=12, dash=None, fin=L(94.05, 94.4, t), halo=0); pais_("KAZ", vis(t, 94.75, 96.6, .4), 60); alto_("NUNCA SE HIZO", 94.65, 96.4, px=62, y=425)

    # ---------- 7 · hay más ----------
    if 95.4 < t < 105.6:
        k = v_(t, 96.0, 98.8, .6, .9)
        if t > 96.3:
            for c in STAN: pon(c, .55 * k, 0, ORO, edge=.8 * k, w=2.2)
        alto_("¿SOLO SIETE?", 96.6, 98.0, OR, px=80)
        for c, a, b, col, es, st, x, y, px, a0 in (("ARM", 97.95, 101.0, NARA, "ARMENIA", "HAYA", 44.9, 40.25, 82, 99.3), ("GRC", 100.7, 104.7, AZUL, "GRECIA", "YUNANI", 23.4, 38.6, 60, 101.4), ("BGR", 102.2, 104.7, VERD, "BULGARIA", "BULGARI", 25.1, 42.8, 56, 103.05)):
            k = v_(t, a, b, .6, .7); up = .012 * pop(t, a + .2, .7) * (1 - L(b - .8, b, t)); pon(c, .9 * k, up, col, edge=k * (1 - .62 * L(a0 - .2, a0 + .3, t) * (c == "GRC")), ecol=(1, 1, 1)); fin = "STÁN" if c == "ARM" else "STAN"
            pill(es, x, y, 58, a + .15, a0 + .25, NEG, lift=up); duo([(st, BL), (fin, OR)], x, y, px * li(.75, 1, min(1.08, pop(t, a0, .5))), vis(t, a0, b - .15, .35), up + .003)
        alto_("EN ARMENIO", 98.6, 100.6, px=58); alto_("EN TURCO", 101.2, 104.4, px=58)
    # ---------- 8 · ¿y tu pueblo? ----------
    if t > 103.8:
        f.noche = L(104.2, 106.0, t); f.dim = .76; k = L(104.4, 105.8, t); lat = .5 + .5 * math.sin((t - 104) * 2.2)
        for c in STAN + ["ARM", "GRC", "BGR"]: pon(c + " ", .10 * k, 0, LUZ, edge=.75 * k, w=2.2, luz=(.42 + .14 * lat) * k)
        q = vis(t, 105.2, 110.5, .5); duo([("¿", BL), ("_____", BL), ("STÁN", OR), ("?", BL)], 502, 560, 100, q, geo_=False)
    f.groups = _agrupa(G)
def hueco():
    im = Image.new("RGBA", (180, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, 172, 192], 30, fill=(10, 18, 30, 165), outline=(255, 204, 86, 255), width=8); return im
def guion(w):
    im = Image.new("RGBA", (int(w), 12), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, int(w) - 1, 11], 6, fill=(255, 255, 255, 255)); return im
def _borde():
    g = capas.zonas()["P_CAS"][1]; q = max(getattr(g, "geoms", [g]), key=lambda y: y.area); a = np.array(q.exterior.coords)[:, :2]; lo, la = geo.inv(a[:, 0], a[:, 1]); return np.c_[lo, la]
BORDE = _borde()
