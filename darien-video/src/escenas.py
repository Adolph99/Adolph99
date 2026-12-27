"""Todo el vídeo en una sola función de tiempo. Cada escena se ancla a una palabra de la voz (publicar/palabras.json): con otra voz, todo se recoloca solo."""
import math, os, json, re, unicodedata, numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo, capas
from engine import *
from engine import _agrupa
RAIZ = os.path.join(HERE, ".."); PAL = json.load(open(f"{RAIZ}/publicar/palabras.json")); DUR = json.load(open(f"{RAIZ}/publicar/dur.json"))
_n = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
def P(w, n=0): return [t for q, t in PAL if _n(q) == _n(w)][n]
from caida import baja, polvo, CAIDAS
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
ORO, AZUL, ROJ, VERD, PIZ = (1., .70, .16), (.10, .42, 1.1), (.86, .15, .10), (.20, .60, .34), (.34, .46, .60)
BL, OR, CEL, SAL = (.97, .96, .93), (1., .80, .40), (.66, .84, 1.), (1., .56, .46)
NAM = "USA CAN MEX GTM BLZ SLV HND NIC CRI PAN".split(); SAM = "COL VEN ECU PER BOL CHL ARG PRY URY BRA GUY SUR GUF".split(); AME = [c for c in NAM + SAM if c in geo.countries()]
AFT = [c for c in "ARG URY CHL PRY BRA BOL PER ECU VEN COL".split() if c in geo.countries()]      # Sudamérica con aftosa en los setenta; Guyana, Surinam y la Guayana Francesa quedan fuera
YAV, TUR, WAS, CEN = (-77.692, 8.157), (-76.729, 8.095), (-77.03, 38.90), (-77.25, 7.95)
R_ = json.load(open(f"{RAIZ}/datos/carretera.json")); NOR, SUR_ = np.array(R_["norte"]), np.array(R_["sur"]); PLAN = np.array([YAV, TUR])
# tiempos
A = dict(paro=P("paró"), enf=P("enfermedad"), larga=P("larga"), hueco=P("hueco"), cientos=P("cientos"), llama=P("llama"), pana=P("Panamericana"), alaska=P("Alaska"), corta=P("corta"), yav=P("Yaviza"), vuelve=P("Vuelve"), turbo=P("Turbo"), linea=P("línea"), km=P("106"), medio=P("medio"), mont=P("montañas"), pant=P("pantanos"), selva=P("selva"), pero1=P("Pero"), a70=P("70"), eeuu=P("Estados"), dos=P("dos"), hasta=P("Hasta"), a75=P("1975"), trib=P("tribunal"), freno=P("frenó"), gob=P("gobierno"), pueb=P("pueblos"), riesgo=P("riesgo"), fiebre=P("fiebre"), esa=P("Esa"), sud=P("Sudamérica"), cen=P("Centroamérica"), nte=P("Norteamérica"), dar=P("Darién", 1), muro=P("muro"), a78=P("1978"), lev=P("levantó"), nunca=P("nunca"), termino=P("terminó"), por=P("Y", 4), clan=P("Clan"), cobr=P("cobraba"), a23=P("2023"), n23=P("520.000"), a26=P("2026"), n26=P("773"), ahora=P("Ahora"), miles=P("miles"), reves=P("revés"), mar=P("mar"), selva3=P("selva", 3), cinc=P("Cincuenta"), ahi=P("ahí"), tu=P("Tú"), fin=P("así"))
g = type("T", (), A)
CAM_ = [
 (-.8, -92, 27, 92, 0, 0), (g.paro + .5, -90, 24, 84, 0, 0, "l"), (g.enf - .1, -76, 2, 78, 0, 0), (g.enf + .9, -76, 2, 75, 0, 0, "l"), (g.larga + .15, -88, 14, 122, 0, 0), (g.hueco - .25, -88, 14, 118, 0, 0, "l"),
 (g.hueco + 1.15, -77.55, 9.0, 5.4, 6, 0), (g.llama + 1.7, -77.55, 8.85, 4.8, 12, 0, "l"), (g.alaska - .1, -113, 44, 98, 0, 0), (g.alaska + .3, -112, 43, 97, 0, 0, "l"),
 (g.yav - .1, -77.75, 8.17, 1.05, 14, 0), (g.vuelve - .1, -77.72, 8.15, .90, 20, 0, "l"), (g.turbo - .2, -76.72, 8.05, 1.05, 14, 0), (g.linea - .3, -76.73, 8.06, .92, 18, 0, "l"), (g.km - .3, -77.20, 8.12, 2.15, 6, 0), (g.medio - .3, -77.20, 8.12, 2.0, 10, 0, "l"),
 (g.mont + .1, -77.44, 8.36, 1.05, 54, -10), (g.selva + .4, -77.12, 7.98, 1.12, 50, 3, "l"), (g.pero1 + 1.0, -77.45, 8.05, 5.0, 14, 0), (g.a70 - .9, -77.45, 8.05, 4.8, 16, 0, "l"),
 (g.eeuu + .5, -88, 27, 76, 0, 0), (g.freno - .25, -87, 27, 73, 0, 0, "l"), (g.gob + 1.0, -77.85, 9.0, 4.9, 8, 0), (g.riesgo, -77.85, 8.95, 4.6, 14, 0, "l"),
 (g.sud - .1, -70, -13, 92, 0, 0), (g.sud + .8, -71, -11, 91, 0, 0, "l"), (g.cen + .6, -88, 16, 104, 0, 0), (g.nte + .6, -89, 18, 102, 0, 0, "l"), (g.dar + .5, -77.6, 8.0, 6.4, 26, 0), (g.muro + .75, -77.6, 8.0, 6.0, 30, 0, "l"),
 (g.a78 + 1.3, -77.20, 8.12, 2.5, 8, 0), (g.termino + .4, -77.20, 8.12, 2.25, 14, 0, "l"), (g.clan - .9, -77.35, 8.30, 3.4, 10, 0), (g.cobr + .5, -77.38, 8.30, 3.2, 12, 0, "l"), (g.a23 + .75, -77.62, 8.50, 1.16, 12, 0), (g.n26 + 1.1, -77.64, 8.49, 1.06, 18, 0, "l"),
 (g.reves + .1, -78.0, 9.35, 4.7, 4, 0), (g.selva3 + .3, -77.95, 9.3, 4.4, 8, 0, "l"), (g.ahi - .6, -88, 14, 116, 0, 0), (g.tu + .1, -88, 14, 113, 0, 0, "l"), (g.fin - .7, -77.45, 8.05, 4.7, 6, 0), (DUR + .5, -77.45, 8.05, 4.2, 10, 0, "l")]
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
CORTES = _cortes(); Z = capas.zonas(); BORDE = Z["_borde"]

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
ARCO = _curva(WAS, (-77.3, 8.6), -6)
MARITIMA = _spl([(-79.336, 9.60), (-79.15, 9.72), (-78.7, 9.66), (-78.2, 9.45), (-77.75, 9.10), (-77.45, 8.80), (-77.30, 8.72), (-77.10, 8.62), (-76.86, 8.47)])      # Miramar (Colón) → frente a Puerto Obaldía → Necoclí, mar adentro; esquemática
SENDA = _spl([(-77.345, 8.625), (-77.43, 8.565), (-77.53, 8.50), (-77.68, 8.457), (-77.80, 8.40), (-77.90, 8.385)])      # Capurganá → Bajo Chiquito → Panamericana, a pie; esquemática
def en(C, u):
    u = np.clip(u, 0, 1) * (len(C) - 1); i = np.minimum(u.astype(int), len(C) - 2); f = (u - i)[..., None]; return C[i] * (1 - f) + C[i + 1] * f
_g = np.random.default_rng(3); NP = 520; _fa, _la, _ve = np.arange(NP) / NP + _g.uniform(-.0009, .0009, NP), _g.normal(0, 1, NP), _g.uniform(-1, 1, NP)
def _gente(e, t, k, u0):
    """un punto por cada mil personas de 2023, repartidos por la senda"""
    u = (_fa * .97 + (t - u0) * .035) % 1.; Q = en(SENDA, u); s = .034 + .010 * np.sin(u * 9); Q = Q + np.c_[_la * s * .5 + .003 * np.sin(t * 2 + _ve * 9), _ve * s * 1.25]; return Q, np.clip(np.minimum(u, 1 - u) * 14, 0, 1) * np.clip(k * 1.6 - _fa * .6, 0, 1)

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
    lejos = L(9, 30, wd); vw = li(4.4, 5.0, lejos)      # de cerca y de lejos la carretera mide lo mismo en pantalla

    # ---------- la carretera, siempre la misma línea real ----------
    kr = 1.; fn = 1.; cr = ORO
    if t < g.larga: fn = max(.001, .30 + .70 * (1 - (1 - L(-.35, g.paro + .30, t)) ** 1.6)); cr = mez(ORO, (1., .30, .20), v_(t, g.paro + .2, g.larga + .3, .15, .4))
    if g.llama + 1.6 < t < g.yav + .5: fn = max(.001, li(0, 1, L(g.pana + .35, g.yav - .25, t))) if t > g.pana + .1 else 1.; kr = 1 - v_(t, g.pana - .55, g.pana + .75, .5, .2)
    ks = L(g.larga - .35, g.larga + .1, t) if t < g.llama + 1.5 else (1 - v_(t, g.pana - .5, g.vuelve + .75, .6, .7)); fs = 1.
    if g.vuelve < t < g.linea: fs = max(.0005, L(g.vuelve + .5, g.linea + .6, t) * .06 + .0004) if t < g.linea + .6 else 1.
    ap = 1 - .72 * v_(t, g.mont - .5, g.pero1 + 1., .6, .8) - .35 * v_(t, g.sud - .4, g.dar + .2, .6, .6) - .45 * v_(t, g.clan - 1, g.cinc + .6, .8, .8)
    raya("norte", NOR, kr * ap, 0, fn, vw, cr); raya("sur", SUR_, ks * ap, 0, fs, vw, ORO)

    # ---------- 1 · gancho ----------
    if t < g.hueco + 1.4:
        z = 1 - L(g.hueco - .3, g.hueco + .5, t); f.dim = .74; pon(AME, .10 * z, 0, PIZ, edge=.42 * z, w=1.5)
        q = v_(t, g.paro + .30, g.larga + .1, .12, .5); luz(*YAV, q, 330, (1., .30, .18)); aro(*YAV, g.paro + .30, 560, SAL, .9); aro(*YAV, g.paro + .55, 420, SAL, .9)
        for n, c in enumerate(AFT):      # la enfermedad sube de sur a norte y se para en el Darién
            b = g.enf - .55 + .13 * n; o = v_(t, b, g.larga + .35, .45, .5); pon([c], .62 * o, 0, ROJ, edge=.8 * o, w=2.2)
    if g.hueco - .2 < t < g.pana + .6:
        k = L(g.hueco + .2, g.hueco + 1., t) * (1 - L(g.pana - .4, g.pana + .4, t)); r = 1 - L(g.llama - .1, g.llama + .6, t); f.dim = li(f.dim, .56, k * r)
        pon("DAR", (.42 * r + .24) * k, 0, mez(ORO, ROJ, r), edge=0); raya("borde", BORDE, k, 0, max(.001, L(g.hueco + .35, g.cientos + .1, t)), 2.4, mez(ORO, (1., .38, .28), r), halo=True)
        duo([("542", SAL)], 502, 470, 210, vis(t, g.cientos - .1, g.llama + .2, .35), geo_=False); duo([("MUERTES Y DESAPARICIONES", BL)], 502, 600, 50, vis(t, g.cientos + .1, g.llama + .2, .35), geo_=False); duo([("OIM, 2014–2025", CEL)], 502, 655, 42, vis(t, g.cientos + .2, g.llama + .2, .35), geo_=False)
        alto_("TAPÓN DEL DARIÉN", g.llama + .5, g.pana + .35, OR, y=440, px=112)
    # ---------- 2 · dónde se corta ----------
    if g.pana - .3 < t < g.medio + 1.2:
        z = L(g.pana + .2, g.alaska, t) * (1 - L(g.corta - .3, g.corta + .5, t)); pon(NAM, .10 * z, 0, PIZ, edge=.45 * z, w=1.5); pill("ALASKA", -150, 63.6, 66, g.alaska - .2, g.corta - .3, dx=.95, dy=.9, d=.25)
        a = max(vis(t, g.yav - .25, g.vuelve + .45, .4), vis(t, g.km - .5, g.medio + .1, .4)); punto_(YAV, a, OR, 26); aro(*YAV, g.yav, 420, OR); q = L(g.linea, g.km, t); duo([("YAVIZA", BL)], *YAV, li(92, 62, q), a, dy=-1.0); pill("PANAMÁ", *YAV, 52, g.yav + .8, g.vuelve + .1, CEL, dy=1.35)
        a = vis(t, g.turbo - .25, g.medio + .1, .4); punto_(TUR, a, OR, 26); aro(*TUR, g.turbo, 420, OR); duo([("TURBO", BL)], *TUR, li(92, 62, q), a, dy=-1.0, dx=li(0, -.12, q)); pill("COLOMBIA", *TUR, 52, g.turbo + .65, g.linea + .1, CEL, dy=1.35)
        k = 1 - L(g.medio - .1, g.medio + .6, t); raya("plan", PLAN, k, 0, max(.001, L(g.linea + .1, g.km + .45, t)), 4.5, BL, .042); n = int(round(106 * L(g.linea + .15, g.km + .5, t))); duo([(f"{n} KM", OR)], 502, 470, 170, vis(t, g.linea + .3, g.medio + .3, .4), geo_=False, caja=True)
    # ---------- 3 · lo que hay en medio ----------
    if g.medio < t < g.eeuu + .9:
        f.dim = li(.82, 1.0, v_(t, g.medio + .3, g.pero1 + .8, .5, .8)); f.desat = 0.
        alto_("MONTAÑAS", g.mont - .1, g.pant + .1, y=440, px=112, d=.22); alto_("PANTANOS", g.pant, g.selva + .1, y=440, px=112, d=.22); alto_("SELVA", g.selva, g.pero1 + .5, y=440, px=112, d=.22)
        k = L(g.pero1 + .5, g.pero1 + 1.3, t) * (1 - L(g.eeuu - .2, g.eeuu + .5, t)); pon("DAR", .26 * k, 0, VERD, edge=0); raya("borde", BORDE, k, 0, 1, 2.4, (.55, .95, .62))
    # ---------- 4 · Washington ----------
    if g.a70 - .6 < t < g.gob + .9:
        z = L(g.eeuu - .2, g.eeuu + .6, t) * (1 - L(g.freno + .4, g.gob + .7, t)); pon([c for c in AME if c not in ("USA",)], .10 * z, 0, PIZ, edge=.40 * z, w=1.5); pon("USA", .52 * z, 0, AZUL, edge=z, w=2.4)
        r = L(g.freno - .1, g.freno + .12, t); raya("arco", ARCO, z, 0, max(.001, L(g.dos - .3, g.dos + .8, t)), 5, mez((.50, .74, 1.), (1., .32, .22), r)); punto_(WAS, z * L(g.eeuu + .3, g.eeuu + .8, t), CEL, 22); aro(*WAS, g.trib, 380, CEL)
        duo([("2/3 DE LA OBRA", CEL)], 502, 440, 104, vis(t, g.dos - .05, g.hasta + .45, .35), geo_=False); duo([("1975", OR)], 502, 440, 170, vis(t, g.a75 - .05, g.freno - .3, .35), geo_=False); pill("WASHINGTON", *WAS, 56, g.trib + .1, g.freno + .3, dy=1.15, dx=.12)
        luz(*YAV, z * r, 330, (1., .30, .18)); aro(*YAV, g.freno, 520, SAL)
    if g.gob - .1 < t < g.sud:
        z = 1 - L(g.fiebre + .3, g.esa + .5, t); k = L(g.gob + .3, g.gob + 1.2, t) * z; pon("DAR", .16 * k, 0, ORO, edge=0); raya("borde", BORDE, .8 * k, 0, 1, 2.2, ORO); q = L(g.pueb - .3, g.pueb + .4, t) * z; pon("COMAR", .55 * q, 0, (.10, .62, .62), edge=.95 * q, ecol=(.62, 1., .95), w=2.4)
        duo([("COMARCAS INDÍGENAS", (.66, 1., .94))], 502, 440, 84, vis(t, g.pueb - .1, g.riesgo + .5, .35), geo_=False)
    # ---------- 5 · la aftosa ----------
    if g.fiebre - .3 < t < g.a78 + 1.4:
        z = 1 - L(g.a78 - .2, g.a78 + .8, t); m = L(g.dar - .1, g.dar + .6, t); s = L(g.sud - 1.3, g.sud + .1, t)
        for n, c in enumerate(AFT): o = L(g.sud - 1.5 + .13 * n, g.sud - .9 + .13 * n, t) * z; pon([c], li(.62, .50, m) * o * (1 + .10 * math.sin(t * 4 - n)), 0, ROJ, edge=.8 * o, w=2.2)
        pon([c for c in AME if c not in AFT], .08 * s * z, 0, PIZ, edge=.35 * s * z, w=1.5); a = L(g.cen - .2, g.cen + .4, t) * z; b = L(g.nte - .2, g.nte + .4, t) * z; pon([c for c in NAM if c not in ("USA", "CAN", "MEX")], .50 * a, 0, VERD, edge=.8 * a, w=2.2); pon("USA CAN MEX", .50 * b, 0, VERD, edge=.8 * b, w=2.2)
        alto_("CON AFTOSA", g.sud - .1, g.cen - .1, SAL, y=430, px=92); alto_("SIN AFTOSA", g.cen, g.dar + .1, (.66, .95, .72), y=430, px=92)
        up = .048 * pop(t, g.dar + .25, .6) * baja(t, CAIDAS[0][0]); k = L(g.dar, g.dar + .6, t) * z; pon("DAR", .95 * k, up, (1.9, 1.25, .28), edge=k, ecol=(1., .88, .55), w=2.6)
    # ---------- 6 · 1978 ----------
    if g.a78 - .3 < t < g.clan + .3:
        k = L(g.a78 + .4, g.a78 + 1.2, t); q = 1 - L(g.nunca, g.termino + .2, t); alto_("1978", g.a78, g.nunca + .1, OR, y=440, px=170); raya("plan", PLAN, k * q, 0, max(.001, L(g.a78 + 1.1, g.lev + .5, t)), 4.5, ORO, .042)
        a = k * (1 - L(g.termino + .3, g.clan - .4, t)); punto_(YAV, a, OR, 24); punto_(TUR, a, OR, 24); duo([("YAVIZA", BL)], *YAV, 58, a, dy=-1.05); duo([("TURBO", BL)], *TUR, 58, a, dy=-1.05, dx=-.12); r = v_(t, g.nunca, g.termino + 1.1, .4, .5); luz(*YAV, r, 260, (1., .30, .18)); luz(*TUR, r, 260, (1., .30, .18))
    # ---------- 7 · los migrantes ----------
    if g.termino < t < g.reves + .3:
        z = 1 - L(g.ahora - .2, g.reves - .1, t); k = L(g.termino + .6, g.por + 1.4, t) * z; f.dim = li(.82, .62, k); raya("borde", BORDE, (.85 - .6 * v_(t, g.a23 - .2, g.ahora + .3, .7, .6)) * k, 0, 1, 2.2, ORO); c = v_(t, g.clan - .3, g.a23 + .3, .6, .6); pon("DARC", max(.05 * k, .50 * c), 0, mez(ORO, ROJ, c), edge=.5 * c, w=2.2)
        duo([("CLAN DEL GOLFO", SAL)], 502, 440, 100, vis(t, g.clan - .05, g.a23 - .1, .35), geo_=False)
        q = v_(t, g.a23 - .1, g.a26 + .9, .9, .9); ent = 1 - L(g.a26 - .1, g.a26 + 1.0, t)
        if q > .01:
            Q, al = _gente(e, t, L(g.a23 - .1, g.n23 + .4, t), g.cobr); im = e.img("luz", _luz)
            for (lo, la), a in zip(Q, al * q * ent):
                if a > .03: f.spr(im, float(lo), float(la), 26, float(a) * .95, 1, (1., .84, .52))
        u = v_(t, g.a26 + .6, g.ahora + .5, .5, .6); s = en(SENDA, np.array([((t - g.a26) * .11) % 1.]))[0]; luz(float(s[0]), float(s[1]), u, 80, (1., .84, .52))      # 773 personas: menos de un punto
        n = 520085; duo([("2023", CEL)], 502, 430, 84, vis(t, g.a23 - .05, g.a26 - .05, .3), geo_=False); duo([("520.085", OR)], 502, 545, 170, vis(t, g.n23 - .15, g.a26 - .05, .35), geo_=False); duo([("CADA PUNTO, MIL PERSONAS", BL)], 502, 648, 44, vis(t, g.n23 + .1, g.a26 - .05, .35), geo_=False)
        duo([("2026", CEL)], 502, 430, 84, vis(t, g.a26, g.ahora + .1, .3), geo_=False); duo([("773", OR)], 502, 545, 170, vis(t, g.n26 - .1, g.ahora + .1, .3), geo_=False); duo([("HASTA EL 22 DE NOVIEMBRE", BL)], 502, 648, 44, vis(t, g.n26 + .1, g.ahora + .1, .3), geo_=False)
    # ---------- 8 · el camino de vuelta, por mar ----------
    if g.ahora - .2 < t < g.ahi:
        z = 1 - L(g.cinc + .1, g.cinc + .9, t); k = L(g.ahora + .1, g.reves, t) * z; pon("DAR", .14 * k, 0, ORO, edge=0); raya("borde", BORDE, .6 * k, 0, 1, 2., ORO); u = L(g.reves + .1, g.mar + .5, t); raya("mar", MARITIMA, k, 0, max(.001, u), 4.6, (.42, .78, 1.), .030)
        for n in range(9): w_ = (n / 9 + t * .10) % 1; q = en(MARITIMA, np.array([w_]))[0]; luz(float(q[0]), float(q[1]), k * (w_ < u) * min(1, w_ * 12, (1 - w_) * 12), 70, (.80, .93, 1.))
        duo([("7.166", CEL)], 502, 430, 150, vis(t, g.miles, g.cinc + .3, .35), geo_=False); duo([("REGRESAN HACIA EL SUR EN 2026", BL)], 502, 530, 44, vis(t, g.miles + .15, g.cinc + .3, .35), geo_=False)
    # ---------- 9 · el hueco sigue ahí ----------
    if t > g.cinc:
        z = L(g.cinc + .3, g.ahi - .5, t) * (1 - L(g.tu + .8, g.fin - .8, t)); pon(AME, .10 * z, 0, PIZ, edge=.42 * z, w=1.5); lat = .5 + .5 * math.sin((t - g.ahi) * 5); luz(*CEN, L(g.ahi - .6, g.ahi, t) * (1 - L(g.fin - 1.2, g.fin - .4, t)) * (.5 + .4 * lat), 300, (1., .34, .20)); aro(*CEN, g.ahi, 480, SAL)
        k = L(g.fin - 1.6, g.fin - .7, t); pon("DAR", .24 * k, 0, ORO, edge=0); raya("borde", BORDE, k, 0, 1, 2.4, ORO); q = L(g.fin - 1.0, g.fin - .3, t); raya("plan", PLAN, q * (.55 + .45 * lat), 0, 1, 4.5, BL, .042); duo([("?", OR)], 502, 470, 230, vis(t, g.fin - .1, DUR + 2, .3), geo_=False)
    f.groups = _agrupa(G)
