"""Todo el vídeo en una sola toma: cámara, sucesos y rótulos como funciones del segundo de la voz."""
import os, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.interpolate import PchipInterpolator
import datos
from datos import xyz
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); DUR = 69.0; rad = math.radians
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def L(a, b, t): x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x)
def v_(t, a, b, e=.35, s=.35): return L(a, a + e, t) * (1 - L(b - s, b, t))
def pop(t, a, d=.55): x = (t - a) / d; return 0. if x <= 0 else 1 - math.exp(-5.5 * x) * math.cos(6.5 * x)
def golpe(t, a, d=.6): return 0. if t < a else math.exp(-(t - a) / d * 3)
li = lambda a, b, k: a + (b - a) * k
# ---------- voz ----------
P = [[w, a + .08, b + .22] for w, a, b in json.load(open(RAIZ + "/datos/palabras.json"))]
FIX = {"cinturón": "Cinturón", "sol.": "Sol.", "sol": "Sol", "azufre,": "azufre.", "envuelve": "Envuelve", "75%": "75 %", "personas.": "personas."}
P = [[("Fuego" if w == "fuego" and i < 10 else FIX.get(w, w)), a, b] for i, (w, a, b) in enumerate(P)]
W = lambda s, n=0: [a for w, a, _ in P if w.strip(".,¿?").lower() == s][n]
def trozos():
    r, c = [], []
    for i, p in enumerate(P):
        c.append(p); n = len(" ".join(x[0] for x in c)); sig = P[i + 1] if i + 1 < len(P) else None
        if sig is None or p[0][-1] in ".?" or (p[0][-1] == "," and n > 9) or n + 1 + len(sig[0]) > 21 or (sig[0] in ("desde", "y", "hasta", "pero") and n > 12): r.append(c); c = []
    # nada de dejar un artículo o una preposición colgando al final
    for a, b in zip(r, r[1:]):
        while len(a) > 1 and a[-1][0].lower() in ("el", "la", "los", "las", "del", "de", "al", "en", "un", "una", "y", "a", "su", "se", "no", "del") and len(" ".join(x[0] for x in b)) + len(a[-1][0]) < 24: b.insert(0, a.pop())
    return r
TROZOS = trozos()
# ---------- cámara: poses encadenadas; entre dos poses lejanas vuela por la curva de van Wijk y Nuij (velocidad aparente constante) ----------
# (t, lon, lat, distancia, inclinación, rumbo, apertura del globo, altura del centro[, "v" = se llega volando])
POSES = [(0, -171, 6, 2.46, 0, 0, 1.50, .07), (6.0, -157, 8, 2.32, 0, 0, 1.48, .05), (7.9, -146, 11, 2.60, 0, 0, 1.40, -.12), (8.7, -141, 13, 2.52, 0, 0, 1.33, -.11), (11.0, -97, 38, .98, 17, 0, 1, .13), (11.7, -95, 36, .95, 19, 0, 1, .13),
 (14.7, -70.0, -23, .335, 62, 0, 1, .22, "v"), (19.6, -70.55, -23, .135, 68, 4, 1, .20), (20.45, -70.5, -23, .134, 67.5, 4, 1, .20), (24.0, -147, 3, 2.32, 0, 0, 1.50, .07, "v"), (25.4, -148, 3, 2.32, 0, 0, 1.52, .07), (27.6, -175, 9, 2.30, 0, 0, 1.52, .07), (29.6, -166, 7, 2.25, 0, 0, 1.49, .07),
 (32.3, -68.0, -23, .168, 65, 0, 1, .25, "v"), (35.45, -67.9, -23, .132, 68, -3, 1, .22), (39.0, -80, 12, .98, 30, 0, 1, .14, "v"), (40.9, -88, 33, .98, 20, 0, 1, .14), (43.8, -58, 29, 2.42, 0, 0, 1, .12, "v"), (46.2, -10, 31, 2.40, 0, 0, 1, .12), (48.4, 24, 46, 1.02, 20, 0, 1, .14), (49.0, 27, 46.5, .96, 22, 0, 1, .14),
 (52.1, 117.9, -8.1, .128, 47, -5, 1, .02, "v"), (53.9, 118.0, -8.1, .104, 53, 4, 1, -.02), (56.9, 284.3, 42.6, .27, 32, 1, 1, .12, "v"), (57.5, 284.6, 42.7, .245, 36, 2, 1, .12),
 (59.4, 212, 14, 2.28, 0, 0, 1.36, .07), (61.4, 84, 27, 2.30, 0, 0, 1, .0), (65.6, 72, 27, 2.12, 0, 0, 1, .0), (67.9, 181, 8, 2.44, 0, 0, 1.47, .06), (69.0, 189, 6, 2.46, 0, 0, 1.50, .07)]
def vuelo(a, b, u, rho=1.15):
    """lon, lat y distancia a lo largo del vuelo óptimo entre dos poses"""
    c = math.cos(rad((a[1] + b[1]) / 2)); dx, dy = (b[0] - a[0]) * c, b[1] - a[1]; d = math.hypot(dx, dy); w0, w1 = a[2] * 40, b[2] * 40; r2 = rho * rho
    b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d * d) / (2 * w0 * r2 * d); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d * d) / (2 * w1 * r2 * d); r0, r1 = -math.asinh(b0), -math.asinh(b1); q = r0 + (r1 - r0) * u; f = w0 / r2 * (math.cosh(r0) * math.tanh(q) - math.sinh(r0)) / d; w = w0 * math.cosh(r0) / math.cosh(q) / 40
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, w if w < 2 else 2 + .62 * math.tanh((w - 2) / .62)
def _claves():
    R = [POSES[0][:8]]
    for a, b in zip(POSES, POSES[1:]):
        if len(b) > 8:
            n = 14; e = lambda u: .5 * u + .5 * u * u * (3 - 2 * u)      # casi uniforme: la entrada y la salida las redondea el filtro
            for i in range(1, n): u = i / n; k = e(u); lo, la, D = vuelo(a[1:4], b[1:4], k); h = clamp((D - .5) / 1.6); m = k * k * (3 - 2 * k); R.append((a[0] + (b[0] - a[0]) * u, lo, la, D, li(a[4], b[4], m) * (1 - .8 * h), li(a[5], b[5], m), li(a[6], b[6], m), li(a[7], b[7], m)))
        R.append(b[:8])
    return np.array(R, float)
_K = _claves(); _C = PchipInterpolator(_K[:, 0], np.c_[_K[:, 1:3], np.log(_K[:, 3]), _K[:, 4:]]); _H = 240; _N = int(DUR * _H); _T = np.arange(-_H * 2, _N + _H * 2 + 1) / _H; _V = np.array([360, 0, 0, 0, 0, 0, 0.])
_Q = np.stack([_C(t % DUR) + _V * math.floor(t / DUR) for t in _T])      # el final empalma con el principio, también en velocidad
def _suave(Q, s): x = np.arange(-int(3 * s * _H), int(3 * s * _H) + 1) / _H; g = np.exp(-x * x / (2 * s * s)); g /= g.sum(); return np.stack([np.convolve(np.pad(Q[:, i], len(x) // 2, "edge"), g, "valid") for i in range(Q.shape[1])], 1)
_Q = _suave(_Q, .24)
def ruta(t): x = (t + 2) * _H; i = int(np.clip(math.floor(x), 0, len(_Q) - 2)); return _Q[i] + (_Q[i + 1] - _Q[i]) * (x - i)
GOLPES = [(W("sueltan") + .02, 1.5, .9), (W("terremoto"), .8, 1.6), (W("revientan") + .02, 1.7, .9), (W("tambora") + .82, .8, .8), (W("erupción") + .05, .55, .6)]
def temblor(t): return sum(a * golpe(t, x, d) for x, a, d in GOLPES) + .30 * v_(t, W("sacudida"), 33.6, .2, .4) + li(.12, .75, L(33.8, 35.5, t)) * v_(t, 33.7, 35.62, .3, .05) + .45 * v_(t, 21.6, 25, .3, 1.)
def camara(t):
    lo, la, ld, inc, rum, A, sy = ruta(t); D = math.exp(ld); up = xyz(lo, la); e = np.array([-math.sin(rad(lo)), math.cos(rad(lo)), 0]); n = np.cross(up, e); i, r = rad(inc), rad(rum); d = n * math.cos(r) + e * math.sin(r)
    ro = up + D * (up * math.cos(i) - d * math.sin(i)); cf = (up - ro) / np.linalg.norm(up - ro); cu = up * math.sin(i) + d * math.cos(i); cr = np.cross(cf, cu); s = temblor(t) * .0085
    if s > 1e-5: a = [sum(math.sin(t * f * 6.283 + k * p) for f, p in ((7.3, 1.7), (11.9, 4.1), (17.3, 2.3))) / 2 for k in (1, 2, 3)]; cf = cf + cr * a[0] * s + cu * a[1] * s; cf /= np.linalg.norm(cf); cr = np.cross(cf, cu + cr * a[2] * s * .5); cr /= np.linalg.norm(cr); cu = np.cross(cr, cf)
    ty = .5333; tx = .30; M = np.zeros((4, 4)); M[0, :3] = cr / tx; M[1, :3] = cu / ty + sy * cf; M[3, :3] = cf; M[:, 3] = -M[:, :3] @ ro; return dict(ro=ro, cr=cr, cu=cu, cf=cf - cu * sy * ty, tf=(tx, ty), vp=M, A=A, ac=up, D=D, f0=cf, t=t)
def deforma(g, V):
    """dirección geográfica → dirección en el globo abierto"""
    if V["A"] < 1.0005: return g
    c = np.clip(g @ V["ac"], -1, 1); th = np.arccos(c); k = g - c[..., None] * V["ac"]; k = k / np.maximum(np.linalg.norm(k, axis=-1, keepdims=True), 1e-9); q = th / V["A"]; return V["ac"] * np.cos(q)[..., None] + k * np.sin(q)[..., None]
def proy(p, V): q = np.append(p, 1.) @ V["vp"].T; return (q[0] / q[3] * .5 + .5) * 1080, (.5 - q[1] / q[3] * .5) * 1920, q[3]
def visible(p, V):
    d = p - V["ro"]; l = np.linalg.norm(d); d = d / l; b = V["ro"] @ d; q = b * b - V["ro"] @ V["ro"] + .996; return q < 0 or -b - math.sqrt(q) > l - .02
# ---------- volcanes ----------
VOL = datos.volcanes(); RNG = np.random.default_rng(5); VOL = VOL[(VOL[:, 0] < -118.5) | (VOL[:, 0] > -103) | (VOL[:, 1] < 30) | (VOL[:, 1] > 49)]; NV = len(VOL); VG = xyz(VOL[:, 0], VOL[:, 1]); VU = VOL[:, 3]; AZ = RNG.random((NV, 4)); VH = np.maximum(VOL[:, 2], 0)
C0 = xyz(-69.5, -23.); E0 = np.array([-math.sin(rad(-69.5)), math.cos(rad(-69.5)), 0]); N0 = np.cross(C0, E0); XV = .0289; CV = C0 * math.cos(XV) + E0 * math.sin(XV); TAMB = xyz(118.0, -8.25)
def _luces():
    """umbral de ruido que deja encendida una fracción dada de la luz real de las ciudades"""
    import globo; from scipy.ndimage import map_coordinates as mc
    n = globo.ruido()[..., 1].astype("f4") / 255; q = np.load(datos.B + "noche.npy", mmap_mode="r")[::8, ::8].astype("f4"); h, w = q.shape; g = xyz(*np.meshgrid(-180 + (np.arange(w) + .5) / w * 360, 90 - (np.arange(h) + .5) / h * 180)); f = lambda k: mc(n, [(g[..., i] * k * 80 - .5) for i in (2, 1, 0)], order=1, mode="grid-wrap"); v = (.6 * f(1.3) + .4 * f(3.1)).ravel(); p = q.ravel() ** 1.25; i = np.argsort(v); c = np.cumsum(p[i]); return c[::200] / c[-1], v[i][::200]
_LU = None
def umbral(k):
    global _LU
    if k > .999: return 2.
    if _LU is None: _LU = _luces()
    return float(np.interp(k, *_LU)) + .05 * L(.9, 1, k)
def sucesos(t, V):
    D = V["D"]; U = dict(T=float(t), ac=tuple(V["ac"]), A=float(V["A"]), ce=tuple(E0), cn=tuple(N0), cc=tuple(CV))
    ex = float(np.interp(D, [.12, .3, .8, 1.6, 2.6], [5.5, 8, 14, 18, 20])) / 6371000; mar = v_(t, 12.6, 23.2, 2.0, 1.9) + v_(t, 30.7, 38.2, 1.5, 2.2)
    U.update(ex=ex, seco=mar * .8)
    # países
    a = [pop(t, W(q) - .06) * (1 - L(28.3, 29.0, t)) * .042 for q in ("chile", "alaska", "japón", "indonesia")]; ny = pop(t, W("nueva") - .05) * (1 - L(57.6, 58.4, t)) * .0075; U.update(lift=tuple(a), liftny=ny)
    cono = .0105 * (v_(t, 12.6, 22.6, .6, .4) if t < 25 else v_(t, 30.6, 37.6, .3, .5)); U["cono"] = cono
    fr = L(21.55, 24.9, t) if t < 40 else 0; U.update(frente=-1. if t < W("sueltan") else (.17 * L(W("sueltan"), W("sueltan") + .22, t) + .89 * (.5 * fr + .5 * clamp((t - 21.55) / 3.3)) if t < 31.6 else 0), falla0=v_(t, 12.9, 20.8, .8, .3) * .8, fallaW=float(np.interp(D, [.15, .4, 1., 2.4], [.05, .10, .28, .55])), temblor=.006 * clamp(D / 1.2, .10, 1) * v_(t, W("sueltan"), 26.5, .15, 1.5))
    if t >= 28.2: U["frente"] = 1.06 if t < 31.75 else 0; U["fallaW"] *= (1 - .35 * L(28.2, 29.2, t)) * (1 - .985 * L(30.95, 31.75, t))
    hm = max(ex * 6500, 0) + max(*a, ny) * 1.2 + U["temblor"] + .0004; U.update(hmax=max(hm, cono * 1.2), NM=int(np.interp(D, [.1, .5, 1.5], [90, 64, 34])) + (18 if max(a) > .002 else 0))
    # luz
    # (derecha, arriba, hacia la cámara)
    S = [(0, -.62, .55, .62), (6.6, -.60, .60, .55), (7.6, .13, .405, -.92), (8.7, .13, .405, -.92), (10.6, -.5, .6, .7), (13, -.6, .55, .6), (30, -.62, .55, .62), (31.5, -.55, .55, .62), (37, -.5, .6, .62), (42, -.45, .55, .75), (57.4, -.5, .55, .7), (69, -.62, .55, .62)]; q = np.array([PchipInterpolator([k[0] for k in S], [k[i] for k in S])(t) for i in (1, 2, 3)]); s = V["cr"] * q[0] + V["cu"] * q[1] - V["f0"] * q[2]
    if t > 9.4 and D < 1.4: s = s + V["ac"] * .9 * L(1.4, .7, D)
    U["sol"] = tuple(s / np.linalg.norm(s)); osc = v_(t, 7.9, 10.3, 1.0, 1.3); med = L(W("parece") - .02, W("medianoche") + .25, t) * (1 - L(41.6, 43.2, t)); apa = v_(t, W("apaga"), 49.6, .9, .8); noc = v_(t, 57.4, 90, 1.9, .1) * (1 - L(66.0, 68.6, t)); gan = 1 - L(8.9, 10.8, t) if t < 20 else L(66.4, 68.8, t)
    U["sunI"] = 1.22 * (1 - .52 * gan) * (1 - .93 * osc) * (1 - .985 * med) * (1 - .75 * apa) * (1 - .97 * noc) * (1 - .45 * v_(t, 23, 30.8, .8, .6)); U["amb"] = .17 * (1 - .4 * gan) * (1 - .55 * osc) * (1 - .62 * med) * (1 - .3 * apa) * (1 - .78 * noc); U["suncol"] = tuple(li(np.array([1., .95, .88]), np.array([1., .42, .16]), max(L(7.7, 8.7, t) * (1 - L(9.1, 10.4, t)), .85 * L(38.9, 40.3, t) * (1 - L(41.2, 43.2, t))))); U["atm"] = .95 * (1 - .5 * noc); U["atmc"] = tuple(li(np.array([.20, .42, .95]), np.array([.62, .50, .34]), max(.8 * v_(t, 8, 9.8), .7 * v_(t, 38, 42.4, 1, .8), .6 * v_(t, 44.8, 50, 1, .8)))); U["bruma"] = .05 * L(1.2, .4, D)
    U["solV"] = v_(t, 7.0, 9.0, .5, .8); U["solC"] = tuple(li(np.array([1., .90, .72]), np.array([1., .16, .03]), L(7.75, 8.6, t)))
    U.update(cult=max(v_(t, 9.3, 12.8, .7, .7), v_(t, 46.9, 49.9, .6, .6)), seca=L(W("quedaría") + .05, W("comida") + .35, t) if t < 20 else .25, helada=L(W("congela") - .1, 49.0, t) * (1 - L(49.5, 51.2, t)) + .10 * v_(t, 46, 47.8), nieve=L(W("nevó") + .35, W("york") + .35, t) * (t < 59.3), nieveO=1 - L(57.5, 58.8, t), bord=.07 * L(2., 1., D) * L(.15, .6, D))
    # fuego del anillo
    bra, bF = 0., 0.
    if t < 10.4: bra, bF = li(.10, 1.06, clamp((t + 1.25) / 3.1)), (.80 + .7 * golpe(t, W("erupción") + .1, 1.) + .35 * v_(t, 4.8, 7.2)) * (1 - L(8.9, 10.3, t))
    elif 35.5 < t < 46: bra, bF = 1.1, L(35.6, 36.4, t) * (1 - L(43.6, 45.4, t)) * 1.1
    elif 57.6 < t < 62: bra, bF = 1.1, v_(t, 57.7, 61.6, .7, 1.2) * 1.35
    elif t > 66: bra = L(66.2, 67.7, t) * 1.06 if t < 67.7 else 1.06 - .633 * L(67.9, 69.0, t); bF = .8
    U.update(brasa=bra, brasaF=bF, brasaR=float(np.interp(D, [.15, .4, 1., 2.5], [.10, .2, .42, .85])))
    U.update(noct=max(med * 1.05, max(0., noc * 2.2 - 1.2)), quedan=umbral(1 - .75 * clamp(.70 * L(W("75 %") + .1, W("75 %") + 1.3, t) + .10 * L(W("tres"), W("tres") + .4, t) + .10 * L(W("cada", 0), W("cada", 0) + .4, t) + .10 * L(W("cuatro"), W("cuatro") + .4, t)) if 50 < t < 66.3 else (1. if t < 50 else .25 + .75 * L(66.3, 68, t))))
    # mantos
    U.update(cenH=float(np.interp(D, [.3, .9, 2.3], [.026, .042, .052])), cenO=1. * 1, cen=0., cenD=0., sul=0., sulO=1.)
    if t < 11.2: U["cen"] = li(0, 34, L(4.4, 9.6, t)); U["cenD"] = L(9.0, 11.1, t)
    elif 35.9 < t < 46.6: U["cen"] = li(0, 66, clamp((t - 35.9) / 4.6) ** 1.35); U["cenD"] = L(43.0, 46.5, t); U["cenO"] = (1 - .62 * L(39.85, 40.7, t) * (1 - .75 * L(41.3, 43.2, t)))
    if 43.4 < t < 51.3: U["sul"] = li(0, 175, clamp((t - 43.5) / 3.6) ** 1.35); U["sulO"] = 1.0 * (1 - .72 * L(46.9, 47.9, t)) * (1 - L(49.2, 51.2, t))
    if 53.6 < t < 58.2: U["sul"] = li(4, 150, clamp((t - 53.8) / 2.)); U["sulO"] = .45 * L(53.7, 54.6, t) * (1 - .7 * L(55.6, 56.4, t)) * (1 - L(57.4, 58.1, t))
    # corte
    # se abre cuando la cámara ya mira al norte y el plano queda bajo el borde del cuadro: la pared entra desde abajo, sin huecos
    ab = L(13.6, 15.0, t) * (1 - L(20.75, 22.15, t)) if t < 25 else (L(31.25, 32.35, t) * (1 - L(36.1, 37.7, t))); U["cd"] = -1. if ab <= .0005 else -(.31 if t < 18 or 25 < t < 34 else .42) * (1 - ab) ** 1.6
    U.update(calor=.8, traba=(v_(t, 15.9, 21.6, 1.4, .5) * li(.45, 1.5, L(16.6, 19.4, t)) + 2.2 * golpe(t, W("sueltan"), .9)) if t < 25 else .25, magma=.55 * v_(t, 14.6, 22.8, .8, .5) if t < 25 else v_(t, 30.8, 38, .4, .4), sube=0. if t < 25 else (.10 * L(33.9, 34.35, t) + .30 * L(W("sube"), W("sube") + .45, t) + .42 * L(W("sube", 1), W("sube", 1) + .5, t) + .18 * L(W("revientan") - .15, W("revientan"), t)), burb=v_(t, 32.0, 38, .8, .5) * li(.45, 1., L(32.3, 34.8, t)), agita=(1.6 * v_(t, W("sacudida"), 33.7, .2, .4) + .8 * v_(t, 33.7, 36.4, .3, .4)) if t > 25 else 2. * golpe(t, W("sueltan"), 1.4))
    if t > 53: U["des"] = 0.
    U["des"] = .30 * v_(t, 51.0, 56.0, .7, 1.0); U["expo"] = 1.08 * (1 + .28 * golpe(t, W("sueltan"), .5) + .35 * golpe(t, W("revientan"), .5) + .15 * golpe(t, W("erupción") + .05, .5)); U["det"] = "andes" if 12.6 < t < 22.6 or 30.7 < t < 37.9 else "tambora" if 50.6 < t < 54.6 else "ny" if 55.4 < t < 58.4 else None; U["sat"] = 1.02
    # sombras del relieve solo de cerca o con países levantados; relámpagos dentro de la ceniza; viento del oeste
    U["NS"], U["lch"] = (7, float(np.interp(D, [.12, .4, 1.2], [.0030, .007, .016]))) if D < 1.45 or max(a) > .002 else (0, .01); U["viento"] = .55; F = lambda a_: max(0., golpe(t, a_, .22) + .7 * golpe(t, a_ + .13, .16)); z = (1 - L(42.6, 43.4, t)) * (38 < t < 43.5); U["rayo"] = tuple(z * q * 1.6 for q in (F(39.15) + F(40.9), F(39.75) + F(41.5), F(40.35) + F(42.1))); U["ry0"], U["ry1"], U["ry2"] = (tuple(map(float, xyz(*q))) for q in ((-103, 21), (-84, 11), (-119, 40))); return U
def columnas(t, V, U):
    """base, dirección, (alto, radio, crecimiento, semilla), (fuego, opacidad) de cada columna eruptiva, de lejos a cerca"""
    D, R = V["D"], []; sal = 0.
    if t < 10.6:
        ini = -1.25 + 2.9 * VU + AZ[:, 0] * .3 - .8 * (VU < .30); op = (1 - L(8.9, 10.4, t)); cr = np.clip((t - ini) / 1.7, 0, 1); esc = .55 + .45 * L(2.75, 3.6, t); sal = 1
    elif 35.55 < t < 46.0: far = np.linalg.norm(VG - CV, axis=1); ini = 35.62 + np.minimum(far * 1.7, 1.5) + AZ[:, 0] * .35; cr = np.clip((t - ini) / 1.5, 0, 1); op = (1 - L(43.6, 45.8, t)) * (1 - .9 * L(37.7, 39.1, t)); esc = 1.; sal = 1
    elif 57.6 < t < 61.6: cr = np.ones(NV); op = v_(t, 57.7, 61.4, .6, 1.); esc = 1.; sal = 1
    elif t > 66.2: ini = 66.4 + VU * 1.3; fin = np.clip((1.25 - 2.9 * VU - AZ[:, 0] * .3 + .8 * (VU < .30)) / 1.7, 0, 1); cr = np.clip((t - ini) / 1.2, 0, 1); cr = cr + (fin - cr) * L(67.9, 68.95, t); op = 1.; esc = li(1, .55, L(67.8, 68.9, t)); sal = 1
    if sal:
        k = float(np.interp(D, [.15, .3, .7, 1.2, 2.5], [.030, .036, .058, .082, .125])); s = deforma(VG, V); cr = 1 - (1 - cr) ** 2.2; alto = k * (.42 + .95 * AZ[:, 1] ** 1.6) * esc; b = s * (1 + VH[:, None] * U["ex"] * .9); d = b - V["ro"]; dist = np.linalg.norm(d, axis=1)
        if D < .5: cr = np.where(np.linalg.norm(VG - CV, axis=1) < .014, 0, cr)
        m = (AZ[:, 0] < np.interp(D, [.3, 1., 2.3], [.75, .50, .36])) & (cr > .02) & ((s @ V["f0"]) < .42) & (op > .01); R = np.c_[b, s, alto * (.35 + .65 * cr), alto * (.34 + .20 * AZ[:, 2]), np.maximum(cr, .05), AZ[:, 3] * 7, 1.15 * np.ones(NV), op * np.clip(cr * 5, 0, 1)][m]
    X = []
    if 35.6 < t < 38.6: g = 1 - (1 - clamp((t - 35.62) / 1.8)) ** 2.4; X.append(np.r_[CV * (1 + U["cono"] * .82), CV, .100 * (.12 + .88 * g), .044 * (.45 + .55 * g), max(.05, g), 2.3, 1.5, 1 - L(37.8, 38.5, t)])
    e = W("hizo")
    if e < t < 56: g = 1 - (1 - clamp((t - e - .05) / 1.9)) ** 2.3; X.append(np.r_[TAMB * (1 + 2600 * U["ex"]), TAMB, .050 * (.12 + .88 * g), .023 * (.42 + .58 * g), max(.05, g), 4.1, 1.5, L(e, e + .15, t) * (1 - L(54.8, 55.6, t))])
    U["pen"], U["penO"] = (0., 0., 0., 0.), 0.
    if X: q = X[-1]; c = q[:3] + q[3:6] * q[6] * .80 * q[8] ** .3; U["pen"], U["penO"] = (*map(float, c), float(q[7] * (.35 + .65 * q[8]))), float(q[11] * min(1, q[8] * 3))
    U["colH"] = (float(k * .85 * esc), float(k * .85 * esc * .44), float(max(U["brasa"], 0) if U["brasaF"] > .05 else -1)) if sal else (0., 0., 0.)
    if X: R = np.r_[R, X] if len(R) else np.array(X)
    U.setdefault("NP", 12)
    if not len(R): return None
    U["NP"], U["NL"] = (60 if 51 < t < 57 else 40, 4) if D < .7 else (18, 3); return R[np.argsort(-np.linalg.norm(R[:, :3] - V["ro"], axis=1))]
def triangulos(t, V):
    a, b = W("hay") - .15, 31.0
    if not a < t < b: return None
    s = deforma(VG, V); ini = a + VU * 1.15 + AZ[:, 0] * .12; k = np.array([pop(t, i, .35) for i in ini]); o = np.clip((t - ini) / .1, 0, 1) * (1 - L(30.3, 30.95, t)); m = (o > .01) & ((s @ V["f0"]) < .30); return np.c_[s * 1.006, 0 * k, 17 * k, o][m][np.argsort((s @ V["f0"])[m])]
# ---------- rótulos ----------
FT = RAIZ + "/public/fonts/"; _f = {}; _s = {}
def fuente(n, px):
    if (n, px) not in _f: _f[n, px] = ImageFont.truetype(FT + n + ".ttf", px)
    return _f[n, px]
def texto(s, n, px, col=(255, 255, 255), tr=0., E=1.):
    """sprite RGBA premultiplicado con sombra suave; px a 1080 de ancho, E = escala de salida"""
    k = (s, n, px, col, tr, E)
    if k in _s: return _s[k]
    f = fuente(n, max(6, round(px * E))); m = round(px * E * .55); w = sum(f.getlength(c) + tr * px * E for c in s) if tr else f.getlength(s); h = round(px * E * 1.3); im = Image.new("L", (int(w) + 2 * m, h + 2 * m), 0); d = ImageDraw.Draw(im)
    if tr:
        x = m
        for c in s: d.text((x, m + h / 2), c, 255, f, "lm"); x += f.getlength(c) + tr * px * E
    else: d.text((m, m + h / 2), s, 255, f, "lm")
    a = np.asarray(im, "f4") / 255; so = np.asarray(im.filter(ImageFilter.GaussianBlur(px * E * .16)), "f4") / 255 * 1.0; so2 = np.asarray(im.filter(ImageFilter.GaussianBlur(px * E * .05)), "f4") / 255; so = np.clip(so * .75 + so2 * .5, 0, .85); al = a + so * (1 - a); _s[k] = np.dstack([a[..., None] * np.array(col, "f4"), al]); return _s[k]
def pega(im, sp, x, y, a=1., ax=.5):
    """x,y en píxeles de salida (centro)"""
    if a <= .004: return
    h, w = sp.shape[:2]; x0, y0 = int(round(x - w * ax)), int(round(y - h / 2)); u0, v0, u1, v1 = max(0, x0), max(0, y0), min(im.shape[1], x0 + w), min(im.shape[0], y0 + h)
    if u1 <= u0 or v1 <= v0: return
    q = sp[v0 - y0:v1 - y0, u0 - x0:u1 - x0]; im[v0:v1, u0:u1] = im[v0:v1, u0:u1] * (1 - q[..., 3:] * a) + q[..., :3] * a
M7, M8 = "montserrat-700", "montserrat-800"; YS = 1405
def subtitulo(im, t, E):
    for i, c in enumerate(TROZOS):
        fin = min(c[-1][2] + .45, TROZOS[i + 1][0][1] - .05 if i + 1 < len(TROZOS) else 1e9)
        if not c[0][1] - .05 <= t < fin: continue
        f = fuente(M7, round(62 * E)); esp = f.getlength(" "); ws = [f.getlength(w[0]) for w in c]; x = im.shape[1] / 2 - (sum(ws) + esp * (len(c) - 1)) / 2
        for w, l in zip(c, ws):
            k = clamp((t - w[1] + .05) / .10)
            if k > 0: sp = texto(w[0], M7, 62, E=E); pega(im, sp, x - round(62 * E * .55), YS * E + (1 - k) * 7 * E, k, 0.)
            x += l + esp
def nombre(im, t, V, E, s, lo, la, a, b, px=58, alt=.05, dy=-46, dx=0, col=(255, 255, 255), n=M8):
    k = v_(t, a, b, .22, .25)
    if k <= 0: return
    p = deforma(xyz(lo, la)[None], V)[0] * (1 + alt)
    if not visible(p, V): return
    x, y, _ = proy(p, V); sp = texto(s, n, px, col, .02, E); m = sp.shape[1] / 2 / E - px * .55 + 44; x = clamp(x + dx, m, 1080 - m); y = clamp(y + dy, 255, 1300); pega(im, sp, x * E, (y + (1 - k) * 10) * E, k)
def fijo(im, t, E, s, x, y, a, b, px, n=M8, col=(255, 255, 255), tr=0., e=.25, z=.3): k = v_(t, a, b, e, z); k > 0 and pega(im, texto(s, n, px, col, tr, E), x * E, (y + (1 - L(a, a + e, t)) * 14) * E, k)
def nieve(im, t):
    k = v_(t, W("nevó") + .1, 58.2, .6, .6)
    if k <= 0: return
    import cv2; h, w = im.shape[:2]; r = np.random.default_rng(3); n = 420; z = r.random(n) ** 2 * .9 + .1; v = .10 + .26 * z; x = (r.random(n) + .02 * np.sin(t * 1.4 + r.random(n) * 6) + t * .035 * z) % 1; y = (r.random(n) + t * v) % 1.04 - .02; lay = np.zeros((h, w), "f4")
    for a, b, q in zip(x, y, z): cv2.circle(lay, (int(a * w * 8), int(b * h * 8)), int((.7 + 3.0 * q) * w / 540 * 8), .30 + .5 * (1 - q), -1, cv2.LINE_AA, 3)
    lay = cv2.GaussianBlur(lay, (0, 0), .7 * w / 540) * k; im[:] = im * (1 - lay[..., None]) + 245 * lay[..., None]
def rotulos(im, t, V):
    E = im.shape[1] / 1080; im = im.astype("f4"); nieve(im, t); N = lambda *a, **k: nombre(im, t, V, E, *a, **k); AM = (255, 196, 92)
    N("PLACA DE NAZCA", -73.6, -20.6, W("placas") - .1, 20.3, px=44, alt=.0, dy=-10); N("PLACA SUDAMERICANA", -65.0, -19.0, W("placas") + .35, 20.3, px=44, alt=.012, dy=-90)
    N("CHILE", -71, -34, W("chile") - .05, 28.5, dy=-20, dx=-30); N("ALASKA", -152, 65, W("alaska") - .05, 28.5, dy=-50); N("JAPÓN", 138, 38, W("japón") - .05, 28.5, dy=-60, dx=20); N("INDONESIA", 116, -2, W("indonesia") - .05, 28.5, dy=74, dx=60)
    fijo(im, t, E, "12:00", 540, 330, W("mediodía") - .05, 41.75, 118, tr=.01); fijo(im, t, E, "DEL MEDIODÍA", 540, 418, W("mediodía") + .08, 41.75, 40, M7, tr=.06)
    N("TAMBORA", 118.0, -8.25, W("tambora") - .05, 54.0, px=66, alt=.0, dy=170); fijo(im, t, E, "1815", 540, 330, W("1815") - .05, W("año") + .1, 150); fijo(im, t, E, "JUNIO DE 1816", 540, 330, W("junio") - .1, 57.75, 84); N("NUEVA YORK", -75.6, 42.9, W("nueva") - .03, 57.75, px=62, alt=.012, dy=-10)
    fijo(im, t, E, "75 %", 540, 335, W("75 %") - .03, 66.0, 230); fijo(im, t, E, "de la humanidad", 540, 478, W("humanidad") - .55, 66.0, 50, M7); fijo(im, t, E, "Estimación basada en estudios de invierno nuclear", 540, 1500, W("75 %") + .4, 66.0, 29, "montserrat-500", (226, 230, 236))
    fijo(im, t, E, "¿Qué volcán", 540, 1340, 66.25, 68.85, 82, e=.35, z=.35); fijo(im, t, E, "tienes más cerca?", 540, 1440, 66.4, 68.85, 82, e=.35, z=.35); subtitulo(im, t, E); return np.clip(im, 0, 255).astype("u1")
def cuadro(g, t):
    V = camara(t); h = .19 / float(os.environ.get("FPS", 30)); V["mov"] = (camara(t - h)["vp"], camara(t + h)["vp"]); U = sucesos(t, V); return rotulos(g.cuadro(V, U, columnas(t, V, U), triangulos(t, V)).copy(), t, V)
