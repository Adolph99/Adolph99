"""Todo el vídeo en una sola toma: pistas de cámara, dobleces y objetos, colocados por PALABRA (src/tiempos.json)."""
import json, math, os, re, unicodedata, numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from motor import *
J = json.load(open(f"{AQUI}/src/tiempos.json")); DUR = J["duracion"]; D = {d["id"]: d for d in J["dialogos"]}
nor = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()))
def cue(d, w=None, n=0, fin=False):
    if w is None: return D[d]["fin" if fin else "inicio"]
    return [p for p in D[d]["palabras"] if nor(p[0]) == nor(w)][n][2 if fin else 1]
sm = lambda a, b, x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(float(np.clip((x - a) / (b - a), 0, 1)))
def ven(t, a, b, e=.28, s=.28): return sm(a, a + e, t) * (1 - sm(b - s, b, t))       # aparece y se va
HZ = 120; TT = np.arange(int(DUR * HZ) + 1) / HZ
class Pista:
    """puntos (t, valor) → curva suave que cierra el bucle"""
    def __init__(s, *K, sig=.13, log=False, gira=0.):
        K = sorted(K); t = np.array([k[0] for k in K]); v = np.array([k[1] for k in K], float); v = np.log(v) if log else v; s.log = log
        t2 = np.concatenate([t - DUR, t, t + DUR]); v2 = np.concatenate([v - gira, v, v + gira]); g = np.arange(-2 * HZ, int((DUR + 2) * HZ)) / HZ; s.y = gaussian_filter1d(PchipInterpolator(t2, v2)(g), sig * HZ)
    def __call__(s, t): x = float(np.interp(t, np.arange(len(s.y)) / HZ - 2, s.y)); return math.exp(x) if s.log else x
def escalon(*E, ini=0.):
    """pista de escalones: (t_inicio, t_fin, valor)"""
    def f(t):
        v = ini
        for a, b, x in E: v += (x - v) * sm(a, b, t)
        return v
    return f
# ---------- instantes ----------
c = cue
B = dict(p2=c("P2", "plana") - .22, p3=c("P3", "plana") - .22, r3=c("P3", "Si"), p4=c("P4", "plana") - .22, r4=c("R4", "globo") - .25, p5=c("P5", "plana") - .22, r5=c("R5", "esfera") - 1.25, p6=c("P6", "plana") - .22, r6=c("R6", "En") - .45, r7=c("R7", "plana") - .55, fin=c("R7", "redondo") - .75, bucle=c("R7", "aun") + .2)
kk = escalon((4.45, 5.15, 1), (B["p2"], B["p2"] + .75, 0), (c("R2") + .02, c("R2") + .95, 1), (B["p3"], B["p3"] + .75, 0), (B["r3"], B["r3"] + .85, 1), (B["p4"], B["p4"] + .8, 0), (B["r4"], B["r4"] + 1.15, 1), (B["p5"], B["p5"] + .8, 0), (B["r5"], B["r5"] + 1.15, 1), (B["p6"], B["p6"] + .8, 0), (B["r6"], B["r6"] + 1.1, 1), (B["r7"], B["r7"] + 1., 0), (B["fin"], B["fin"] + 1., 1), (B["bucle"], B["bucle"] + 1.15, 0))
GOLPES = [(B[x], 0) for x in ("p2", "p3", "p4", "p5", "p6", "r7", "bucle")] + [(c("R2") + .02, 1)] + [(B[x], 1) for x in ("r3", "r4", "r5", "r6", "fin")]
grueso = escalon((2.6, 3.4, 0), (B["p4"] + .55, B["p4"] + 1.5, 1), (B["r4"] - .5, B["r4"] + .1, 0), (B["p6"] + .55, B["p6"] + 1.4, 1), (72.6, 73.2, 0), (B["bucle"] + .75, DUR - .02, 1), ini=1.)
q2_ = c("P2", "Dicen"); muro_ = escalon((2.9, 3.6, 0), (q2_ - .9, q2_ - .3, 1), (c("R2"), c("R2") + .4, 0), (c("P4", "como") - .55, c("P4", "muro") + .5, 1), (B["r4"] - .4, B["r4"] + .2, 0), (B["p6"] + .4, B["p6"] + 1.3, 1), (B["r6"] - .1, B["r6"] + .3, 0), (B["bucle"] + .75, DUR - .02, 1), ini=1.)
# ---------- cámara ----------
PL = (-32.8655, -71.5108); EY = .030; q2 = c("P2", "Dicen"); z2 = c("P2", "con"); r2 = c("R2"); m2 = c("R2", "más"); r3 = c("R3"); r4 = c("R4"); sl = c("R4", "Santiago"); vu = c("R4", "Pero"); r5 = c("R5"); t3, t4 = c("R5", "tercera"), c("R5", "cuarta"); p6 = c("P6"); r6 = c("R6"); an = c("R6", "Antártida"); so = c("R6", "Sol"); un = c("R6", "Y"); r7 = c("R7")
#        t         lat   lon    dist  incl rumbo hondo fov alza sube
CAM = [(0.,        90., -80.,  16.4,  60,   0,   0.,  1.,  0,  .02), (2.05, 90., -73., 15.4, 58, 0, 0., 1., 0, .02),
       (2.95, -32.5, -70.9, .50, 8, -50, 0, 1., 8, .0), (3.55, PL[0], PL[1] + .070, .0011, 0, -90, 0, 1., 74, .0), (4.55, PL[0], PL[1] + .066, .00050, 0, -90, 0, 1., 80, .0),
       (5.3, PL[0], PL[1] + .05, .0022, 0, -90, 0, 1., 34, .0), (6.15, *PL, .0066, 0, -90, 0, 1., 0, 0.), (9.35, *PL, .0059, 0, -84, 0, 1., 0, 0.), (10.05, PL[0] + .3, -72., .30, 0, -30, 0, 1., 0, .0), (11.15, -14., -74., 7.3, 0, 0, 1., 1., 0, .0), (12.7, -8., -58., 7.1, 0, 0, 1., 1., 0, .0), (13.85, 4., -8., 1.5, 0, 95, .2, 1., 40, 0),
       (q2 + .30, 8., 0., EY, 0, 180, 0, 1., 82, 0), (z2 - .1, 8., 0., EY, 0, 180, 0, 1., 83, 0), (z2 + 1.1, 8., 0., EY, 0, 180, 0, 2.5, 84, 0), (r2 - .05, 8., 0., EY, 0, 180, 0, 2.6, 84, 0), (r2 + 1., 8., 0., EY, 0, 180, 0, 1.1, 77, 0), (m2 - .75, 8., 0., EY, 0, 180, 0, 1.15, 77, 0), (m2 + .55, 8., 0., EY, 0, 180, 0, 2.7, 77, 0), (c("R2", None, fin=True) - .05, 8., 0., EY, 0, 180, 0, 2.9, 77, 0),
       (B["p3"] - .15, 10., -3., .75, 4, 222, 0, 1., 40, 0), (B["p3"] + .85, 22., -8., 4.4, 74, 270, .1, 1., 0, -.05), (B["r3"] + .9, 24., -8., 4.0, 82, 270, .42, 1., 0, .0), (r3 - .1, 27., -8., 4.1, 84, 270, .38, 1., 0, .0), (r3 + 1.4, 26., -8., 2.25, 82, 270, .16, 1., 0, .0), (c("R3", None, fin=True), 31., -8., 2.15, 82, 270, .16, 1., 0, .0),
       (B["p4"] + 1.1, 90., -130., 19.2, 42, 360, 0, 1., 0, .02), (c("P4", "centro", fin=True), 90., -138., 18.6, 42, 360, 0, 1., 0, .02), (c("P4", "muro") - .25, -84., -141., 3.5, 72, 360, 0, 1., 0, .06), (r4 + .25, -85., -143., 3.1, 73, 360, 0, 1., 0, .06), (sl - .1, 90., -140., 21.6, 20, 360, 0, 1., 0, .0), (vu + 1., 90., -140., 21.2, 18, 360, 0, 1., 0, .0), (B["r4"], 88., -140., 21., 14, 360, 0, 1., 0, .0), (B["r4"] + 1.5, -50., -140., 7.0, 0, 360, 1, 1., 0, .02), (c("R4", None, fin=True) + .2, -48., -138., 6.6, 0, 360, 1, 1., 0, .02),
       (c("P5", "Dos") + .25, 27.4, 31.4, .80, 60, 270, 0, 1., 0, .10), (c("P5", "sombras", fin=True), 27.4, 31.4, .66, 62, 270, 0, 1., 0, .10), (c("P5", "Con") + .75, 32., 31.4, 4.0, 82, 270, -.60, 1., 0, .15), (r5 + 2.2, 33., 33., 3.8, 80, 277, -.60, 1., 0, .15), (t3 + .2, 45., 32., 4.6, 80, 276, -.52, 1., 0, .15), (B["r5"], 47., 31.4, 4.7, 80, 270, -.50, 1., 0, .15), (B["r5"] + 1.3, 46., 31.4, 6.6, 84, 270, .35, 1., 0, .0), (p6 + .1, 46., 31.4, 6.5, 84, 270, .35, 1., 0, .0),
       (B["p6"] + 1.35, 90., 10., 19.8, 58, 360, 0, 1., 0, -.03), (r6 - .3, 90., 4., 19.0, 60, 360, 0, 1., 0, -.03), (r6 + .15, 74., 2., 7., 58, 360, 0, 1., 0, .0), (r6 + .55, 48., 0., 2., 68, 360, 0, 1., 0, .0), (r6 + 1.05, 34., 0., .62, 85.5, 360, 0, 1., 0, 0), (B["r6"] - .05, 34., 0., .62, 85, 360, 0, 1., 0, 0),
       (B["r6"] + 1.5, -70., -83., 8.4, 0, 360, 1, 1., 0, .0), (an, -78., -83., 8.6, 0, 360, 1, 1., 0, .0), (un - .2, -80., -83., 8.6, 0, 360, 1, 1., 0, .0), (un + 1.6, -74., -83., 5.6, 24, 360, .85, 1., 0, .0), (r7 - .1, -72., -83., 5.3, 26, 360, .85, 1., 0, .0),
       (B["r7"] + 1.15, 90., -84., 20.8, 0, 360, 0, 1., 0, .05), (B["fin"] - .1, 90., -84., 20.4, 0, 360, 0, 1., 0, .05), (B["fin"] + 1.05, 14., -84., 7.0, 0, 360, 1, 1., 0, .0), (B["bucle"], 16., -83., 6.9, 0, 360, 1, 1., 0, .0), (B["bucle"] + .8, 72., -82., 15.6, 16, 360, 0, 1., 0, .0)]
_t = [q[0] for q in CAM]; assert _t == sorted(_t), [(a, b) for a, b in zip(_t, _t[1:]) if b < a]
P_ = [Pista(*[(q[0], q[i]) for q in CAM], log=i in (3, 7), gira=360. if i == 5 else 0.) for i in range(1, 10)]
# ---------- objetos ----------
def avion():
    """avión de línea sencillo; morro hacia −z, largo ≈ 1"""
    T = []; bl, gr, az = (.90, .92, .93), (.55, .60, .65), (.10, .24, .42)
    def malla(P, col, dos=False):
        m, n, _ = P.shape
        for i in range(m - 1):
            for j in range(n - 1):
                a, b, c_, d = P[i, j], P[i + 1, j], P[i, j + 1], P[i + 1, j + 1]
                for tr in ((a, b, c_), (c_, b, d)):
                    N = np.cross(tr[1] - tr[0], tr[2] - tr[0]); l = np.linalg.norm(N)
                    if l > 1e-12: T.extend([*v, *(N / l), *(col(v) if callable(col) else col)] for v in tr)
    u = np.linspace(0, 1, 26); ra = .050 * np.where(u < .16, np.sqrt(np.clip(1 - (1 - u / .16) ** 2, 0, 1)), np.where(u > .66, 1 - (np.clip(u - .66, 0, 1) / .34) ** 1.6 * .86, 1)); ph = np.linspace(0, 2 * np.pi, 19)
    F = np.stack([ra[:, None] * np.cos(ph), ra[:, None] * np.sin(ph) + np.where(u > .66, (u - .66) * .10, 0)[:, None], np.broadcast_to((u - .5)[:, None], (26, 19))], -1); malla(F[:, ::-1], lambda v: az if v[2] > .36 else bl if v[1] > -.018 else gr)
    def ala(x0, x1, z0, z1, c0, c1, y0, y1, e, col, vert=False):
        s = np.linspace(0, 1, 6); per = np.array([(0, 0), (.08, .5), (.35, .8), (.7, .45), (1, 0), (.7, -.35), (.35, -.5), (.08, -.35), (0, 0)]); P = np.zeros((6, 9, 3))
        for i, a in enumerate(s): ch = c0 + (c1 - c0) * a; P[i] = np.stack([np.full(9, x0 + (x1 - x0) * a), y0 + (y1 - y0) * a + per[:, 1] * ch * e, z0 + (z1 - z0) * a + per[:, 0] * ch], -1)
        if vert: P = P[..., [1, 0, 2]]; malla(P, col); return
        malla(P[:, ::-1], col); Q = P * [-1, 1, 1]; malla(Q, col)
    ala(.03, .47, -.10, .16, .20, .055, -.02, .035, .09, bl); ala(.02, .17, .37, .455, .10, .045, .035, .05, .08, bl); ala(.04, .19, .33, .43, .15, .06, 0, 0, .08, az, True)
    for x in (-.155, .155): r = np.array([.0, .022, .027, .024, .014]); z = np.array([-.105, -.105, -.06, .0, .03]); G = np.stack([x + r[:, None] * np.cos(ph), -.032 + r[:, None] * np.sin(ph), np.broadcast_to(z[:, None], (5, 19))], -1); malla(G[:, ::-1], gr)
    A = np.array(T, "f4")
    # normales suaves en el fuselaje
    return A
BAR = np.fromfile(f"{AQUI}/public/modelos/barco.bin", "f4").reshape(-1, 9)
def cilindro(n=18):
    a = np.linspace(0, 2 * np.pi, n + 1); T = []
    for i in range(n):
        for (u, h) in ((a[i], 0), (a[i], 1), (a[i + 1], 0), (a[i + 1], 0), (a[i], 1), (a[i + 1], 1)): T.append([math.cos(u) * (1 - .55 * h), h, math.sin(u) * (1 - .55 * h), math.cos(u), .2, math.sin(u), .93, .86, .70])
    return np.array(T, "f4")
def slerp(a, b, t): w = math.acos(np.clip(a @ b, -1, 1)); t = np.asarray(t)[..., None]; return (np.sin((1 - t) * w) * a + np.sin(t * w) * b) / math.sin(w)
def ll(v): v = np.asarray(v, float); v = v / np.linalg.norm(v, axis=-1, keepdims=True); return np.degrees(np.arcsin(v[..., 2])), np.degrees(np.arctan2(v[..., 1], v[..., 0]))
def dirs(lat, lon): return punto(lat, lon, 1.) + np.array([0, 0, 1.])
SCL, SYD = (-33.39, -70.79), (-33.95, 151.18); _u = np.linspace(0, 1, 161)
_a, _b = [np.array([(90 - p[0]) * math.cos(R(p[1])), (90 - p[0]) * math.sin(R(p[1]))]) for p in (SCL, SYD)]; _c = _a + (_b - _a) * _u[:, None]; CUERDA = dirs(90 - np.hypot(*_c.T), np.degrees(np.arctan2(_c[:, 1], _c[:, 0]))); ARCO = slerp(dirs(*SCL), dirs(*SYD), _u)
def ruta(m, k, h):
    """de la recta del mapa plano (m = 0) al camino real (m = 1)"""
    v = CUERDA * (1 - m) + ARCO * m; v = v + 1e-9; la, lo = ll(v); return punto(la, lo, k, h), la, lo
CIU = [("Asuán", 24.09, 32.90), ("Alejandría", 31.20, 29.92), ("Kiev", 50.45, 30.52), ("Múrmansk", 68.97, 33.08)]; TROP = 24.09
AMB, CEL, SOLC = (1., .70, .26), (.45, .80, 1.), (1., .80, .42); num = lambda x: f"{int(round(x)):,}".replace(",", ".")

class Toma:
    def __init__(s, m):
        s.m = m; m.modelo("barco", BAR); m.modelo("avion", avion()); m.modelo("poste", cilindro()); J = json.load(open(f"{AQUI}/cache/tex/recortes.json"))
        for n in ("playa8", "playa10", "playa13", "egipto"): m.recorte(np.load(f"{AQUI}/cache/tex/{n}.npy"), *J[n])
    def camara(s, t):
        la, lo, d, inc, ru, ho, fo, al, su = [p(t) for p in P_]; k = kk(t); mira = None; ho = ho * float(np.clip((d - 1.) / 3., 0, 1)) if ho > 0 else ho; bajo = 1 - (sm(.0009, .035, d) if t < 12 else sm(.06, .7, d)); al *= bajo
        if q2 + .2 < t < B["p3"] + .3:
            w = ven(t, q2 + .3, B["p3"] + .25, .9, .4); w *= bajo; mira = (s.barco(t, 1)[0], w, -.05)
            if t > r2 - .1:
                a, b = s.barco(t, 0)[0], s.barco(t, 1)[0]; q = 1 - sm(r2 - .1, r2 + .9, t) * (1 - sm(m2 - .85, m2 + .1, t)); mira = (b * q + ((a + b) / 2) * (1 - q), w, -.05)
        if r6 < t < B["r6"] + .3: w = ven(t, r6 + .1, B["r6"] + .25, .8, .4); S = s.lampara(t); mira = (S, w, -10.5)
        return Camara(la, lo, k, d, inc, ru, ho, fo, su, 0., al, mira)
    # --- barcos: 1 = el que se aleja, 0 = el que aún no ha cruzado
    def barco(s, t, i):
        k = kk(t); d = np.interp(t, [q2, z2 + .2, r2, B["p3"]], [.10, .29, .308, .318]) if i else .196 + .003 * (t - r2); lon = -.35 if i else 1.05 + 2.2 * sm(m2 - 1., m2 + .3, t)
        if i and t > r2 - .2: lon = -.35 - .9 * sm(r2, r2 + 1, t) * (1 - sm(m2 - .8, m2 + .3, t))
        lat = 8 - math.degrees(d); P, N, T, E = marco(lat, lon * (1. if k > .5 else 1.), k); g = R(180 + (52 if i else -48)); F = math.cos(g) * T + math.sin(g) * E; return P, N, F, d
    def lampara(s, t):
        lo = np.interp(t, [p6, B["p6"] + .5, r6, r6 + .9, B["r6"]], [125, 75, -58, -92, -179]); return punto(TROP, lo, 0., .80)
    def pinta(s, t):
        m = s.m; k = kk(t); cam = s.camara(t); g = grueso(t) * (1 - sm(.0, .12, k)); mu = muro_(t) * (1 - sm(0., .25, k)) * (1 - .55 * ven(t, q2 - .4, B['p3'] + .4)); la, lo = cam.ancla; X = {}
        Lc = unit(-.55 * cam.r + .55 * cam.u - .70 * cam.f); L = unit(Lc * k + unit(np.array([0, 0, .62]) - .55 * cam.r - .25 * cam.f * [1, 1, 0]) * (1 - k)); noche = sm(B["r6"] + .1, B["r6"] + .9, t) * (1 - sm(B["r7"] - .2, B["r7"] + .5, t)); osc = sm(B["p6"] + .3, B["p6"] + 1.1, t) * (1 - sm(B["r6"] + .15, B["r6"] + .8, t))
        dia24 = s.giro(t); Ls = np.array([math.cos(R(-23.4)) * math.cos(R(dia24)), math.cos(R(-23.4)) * math.sin(R(dia24)), math.sin(R(-23.4))])
        if noche > 0: L = unit(L * (1 - noche) + Ls * noche)
        suelo = ven(t, 3.2, 6.1, .5, .9); atm = sm(.9, 1., k) * (1 - suelo); d = cam.dist; ins = []; ex = 11 * float(np.clip((d - .2) / 2.5, 0, 1)) + 1.5 * float(np.clip(d / .2, 0, 1)) * (d > .02)
        if 2.4 < t < 11.4: z = -math.log(d); ins = [(0, sm(-1.2, 0., z)), (1, sm(.8, 2.6, z)), (2, sm(3., 4.6, z))]
        elif c("P5") < t < p6 + 1: ins = [(3, sm(B["p5"] + .2, B["p5"] + 1.2, t) * (1 - sm(p6, p6 + .9, t)))]
        foco, fc = (0, 0, 0, 0), (0, 0, 0); S = s.lampara(t)
        if osc > 0: foco = (*S, .55); fc = tuple(np.array([1.5, 1.22, .84]) * 1.35 * osc)
        m.empieza(); barcos = q2 < t < B["p3"] + .75
        m.tierra(cam, k, ex, mu, ins, L=L, luzE=.85 * k * (1 - noche), atm=atm * (1 if d > .5 else .4), liso=ven(t, q2 - .3, B['p3'] + .3, .6, .4), noche=noche, osc=osc * (.84 - .14 * sm(r6, r6 + .8, t)), foco=foco, focoC=fc, limbo=k, bruma=suelo, claro=1. + .06 * (1 - k), enfoque=.30 if barcos else None); m.canto(cam, g * 1.0, unit(L + .25 * cam.r - .25 * cam.f), mu, osc, ex); m.fondo(cam, atm * (1 if d > .5 else .4), L, noche, 1 - suelo, suelo)
        for f in (s.e1, s.e2, s.e3, s.e4, s.e5, s.e6, s.e7): f(t, k, cam, L, noche)
        m.revela(); return m.lee()
    def giro(s, t): return -112 - 360 * sm(so - .1, c("R6", "ocultarse", fin=True) + .1, t) - 14 * (t - so)
    def pin(s, cam, P, txt, a, dx=0, dy=-46, color=AMB, tam=52, sub=None, r=11):
        if a <= .003: return
        x, y, w = cam.px(P)
        if w <= 0: return
        s.m.disco(cam, P, r * (.6 + .4 * a), color, a); s.m.rotulo(x + dx, y + dy, txt, tam, a=a, sub=sub)
    # 1. la playa y el horizonte
    def e1(s, t, k, cam, L, noche):
        if not 4 < t < 13.6: return
        m = s.m; pe = c("R1", "pie"); ho = c("R1", "horizonte"); fuera = 1 - sm(9.4, 9.8, t); a = sm(pe, pe + .35, t); P = punto(*PL, k)
        if a * fuera > 0:
            f = sm(ho - .15, ho + 1.0, t); r = 4.654 / 6371 * f; _, N, T, E = marco(*PL, k); w = np.linspace(0, 2 * np.pi, 181); C = P + r * (np.cos(w)[:, None] * T + np.sin(w)[:, None] * E)
            m.linea(cam, C, (1, 1, 1), 5, .95 * f * fuera, brillo=.2, prof=False); m.disco(cam, P, 15 * a, AMB, a * fuera); x, y, _ = cam.px(P); m.rotulo(x + 74, y + 4, "TÚ", 58, a=a * fuera)
            b = sm(ho + .45, ho + .85, t) * fuera; Q = P + r * (math.cos(R(-60)) * T + math.sin(R(-60)) * E); Q2 = P + r * .06 * (math.cos(R(-60)) * T + math.sin(R(-60)) * E); m.linea(cam, np.array([Q2, Q]), AMB, 4, b, raya=r / 13, prof=False); x, y, _ = cam.px(P * .42 + Q * .58); m.rotulo(x - 18, y - 74, "5 km", 74, a=b)
        q = c("R1", "mide"); b = ven(t, q - .1, 13.35, .3, .3); 
        if b > 0:
            f = sm(q - .1, q + 1.15, t); p0 = dirs(*PL); e = unit(np.cross([0, 0, 1.], p0)); n_ = np.cross(p0, e); tg = e * .92 + n_ * .39; tg = unit(tg - (tg @ p0) * p0); w = np.linspace(0, 2 * np.pi, 241); C = np.array([0, 0, -1.]) + 1.012 * (np.cos(w)[:, None] * p0 + np.sin(w)[:, None] * tg); m.linea(cam, C, AMB, 7, b * k, hasta=f, brillo=.35); m.disco(cam, P, 10, (1, 1, 1), b * k); m.rotulo(540, 372, f"{num(40000 * f)} km", 96, a=b * k, sub="una vuelta entera")
    # 2. los barcos
    def e2(s, t, k, cam, L, noche):
        if not q2 - .3 < t < B["p3"] + .7: return
        m = s.m; a0 = ven(t, q2 - .1, B["p3"] + .45, .4, .4)
        for i in (0, 1):
            a = a0 * (1 if i else sm(r2 + .1, r2 + .8, t) * (1 - .0 * sm(m2, m2 + .5, t))); P, N, F, d = s.barco(t, i); Z = -F; X = np.cross(N, Z); e = .036
            if a <= 0: continue
            m.sombra(cam, P + N * 2e-4 + X * .012 * e, X, Z, .16 * e, .62 * e, .55 * a)
            for sg in (-1, 1): q = np.linspace(0, 1, 24)[:, None]; m.linea(cam, P + N * 1.5e-4 + F * .43 * e - F * q * e * 1.7 + X * sg * e * (.03 + .24 * q), (.86, .92, .95), 2.6 * math.sqrt(cam.t and .3057 / cam.t), .40 * a, funde=.4)
            m.objeto(cam, "barco", P - N * .0004 * e, X, N, Z, e, unit(L + .5 * N), a)
        h = ven(t, r2 + 1.0, m2 - .35, .35, .35)
        if h > 0:
            dh = math.acos(1 / (1 + EY)); az = np.radians(np.linspace(-34, 34, 90)); o = dirs(8., 0.); T = marco(8., 0., 1.)[2]; E = marco(8., 0., 1.)[3]; C = np.array([math.cos(dh * .985) * o + math.sin(dh * .985) * (-math.cos(x) * T + math.sin(x) * E) for x in az]) - [0, 0, 1.]; m.linea(cam, C, (1, 1, 1), 4, h * .9, raya=.0045, prof=False); x, y, _ = cam.px(C[14]); m.rotulo(300, cam.px(C[45])[1] - 150, "Horizonte", 58, a=h)
    # 3. el avión
    def e3(s, t, k, cam, L, noche):
        if not B["r3"] + .1 < t < B["p4"] + .5: return
        m = s.m; h = .055; l0, lon = 4., -8.; a = ven(t, B["r3"] + .5, B["p4"] + .35, .4, .3); P0, N0, T0, E0 = marco(l0, lon, k); t0, t1, tf = B["r3"] + .6, c("P3", "espacio", fin=True), r3 + .1
        amb = a * (1 - sm(tf, tf + .7, t)); s_ = 1.32 * ((t - t0) / (t1 - t0 + .3)) if t > t0 else 0; s_ = max(0, min(s_, 1.7))
        if amb > 0: C = np.array([P0 + N0 * h, P0 + N0 * h + T0 * s_]); m.linea(cam, C, AMB, 5, amb, raya=.030, brillo=.3); m.objeto(cam, "avion", C[1], -E0, N0, -T0, .20, unit(L + .4 * N0), amb)
        b = sm(tf, tf + .5, t) * a
        if b > 0:
            v = 6.4; g = (t - tf) * v + 3.; q = np.linspace(l0, l0 + g, 80); C = punto(q, np.full(80, lon), k, h); m.linea(cam, C, CEL, 5, b, brillo=.3); P, N, T, E = marco(l0 + g, lon, k); m.objeto(cam, "avion", P + N * h, -E, N, -T, .16, unit(L + .4 * N), b)
            for j in range(1, int(g) + 1): f = sm(j - .1, j + 1.2, g); m.linea(cam, np.array([punto(l0 + j, lon, k, h - .012 * f - .004), punto(l0 + j, lon, k, h + .012 * f)]), (1, 1, 1), 4, b * f * .9)
            f = ven(t, c("R3", "grado") - .1, B["p4"] + .3, .3, .25); m.rotulo(540, 452, "1° cada 7 minutos", 88, a=f * a)
    # 4. el mapa plano y el vuelo
    def e4(s, t, k, cam, L, noche):
        if not B["p4"] < t < B["p5"] + .8: return
        m = s.m; a = ven(t, c("P4", "Norte") - .25, c("P4", "centro", fin=True) + .1); s.pin(cam, punto(89.9, 0, k, .01), "Polo Norte", a, 0, -58, CEL, 60)
        b = ven(t, c("P4", "alrededor") + .1, r4 + .3, .35); la0_ = cam.ancla[1]; x, y, _ = cam.px(punto(-88., la0_, k, .24)); m.rotulo(x, y - 46, "Antártida", 84, a=b * 1.)
        sa = ven(t, sl - .05, B["p5"] + .4); sy = ven(t, c("R4", "Sídney") - .15, B["p5"] + .4); mz = sm(B["r4"], B["r4"] + 1.2, t); h = .010 + .02 * mz; f = sm(c("R4", "Sídney") - .05, c("R4", "kilómetros", fin=True) - .2, t); C, la_, lo_ = ruta(mz, k, h)
        w = 7
        if sa > 0: m.linea(cam, C, AMB if mz < .5 else CEL, w, sa * f ** .2, hasta=f, brillo=.35, prof=k > .5)
        v = np.interp(t, [vu, B["r4"], B["r4"] + 1.2, B["p5"]], [0, .62, .62, .99])
        if ven(t, vu - .1, B["p5"] + .3) > 0: i = v * 160; j = int(min(i, 159)); P = C[j] + (C[min(j + 1, 160)] - C[j]) * (i - j); dr = unit(C[min(j + 2, 160)] - C[max(j - 2, 0)]); N = marco(la_[j], lo_[j], k)[1]; X = unit(np.cross(N, -dr)); es = .046 * cam.dist * (.8 if k < .5 else .75); m.sombra(cam, P, X, dr, es * .5, es * .55, .5); m.objeto(cam, "avion", P + N * es * .25, X, N, -dr, es, unit(L + .5 * N), ven(t, vu - .1, B["p5"] + .3))
        s.pin(cam, punto(*SCL, k, h), "Santiago", sa, 6, 62 if mz < .5 else -56, AMB, 54); s.pin(cam, punto(*SYD, k, h), "Sídney", sy, -6, 62 if mz < .5 else -56, AMB, 54)
        km = 25679 * f * (1 - mz) + 11340 * mz; A = ven(t, c("R4", "Sídney"), B["p5"] + .35); ti = c("R4", "Tendría"); ho = ven(t, c("R4", "15") - .1, ti - .02); ve = ven(t, ti + .25, B["r4"] + .25); fi = ven(t, c("R4", "11.000") - .1, B["p5"] + .35)
        m.rotulo(540, 330, f"{num(km)} km", 104, a=A); m.rotulo(540, 428, "en menos de 15 horas", 60, (255, 214, 150), a=ho); m.rotulo(540, 428, "a más de 1.700 km/h", 60, (255, 214, 150), a=ve); m.rotulo(540, 492, "un avión comercial: unos 900", 46, (205, 218, 230), a=ven(t, c("R4", "avión") - .1, B["r4"] + .2)); m.rotulo(540, 428, "a unos 800 km/h", 60, (170, 222, 255), a=ven(t, c("R4", "cuadra") - .35, B["p5"] + .35))
    # 5. las sombras
    def e5(s, t, k, cam, L, noche):
        if not B["p5"] < t < B["p6"] + .7: return
        m = s.m; fin = B["p6"] + .3; so_ = c("P5", "Con"); ap = [c("P5", "Dos") + .1, c("P5", "ciudades") + .1, t3 - .1, t4 - .1]; rr = [so_ + .3, so_ + .45, t3 + .25, t4 + .2]; z = max(cam.dist, .66); hp = float(np.interp(z, [.66, 4.], [.055, .13]))
        for i, (n, la, lo) in enumerate(CIU):
            a = ven(t, ap[i], fin, .35, .3)
            if a <= 0: continue
            P, N, T, E = marco(la, lo, k); al = R(la - TROP); dr = math.cos(al) * N - math.sin(al) * T; so = hp * math.tan(al); X = E
            if so > 1e-4: m.linea(cam, np.array([punto(la, lo, k, 5e-4), punto(la + math.degrees(so) * a, lo, k, 5e-4)]), (.02, .03, .05), 9 if z < 1.5 else 8, .85 * a, acerca=.002)
            m.objeto(cam, "poste", P, X, N, np.cross(X, N), 1., unit(L + .3 * N), 0.) ; e = hp * .045; m.linea(cam, np.array([P, P + N * hp * a]), (.98, .90, .72), 9, a, acerca=.002); m.disco(cam, P, 9, (1, 1, 1), a)
            x, y, _ = cam.px(P); ce = z < 1.6; dy = 58 if i != 1 or not ce else 58; 
            m.rotulo(x + (0 if ce else (-34, 40, 6, 0)[i]), y + (dy if i or ce else dy), n, 50 if ce else 44, a=a)
            f = sm(rr[i], rr[i] + .7, t) * a
            if f > 0:
                g_ = la - TROP; hc = R(g_) / math.tan(al) if i else 6340 / 6371; lg = (hc / math.cos(al)) if i else hc; lar = lg * (1 - sm(0., .25, k)) + 2.6 * sm(0., .25, k); Q = P + N * hp + dr * (lar - hp / math.cos(al) * (k < .5)); m.linea(cam, np.array([Q, P + N * hp]) , SOLC, 5, .95 * a, hasta=f, brillo=.5)
                if i != 1: C = marco(TROP, lo, k); Q0 = C[0] + C[1] * hc; b = sm(rr[i] + .0, rr[i] + .5, t) * a * (1 - sm(0., .12, k)); m.disco(cam, Q, (150 if i == 0 else 96), SOLC, b * (1 if i == 0 else .9), 0)
        x, y, _ = cam.px(punto(TROP, 32.9, k, .995)); m.rotulo(x, y - 96, "Sol cercano", 56, (255, 224, 170), a=ven(t, c("P5", "cercano") - .2, t3 - .1) * (k < .3))
        m.rotulo(540, 330, "¿Dónde está el Sol?", 78, a=ven(t, t3 + .5, B["r5"] + .1)); m.rotulo(540, 330, "Rayos paralelos", 78, a=ven(t, B["r5"] + .75, fin))
    # 6. el Sol
    def e6(s, t, k, cam, L, noche):
        if not p6 < t < B["r7"] + .7: return
        m = s.m; a = ven(t, B["p6"] + .35, B["r6"] + .3, .5, .35)
        if a > 0:
            P = s.lampara(t); d = np.linalg.norm(P - cam.ojo); m.disco(cam, P, float(np.clip(330 * (2. / d) ** 3.2, 46, 460)) if cam.dist < 5 else 170, SOLC, a, 0, prof=False)
            w = np.linspace(-180, 180, 200); b = a * (1 - sm(r6 - .1, r6 + .4, t)); m.linea(cam, punto(np.full(200, TROP), w, 0., .80), SOLC, 3, .45 * b, raya=.09)
        if noche > 0:
            b = noche * sm(B["r6"] + .8, B["r6"] + 1.3, t); g = s.giro(t); r = 1.42; C0 = np.array([0, 0, -1.]); f = lambda x: C0 + r * np.stack([math.cos(R(-23.4)) * np.cos(np.radians(x)), math.cos(R(-23.4)) * np.sin(np.radians(x)), np.full_like(np.asarray(x, float), math.sin(R(-23.4)))], -1)
            m.linea(cam, f(np.linspace(0, 360, 240)), SOLC, 3, .40 * b, raya=.05); m.disco(cam, f(np.float64(g)), 150, SOLC, b, 0, prof=False)
            s.pin(cam, punto(-79.77, -83.32, k, .012), "Union Glacier", b * sm(an - .2, an + .15, t), 0, -56, AMB, 54); m.rotulo(540, 270, "Diciembre de 2024", 78, a=ven(t, c("R6", "diciembre"), so - .15)); fo = c("R6", "ocultarse", fin=True); x = sm(so - .1, fo + .1, t); m.rotulo(540, 280, f"{int(round(24 * x)):02d} h", 104, a=ven(t, so - .02, B["r7"] - .1), sub="con el Sol a la vista")
    def e7(s, t, k, cam, L, noche): pass
