"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav). Los cuatro territorios van siempre en oro; quien los reclama, en rojo."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo, capas
from caida import baja, polvo
from engine import *
from engine import _agrupa
DUR = 94.2
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
OROV, ORO, AZUL, ROJ, VERD, PIZ = (1.75, 1.18, .22), (1., .70, .16), (.02, .40, 1.25), (.88, .16, .11), (.20, .60, .34), (.34, .46, .60)
BL, OR, CEL, SAL = (.97, .96, .93), (1., .80, .40), (.66, .84, 1.), (1., .58, .50)
AFR = "DZA AGO BEN BWA BFA BDI CMR CPV CAF TCD COM COG COD CIV DJI EGY GNQ ERI SWZ ETH GAB GMB GHA GIN GNB KEN LSO LBR LBY MDG MWI MLI MRT MUS MARN MOZ NAM NER NGA RWA STP SEN SYC SLE ZAF SDS SDN SOMR SOL TZA TGO TUN UGA ZMB ZWE".split()
CUATRO = ["TRN", "KOS", "TWN", "ESH"]      # siempre en oro
MUNDO = [c for c in geo.countries() if c not in ("ATA", "_CAS", "MDA", "MAR", "ESH", "SOM", "KOS", "TWN")] + ["MDAR", "MARN", "SOL", "SOMR"]
RECO = set("CRI AFG ALB FRA SEN TUR GBR USA AUS LVA DEU EST ITA DNK LUX PER BEL POL CHE AUT IRL SWE NLD ISL SVN FIN CAN JPN MCO HUN HRV BGR LIE KOR NOR MHL BFA LTU SMR CZE LBR SLE COL BLZ MLT WSM PRT MNE MKD ARE MYS FSM PAN MDV PLW GMB SAU COM BHR JOR DOM NZL MWI MRT SWZ VUT DJI SOMR SOL HND KIR TUV QAT GNB OMN AND GIN NER BEN LCA GAB CIV KWT GHA HTI BRN TCD TLS FJI KNA PAK TZA GUY YEM EGY THA LBY TON LSO SLV ATG SGP BGD BRB ISR KEN SDN SYR BHS IMN JEY GGY FRO ALA GRL SJM".split())      # reconocen a Kosovo (lista de Wikipedia, dic. 2026)
SINK = set(MUNDO) - RECO
TIR, BERN, MOSC, PRIS, TAIP, VATI, SAHA = (29.64, 46.84), (-3.688, 40.453), (37.62, 55.75), (21.17, 42.66), (121.0, 23.75), (12.45, 41.90), (-12.9, 24.6)
LUGAR = [((29.6, 47.2), "TRANSNISTRIA"), ((20.9, 42.6), "KOSOVO"), ((121., 23.7), "TAIWÁN"), ((-13., 24.6), "SÁHARA OCCIDENTAL")]
CAM = Cam([
 (-.6, 29.35, 47.25, 5.4, 10, 0), (.5, 29.35, 47.25, 5.0, 12, 0, "l"), (2.4, 10.2, 44.5, 52, 0, 0), (3.7, 10.2, 44.5, 51, 0, 0, "l"), (5.2, 29.4, 47.2, 5.0, 14, 0), (7.0, 29.4, 47.2, 4.7, 18, 0, "l"),
 (8.9, 29.3, 47.2, 8.2, 8, 0), (11.8, 29.3, 47.2, 7.8, 10, 0, "l"), (13.2, 29.45, 47.05, 4.3, 14, 0), (15.6, 29.5, 47.0, 3.9, 22, 0, "l"), (17.6, 40, 54, 84, 0, 0), (20.6, 41, 54, 79, 0, 0, "l"),
 (22.5, 20.9, 42.6, 5.4, 10, 0), (23.4, 20.9, 42.6, 5.1, 14, 0, "l"), (25.0, 13.5, 50, 42, 0, 0), (26.0, 13.5, 50, 40.5, 0, 0, "l"), (27.7, 20.8, 43.6, 10.4, 8, 0), (31.4, 20.8, 43.6, 9.8, 14, 0, "l"),
 (33.0, -3.4, 40.2, 17.5, 0, 0), (34.5, -3.4, 40.2, 17, 4, 0, "l"), (35.8, -.5, 42.0, 10.2, 8, 0), (36.8, -.6, 42.0, 9.8, 10, 0, "l"), (38.8, 121, 23.8, 9, 10, 0), (39.6, 121, 23.8, 8.7, 12, 0, "l"), (41.2, 115.5, 28, 60, 0, 0), (43.7, 114.5, 29, 57, 0, 0, "l"),
 (45.4, 65, 25, 152, 0, 0), (46.8, 65, 25, 150, 0, 0, "l"), (48.8, 121, 23.8, 9, 8, 0), (51.0, 121, 23.8, 8.4, 14, 0, "l"), (53.3, -12.9, 24.5, 19.5, 6, 0), (57.0, -12.9, 24.5, 18, 12, 0, "l"), (65.7, -12.9, 24.5, 16.6, 18, 0, "l"),
 (67.1, -10, 27.6, 27, 4, 0), (68.1, -10, 27.6, 26.4, 6, 0, "l"), (69.9, 18.5, 4, 96, 0, 0), (71.4, 19, 4, 93, 0, 0, "l"), (72.6, 46, 9.0, 20, 6, 0), (73.5, 46, 9.0, 19.2, 8, 0, "l"), (75.4, 52.5, 30, 190, 0, 0), (78.0, 52.5, 30, 188, 0, 0, "l"),
 (79.6, 29.4, 47.2, 5.6, 6, 0), (85.3, 29.4, 47.2, 5.0, 16, 0, "l"), (87.0, 29.4, 47.2, 7.4, 10, 0), (89.4, 29.4, 47.2, 7.0, 14, 0, "l"), (91.2, 52.5, 30, 190, 0, 0), (95.0, 52.5, 30, 187, 0, 0, "l")])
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
CORTES = _cortes(); Z = capas.zonas(); BORDE = Z["_trn"]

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

def _curva(a, b, h, n=70): return [(li(a[0], b[0], u), li(a[1], b[1], u) + h * math.sin(math.pi * u)) for u in np.linspace(0, 1, n)]
MAD, MOS = _curva(TIR, BERN, 5), _curva(MOSC, (29.5, 47.2), 0)
DOCE = [(-88.8, 17.2), (-90.5, 14.6), (-57.6, -25.3), (-72.3, 18.5), (-62.7, 17.3), (-61., 13.9), (-61.2, 13.2), (31.4, -26.5), VATI, (134.5, 7.4), (171.2, 7.1), (179.2, -8.5)]      # Belice, Guatemala, Paraguay, Haití, San Cristóbal, Santa Lucía, San Vicente, Esuatini, Vaticano, Palaos, Marshall, Tuvalu
HILOS = [_curva(p, TAIP, 9 if p[1] > 0 else -5) for p in DOCE]
CHIPS = [_curva(TAIP, p, h) for p, h in (((139.7, 35.7), 3), ((126.9, 37.5), 2), ((103.8, 1.35), -2), ((77.2, 28.6), 5), ((151.2, -33.9), -3), ((90, 62), 6), ((175, 45), 8), ((72, 8), 3), ((165, 12), 4), ((106, 52), 4))]
g_ = np.random.default_rng(5); GENTE = [(29.63, 46.84, 1.), (29.48, 46.82, .8), (28.99, 47.77, .7), (29.16, 47.26, .6), (28.70, 48.0, .45), (29.63, 47.12, .4), (29.30, 47.15, .4), (28.86, 47.90, .4), (29.80, 46.65, .45), (29.02, 47.55, .35)]      # ciudades de Transnistria
VOTOS = [(-13.0, 27.2), (-11.68, 26.74), (-14.2, 26.0), (-15.4, 23.9), (-12.7, 25.5), (-13.9, 24.8), (-10.4, 27.1), (-9.5, 26.7), (-14.9, 22.7), (-13.6, 23.6), (-15.9, 21.9), (-14.2, 21.9), (-12.6, 26.4), (-12.8, 24.4)]
FUERA_ = [_curva((29.75, 47.0), p, h) for p, h in (((32.6, 48.3), .3), ((26.0, 46.0), .4), ((27.0, 48.9), .4), ((31.6, 45.6), .3))]

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .80, .12; f.fade = L(-.2, .0, t) * (1 - L(93.65, 94.15, t)); G = {}; CAJAS.clear(); polvo(f, t, CAM); v = f.v
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2):
        for c in (who.split() if isinstance(who, str) else who):
            if k > .004 or (edge or 0) > .01:
                o = G.get(c); G[c] = g = dict(k=max(k, .003), lift=lift, col=col, ecol=ecol or mez(col, (1, 1, 1), .45), edge=k if edge is None else edge, wpx=w, on=min(1., max(k, .003)))
                if o: q = g["k"] / (g["k"] + o["k"]); g.update(k=max(g["k"], o["k"]), edge=max(g["edge"], o["edge"]), lift=max(lift, o["lift"]), on=max(g["on"], o["on"]), col=mez(o["col"], g["col"], q), ecol=mez(o["ecol"], g["ecol"], q), wpx=li(o["wpx"], w, q))      # dos escenas a la vez: se funden
    def xy(lo, la, lift=0.): p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); return (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H
    def duo(partes, x, y, px, k, lift=0., geo_=True, dy=0., caja=True):
        if k < .01: return
        X, Y = xy(x, y, lift) if geo_ else (x, y); w = an("".join(s for s, _ in partes)) * px; Y += dy * px; caja and CAJAS.append(("".join(s for s, _ in partes), X - w / 2, Y - px * .40, X + w / 2, Y + px * .40, k)); f.spr(e.img(("duo", tuple(partes)), _duo(partes)), 0, 0, px * 1.9, k, 2, px=(X, Y))
    def pill(st, lo, la, px, a, b, col=BL, lift=0., d=.4, dy=0.): duo([(st, col)], lo, la, px, vis(t, a, b, d), lift, dy=dy)
    def alto_(st, a, b, col=BL, y=430, px=100, d=.45): duo([(st, col)], 502, y + 10 * (1 - out(t, a, d)), px, vis(t, a, b, d), geo_=False)
    def raya(key, P, a, ini=0., fin=1., w=6., col=ORO, dash=None, lift=0., halo=True):
        if a < .01 or fin <= ini + 1e-4: return
        halo and f.linea(key, P, tuple(q * .9 for q in col), a, w=w, dash=None, ini=ini, fin=fin, halo=2, lift=lift); f.linea(key, P, mez(col, (1, 1, 1), .35), a, w=w, dash=dash, duty=.58, ini=ini, fin=fin, halo=0, lift=lift)
    def luz(lo, la, a, px=150, col=(1., .93, .72)): f.spr(e.img("luz", _luz), lo, la, px, a, 1, col)
    def aro(lo, la, a0, px=260, col=BL, d=1.1):
        u = (t - a0) / d
        if 0 < u < 1: f.spr(e.img("aro", _aro), lo, la, px * (.15 + .85 * (1 - (1 - u) ** 2)), (1 - u) ** 1.2 * .95, 1, col)
    def punto_(P, a, col, px=26): luz(*P, a, px * 5, col); f.spr(e.img("punto", punto), *P, px, a, 1, mez(col, (1, 1, 1), .6))

    # ---------- 1 · le ganó al Madrid, y no existe ----------
    if t < 7.6:
        z = 1 - L(5.0, 5.8, t); m = L(1.0, 1.9, t); pon(MUNDO, .16 * z * m, 0, PIZ, edge=.60 * z * L(-.2, .6, t), w=1.7); up = .016 * pop(t, 5.05, .6) * baja(t, 6.4); no = L(6.38, 7.0, t); pon("TRN", .92 * (1 - .9 * no) * (1 - L(7.0, 7.6, t) * 0), up, OROV, edge=1 - .55 * no, w=3.4)
        r = L(1.75, 2.9, t); q = 1 - L(4.1, 4.8, t); luz(*TIR, .9 * q, 170); raya("mad", MAD, q, 0, max(.001, r), 6, ORO); punto_(BERN, L(2.75, 2.95, t) * q, OR, 30); aro(*BERN, 2.85, 420, OR); aro(*BERN, 3.2, 420, OR); pon("ESP", .55 * L(2.75, 3.1, t) * q, 0, PIZ, edge=.8 * q * L(2.75, 3.1, t), w=2.2)
        pill("MADRID", BERN[0], BERN[1], 66, 2.9, 4.35, dy=1.05)
    # ---------- 2 · Transnistria ----------
    if 6.6 < t < 23.4:
        k = L(7.3, 8.0, t); z = 1 - L(20.7, 21.7, t); pon("TRN", li(.10, .88, k) * (1 - .35 * L(21.0, 22.0, t)) * (1 - L(22.6, 23.3, t)), 0, OROV, edge=li(.45, 1, k) * (1 - L(22.6, 23.3, t)), w=3.2); m = L(10.4, 10.8, t); u = L(11.1, 11.5, t); q = 1 - L(12.4, 13.3, t)
        pon("MDAR", .50 * m * q, 0, AZUL, edge=.7 * m * q, w=2.4); pon("UKR", .42 * u * q, 0, VERD, edge=.7 * u * q, w=2.4); pill("MOLDAVIA", 28.05, 46.85, 60, 10.45, 12.7); pill("UCRANIA", 30.75, 47.75, 60, 11.2, 12.7); pill("TRANSNISTRIA", 29.4, 48.62, 88, 7.75, 10.2)
        a = vis(t, 13.0, 15.9, .5); punto_(TIR, a, OR, 26); aro(*TIR, 13.1, 300, OR); pill("TIRASPOL", TIR[0], TIR[1], 62, 13.2, 15.7, dy=1.1)
        w_ = L(16.0, 16.9, t) * z; ru = L(19.15, 19.6, t); pon([c for c in MUNDO if c != "RUS"], .30 * w_, 0, PIZ, edge=.70 * w_, w=1.6); pon("RUS", li(.30, .78, ru) * w_, 0, mez(PIZ, ROJ, ru), edge=li(.70, 1, ru) * w_, w=li(1.6, 2.8, ru)); luz(29.5, 47.2, w_ * (.55 + .3 * math.sin(t * 4)), 200, (1., .80, .42)); pill("RUSIA", 52, 58.5, 104, 19.25, 20.7)
        s_ = v_(t, 20.05, 21.2, .25, .5); raya("mos", MOS, s_, 0, L(19.9, 20.45, t), 5, ROJ); [aro(29.5, 47.2, b, 300, SAL) for b in (20.35, 20.7)]
    # ---------- 3 · Kosovo ----------
    if 20.9 < t < 37.9:
        k = L(21.6, 22.5, t); la = .5 + .5 * math.sin((t - 26) * 5); f_ = v_(t, 26.0, 28.6, .4, .5); z = 1 - L(33.4, 34.4, t); pon("KOS", .90 * k * z, 0, OROV, edge=k * z, w=3.2); pill("KOSOVO", 20.9, 42.62, 92, 22.55, 24.0)
        e_ = L(23.6, 24.4, t) * (1 - L(27.0, 28.0, t)); si = [c for c in MUNDO if c not in SINK]; pon(si, .62 * e_ * L(23.75, 24.7, t), 0, VERD, edge=.8 * e_, ecol=(.75, .95, .80), w=1.8); pon([c for c in MUNDO if c in SINK and c != "SRB"], .24 * e_, 0, PIZ, edge=.45 * e_, w=1.5); luz(*PRIS, e_ * .8, 190)
        alto_("+100", 23.75, 26.1, (.76, .96, .82), y=455, px=190); [aro(*PRIS, b, 420, OR, 1.3) for b in (26.75, 27.35, 27.95)]
        s_ = L(28.9, 29.5, t) * (1 - L(31.6, 32.5, t)); pon("SRB", max(.24 * e_, .78 * s_), 0, mez(PIZ, ROJ, L(28.6, 29.2, t)), edge=max(.45 * e_, .9 * s_), w=2.8); pill("SERBIA", 20.75, 44.35, 92, 29.05, 31.3); pill("KOSOVO", 20.9, 42.62, 56, 28.2, 31.5)
        a = L(32.0, 32.8, t) * (1 - L(36.9, 37.7, t)); c_ = L(35.5, 36.0, t); pon("ESP", li(.72, .30, c_) * a, 0, ROJ, edge=.9 * a, w=2.8); pill("ESPAÑA", -3.7, 39.7, 100, 32.6, 34.7); u, w_ = L(35.65, 36.25, t) * a, L(36.4, 36.95, t) * a; pon("CAT", .85 * u, 0, (1.8, 1.05, .22), edge=u, w=2.8); pon("EUS", .85 * w_, 0, (.35, 1.45, .60), edge=w_, w=2.8)
        pill("CATALUÑA", 1.5, 41.55, 66, 35.8, 37.5); pill("EUSKADI", -2.6, 43.75, 62, 36.55, 37.5)
    # ---------- 4 · Taiwán ----------
    if 36.9 < t < 52.6:
        k = L(37.5, 38.4, t); z = 1 - L(51.2, 52.3, t); ch = L(42.55, 43.1, t) * (1 - L(44.0, 44.9, t)); g = L(50.2, 50.6, t); pon("TWN", li(.92, .60, g) * k * z, 0, mez(OROV, PIZ, g * .85), edge=k * z, w=3.2); pill("TAIWÁN", 121.05, 23.7, 92, 38.3, 39.9, dy=2.35); luz(*TAIP, L(39.8, 40.6, t) * (1 - L(47.2, 48.2, t)) * .85, 210)
        c_ = L(39.6, 40.4, t) * (1 - L(42.6, 43.4, t))
        for n, P in enumerate(CHIPS):
            raya(("chip", n), P, .75 * c_, 0, max(.001, L(39.8 + .06 * n, 41.4 + .06 * n, t)), 4, OR, halo=False)
            for m in range(2): u = ((t - 39.9) * .42 + n * .137 + m * .5) % 1; q = u * (len(P) - 1); a, b = P[int(q)], P[min(len(P) - 1, int(q) + 1)]; luz(li(a[0], b[0], q % 1), li(a[1], b[1], q % 1), c_ * L(40.4, 41.2, t) * min(1, u * 8, (1 - u) * 8), 60, (1., .90, .62))
        alto_("90 %", 39.75, 42.5, OR, y=455, px=190); pon("CHN", .74 * ch, 0, ROJ, edge=ch, w=2.6); pill("CHINA", 104, 34.5, 104, 42.65, 44.2)
        h_ = L(44.0, 44.5, t) * (1 - L(47.3, 48.2, t)); w_ = L(44.3, 45.2, t) * (1 - L(47.3, 48.2, t)); pon([c for c in MUNDO if c != "CHN"], .16 * w_, 0, PIZ, edge=.42 * w_, w=1.5); pon("CHN", .16 * w_, 0, PIZ, edge=.42 * w_, w=1.5); va = L(45.75, 46.1, t)
        for n, P in enumerate(HILOS): raya(("hilo", n), P, h_ * (li(.85, .30, va) if n != 8 else 1), 0, max(.001, L(44.1 + .05 * n, 45.4 + .05 * n, t)), 6 if n == 8 else 4, ORO, halo=n == 8); luz(*DOCE[n], h_ * L(44.1 + .05 * n, 44.4 + .05 * n, t) * .8, 90)
        alto_("12", 44.15, 45.85, OR, y=455, px=190); aro(*VATI, 45.85, 420, OR); aro(*VATI, 46.2, 420, OR); luz(*VATI, h_ * va, 200); pill("VATICANO", VATI[0] + 22, VATI[1], 60, 45.9, 47.2, dy=-1.1)
        pill("TAIWÁN", 121.05, 23.7, 92, 48.1, 49.9, dy=2.35); pill("CHINA TAIPÉI", 121.05, 23.7, 92, 50.35, 51.7, (.78, .84, .90), dy=2.35)
    # ---------- 5 · Sáhara Occidental ----------
    if 51.4 < t < 74.6:
        k = L(52.0, 53.0, t); up = .014 * pop(t, 57.4, .8) * baja(t, 65.25); no = L(65.2, 65.6, t); ma = L(66.15, 66.8, t); z = 1 - L(73.6, 74.4, t); ua = L(68.3, 69.2, t)
        pa = L(65.9, 66.3, t); kk = li(.95, .66, no * (1 - pa)) * k; pon("ESH", kk * (1 - pa), up, ORO, edge=k * (1 - pa), w=3.); w1 = mez(mez(ORO, ROJ, ma), ORO, L(68.4, 69.0, t))      # el muro solo aparece al hablar de Marruecos
        pon("ESHW", .90 * k * z * pa, 0, w1, edge=.7 * k * z * pa * (1 - L(68.4, 69.0, t)), w=2.8); pon("ESHE", .90 * k * z * pa, 0, ORO, edge=.7 * k * z * pa * (1 - L(68.4, 69.0, t)), w=2.8); pon("MARN", .78 * ma * (1 - L(68.2, 69.0, t)), 0, ROJ, edge=ma * (1 - L(68.2, 69.0, t)), w=2.8)
        pill("SÁHARA OCCIDENTAL", -12.9, 24.3, 76, 53.2, 57.3); pill("MARRUECOS", -6.6, 31.6, 84, 66.55, 68.25); alto_("1991", 54.95, 57.6, y=440, px=150); [aro(*SAHA, b, 620, CEL, 1.4) for b in (56.4, 56.95, 57.5)]
        for n, p in enumerate(VOTOS): a = L(57.95 + .06 * n, 58.25 + .06 * n, t) * (1 - L(65.0, 65.35, t)); punto_(p, a * (.75 + .25 * math.sin(t * 3 + n * 1.7)), CEL, 20)
        an_ = int(round(1991 + 35 * float(np.clip((t - 59.75) / 4.4, 0, 1))))
        for n, c in enumerate(str(an_)): duo([(c, SAL if t > 65.2 else BL)], 502 + (n - 1.5) * 76, 440, 150, vis(t, 59.55, 66.1, .4), geo_=False, caja=False)
        a = ua * (1 - L(72.6, 73.5, t)); so = L(71.7, 72.4, t); pon([c for c in AFR if c != "SOL"], .46 * a * li(1, .55, so), 0, VERD, edge=.75 * a, ecol=(.75, .92, .80), w=1.8); s_ = L(73.4, 74.4, t); pon("SOL", max(.46 * a * (1 - so), .85 * so) * (1 - s_), 0, mez(VERD, ROJ, so), edge=max(.75 * a, so) * (1 - s_), w=li(1.8, 3., so)); luz(*SAHA, a * .55, 210); alto_("UNIÓN AFRICANA", 69.6, 72.0, (.72, .94, .78), y=420, px=80); pill("SOMALILANDIA", 46.0, 9.45, 62, 72.4, 74.0)
    # ---------- 6 · ¿quién decide? ----------
    if 73.2 < t < 80.0:
        k = L(73.6, 74.8, t) * (1 - L(78.4, 79.4, t)); la = .5 + .5 * math.sin((t - 74) * 4); pon(MUNDO, .30 * k, 0, (.42, .56, .74), edge=.8 * k, w=1.5); pon(CUATRO, 1.0 * k, 0, OROV, edge=k, w=2.4)
        for (p, _), n in zip(LUGAR, range(4)): luz(*p, k * (.45 + .35 * la), 150, (1., .82, .45)); aro(*p, 74.6 + .2 * n, 260, OR)
        alto_("1933", 77.1, 79.0, OR, y=440, px=150)
    if 78.2 < t < 91.0:      # población, territorio, gobierno, trato con otros: se dibujan en Transnistria según se nombran
        z = 1 - L(89.7, 90.6, t); te = L(80.15, 81.1, t); re = L(83.75, 84.6, t); ro = L(88.8, 89.2, t); pon("TRN", li(.10, .90, re) * L(78.4, 79.2, t) * z, 0, OROV, edge=.30 * z * L(78.4, 79.2, t), w=2.); raya("borde", BORDE, te * z, 0, max(.001, te), 4.5, (1., .86, .50))
        pb = L(79.4, 79.9, t) * z
        for n, (lo, la, s_) in enumerate(GENTE): luz(lo, la, L(79.45 + .05 * n, 79.8 + .05 * n, t) * z * (.9 - .45 * re), 60 + 110 * s_, (1., .90, .66))
        g = L(80.85, 81.2, t); punto_(TIR, g * z, OR, 32); aro(*TIR, 80.95, 380, OR); aro(*TIR, 81.25, 380, OR)
        for n, P in enumerate(FUERA_):
            a = L(81.6 + .1 * n, 82.8 + .1 * n, t); raya(("fuera", n), P, z * (1 - L(86.3, 87.0, t)), 0, max(.001, a), 5, CEL); b = L(87.4 + .08 * n, 88.5 + .08 * n, t); raya(("vuelve", n), P, z * (1 - .25 * ro * (.5 + .5 * math.sin(t * 11))), 0, max(.001, .30 * b), 6, mez(CEL, (1., .30, .24), ro))      # el pasaporte no pasa de la frontera
            m = int(.30 * (len(P) - 1)); punto_(P[m], ro * z, (1., .36, .28), 22)
    # ---------- 7 · ¿cuál? ----------
    if t > 89.6:
        k = L(89.8, 90.8, t); pon(MUNDO, .22 * k, 0, PIZ, edge=.6 * k, w=1.5); pon(CUATRO, 1.0 * k, 0, OROV, edge=k, w=2.4)
        for n, (p, st) in enumerate(LUGAR):
            la = .5 + .5 * math.sin((t - 90) * 4 - n * 1.5); a = L(90.3 + .15 * n, 90.7 + .15 * n, t); luz(*p, a * (.6 + .4 * la), 230, (1., .82, .45)); aro(*p, 90.4 + .15 * n, 280, OR)
            dx, dy = ((15, -1.15), (-1, 1.2), (-13, 1.3), (34, 1.4))[n]; pill(st, p[0] + dx, p[1], 56, 90.9 + .15 * n, 96, OR, dy=dy)
    f.groups = _agrupa(G)
