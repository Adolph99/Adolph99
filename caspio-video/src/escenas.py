"""Todo el vídeo en una sola función de tiempo. Cada escena se ancla a una palabra de la voz (publicar/palabras.json): con otra voz, todo se recoloca solo."""
import math, os, json, re, unicodedata, numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo, capas
from engine import *
from engine import _agrupa, PROF_G
from tiempos import A
RAIZ = os.path.join(HERE, ".."); DUR = json.load(open(f"{RAIZ}/publicar/dur.json"))
from caida import baja, polvo, CAIDAS
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
ORO, AZUL, VERD, ROJ = (1., .66, .14), (.10, .50, 1.05), (.16, .78, .42), (.92, .18, .12)
VIO = (.62, .24, 1.)      # ni mar (azul) ni lago (verde)
BL, OR, CEL, SAL, VER = (.97, .96, .93), (1., .80, .40), (.60, .84, 1.), (1., .56, .46), (.62, .95, .70)
CINCO = [("RUS", (.80, .20, .16)), ("KAZ", (.95, .62, .10)), ("TKM", (.16, .62, .36)), ("IRN", (.52, .30, .78)), ("AZE", (.10, .52, .86))]
g = type("T", (), dict(paises=A("países"), preg=A("pregunta:"), mar0=A("mar…"), lago0=A("lago?"), resp=A("respuesta"), petro=A("petróleo"), uno0=A("cada uno."), casp=A("Caspio."), mil=A("mil kilómetros"), largo=A("largo y"), tan=A("tan grande"), ale=A("Alemania."), peor=A("En sus peores"), tor=A("tormentas,"), ocho=A("ocho metros."), hondo=A("hondo cabe"), cabe=A("cabe"), edif=A("edificio"), alto=A("alto del mundo…"), sob=A("sobran"), dosc=A("doscientos"), adem=A("Además,"), sal=A("salada."), tiene=A("Lo tiene"), menos=A("Menos"), salida=A("salida al"), oce=A("océano."), mira=A("Mira"), negro=A("Negro."), enc=A("encerrado."), pero=A("Pero su"), bos=A("Bósforo,"), med=A("Mediterráneo…"), atl=A("Atlántico"), gib=A("Gibraltar."), cas2=A("El Caspio no."), no=A("no. Le"), ent=A("entran"), rios=A("ríos…"), ning=A("ninguno."), eso=A("Por eso,"), lago1=A("lago: el"), masg=A("grande del mundo."), ento=A("Entonces,"), sal2=A("sal?"), ya=A("ya no existe."), hace=A("Hace unos"), doce=A("doce"), cub=A("cubría"), alpes=A("Alpes"), asia=A("Asia"), mont=A("montañas"), cerr=A("cerraron"), oce2=A("océano.", 2), fue=A("Fue"), conoce=A("conoce:"), para=A("Paratetis."), con=A("Con el"), partio=A("partió"), pedaz=A("pedazos."), neg2=A("Negro.", 2), otro=A("Otro,"), cas3=A("Caspio.", 3), cree=A("Y se cree"), sal3=A("sal sigue"), en18=A("En 2018,"), cinco=A("cinco países", 2), firm=A("firmaron."), mar3=A("mar o", 2), lago3=A("lago?", 4), nin2=A("Ninguno", 2), reg=A("reglas"), el=A("para él.") + .32, mien=A("Y mientras"), enco=A("encogía."), haba=A("Ha bajado"), metros=A("metros desde"), nov=A("noventa."), tu=A("¿Tú"), mar4=A("mar… o", 3), lago4=A("lago?", 5)))
HON = capas.hondo(); CLO, CLA = 51., 41.8
CAM_ = [
 (-1.2, 53, 44.2, 45, 0, 0), (g.preg + .25, 52.5, 43.6, 41, 0, 0, "l"), (g.lago0 - .25, CLO, CLA, 15.5, 0, 0), (g.resp, CLO, CLA, 14.4, 0, 0, "l"), (g.petro + .1, 50.9, 41.6, 12.2, 10, 0), (g.uno0 + .2, 50.9, 41.6, 11.4, 14, 0, "l"),
 (g.casp - .15, CLO, 43.9, 19.5, 0, 0), (g.largo + .12, CLO, 43.9, 19.0, 0, 0, "l"), (g.ale - .25, 27.0, 47.0, 70, 0, 0), (g.ale + .30, 27.6, 46.9, 69, 0, 0, "l"), (CAIDAS[0][0] + .05, 50.6, 41.9, 22, 0, 0),
 (g.tor + .55, 51.0, 41.7, 7.2, 34, -6), (g.ocho + .75, 50.9, 41.9, 6.7, 38, -3, "l"), (g.cabe - .05, 51.0, 39.9, 9.6, 46, 8), (g.alto + .2, HON[0] - .05, HON[1] + .02, 3.7, 49, 2), (g.dosc + .95, HON[0] - .05, HON[1] + .02, 3.3, 51, -12, "l"),
 (g.sal - .1, CLO, CLA, 15.0, 8, 0), (g.menos + .1, CLO, CLA, 14.4, 10, 0, "l"), (g.salida + .2, 51, 42.5, 60, 0, 0), (g.oce + .35, 51, 42.5, 58.5, 0, 0, "l"),
 (g.negro + .25, 34.6, 43.4, 18.0, 0, 0), (g.enc + .5, 34.4, 43.3, 17.3, 0, 0, "l"), (g.bos - .1, 29.08, 41.10, 3.3, 14, 0), (g.bos + .45, 29.02, 41.08, 3.1, 18, 0, "l"), (g.med + .35, 15.5, 39.2, 51, 0, 0), (g.atl - .15, 13.5, 39.2, 50, 0, 0, "l"), (g.gib - .05, -5.9, 36.3, 13, 8, 0), (g.gib + .55, -6.1, 36.3, 12.6, 10, 0, "l"),
 (g.no + .15, 51.5, 46.2, 33, 0, 0), (g.ning + .55, 51.5, 46.4, 35, 0, 0, "l"), (g.lago1 + .05, 56.6, 41.7, 33., 0, 0), (g.masg + 1.0, 56.6, 41.8, 32., 0, 0, "l"),
 (g.ento + 1.0, CLO, CLA, 17, 0, 0), (g.ya - .5, CLO, CLA, 16.2, 4, 0, "l"), (g.doce + .3, 38.0, 47.2, 70, 0, 0), (g.para + 1.1, 38.4, 47.0, 67, 0, 0, "l"), (g.pedaz + .2, 42.5, 44.6, 48, 0, 0), (g.cas3 + .45, 43.0, 44.5, 45.5, 0, 0, "l"),
 (g.sal3 - .1, CLO, CLA, 14.6, 8, 0), (g.sal3 + .9, CLO, CLA, 14.2, 10, 0, "l"), (g.cinco - .3, 53, 44.2, 43, 0, 0), (g.firm + .6, 53, 44.2, 41.5, 0, 0, "l"), (g.nin2 - .1, CLO, CLA, 18, 0, 0), (g.el + .25, CLO, CLA, 16.8, 0, 0, "l"),
 (g.enco - .3, 50.6, 45.3, 10.4, 10, 0), (g.nov + .35, 50.7, 45.4, 9.6, 16, 0, "l"), (g.mar4 - .5, CLO, CLA, 21, 0, 0), (DUR + .5, CLO, CLA, 18.6, 0, 0, "l")]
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
CORTES = _cortes(); Z = capas.zonas(); ORI = capas.orilla(); RIOS = Z["_rios"]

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
def _curva(a, b, h, n=70): return [(li(a[0], b[0], u) + h * math.sin(math.pi * u), li(a[1], b[1], u)) for u in np.linspace(0, 1, n)]
def _spl(Q, n=14):
    Q = np.array(Q, float); Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]]); r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False): r.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(r + [Q[-2]])
def en(C, u):
    u = np.clip(u, 0, 1) * (len(C) - 1); i = np.minimum(u.astype(int), len(C) - 2); f = (u - i)[..., None]; return C[i] * (1 - f) + C[i + 1] * f
def _den(P):      # Bósforo → Atlántico por el agua: Mármara, Dardanelos, Egeo, canal de Sicilia y Gibraltar
    return _spl(P, 8)
SALIDA = _den([(34.5, 43.3), (32.0, 42.5), (30.0, 41.75), (29.25, 41.35), (29.135, 41.225), (29.085, 41.175), (29.055, 41.135), (29.066, 41.105), (29.053, 41.07), (29.035, 41.045), (29.003, 41.02), (28.96, 40.97), (28.6, 40.82), (27.8, 40.72), (27.1, 40.52), (26.72, 40.40), (26.50, 40.26), (26.38, 40.17), (26.33, 40.09), (26.15, 40.0), (25.75, 39.75), (25.1, 39.0), (24.65, 38.02), (24.2, 37.3), (23.4, 36.5), (22.6, 36.1), (20.0, 36.0), (16.5, 35.9), (13.6, 36.5), (11.6, 37.3), (9.8, 37.9), (6.0, 37.9), (1.0, 37.1), (-2.5, 36.1), (-4.6, 35.98), (-5.6, 35.95), (-6.6, 35.85), (-9.0, 35.8), (-13.0, 35.2), (-18.0, 34.2)])
def _corta(q):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(capas.M(SALIDA), axis=0).T))]; i = np.argmin(np.hypot(*(SALIDA - q).T)); return float(d[i] / d[-1])
KB, KE, KG = _corta(np.array((29.0, 41.02))), _corta(np.array((22.6, 36.1))), _corta(np.array((-5.6, 35.95)))
SONDAS = [_spl(q, 10) for q in ([(51.0, 47.2), (51.5, 53.), (51., 57.), (50., 62.)], [(47.6, 43.4), (44., 44.3), (40.5, 44.6), (36., 43.8)], [(51.6, 36.6), (52., 33.5), (51.5, 30.5), (52.5, 26.5)], [(54.0, 41.2), (60., 41.8), (67., 41.), (76., 38.)])]      # hacia el Ártico, el mar Negro, el golfo Pérsico y el este
CAMPOS = [(51.45, 40.05), (50.35, 39.90), (50.85, 40.25), (51.55, 46.15), (48.45, 44.95), (52.95, 39.55), (52.45, 39.75), (51.05, 45.45), (53.05, 45.55), (48.9, 44.3), (51.9, 40.15), (50.05, 40.35)]      # campos de petróleo y gas en el mar, posición aproximada
_g = np.random.default_rng(5); _fo = capas.fondo(); _x0, _y0, _x1, _y1 = capas._caja(capas.FBOX)
def _granos(n):
    """granos repartidos al azar dentro del lago: muchos pequeños y pocos grandes"""
    r = []
    while len(r) < n:
        u, v = _g.random(2); d = _fo[int(v * _fo.shape[0]), int(u * _fo.shape[1])]
        if d[1] > .99 and d[0] > .0009: r.append((u, v))
    u, v = np.array(r).T; return np.c_[geo.inv(_x0 + u * (_x1 - _x0), _y0 + v * (_y1 - _y0))]
GRANOS = _granos(620); _gf, _gt = _g.random(620), np.clip(.26 / _g.random(620) ** .42, .26, 1.5)
NUB = np.array([(0, 0, q * (1.15 - .13 * r), h, a, r) for r, a, q, h in ((r, b * math.pi + 1.9 * math.log(r) + _g.normal(0, .16), _g.uniform(.6, 1.15), _g.uniform(.36, .80)) for b in (0, 1) for r in np.linspace(.9, 5.2, 46))])      # dos brazos en espiral

def _cubo():
    k = 4; im = Image.new("RGBA", (24 * k, 24 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(12 * k, 2 * k), (21 * k, 7 * k), (12 * k, 12 * k), (3 * k, 7 * k)], fill=(255, 255, 255, 255)); d.polygon([(3 * k, 7 * k), (12 * k, 12 * k), (12 * k, 22 * k), (3 * k, 17 * k)], fill=(214, 226, 240, 255)); d.polygon([(21 * k, 7 * k), (12 * k, 12 * k), (12 * k, 22 * k), (21 * k, 17 * k)], fill=(168, 188, 212, 255)); return im
def _equis():
    k = 4; im = Image.new("RGBA", (64 * k, 64 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for w, c in ((17, (30, 6, 4, 170)), (10, (255, 255, 255, 255))):
        for a, b in (((14, 14), (50, 50)), ((50, 14), (14, 50))):
            d.line([tuple(q * k for q in a), tuple(q * k for q in b)], fill=c, width=w * k)
            for q in (a, b): d.ellipse([q[0] * k - w * k / 2, q[1] * k - w * k / 2, q[0] * k + w * k / 2, q[1] * k + w * k / 2], fill=c)
    return im
def _igual(Q, n=600):
    """la misma línea con puntos a distancias iguales: las luces la recorren a velocidad constante"""
    P = capas.M(Q); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, d[-1], n); return np.c_[geo.inv(np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1]))]
SAL_U = _igual(SALIDA); SONDAS = [_igual(q, 120) for q in SONDAS]; GRAN = {"Volga": 2.6, "Kama": 1.9, "Oka": 1.6, "Ural": 1.9, "Kura": 1.8, "Terek": 1.4, "Aras": 1.4, "Vyatka": 1.2, "Belaya": 1.2, "Atrek": 1.2}
RIOS = [(n, next((w for k, w in GRAN.items() if nm.startswith(k)), .72), _igual(q, max(12, min(400, len(q))))) for n, nm, q in RIOS]

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .82, .10; f.fade = L(-.3, -.05, t) * (1 - L(DUR - .45, DUR - .02, t)); G = {}; CAJAS.clear(); polvo(f, t, CAM); v = f.v; wd = v.w * 360
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2):
        for c in (who.split() if isinstance(who, str) else who):
            if k > .004 or (edge or 0) > .01:
                o = G.get(c); G[c] = q_ = dict(k=max(k, .003), lift=lift, col=col, ecol=ecol or mez(col, (1, 1, 1), .45), edge=k if edge is None else edge, wpx=w, on=min(1., max(k, .003)))
                if o: q = q_["k"] / (q_["k"] + o["k"]); q_.update(k=max(q_["k"], o["k"]), edge=max(q_["edge"], o["edge"]), lift=max(lift, o["lift"]), on=max(q_["on"], o["on"]), col=mez(o["col"], q_["col"], q), ecol=mez(o["ecol"], q_["ecol"], q), wpx=li(o["wpx"], w, q))      # dos escenas a la vez: se funden
    def xy(lo, la, lift=0.): p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); return (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H
    def duo(partes, x, y, px, k, lift=0., geo_=True, dy=0., caja=True, dx=0.):
        if k < .01: return
        X, Y = xy(x, y, lift) if geo_ else (x, y); w = an("".join(s for s, _ in partes)) * px; X += dx * w; Y += dy * px; caja and CAJAS.append(("".join(s for s, _ in partes), X - w / 2, Y - px * .40, X + w / 2, Y + px * .40, k)); f.spr(e.img(("duo", tuple(partes)), _duo(partes)), 0, 0, px * 1.9, k, 2, px=(X, Y))
    def pill(st, lo, la, px, a, b, col=BL, lift=0., d=.4, dy=0., dx=0.): duo([(st, col)], lo, la, px, vis(t, a, b, d), lift, dy=dy, dx=dx)
    def alto_(st, a, b, col=BL, y=430, px=100, d=.4): duo([(st, col)], 502, y + 10 * (1 - out(t, a, d)), px, vis(t, a, b, d), geo_=False)
    def raya(key, Q, a, ini=0., fin=1., w=5., col=ORO, dash=None, lift=.0015, halo=True):
        if a < .01 or fin <= ini + 1e-4: return
        halo and f.linea(key, Q, tuple(q * .9 for q in col), a, w=w, dash=None, ini=ini, fin=fin, halo=2, lift=lift); f.linea(key, Q, mez(col, (1, 1, 1), .30), a, w=w, dash=dash, duty=.58, ini=ini, fin=fin, halo=0, lift=lift)
    def luz(lo, la, a, px=150, col=(1., .93, .72)): f.spr(e.img("luz", _luz), lo, la, px, a, 1, col)
    def aro(lo, la, a0, px=260, col=BL, d=1.1):
        u = (t - a0) / d
        if 0 < u < 1: f.spr(e.img("aro", _aro), lo, la, px * (.15 + .85 * (1 - (1 - u) ** 2)), (1 - u) ** 1.2 * .95, 1, col)
    def punto_(Q, a, col, px=26): luz(*Q, a, px * 5, col); f.spr(e.img("punto", punto), *Q, px, a, 1, mez(col, (1, 1, 1), .6))
    COSTA = [np.c_[geo.inv(*r.T)] for r in f.e.contorno(f.e.paises["_CAS"][0], 0)][:1] if hasattr(f.e, "contorno") else [np.array([(50, 40), (51, 41)])]
    COSTA = COSTA[0]; f.linea_costa = None
    def costa(a, col, w=4., fin=1.): raya("costa", COSTA, a, 0, max(.001, fin), w, col)
    def lago(k, col, edge=None, w=4.): pon("_CAS", k, 0, col, edge=k if edge is None else edge, ecol=mez(col, (1, 1, 1), .35), w=w)
    def proy(lo, la, alt_): p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, alt_, 1.]); return (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H
    def tramo(p, q, a, w=5., col=BL):
        """segmento en píxeles, encima de todo"""
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        if a > .01 and d > 1: f.spr(e.img("raya", lambda: Image.new("RGBA", (64, 64), (255, 255, 255, 255))), 0, 0, 1, a, 2, col, px=((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)); f.sprites[-1].update(tex=(f.sprites[-1]["tex"][0], (d, w), 1), size=w, rot=-math.atan2(q[1] - p[1], q[0] - p[0]))
    def sal(a, lento=1.):
        for i, (lo, la) in enumerate(GRANOS):
            u = a * 1.8 - _gf[i] * .8
            if u <= .02: continue
            q = max(0., math.sin(t * (1.3 + 1.9 * _gf[i] * lento) + _gf[i] * 71)) ** 3; T_ = _gt[i]; x, y = float(lo) + .03 * math.sin(t * .5 + i), float(la) + .02 * math.cos(t * .6 + i * 2)
            if T_ > .55 or q > .5: luz(x, y, min(1, u) * (.12 + .88 * q), 34 + 62 * T_, (.90, .96, 1.))
            f.spr(e.img("cubo", _cubo), x, y, 4 + 15 * T_, min(1, u) * (.42 + .58 * max(q, T_ * .55)), 1, rot=_gf[i] * 3 + .15 * math.sin(t * .7 + i))

    # ---------- 1 · gancho: cinco países y una pregunta ----------
    if t < g.casp:
        z = 1 - L(g.preg + .5, g.lago0 - .1, t); f.dim = .70
        for n, (c, col) in enumerate(CINCO):
            b = -.55 + .27 * n; o = (.35 + .65 * L(b, b + .45, t)) * z if n else z; pon([c], .72 * o * (1 + .10 * math.sin(t * 5 + n * 1.3)), 0, col, edge=.95 * o, w=2.6)
        m = v_(t, g.mar0 - .25, g.lago0 + .12, .25, .25); q = v_(t, g.lago0 - .08, g.resp + .5, .25, .6); lago(.62 * m + .62 * q, mez(AZUL, VERD, q / (m + q + 1e-6)), edge=m + q, w=5.); r = L(-.5, .6, t) * z; costa(.8 * r, BL, 3.2)
        u = v_(t, g.petro - .55, g.casp - .1, .5, .7)
        for n, (lo, la) in enumerate(CAMPOS):
            k = L(g.petro - .5 + .07 * n, g.petro - .05 + .07 * n, t) * u; luz(lo, la, k * (.80 + .20 * math.sin(t * 9 + n * 2)), 150, (1., .62, .20)); luz(lo, la, k, 54, (1., .92, .70)); aro(lo, la, g.petro - .4 + .07 * n, 190, OR, .9)
        costa(u * .9, OR, 3.6)
    # ---------- 2 · tamaño ----------
    if g.uno0 < t < g.tor + .4:
        k = L(g.casp - .5, g.casp + .1, t) * (1 - L(g.ale - .7, g.ale - .2, t)); lago(.42 * k, AZUL, edge=k, w=4.5); pill("MAR CASPIO", CLO, 48.35, 104, g.casp - .1, g.mil + .15, CEL)
        A0, B0 = (50.3, 46.6), (51.9, 36.75); a = v_(t, g.mil - .5, g.ale - .5, .35, .35); u = L(g.mil - .4, g.largo + .1, t); Q = np.array([A0, B0]); raya("medida", Q, a, 0, max(.002, u), 6, BL); c_ = en(Q, np.array([u]))[0]; luz(*A0, a, 90); luz(float(c_[0]), float(c_[1]), a, 120)
        n = int(round(1000 * L(g.mil - .3, g.largo, t) / 10) * 10); duo([("+ " if n >= 1000 else "", OR), (f"{n // 1000}.{n % 1000:03d} KM" if n >= 1000 else f"{n} KM", OR)], CLO, 48.35, 120, a * L(g.mil - .1, g.mil + .15, t))
        T0 = CAIDAS[0][0]; k = L(g.ale - .30, g.ale + .10, t) * (1 - L(g.tor - .25, g.tor + .25, t)); w_ = L(g.ale + .20, T0 - .22, t)      # Alemania se levanta, viaja a escala real y cae encima
        if k > 0: G["ALE"] = dict(k=.95 * k, lift=max(2e-4, .040 * pop(t, g.ale - .15, .45) * baja(t, T0)), col=(1.7, 1.12, .22), ecol=(1., .88, .55), edge=k, wpx=3.2, on=k, off=min(1., max(.0001, w_)))
        q = v_(t, g.ale - .5, T0 + .7, .4, .5); lago(.45 * q, AZUL, edge=q, w=4.)
    # ---------- 3 · tormenta ----------
    if g.peor + .3 < t < g.edif:
        z = v_(t, g.tor - .15, g.hondo + .1, .7, .7); f.olas = 1.25 * z; f.dim = li(f.dim, .60, z); f.desat = li(f.desat, .35, z); ce = np.array([50.9, 42.0]); gi = .10 * (t - g.tor); P = []
        for _, _, q, h, a, r in NUB: b = a + gi * 2.2 / (r ** .5); P.append((ce[0] + math.cos(b) * r * 1.0, ce[1] + math.sin(b) * r * .80, q, h, z * .98))
        z > .02 and f.aire.append(("volumen", P, dict(base=.18, tam=1.9, sig=2.1, ero=1.0, som=.70, tinte=(.46, .505, .57), mov=(.02 * t, .01 * t, .015 * t))))
        for b, lo, la in ((g.tor + .62, 49.6, 43.4), (g.ocho - .15, 52.6, 41.2), (g.ocho + .5, 50.2, 40.5)):
            d = t - b; q = (math.exp(-d * 11) + .7 * math.exp(-abs(d - .16) * 26)) * z if d >= 0 else 0.; q > .02 and (luz(lo, la, min(1, q), 900, (.72, .84, 1.)), luz(lo, la, min(1, q), 300, (.95, .98, 1.)))
        alto_("8 METROS", g.ocho - .1, g.hondo - .1, BL, y=440, px=130)
    # ---------- 4 · el fondo ----------
    if g.hondo - .8 < t < g.sal + .3:
        f.vacia = L(g.hondo - .45, g.edif, t) * (1 - L(g.adem - .25, g.sal - .15, t)); f.torre = L(g.edif - .25, g.alto + .25, t) * (1 - L(g.adem - .3, g.adem + .15, t)); a = f.vacia; f.dim = li(f.dim, .72, a); lo, la, _ = HON; costa(.75 * L(.02, .5, a), CEL, 3.2)
        u = PROF_G / 360 / v.w; piso = -u * a; cima = piso + u * 828 / 1025 * f.torre; dx = .54; k = v_(t, g.edif - .5, g.adem - .1, .4, .3)
        s0, s1 = proy(lo - dx, la, 0.), proy(lo - dx, la, piso); tramo(s0, s1, k, 5., CEL); tramo((s0[0] - 16, s0[1]), (s0[0] + 16, s0[1]), k, 5., CEL); tramo((s1[0] - 16, s1[1]), (s1[0] + 16, s1[1]), k, 5., CEL); duo([("1.025 M", CEL)], s0[0] - 112, (s0[1] + s1[1]) / 2, 74, k, geo_=False)
        k2 = v_(t, g.alto + .1, g.adem - .1, .35, .3); c0, c1 = proy(lo, la, 0.), proy(lo, la, cima); p1 = proy(lo, la, (piso + cima) / 2); duo([("828 M", BL)], p1[0] + 132, p1[1], 74, k2, geo_=False)
        k3 = v_(t, g.sob - .05, g.adem - .1, .3, .3); tramo(c0, c1, k3, 6., OR); tramo((c0[0] - 14, c0[1]), (c0[0] + 14, c0[1]), k3, 6., OR); q = pop(t, g.dosc - .15, .4); duo([("+197 M", OR)], c0[0] + 60, c0[1] - 78, 60 + 62 * q, k3 * L(g.dosc - .2, g.dosc, t), geo_=False)
    # ---------- 5 · sal ----------
    if g.adem + .3 < t < g.salida + .5: k = L(g.adem + .55, g.sal + .5, t) * (1 - L(g.menos + .1, g.salida, t)); sal(k); costa(.8 * k, BL, 3.2)
    # ---------- 6 · sin salida al océano ----------
    if g.menos < t < g.negro + .3:
        z = 1 - L(g.mira - .1, g.mira + .5, t); k = L(g.menos + .2, g.salida, t) * z; r = L(g.oce - .35, g.oce + .05, t); f.dim = .72; lago(.6 * k, mez(AZUL, ROJ, r), edge=k, w=5.)
        for n, Q in enumerate(SONDAS):
            b = g.menos + .75 + .10 * n; u = L(b, b + 1.15, t) * .72; raya(f"sonda{n}", Q, k, 0, max(.002, u), 6, mez((.62, .84, 1.), (1., .28, .20), r), .016); p = en(Q, np.array([u]))[0]; luz(float(p[0]), float(p[1]), k * (1 - r), 130, (.8, .93, 1.)); q = k * r; f.spr(e.img("equis", _equis), float(p[0]), float(p[1]), 58 * (.6 + .4 * pop(t, g.oce - .3 + .04 * n, .35)), q, 1, (1., .34, .26))
    # ---------- 7 · el mar Negro sí sale ----------
    if g.mira < t < g.no + .4:
        z = 1 - L(g.cas2 - .3, g.cas2 + .3, t); k = L(g.negro - .45, g.negro + .15, t) * z; ce_ = 1 - L(4.5, 9, wd) * 0; pon("NEG", li(.50, .30, L(8, 3, wd)) * k, 0, AZUL, edge=k, ecol=CEL, w=4.); r = v_(t, g.enc - .35, g.pero + .5, .3, .5); r > .01 and pon("NEG", .5 * r, 0, ROJ, edge=r, ecol=SAL, w=5.)
        pill("MAR NEGRO", 34.4, 47.75, 92, g.negro - .1, g.enc + .45, CEL); alto_("BÓSFORO", g.bos - .15, g.bos + .85, CEL, y=440, px=120, d=.3); alto_("GIBRALTAR", g.gib - .1, g.cas2 + .1, CEL, y=440, px=120, d=.3)
        u = li(0, KB, L(g.pero - .1, g.bos + .35, t)); u = li(u, KE, L(g.bos + .30, g.med + .25, t)); u = li(u, KG, L(g.med + .15, g.gib - .1, t)); u = li(u, 1., L(g.gib - .25, g.gib + .75, t)); raya("salida", SALIDA, z, 0, max(.0005, u), li(8, 5.5, L(3, 20, wd)), (.45, .84, 1.), .030 if wd > 4 else .045)
        for n in range(26):
            w_ = (n / 26 + t * .16) % 1 * u; q = en(SAL_U, np.array([w_]))[0]; luz(float(q[0]), float(q[1]), z * .9 * min(1, (u - w_) * 30) * min(1, u * 40), 70, (.82, .95, 1.))
        q = en(SAL_U, np.array([u]))[0]; luz(float(q[0]), float(q[1]), z * L(g.pero, g.pero + .3, t), 190, (.80, .94, 1.))
    # ---------- 8 · entran ríos, no sale ninguno ----------
    if g.cas2 < t < g.lago1 + .3:
        z = 1 - L(g.eso + .1, g.lago1 - .3, t); k = L(g.cas2 + .1, g.no, t) * z; r = v_(t, g.ning - .35, g.eso + .4, .3, .5); f.dim = .70; lago(.55 * k, mez(AZUL, ROJ, r), edge=k, w=5.)
        for n, (nv, gro, Q) in enumerate(RIOS):
            b = g.no - .1 + .075 * nv; fr = L(b, b + .85, t)      # crecen desde la orilla río arriba; las luces bajan hacia el lago
            if fr > .004: raya(f"rio{n}", Q, k * .95, 1 - fr, 1., 2.6 * gro, (.16, .60, 1.), halo=gro > 1.8)
            if gro > 1 and fr > .5:
                for m_ in range(1 + len(Q) // 170): w_ = (n * .37 + m_ * .5 + t * .38) % 1; q = en(Q, np.array([w_]))[0]; luz(float(q[0]), float(q[1]), k * (fr - .5) * 2 * math.sin(math.pi * w_) ** .5, 66, (.84, .95, 1.))
        aro(CLO, CLA, g.ning - .1, 900, SAL, .9)
    # ---------- 9 · el lago más grande ----------
    if g.eso + .2 < t < g.ento + .9:
        k = L(g.lago1 - .8, g.lago1, t) * (1 - L(g.ento - .45, g.ento - .05, t)); f.dim = li(.70, .62, k); lago(.95 * k, VERD, edge=k, w=4.)
        for n, (nom, lo, la) in enumerate(sorted(Z["_cmp"], key=lambda q: ["SUPERIOR", "VICTORIA", "HURÓN", "MICHIGAN"].index(q[0]))):      # los que le siguen, a la misma escala
            b = g.lago1 + .12 + .20 * n; o = L(b, b + .55, t) * k; pon(["L_" + nom], 1.5 * o, 0, (.08, .46, 1.0), edge=o, ecol=CEL, w=3.6); duo([(nom, BL)], lo, la - .62, 48, o)
        aro(CLO, CLA, g.lago1 - .05, 760, VER, 1.); duo([("371.000 KM²", VER)], CLO + .3, 48.75, 78, vis(t, g.lago1 + .05, g.ento - .05, .35))
    # ---------- 10 · ¿de dónde salió la sal? ----------
    if g.ento < t < g.hace + .8: k = L(g.ento + .5, g.sal2, t) * (1 - L(g.ya + .1, g.hace + .4, t)); sal(k); costa(.7 * k, BL, 3.)
    # ---------- 11 · Paratetis ----------
    if g.hace - .3 < t < g.sal3 + .3:
        n1 = .915 * L(g.cub - .75, g.asia + .35, t) ** .85; se = L(g.con + .2, g.pedaz + .75, t); f.nivel = li(n1, .10, se ** .8) if se < 1 else .10; fin_ = L(g.pedaz + .9, g.cas3 + .1, t); f.nivel = li(f.nivel, 0., fin_) if t < g.sal3 else 0.
        f.dim = .82; k = L(g.mont - .1, g.oce2 + .1, t) * (1 - L(g.con - .1, g.con + .5, t)); r = v_(t, g.cerr - .1, g.fue + .3, .3, .6); col = mez((1., .80, .40), (1., .36, .24), r)
        for n, q in enumerate(ORI[:6]): raya(f"ori{n}", q, k, 0, max(.001, L(g.mont - .1, g.oce2, t)), 5. if n < 2 else 3.2, col)
        alto_("HACE 12 MILLONES DE AÑOS", g.doce - .1, g.mont, OR, y=440, px=76); luz(12.0, 47.0, v_(t, g.alpes - .15, g.asia + .2, .3, .4), 260, (.9, .96, 1.)); pill("ALPES", 16.6, 49.0, 58, g.alpes - .1, g.mont + .2); pill("ASIA CENTRAL", 53.6, 51.6, 58, g.asia - .1, g.mont + .2)
        alto_("PARATETIS", g.para - .1, g.con + .35, CEL, y=450, px=150); duo([("2,8 MILLONES DE KM²", BL)], 502, 560, 56, vis(t, g.para + .3, g.con + .35, .35), geo_=False); duo([("COSTA APROXIMADA", (.86, .89, .93))], 502, li(520, 628, L(g.mont, g.para - .3, t)), 38, .9 * vis(t, g.cub + .1, g.con + .3, .4) * (1 - v_(t, g.mont - .05, g.para, .15, .3)), geo_=False)
        o = v_(t, g.pedaz + .45, g.cree + .1, .4, .5); pon("NEG", .55 * o, 0, AZUL, edge=L(g.neg2 - .6, g.neg2 - .1, t) * o, ecol=CEL, w=4.); q = v_(t, g.otro - .1, g.cree + .7, .35, .6); lago(.62 * q, AZUL, edge=q, w=4.5); pill("MAR NEGRO", 34.6, 48.6, 62, g.neg2 - .35, g.cree, CEL); pill("CASPIO", CLO, 49.3, 62, g.cas3 - .25, g.cree, CEL)
    if g.cree < t < g.cinco: k = L(g.cree + .4, g.sal3 + .1, t) * (1 - L(g.en18 - .1, g.en18 + .5, t)); sal(k); costa(.8 * k, BL, 3.2)
    # ---------- 12 · 2018 ----------
    if g.en18 < t < g.mien + .7:
        z = 1 - L(g.lago3 - .1, g.nin2, t); ac = L(g.firm - .15, g.firm + .35, t); f.dim = .72
        for n, (c, col) in enumerate(CINCO): b = g.en18 + .25 + .16 * n; o = L(b, b + .5, t) * z; pon([c], .68 * o, 0, mez(col, ORO, ac), edge=.95 * o, w=2.6)
        alto_("2018", g.en18 + .1, g.firm + .35, OR, y=440, px=170)
        m = v_(t, g.mar3 - .15, g.lago3 + .1, .25, .25); q = v_(t, g.lago3 - .15, g.nin2 + .1, .25, .25); o = L(g.nin2, g.nin2 + .3, t) * (1 - L(g.mien, g.mien + .6, t)); s = m + q + o + 1e-6; lago(.66 * (m + q) + .72 * o, tuple((AZUL[i] * m + VERD[i] * q + VIO[i] * o) / s for i in range(3)), edge=min(1., m + q + o), w=5.); aro(CLO, CLA, g.nin2 + .05, 900, (.80, .62, 1.), 1.)
    # ---------- 13 · se encoge ----------
    if g.mien < t < g.mar4 - .2:
        z = 1 - L(g.tu, g.mar4 - .6, t); f.seca = L(g.enco - .35, g.metros + .3, t) * z; k = L(g.mien + .5, g.enco - .3, t) * z; f.dim = .88; f.desat = .05; costa(.95 * k, (1., .45, .32), 4.)
        alto_("−2 METROS", g.metros - .55, g.tu + .2, SAL, y=440, px=140)
    # ---------- 14 · ¿mar o lago? ----------
    if t > g.tu + .3:
        m = v_(t, g.mar4 - .55, g.lago4 + .02, .35, .3); q = L(g.lago4 - .12, g.lago4 + .2, t); lat = .5 + .5 * math.cos((t - g.lago4 - .5) * 3.4); q2 = q * li(1., lat, L(g.lago4 + .4, g.lago4 + .8, t)); s = m + q + 1e-6; col = mez(AZUL, VERD, clamp(q2 / s)); lago(.66 * min(1., m + q), col, edge=min(1., m + q), w=5.); f.dim = .74
    f.groups = _agrupa(G)
