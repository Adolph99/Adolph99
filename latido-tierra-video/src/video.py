"""video.py hoja salida.jpg t … | tramo salida.mp4 f0 f1 | plan      ESC=.5 ligera, 1 final; FPS"""
import os, sys, math, json, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
from globo import Globo, Vista, vec, norm; from tiempos import cue, lineas, FIN, R
ESC = float(os.environ.get("ESC", .5)); FPS = int(os.environ.get("FPS", 30)); W, H = round(1080 * ESC), round(1920 * ESC); HZ = 100; NT = int(FIN * HZ) + 2
MES = "ENERO FEBRERO MARZO ABRIL MAYO JUNIO JULIO AGOSTO SEPTIEMBRE OCTUBRE NOVIEMBRE DICIEMBRE".split(); PUL = json.load(open(R + "/datos/pulso.json"))["total"]
def sm(a, b, x): u = min(1, max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def pista(pts, s=.35):
    """curva suave que pasa por (segundo, valor)"""
    p = sorted(pts); x = np.array([a[0] for a in p], float); y = np.array([a[1:] for a in p], float); t = np.arange(NT) / HZ; v = PchipInterpolator(np.r_[-1, x, FIN + 1], np.vstack([y[0], y, y[-1]]))(t); v = gaussian_filter1d(v, s * HZ, axis=0, mode="nearest"); return lambda q: v[min(NT - 1, max(0, int(round(q * HZ))))]
c = cue; S = {f"S{i}": c(f"S{i}") for i in range(1, 11)}
INI = (-91, 27, 14900, 0, 640)
# ---------- cámara: lon, lat, ancho en km, inclinación, altura en pantalla ----------
CAM = pista([(0, *INI), (S["S2"], -89, 25, 15600, 0, 690), (c("S2", "algunos"), -84, 20, 15000, 0, 690), (S["S3"] - .2, -64, -3, 9800, 10, 740), (c("S3", "noche"), -62, -6, 7600, 16, 760), (c("S3", "golpe"), -61, -6, 7000, 18, 770), (c("S4", "hacen"), -61, -6, 5400, 25, 800), (c("S4", "tus") + .6, -59, -5, 4700, 30, 800), (S["S5"] + .9, -66, 6, 15600, 0, 690), (c("S5", "fuerte"), -72, 10, 15600, 0, 690),
    (c("S6", "enero"), 62, 40, 15600, 0, 690), (c("S6", "enciende"), 74, 44, 15600, 0, 690), (c("S6", "europa"), 40, 43, 15600, 0, 690), (c("S6", "norteamérica"), 8, 42, 15600, 0, 690), (c("S6", "pico"), -62, 37, 15600, 0, 690), (c("S6", "planeta"), -84, 33, 15600, 0, 690), (c("S7", "maíz"), -80, 20, 13600, 0, 690), (c("S7", "amazonía", fin=True), -78, 17, 13600, 0, 690),
    (c("S8", "apaga"), -70, 18, 15600, 0, 690), (c("S8", "despierta"), -32, -18, 15600, 0, 690), (c("S8", "tierra"), -16, -20, 15600, 0, 690), (S["S9"] + .35, -14, 26, 15600, 0, 690), (c("S9", "dióxido"), 6, 42, 14800, 0, 700), (c("S9", "apaga"), 34, 42, 14800, 0, 700), (c("S9", fin=True), 44, 40, 14800, 0, 700), (c("S10", "acabas"), -58, 8, 15600, 0, 690), (FIN - .8, *INI)], .5)
# ---------- semana del año (46 por vuelta); el final enlaza con el principio ----------
SEM = pista([(0, 23), (S["S5"], 23), (c("S5", "fuerte"), 25), (S["S6"] + .8, 27), (c("S6", "enero") - .1, 46), (c("S6", "apagado"), 50), (c("S6", "siberia"), 61), (c("S6", "norteamérica"), 66), (c("S6", "pico"), 69), (c("S7", "amazonía", fin=True), 70.5), (c("S8", "apaga"), 82), (c("S8", "despierta") + .3, 93), (c("S8", "tierra"), 95.5), (S["S9"], 102), (c("S9", "enciende"), 112), (c("S9", "baja"), 121), (c("S9", "apaga"), 133), (c("S9", fin=True), 147), (c("S10", "terminar"), 160), (FIN, 163)], .22)
DIA = pista([(0, 0), (S["S3"] + .2, 0), (c("S3", "noche"), .95), (c("S4", "mínima"), 1), (c("S4", "brillo") + .1, .10), (c("S4", "débil"), .20), (c("S4", "ojos"), 1), (S["S5"] - .35, 1), (S["S5"] + .75, 0)], .15); LUZ = pista([(0, 0), (c("S4", "sol"), 0), (c("S4", "brillo") + .2, .24), (c("S4", "débil"), .15), (c("S4", "tus") + .1, 0), (S["S5"] + .3, 0), (S["S5"] + .5, 1), (FIN - 2.0, 1), (FIN - .9, 0)], .12)
# ---------- horas del CO₂: máximo del día en 14 (mod 24), justo antes de amanecer en la Amazonía; UTC = hora + 21 ----------
TX = c("S2", "es"); HORA = pista([(0, 36), (TX, 197), (S["S3"], 228), (c("S3", "carbono"), 231), (c("S3", "noche") + .45, 242.6), (c("S3", "acumula", fin=True), 253.4), (c("S3", "sale"), 254.2), (c("S3", "golpe"), 260), (c("S3", "un"), 263), (S["S4"], 306), (S["S4"] + 1.2, 331), (FIN, 331)], .10)
# TER: 0 = luz de estudio, 1 = sol a su hora real; se funden, el sol nunca salta
KG = pista([(0, 1), (S["S4"] + .1, 1), (S["S4"] + .9, 0), (FIN - 1.9, 0), (FIN - .7, 1)], .1); TER = pista([(0, 0), (c("S3", "carbono"), 0), (c("S3", "noche") + .35, 1), (c("S3", "golpe"), 1), (c("S3", "golpe", fin=True) + .7, 0)], .12); PD = json.load(open(R + "/datos/amazonia.json"))
_G = {}
def hora(t): return float(HORA(t)[0]) if t < FIN - 2.2 else 36 - (FIN - t) * 17.5
def campo(v, i):
    k = v, i
    if k not in _G:
        if v not in _G: _G[v] = np.load(f"{R}/cache/crudo_{v}.npy", mmap_mode="r"), np.load(f"{R}/cache/base_{v}.npy")
        M, B = _G[v]; m = np.asarray(M[min(max(i, 0), len(M) - 1)]).astype(np.float32); q = np.where(m > 0, np.clip((m - B - 3) / 185, 0, 1), 0); _G[k] = cv2.GaussianBlur(q, (0, 0), .8)
        for z in [z for z in _G if isinstance(z, tuple) and (z[0] == v and abs(z[1] - i) > 2)]: del _G[z]
    return _G[k]
def gas(t):
    h = hora(t); w = sm(TX - .7, TX + .7, t) if t < FIN - 2.2 else 0.; o = 0
    for v, d, p in (("zoom", 0, 1 - w), ("orbita", 7, w)):
        if p > 0: a = math.floor(h + d); f = h + d - a; o = o + p * (campo(v, a) * (1 - f) + campo(v, a + 1) * f)
    return (o * 255).astype(np.uint8)
def puld(h): h = np.asarray(h, float); z, o = np.array(PD["zoom"]), np.array(PD["orbita"]); w = np.clip((h - 185) / 8, 0, 1); return np.interp(h, np.arange(len(z)), z) * (1 - w) + np.interp(h + 7, np.arange(len(o)), o) * w
# ---------- pasadas del satélite: de sur a norte, cada una más al oeste ----------
T0 = S["S5"] + .25; DP = 1.35
def orbita(lon): i = vec(lon, 0); n = norm(np.array([0, 0, 1.]) * math.cos(.14) - np.cross([0, 0, 1.], i) * math.sin(.14)); return np.cross(i, n), i, n
ORB = [orbita(l) for l in (-50, -76, -102)]; ang = lambda t, k: -1.75 + 3.5 * (t - T0 - k * DP) / DP
_F = {}
def fuente(p, s): return _F.setdefault((p, s), ImageFont.truetype(f"{R}/public/fonts/barlow-condensed-latin-{p}-normal.ttf", max(6, round(s * ESC))))
_T = {}
def texto(s, p, tam, esp):
    k = s, p, tam, esp
    if k not in _T:
        f = fuente(p, tam); e = esp * tam * ESC; m = round(26 * ESC) + 2; an = f.getlength(s) + e * (len(s) - 1); im = Image.new("L", (int(an) + 2 * m + 2, int(tam * ESC * 1.35) + 2 * m)); g = ImageDraw.Draw(im); y = m + tam * ESC; x = m
        if not esp: g.text((x, y), s, 255, f, "ls")
        else:
            for q in s: g.text((x, y), q, 255, f, "ls"); x += f.getlength(q) + e
        t = np.asarray(im, np.float32) / 255; _T[k] = t, np.clip(cv2.GaussianBlur(t, (0, 0), 8 * ESC) * 1.4 + cv2.GaussianBlur(t, (0, 0), 2.4 * ESC) * .8, 0, 1), an, m, y
    return _T[k]
CAJAS = []
def pon(im, s, x, y, tam, p=600, al=1., anc="c", esp=0., col=(1, 1, 1), som=.7):
    if al < .004: return
    t, so, an, m, by = texto(s, p, tam, esp); X = x * ESC - (an / 2 if anc == "c" else an if anc == "d" else 0) - m; Y = y * ESC - by; ix, iy = math.floor(X), math.floor(Y); M = np.float32([[1, 0, X - ix], [0, 1, Y - iy]]); h, w = t.shape; t, so = (cv2.warpAffine(q, M, (w + 1, h + 1)) for q in (t, so)); a, b, cc, d = max(ix, 0), max(iy, 0), min(ix + w + 1, W), min(iy + h + 1, H)
    CAJAS.append((s, (X + m) / ESC, y - tam * .75, (X + m + an) / ESC, y + tam * .22))
    if cc <= a or d <= b: return
    z = im[b:d, a:cc]; q = lambda r: (r[b - iy:d - iy, a - ix:cc - ix] * al)[..., None]; z *= 1 - som * q(so); z += (np.array(col, np.float32) - z) * q(t)
def capa(): return np.zeros((H, W), np.uint8)
P4 = lambda q: np.round(np.asarray(q) * ESC * 16).astype(np.int32)
def linea(m, q, g, v=255): cv2.polylines(m, [P4(q)], False, v, max(1, round(g * ESC)), cv2.LINE_AA, 4)
def punto(m, q, r, v=255): cv2.circle(m, tuple(int(a) for a in P4(q)), max(1, round(r * ESC * 16)), int(v), -1, cv2.LINE_AA, 4)
def suma(im, m, col, al=1., halo=0.):
    f = m.astype(np.float32) / 255; col = np.array(col, np.float32)
    if halo: im += (cv2.GaussianBlur(f, (0, 0), halo * ESC) * al)[..., None] * col
    im += (col - im) * (f * al)[..., None]
AZ = np.random.default_rng(7)
# ---------- pulso: total real de fotosíntesis del planeta, como un monitor ----------
def pul(s): s = np.asarray(s) % 46; return (np.interp(s, range(47), PUL + PUL[:1]) - .49) / .51
def monitor(im, t, s, al, mes, f=pul, anch=62, amp=84, col=(1., .50, .40), rot=None):
    if al < .004: return
    x1 = 640 if mes > .5 else 700; x1 = 700 - 60 * mes; x0 = 130; q = np.linspace(-1, 0, 260); xs = x1 + q * (x1 - x0); ys = 1168 - amp * f(s + q * anch); m = np.zeros((H, W), np.float32)
    for a, b in ((0, 90), (90, 180), (180, 259)): k = capa(); linea(k, np.c_[xs, ys][a:b + 1], 4.5); m = np.maximum(m, k / 255 * np.clip((np.arange(W) / ESC - x0) / (x1 - x0), 0, 1)[None] ** 1.1)
    suma(im, m * 255, col, al, 9); k = capa(); punto(k, (x1, ys[-1]), 10); suma(im, k, (1, .93, .86), al, 14)
    pon(im, rot or MES[int((s % 46) * 8 / 365 * 12) % 12], x1 + 28, ys[-1] + 15, 46, 600, al * mes, "i", .03)
def rotulo(im, v, s, lon, lat, dx, dy, al, sub=None):
    q, vis = v.pantalla(vec(lon, lat)); x, y = q[0]
    if al < .004 or not vis[0]: return
    k = capa(); u = np.array([dx, dy]) / math.hypot(dx, dy); linea(k, [(x, y) + u * 8, (x + dx, y + dy) - u * 4], 2.6); punto(k, (x, y), 6.5); suma(im, k, (1, 1, 1), al * .95); an = "d" if dx < 0 else "i"; e = -12 if dx < 0 else 12
    pon(im, s, x + dx + e, y + dy + 14, 44, 600, al, an)
# ---------- sol que baja y brillo que sube ----------
N = 260; RL = np.c_[AZ.uniform(-72, -50, N), AZ.uniform(-13, 2, N)]; RF = AZ.random(N); RV = AZ.uniform(.75, 1.25, N); RD = np.array([vec(*q) for q in RL])
def rayos(im, v, t):
    a = sm(c("S4", "trabajan") - .5, c("S4", "trabajan") + .3, t) * (1 - sm(c("S4", "sol"), c("S4", "sol") + .5, t)); b = sm(c("S4", "sol") - .1, c("S4", "brillo") + .1, t) * (1 - sm(c("S4", "tus") - .2, c("S4", "ven") + .1, t))
    sol = Globo.foco(None, v)
    for al, col, sube, n in ((a, (1., .84, .50), 0, 90), (b, (1., .30, .22), 1, 110)):
        if al < .01: continue
        m = np.zeros((H, W), np.uint8); f = (RF[:n] + t * RV[:n] * (.42 if sube else .55)) % 1
        for i in range(n):
            u = f[i] if sube else 1 - f[i]; d = RD[i] if sube else sol; o = RD[i]; L = .020 if sube else .085; p, _ = v.pantalla(np.array([o + d * (u * .30), o + d * (u * .30 + L)])); k = math.sin(math.pi * min(1, max(0, f[i]))) ** .7; q = capa if 0 else None; cv2.line(m, tuple(map(int, P4(p[0]))), tuple(map(int, P4(p[1]))), int(255 * k), max(1, round((3.4 if sube else 2.2) * ESC)), cv2.LINE_AA, 4)
        suma(im, m, col, al * (.85 if sube else .5), 9)
def satelite(im, v, t):
    k = int((t - T0) // DP)
    if t < T0 or k >= len(ORB): return
    nn, i, n = ORB[k]; a = ang(t, k); al = sm(-1.72, -1.45, a) * (1 - sm(1.45, 1.72, a)); r = 1.14; en = lambda z, h=r: (i * math.cos(z) + n * math.sin(z)) * h; p = en(a); ar = norm(p); av = -i * math.sin(a) + n * math.cos(a); la = np.cross(av, ar)
    q, vis = v.pantalla(np.array([en(z) for z in np.linspace(a - .75, a + .55, 60)])); m = capa()      # órbita discontinua
    for j in range(0, 58, 3):
        if vis[j] and vis[j + 1]: linea(m, q[j:j + 2], 2.4, 150)
    suma(im, m, (.75, .88, 1), al * .7)
    if not v.pantalla(p)[1][0]: return
    e = [norm(ar + la * z) for z in np.linspace(-.225, .225, 9)]; pp, vv = v.pantalla(np.array([p] + e)); m = capa(); cv2.fillPoly(m, [P4(pp)], 255, cv2.LINE_AA, 4); im += (m.astype(np.float32) / 255 * .10 * al)[..., None] * np.array([1, .55, .45], np.float32); m = capa(); linea(m, pp[1:], 3.4); suma(im, m, (1, .72, .60), al * .9, 8)
    z = .050 * v.ancho / 15000; caras = []; luz = Globo.foco(None, v)
    def caja(o, x, y, w, col):
        X, Y, Z = av * x, la * y, ar * w
        for s1, (A, B, C) in ((g, q) for g in (-1, 1) for q in ((X, Y, Z), (Y, Z, X), (Z, X, Y))):
            nrm = norm(C) * s1; cen = o + C * s1
            if nrm @ (v.ojo - cen) > 0: caras.append((np.linalg.norm(v.ojo - cen), [cen + A * g + B * h for g, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))], np.array(col) * (.38 + .75 * max(0, nrm @ luz))))
    caja(p, z * .62, z * .42, z * .42, (.86, .74, .46)); caja(p + av * z * .75, z * .16, z * .30, z * .30, (.85, .87, .9)); caja(p - ar * z * .5, z * .2, z * .2, z * .14, (.25, .27, .3))
    for g in (-1, 1):
        caja(p + la * g * z * .58, z * .05, z * .18, z * .05, (.7, .7, .7))
        for j in range(4): caja(p + la * g * z * (1.05 + j * .66), z * .40, z * .31, z * .025, (.13, .22, .46))
    for _, f, col in sorted(caras, key=lambda x: -x[0]): m = capa(); cv2.fillPoly(m, [P4(v.pantalla(np.array(f))[0])], 255, cv2.LINE_AA, 4); suma(im, m, col, al)
# ---------- CO₂: baja a las plantas entre mayo y septiembre, vuelve de octubre a abril ----------
NC = 620; _g = None
def semillas():
    global _g
    if _g is None:
        b = np.load(R + "/cache/brillo.npy", mmap_mode="r")[23, ::8, ::8].astype(float) ** 2; la = 90 - (np.arange(256) + .5) * 180 / 256; b *= (np.cos(np.radians(la)) * (la > 28))[:, None]; j = AZ.choice(b.size, NC, p=(b / b.sum()).ravel()); y, x = np.divmod(j, 512)
        _g = np.array([vec(-180 + (a + AZ.random()) * 360 / 512, 90 - (o + AZ.random()) * 180 / 256) for a, o in zip(x, y)]), AZ.uniform(.035, .15, NC), AZ.random(NC), AZ.uniform(-1, 1, NC)
    return _g
def co(im, q, al):
    k = dict(p=600, al=al, anc="i", col=(1, .86, .82)); pon(im, "CO", q[0] + 10, q[1] + 10, 36, **k); pon(im, "2", q[0] + 10 + fuente(600, 36).getlength("CO") / ESC + 1, q[1] + 18, 24, **k)
def co2(im, v, t, s):
    al = sm(S["S9"] - .4, S["S9"] + .5, t) * (1 - sm(S["S10"] - .5, S["S10"] + .3, t))
    if al < .01: return
    p, h, th, de = semillas(); w = s % 46; w += 46 if w < 12 else 0; f = sm(16, 35, w) * (1 - sm(37, 54, w)); e = np.clip((f * 1.35 - th) / .35, 0, 1); e = e * e * (3 - 2 * e); r = 1 + h * (1 - e) + .003; a = de * .22 * (1 - e) + .02 * np.sin(t * .7 + th * 9); q = np.stack([p[:, 0] * np.cos(a) - p[:, 1] * np.sin(a), p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a), p[:, 2]], 1); x, vis = v.pantalla(q * r[:, None]); m = capa(); z = (v.ojo - q * r[:, None]) @ v.c; z = (z.max() - z) / np.ptp(z); g = np.clip((1 - e) * 5, 0, 1) * (.42 + .58 * np.clip(q @ Globo.foco(None, v) * 1.6 + .45, 0, 1))      # los de la sombra, más apagados
    for i in np.flatnonzero(vis & (g > .02)): punto(m, x[i], 4.2 + 2.6 * z[i], 255 * g[i])
    m = cv2.GaussianBlur(m, (0, 0), 1.5 * ESC)
    suma(im, m, (1., .42, .36), al * .95, 7); n = 0
    for i in np.argsort(th)[::-1]:
        if n < 7 and i % 9 == 0: n += 1; vis[i] and 110 < x[i, 0] < 850 and x[i, 1] > 380 and co(im, x[i], al * g[i])
def soplo(im, v, t):
    """tu aire: un punto que sale de abajo y termina en el bosque"""
    a, b = c("S10", "dióxido") - .1, c("S10", "convertido"); u = sm(a, b, t); al = sm(a, a + .4, t) * (1 - sm(b + 1.3, b + 2.1, t))
    if al < .01: return
    q, vis = v.pantalla(vec(-61, -4)); A, D = np.array([502., 1165]), q[0]; B = np.array([770., 1010]); f = lambda z: (1 - z) ** 2 * A + 2 * z * (1 - z) * B + z * z * D; m = np.zeros((H, W), np.float32); z = np.linspace(max(0, u - .38), u, 30)
    for i in range(29): k = capa(); linea(k, [f(z[i]), f(z[i + 1])], 5); m = np.maximum(m, k * (i / 29.) ** 1.5)
    if u > z[0] + 1e-3: suma(im, m * (1 - sm(b, b + .5, t)), (1., .50, .42), al, 8)
    k = capa(); punto(k, f(u), 9); suma(im, k, np.array([1., .74, .68]) * (1 - sm(b - .1, b + .3, t)) + np.array([.45, 1., .5]) * sm(b - .1, b + .3, t), al, 14)
    for d in (0, .45):
        g = (t - b - d) / 1.3
        if 0 < g < 1: k = capa(); cv2.circle(k, tuple(map(int, P4(D))), int((12 + 95 * g ** .6) * ESC * 16), 255, max(1, round(4 * ESC)), cv2.LINE_AA, 4); suma(im, k, (.5, 1, .55), (1 - g) * .8, 7)
LIN = lineas(lambda s: ImageFont.truetype(f"{R}/public/fonts/barlow-condensed-latin-600-normal.ttf", 64).getlength(s), 800)
TIT = c("S1", "míralo") - .05      # el gancho va en grande, como un titular; después, subtítulos normales
def titulo(im, t):
    al = 1 - sm(TIT - .25, TIT, t)
    if al < .004: return
    y = 1056
    for x in ("LOS DATOS SATELITALES", "REVELAN QUE NUESTRO PLANETA", "TIENE UN LATIDO"):
        tam = 800 / (ImageFont.truetype(f"{R}/public/fonts/barlow-condensed-latin-600-normal.ttf", 200).getlength(x) / 200); tam = min(tam, 112); y += tam * .84; pon(im, x, 502, y, tam, 600, al); y += 12
def cuadro(G, t):
    lon, lat, an, inc, cy = CAM(t); v = Vista(lon, lat, an, inc, cy=cy); s = float(SEM(t)[0]); pas = [(ORB[k][0], ORB[k][1], ang(t, k)) for k in range(3)]; fin = T0 + 3 * DP
    te = float(TER(t)[0]); te = 0 if te < .004 else 1 if te > .996 else te; g = gas(t) if KG(t)[0] > .004 else None
    dib = lambda z: G.dibuja(v, s, float(DIA(t)[0]), float(LUZ(t)[0]), float(pul(s)), pas if S["S5"] - .2 < t < fin + 1.2 else None, sm(fin - .7, fin + .7, t), g, float(KG(t)[0]), vec((12 - (hora(t) + 21) % 24) * 15, -11), z, sm(S["S5"] - .2, S["S5"], t)); f = ESC / .5
    b, e = dib(te) if te in (0, 1) else [x * (1 - te) + y * te for x, y in zip(dib(0.), dib(1.))]
    pe = cv2.resize(e, (W // 4, H // 4), interpolation=cv2.INTER_AREA); bl = lambda q, z: cv2.GaussianBlur(q, (0, 0), z * f); hal = cv2.resize(bl(pe, 1.5) * .26 + bl(pe, 5) * .20 + bl(pe, 16) * .16, (W, H), interpolation=cv2.INTER_CUBIC)
    x = np.clip(b + e + hal, 0, None) * 1.12; im = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1) ** .80; gr = im.mean(2, keepdims=True); im = np.clip(gr + (im - gr) * 1.05, 0, 1); y = np.arange(H) / H; ce = float(np.clip((9000 - an) / 3000, 0, 1)); im *= (1 - ce * .55 * np.clip((y - .58) / .12, 0, 1))[:, None, None].astype(np.float32); im = im.astype(np.float32); CAJAS.clear()
    rayos(im, v, t); satelite(im, v, t); co2(im, v, t, s)
    ver = sm(S["S6"] + .1, S["S6"] + .8, t) * (1 - sm(S["S10"] - .4, S["S10"] + .4, t)); mes = sm(S["S6"] + .2, S["S6"] + .9, t) * (1 - sm(c("S9", fin=True) - .1, S["S10"] + .5, t)); monitor(im, t, s, ver, mes, col=(.55, 1., .45))
    h = hora(t); d = sm(TIT - .1, TIT + .4, t) * (1 - sm(S["S4"] - .1, S["S4"] + .5, t)); monitor(im, t, h, d, sm(c("S3", "noche") - .4, c("S3", "noche"), t) * (1 - sm(c("S3", "un") - .2, c("S3", "un") + .1, t)), puld, 100, 84, rot=f"{int(h + 17) % 24:02d}:00")
    pon(im, "Dióxido de carbono · modelo GEOS de la NASA, 2020", 502, 1326, 30, 500, .72 * sm(TIT + .1, TIT + .6, t) * (1 - sm(TX, TX + .5, t))); titulo(im, t)
    a = sm(c("S7", "maíz") - .5, c("S7", "maíz"), t) * (1 - sm(S["S8"] - .5, S["S8"], t)); rotulo(im, v, "Cinturón del maíz", -91, 41.5, 170, 48, a); rotulo(im, v, "Amazonía", -63, -5, -120, 40, a * sm(c("S7", "más") - .1, c("S7", "más") + .3, t))
    pon(im, "Fotosíntesis estimada por satélite, 2023 · NASA / VIIRS", 502, 1326, 30, 500, .72 * sm(S["S5"] + 1.6, S["S5"] + 2.2, t) * (1 - sm(c("S6", "siberia"), c("S6", "siberia") + .6, t))); soplo(im, v, t)
    for x, p, q in LIN:
        if p < TIT - .05: continue
        if p - .04 <= t < q - .04: pon(im, x, 502, 1262, 64, 600, sm(p - .04, p + .10, t))
    return np.clip(im, 0, 1)
def b8(im): return (im * 255 + .5 + np.random.default_rng(1).uniform(-.5, .5, im.shape)).clip(0, 255).astype(np.uint8)
if __name__ == "__main__":
    if sys.argv[1] == "plan": print(round(FIN, 2), {k: round(x, 2) for k, x in S.items()}); print("\n".join(f"{p:6.2f} {q:6.2f} {x}" for x, p, q in LIN)); sys.exit()
    G = Globo(W, H)
    if sys.argv[1] == "hoja":
        o = []; mal = set()
        for t in map(float, sys.argv[3:]):
            im = b8(cuadro(G, t)); mal |= {(round(t, 1), x[0], *map(round, x[1:])) for x in CAJAS if x[1] < 86 or x[3] > 918 or x[2] < 346 or x[4] > 1344}; im = im[..., ::-1].copy(); cv2.putText(im, f"{t:g}", (8, 24), 0, .7, (0, 255, 255), 2)
            if os.environ.get("ZONA"): cv2.rectangle(im, (round(86 * ESC), round(346 * ESC)), (round(918 * ESC), round(1344 * ESC)), (0, 255, 0), 1)
            o.append(im)
        n = min(6, len(o)); o += [np.zeros_like(o[0])] * (-len(o) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(o[i:i + n]) for i in range(0, len(o), n)])); print("fuera de la zona segura:", sorted(mal) or "nada")
    else:
        f0, f1 = map(int, sys.argv[3:5]); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", os.environ.get("PRE", "medium"), "-crf", os.environ.get("CRF", "20"), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(f0, f1): p.stdin.write(b8(cuadro(G, f / FPS)).tobytes())
        p.stdin.close(); sys.exit(p.wait())
