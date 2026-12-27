"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav). Somalilandia va siempre en oro; Somalia, en azul."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo, capas
from caida import baja, polvo, GANCHO, DG
from engine import *
from engine import _agrupa
DUR = 94.2 + DG
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
ORO, AZUL, ROJ, VERD, PIZ, BRIT = (1., .70, .16), (.02, .40, 1.25), (.88, .16, .11), (.20, .60, .34), (.34, .46, .60), (.80, .36, .42)
BL, OR, CEL, SAL = (.97, .96, .93), (1., .80, .40), (.66, .84, 1.), (1., .58, .50)
AFR = "DZA AGO BEN BWA BFA BDI CMR CPV CAF TCD COM COG COD CIV DJI EGY GNQ ERI SWZ ETH GAB GMB GHA GIN GNB KEN LSO LBR LBY MDG MWI MLI MRT MUS MAR MOZ NAM NER NGA RWA ESH STP SEN SYC SLE ZAF SDS SDN TZA TGO TUN UGA ZMB ZWE".split()
MUNDO = [c for c in geo.countries() if c not in ("ATA", "_CAS", "SOM", "ISR")]
HARG, JERU, ANOD, WASH, BAB = (44.065, 9.560), (35.22, 31.775), (47.36, 8.477), (-77.03, 38.90), (43.33, 12.57)
CAM_ = [
 (-.6, 43, 11, 78, 0, 0), (1.3, 43.5, 10.5, 72, 0, 0, "l"), (3.0, 46.2, 8.0, 25, 8, 0), (4.0, 46.2, 8.0, 24, 10, 0, "l"), (5.3, 45.9, 9.7, 10.6, 16, 0), (8.6, 45.9, 9.7, 9.8, 22, 0, "l"),
 (10.6, 42, 17, 108, 0, 0), (13.65, 42, 17, 98.7, 0, 0, "l"), (15.4, 45.9, 9.7, 11.515, 8.57, 0), (22.0, 45.9, 9.7, 10.2, 18, 0, "l"), (23.7, 46.2, 6.6, 24, 8, 0), (26.6, 46.2, 6.6, 23, 10, 0, "l"),
 (28.9, 44.2, 9.60, 4.6, 10, 0), (32.3, 44.15, 9.57, 4.0, 20, 0, "l"), (34.2, 45.9, 9.7, 11.0, 12, 0), (38.4, 45.9, 9.7, 10.2, 20, 0, "l"), (40.4, 42, 22, 104, 0, 0), (45.2, 42, 23, 96, 0, 0, "l"),
 (47.4, 47.3, 13.3, 18.5, 12, 0), (50.6, 47.3, 13.3, 17.6, 18, 0, "l"), (52.0, 43.6, 12.9, 8.6, 12, 0), (52.9, 43.5, 12.9, 8.2, 16, 0, "l"), (54.3, 46.2, 5.5, 24, 8, 0), (55.5, 46.2, 5.5, 23.4, 10, 0, "l"),
 (57.2, 20, 1.5, 95, 0, 0), (60.7, 21, 1.5, 90, 0, 0, "l"), (62.4, 45.9, 9.7, 10.8, 10, 0), (66.0, 45.9, 9.7, 10.0, 20, 0, "l"), (68.6, 47.3, 9.1, 7.6, 12, 0), (73.9, 47.3, 9.0, 6.8, 20, 0, "l"),
 (75.9, 35.2, 31.7, 9.5, 8, 0), (77.1, 35.2, 31.7, 9.0, 12, 0, "l"), (78.8, 45.2, 9.7, 10.4, 10, 0), (80.2, 45.2, 9.7, 10.0, 14, 0, "l"), (81.8, -96, 39, 72, 0, 0), (83.2, -95.5, 39, 68, 0, 0, "l"), (84.7, -24, 24, 170, 0, 0), (85.8, -24, 24, 167, 0, 0, "l"),
 (87.6, 30, 17, 122, 0, 0), (90.4, 32, 17, 116, 0, 0, "l"), (92.0, 45.9, 9.6, 13.4, 8, 0), (95.0, 45.9, 9.6, 12.2, 14, 0, "l")]
CAM = Cam(CAM_)
if GANCHO: CAM = Cam([(-.6, 45.9, 9.5, 14.2, 6, 0), (1.55, 45.9, 9.5, 13.4, 9, 0, "l"), (2.9, 46.3, 7.6, 22.5, 6, 0), (4.95, 46.3, 7.7, 21.2, 9, 0, "l")] + [(q[0] + DG, *q[1:]) for q in CAM_ if q[0] > 5])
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
CORTES = _cortes(); Z = capas.zonas(); DIV, BORDE = Z["_div"], Z["_borde"]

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

# ---------- el este que no controla: mancha de bordes difuminados, recortada por la frontera ----------
EX0, EX1, EY0, EY1 = 46.0, 49.2, 7.8, 11.7
def _este(col):
    def mk():
        n = 420; m = int(n * (geo.my(EY0) - geo.my(EY1)) / (geo.mx(EX1) - geo.mx(EX0))); P = lambda a: np.int32(np.c_[(geo.mx(a[:, 0]) - geo.mx(EX0)) / (geo.mx(EX1) - geo.mx(EX0)) * n, (geo.my(a[:, 1]) - geo.my(EY1)) / (geo.my(EY0) - geo.my(EY1)) * m]); A = np.zeros((m, n), np.uint8); B = A.copy()
        cv2.fillPoly(A, [P(np.array([(46.35, 7.6), (46.5, 8.25), (46.95, 8.75), (47.25, 9.15), (47.7, 9.6), (47.95, 10.3), (48.15, 11.0), (48.2, 11.9), (49.6, 11.9), (49.6, 7.6)]))], 255); cv2.fillPoly(B, [P(BORDE)], 255)
        a = cv2.GaussianBlur(cv2.copyMakeBorder(A, 80, 80, 80, 80, cv2.BORDER_REPLICATE), (0, 0), 20)[80:-80, 80:-80] / 255. * cv2.GaussianBlur(B, (0, 0), 1.2) / 255.
        return Image.fromarray((np.dstack([*(np.full_like(a, c) for c in col), a * .80]) * 255).astype(np.uint8), "RGBA")
    return mk
def _curva(a, b, h, n=70): return [(li(a[0], b[0], u), li(a[1], b[1], u) + h * math.sin(math.pi * u)) for u in np.linspace(0, 1, n)]
LAZO, ATL = _curva(JERU, HARG, 0), _curva(WASH, HARG, 17)
ROJO = [(37.9, 23.8), (37.7, 22.4), (38.7, 19.8), (40.6, 16.9), (42.2, 14.3), (43.0, 13.1), (43.31, 12.58), (43.75, 12.2), (45.5, 12.0), (48.5, 12.5), (52, 13.2)]
def _spl(P, n=14):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False): r.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(r + [P[-1]])
ROJO = _spl(ROJO)
_c = {c: geo.countries()[c][3].representative_point() for c in AFR}; _s = (float(geo.mx(46)), float(geo.my(9.7))); DIST_ = {c: math.hypot(p.x - _s[0], p.y - _s[1]) for c, p in _c.items()}; _o = sorted(AFR, key=DIST_.get); ONDA = {c: i * 8 // len(_o) for i, c in enumerate(_o)}      # ocho oleadas, de cerca a lejos

def pinta(f, t):
    tn, t = t, t - DG; e = f.e; f.borders = 0.; f.dim, f.desat = .80, .12; f.fade = L(-.2, .0, tn) * (1 - L(93.65, 94.15, t)); G = {}; CAJAS.clear(); polvo(f, tn, CAM); v = f.v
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

    # ---------- 1 · ¿uno más? ----------
    if GANCHO and tn < 6.9:      # el error: unirse a Somalia al quinto día; después, treinta y cinco años intentando salir
        ab = L(1.0, 1.42, tn); fin = L(5.7, 6.5, tn); q = 1 - L(5.8, 6.7, tn); sr = L(.92, 1.35, tn) * q; pon([c for c in MUNDO if c != "YEM"], 0, 0, PIZ, edge=.42 * q, w=1.6)
        la = math.sin(math.pi * min(1., max(0., (tn - 3.15) / .76))) ** 2 + math.sin(math.pi * min(1., max(0., (tn - 3.95) / .76))) ** 2 + math.sin(math.pi * min(1., max(0., (tn - 4.75) / .76))) ** 2; g = max(1 - ab, .88 * la, fin)      # tres intentos: se enciende, sube un poco y vuelve a hundirse
        pon("SOMR", .86 * sr, 0, AZUL, edge=.9 * sr, w=2.8); pon("SOL", li(.92, .82, fin), .016 * baja(tn, 1.24) + .009 * la * q, mez(AZUL, ORO, g), edge=.9 * max(g, .25), w=3.4)
        d = min(5, 1 + int(max(0., tn - .06) / .2)); duo([(f"DÍA {d}", OR)], 502, 432, 160 * (1 + .10 * math.exp(-max(0., tn - .86) * 7) * (tn > .86)), 1 - L(2.55, 2.85, tn), geo_=False, caja=False)
        an_ = int(round(1991 + 35 * float(np.clip((tn - 3.1) / 1.75, 0, 1))))
        for n, c in enumerate(str(an_)): duo([(c, BL)], 502 + (n - 1.5) * 81, 432, 160, vis(tn, 2.95, 5.75, .35), geo_=False, caja=False)
        pill("SOMALILANDIA", 45.95, 9.45, 92, 4.95, 8.75)
    elif t < 9.9:
        z = 1 - L(2.0, 3.2, t); pon(MUNDO, .30 * z * L(-.2, .6, t), 0, PIZ, edge=.75 * z, w=1.7); u = L(2.45, 3.2, t); q = 1 - L(4.7, 5.4, t)
        pon("SOMR", li(.30 * z, 1., u) * q, 0, mez(PIZ, AZUL, u), edge=li(.75 * z, .9, u) * q, w=li(1.7, 2.8, u)); s = L(2.75, 3.1, t); no = L(3.95, 4.3, t); si = L(4.75, 5.3, t); m = max(s * (1 - no), si)
        up = .016 * pop(t, 2.8, .55) * baja(t, 4.15); pon("SOL", max(li(.30 * z, .62, u) * q, .82 * m) * (1 - L(9.0, 9.9, t)), up, mez(mez(PIZ, AZUL, u), ORO, m), edge=li(.75 * z, .9, u) * (1 - L(9.0, 9.9, t)), w=li(1.7, 3.4, u))
        a = 1 - L(4.25, 4.6, t); duo([("195", BL)], 502, 470, 210, out(t, .75, .4) * (1 - L(2.75, 2.95, t)), geo_=False); duo([("196", OR)], 502, 470, 210 * li(1.12, 1, out(t, 2.9, .4)), L(2.85, 3.05, t) * (1 - L(3.5, 3.6, t)), geo_=False); duo([("¿196?", OR)], 502, 470, 210, L(3.5, 3.6, t) * a, geo_=False)
        pill("SOMALILANDIA", 45.95, 9.45, 92, 4.95, 8.75)
        punto_(HARG, vis(t, 6.2, 8.8, .5), OR, 20)
    # ---------- 2 · 193 y solo uno ----------
    if 8.7 < t < 14.9:
        k = L(9.0, 10.2, t) * (1 - L(13.7, 14.6, t)); u = L(11.5, 12.2, t); pon(MUNDO + ["SOMR"], .42 * k * li(1, .45, u), 0, mez((.42, .56, .74), PIZ, u), edge=.85 * k * li(1, .35, u), w=1.6); i = L(12.75, 13.05, t); pon("ISR", li(.42 * k * li(1, .45, u), .95 * k, i), 0, mez(PIZ, (1., .92, .70), i), edge=.9 * k, w=li(1.6, 2.6, i)); pon("SOL", .9 * k, 0, ORO, w=2.2)
        duo([("193", BL)], 502, 470, 190, vis(t, 9.45, 11.6, .4), geo_=False); luz(*JERU, i * k * .9, 210); aro(*JERU, 12.85, 300, OR); aro(*JERU, 13.25, 300, OR); raya("lazo", LAZO, i * k, 0, L(12.95, 13.6, t), 5, ORO); pill("ISRAEL", 35.0, 38.2, 62, 12.8, 14.1)
    # ---------- 3 · cinco días de 1960 ----------
    if 13.9 < t < 27.6:
        z = 1 - L(26.5, 27.4, t); k = L(14.2, 15.2, t) * z; ind = L(20.65, 21.3, t); un = L(25.3, 26.0, t); col = mez(mez(ORO, BRIT, L(18.0, 18.9, t)), ORO, ind); sr = L(22.4, 23.3, t)
        pon("SOL", li(.82, 1.1, un) * k, 0, mez(col, AZUL, un), edge=k * li(1, .45, un), w=3.2); pon("SOMR", li(.82, 1.1, un) * sr * z, 0, mez(VERD, AZUL, un), edge=sr * z * .9, w=2.8)
        pill("PROTECTORADO BRITÁNICO", 45.95, 9.5, 62, 18.9, 20.75, dy=0.); pill("SOMALIA ITALIANA", 45.3, 4.3, 58, 24.6, 26.2)
        for n, d in enumerate(("26", "27", "28", "29", "30")):      # los cinco días, uno a uno
            q = vis(t, 16.7 + .05 * n, 23.3, .35); on = L(16.95 + .19 * n, 17.15 + .19 * n, t); x = 502 + (n - 2) * 136; q > .01 and duo([(d, mez((.55, .60, .66), OR, round(on * 6) / 6))], x, 500, 104 * (1 + .10 * math.sin(math.pi * on)), q, geo_=False)
        alto_("JUNIO DE 1960", 16.7, 23.3, y=400, px=62); alto_("1 DE JULIO", 23.4, 26.3, CEL, y=430, px=92)
    # ---------- 4 · Hargeisa, 1988 ----------
    if 26.6 < t < 39.6:
        no = L(27.3, 28.6, t) * (1 - L(32.8, 34.0, t)); f.dim = li(.80, .50, no); f.desat = li(.12, .45, no); alto_("1988", 27.75, 30.2, y=440, px=150)
        a = vis(t, 28.7, 33.2, .5); fu = L(30.25, 30.5, t) * (1 - L(32.0, 33.2, t)); punto_(HARG, a, mez(BL, (1., .40, .25), fu), 28); pill("HARGEISA", *HARG, 74, 29.0, 33.1, dy=1.05)
        for n, (dx, dy, d) in enumerate(((-.05, .06, 0), (.10, .02, .22), (.02, -.09, .5), (-.12, -.03, .74), (.07, .11, 1.0), (-.03, .0, 1.3))):
            t0 = 30.3 + d; q = math.exp(-max(0, t - t0) * 2.1) * L(t0, t0 + .05, t); luz(HARG[0] + dx, HARG[1] + dy, min(1, q * 1.2), 330, (1., .55, .28)); aro(HARG[0] + dx, HARG[1] + dy, t0, 420, (1., .48, .32), .9)
        luz(*HARG, .75 * fu * (.8 + .2 * math.sin(t * 17) * math.sin(t * 7.3)), 560, (1., .32, .16))
        # 1991: vuelve a separarse
        k = L(33.0, 34.0, t) * (1 - L(38.6, 39.5, t)); s = L(35.4, 36.1, t); pon("SOMR", 1.05 * k, 0, AZUL, edge=.8 * k, w=2.4); pon("SOL", li(1.05, .85, s) * L(33.0, 34.0, t) * (1 - .1 * L(38.6, 39.5, t)), .013 * pop(t, 35.5, .7) * baja(t, 37.7), mez(AZUL, ORO, s), edge=k, w=3.2)
        alto_("1991", 33.05, 35.6, y=440, px=150); pill("SOMALILANDIA", 45.95, 9.45, 86, 35.75, 38.35, lift=.013 * baja(t, 37.7))
    # ---------- 5 · treinta y cuatro años ----------
    if 38.5 < t < 47.6:
        z = 1 - L(45.9, 47.0, t); k = L(38.7, 39.9, t) * z; pon(MUNDO + ["SOMR"], .22 * k, 0, PIZ, edge=.42 * k, w=1.5); lat = .5 + .5 * math.sin((t - 39) * 3.4); i = L(44.0, 44.35, t); pon("SOL", li(.60 + .28 * lat, .95, i) * li(1, .8, L(45.9, 47.0, t)), 0, ORO, edge=.9, w=2.4); luz(46, 9.6, k * li(.25 + .30 * lat, .6, i), 200)
        pon("ISR", li(.22, .95, i) * k, 0, mez(PIZ, (1., .92, .70), i), edge=k * li(.42, 1, i), w=li(1.5, 2.6, i)); luz(*JERU, i * z * .9, 210); aro(*JERU, 44.1, 320, OR); aro(*JERU, 44.5, 320, OR); raya("lazo", LAZO, i * z, 0, L(44.25, 45.0, t), 5, ORO)
        an_ = int(round(1991 + 34 * float(np.clip((t - 39.1) / 4.95, 0, 1)))); kk = 1 + .08 * v_(t, 44.0, 44.6, .15, .4)
        for n, c in enumerate(str(an_)): duo([(c, OR if an_ == 2025 else BL)], 502 + (n - 1.5) * 86 * kk, 470, 170 * kk, vis(t, 38.95, 46.0, .4), geo_=False, caja=False)      # cada cifra en su sitio: el número no baila
    # ---------- 6 · lo que tiene enfrente ----------
    if 45.9 < t < 54.2:
        z = 1 - L(52.9, 53.9, t); pon("SOL", .85 * L(46.0, 46.8, t) * (1 - L(53.6, 54.15, t)), 0, ORO, w=2.8); y = L(48.3, 48.9, t) * z; pon("YEM", .80 * y, 0, ROJ, edge=y, w=3.); pill("YEMEN", 47.3, 15.7, 104, 48.55, 51.0); pill("SOMALILANDIA", 46.0, 9.45, 52, 47.2, 50.9)
        r = L(50.9, 51.7, t) * z; raya("rojo", ROJO, .55 * r, 0, 1, 4, CEL, .020, halo=False)
        for n in range(16):
            u = (n / 16 + t * .035) % 1; P = ROJO[int(u * (len(ROJO) - 1))]; Q = ROJO[min(len(ROJO) - 1, int(u * (len(ROJO) - 1)) + 1)]; w_ = u * (len(ROJO) - 1) % 1; luz(li(P[0], Q[0], w_), li(P[1], Q[1], w_), r * min(1, u * 12, (1 - u) * 12), 52, (.85, .95, 1.))
        aro(*BAB, 51.4, 420); aro(*BAB, 51.9, 420); luz(*BAB, .7 * r, 260, (1., .93, .72)); pill("BAB EL-MANDEB", 43.33, 12.57, 60, 51.55, 53.7, dy=1.6); pill("MAR ROJO", 41.6, 14.75, 58, 52.3, 53.7, CEL)
    # ---------- 7 · Somalia y la Unión Africana ----------
    if 53.0 < t < 62.6:
        k = L(53.2, 54.0, t); q = L(53.9, 54.7, t); z = 1 - L(55.9, 56.6, t); w1 = L(60.6, 61.6, t); af = L(55.9, 56.7, t) * (1 - w1); no = L(56.75, 57.2, t)
        pon("SOMR", li(1.15, .30, af) * k * (1 - .9 * w1), 0, mez(AZUL, VERD, af), edge=k * (1 - .9 * w1), w=2.8); pon("SOL", li(.85, 1.15, q) * li(1, li(.55, .75, w1), af) * (1 - L(61.6, 62.5, t)), 0, mez(mez(ORO, AZUL, q), ORO, L(56.2, 56.9, t)), edge=li(1, .3, q * (1 - L(56.2, 56.9, t))) * (1 - L(61.6, 62.5, t)), w=2.8); pill("SOMALIA", 45.4, 4.6, 104, 54.0, 55.9)
        for c in AFR:      # la inquietud corre de frontera en frontera
            b = 58.45 + .24 * ONDA[c]; o = v_(t, b, b + 1.5, .3, 1.0); pon([c], li(.40, .14, no) * af + .42 * o * af, 0, mez(VERD, ROJ, round(o, 1)), edge=af * li(.75, 1, o), ecol=mez((.75, .92, .80), (1., .62, .50), round(o, 1)), w=round(li(1.8, 4.6, o), 1))
        alto_("UNIÓN AFRICANA", 56.1, 58.2, (.72, .94, .78), y=420, px=80)
    # ---------- 8 · la misma frontera ----------
    if 60.8 < t < 68.4:
        k = L(61.0, 61.8, t); z = 1 - L(66.6, 67.8, t); u = L(63.0, 65.3, t); pon("SOL", .80 * k, 0, ORO, edge=.45 * k, w=2.4); pon("SOMR", .55 * k, 0, AZUL, edge=.4 * k, w=2.2)
        raya("borde", BORDE, k * z, 0, max(.001, u), 7, (1., .86, .50)); alto_("1960", 64.75, 66.7, OR, y=430, px=150); pill("SOMALILANDIA", 45.95, 9.45, 82, 61.6, 64.6)
    # ---------- 9 · el este ----------
    if 66.4 < t < 76.6:
        z = 1 - L(74.3, 75.4, t); m = L(69.0, 69.9, t); s = L(73.2, 73.9, t); d = L(72.6, 73.6, t); a = L(66.4, 67.2, t) * z; pon("SOL", .80 * a, 0, ORO, edge=.9 * a, w=2.8); pon("SOMR", li(.55, 1.05, s) * z, 0, AZUL, edge=.6 * z, w=2.4); H_ = (float(geo.my(EY0)) - float(geo.my(EY1))) / v.w
        for n, (c, a) in enumerate((((.17, .20, .25), m * (1 - s)), ((.17, .30, .76), m * s))): f.spr(e.img(("este", n), _este(c)), *(float(q) for q in geo.inv((geo.mx(EX0) + geo.mx(EX1)) / 2, (geo.my(EY0) + geo.my(EY1)) / 2)), H_, min(1, a * 1.1) * z, 0)
        a = vis(t, 71.2, 74.6, .4); punto_(ANOD, a, (1., .62, .50), 24); aro(*ANOD, 71.3, 320, SAL); pill("LAS ANOD", *ANOD, 66, 71.35, 74.5, dy=-1.0)
    # ---------- 10 · un año después ----------
    if 74.6 < t < 81.6:
        k = v_(t, 74.9, 78.2, .7, .7); pon("ISR", .80 * k, 0, (.80, .84, .90), edge=k, ecol=(1, 1, 1), w=3.); a = vis(t, 76.45, 78.1, .35); punto_(JERU, a, OR, 28); aro(*JERU, 76.7, 340, OR); pill("JERUSALÉN", 33.75, 32.75, 66, 76.55, 77.8)
        k = L(77.3, 78.3, t); q = 1 - L(80.7, 81.6, t); lat = .5 + .5 * math.sin((t - 78) * 5); pon("SOL", .85 * k, 0, ORO, w=3.); punto_(HARG, k * q * vis(t, 77.9, 80.9, .4), OR, 26); [aro(*HARG, b, 520, OR, 1.4) for b in (78.4, 78.95, 79.5, 80.05)]; luz(*HARG, k * q * (.45 + .25 * lat), 420, (1., .80, .42))
        alto_("26 DIC", 78.35, 80.8, OR, y=430, px=140); alto_("DÍA DEL RECONOCIMIENTO", 78.9, 80.8, y=545, px=62)
    # ---------- 11 · Estados Unidos ----------
    if 80.4 < t < 87.4:
        k = L(80.8, 81.7, t) * (1 - L(86.1, 87.0, t)); n = L(83.5, 84.4, t); pon([c for c in MUNDO if c != "USA"] + ["SOMR", "ISR"], .20 * k, 0, PIZ, edge=.40 * k, w=1.5); pon("USA", li(1.0, .60, n) * k, 0, mez(AZUL, PIZ, n * .8), edge=k, w=2.6); q = 1 - L(86.6, 87.35, t); pon("SOL", .95 * q, 0, ORO, edge=.95 * q, w=2.4); luz(46, 9.6, L(83.6, 84.4, t) * k * .6, 190)
        pill("EE. UU.", -97.5, 39, 104, 81.75, 83.75); g = L(83.75, 84.8, t); r = L(84.85, 85.15, t); raya("atl", ATL, k * (1 - .35 * r * (.5 + .5 * math.sin((t - 85) * 9))), 0, max(.001, .47 * g), 6, mez((.55, .76, 1.), (1., .36, .28), r))      # la línea no llega
    # ---------- 12 · depende de a quién le preguntes ----------
    if 86.0 < t < 92.2:
        k = L(86.1, 87.0, t) * (1 - L(90.7, 91.7, t)); lat = .5 + .5 * math.sin((t - 86) * 3.2); pon(MUNDO + ["SOMR", "ISR"], .34 * k, 0, (.42, .56, .74), edge=.8 * k, w=1.6); q = 1 - L(91.4, 92.1, t); pon("SOL", (.55 + .40 * lat) * q, 0, ORO, edge=q, w=2.2); luz(46, 9.6, k * (.25 + .3 * lat), 180)
        for st, a, b, c in (("193", 87.0, 88.95, BL), ("195", 88.95, 89.8, BL), ("196", 89.8, 91.3, OR)): duo([(st, c)], 502, 470, 190 * li(1.08, 1, out(t, a, .3)), L(a - .06, a + .10, t) * (1 - L(b - .06, b + .06, t) if b < 91 else 1 - L(90.9, 91.3, t)), geo_=False)
    # ---------- 13 · ¿tú? ----------
    if t > 90.7:
        k = L(90.9, 91.8, t); up = .016 * pop(t, 91.35, .7) * baja(t, 92.55); pon("SOMR", .60 * k, 0, AZUL, edge=.7 * k, w=2.4); pon("SOL", .90 * k, up, ORO, edge=k * (1 - L(92.5, 92.9, t)), w=3.2); raya("borde", BORDE, k, 0, 1, 6, ORO, .030, lift=up * 1.004); duo([("?", OR)], 45.9, 9.55, 200 * li(1.15, 1, out(t, 92.5, .35)), vis(t, 92.5, 96, .3))
    f.groups = _agrupa(G)
