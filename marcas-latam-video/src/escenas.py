"""Todo el vídeo en una función de tiempo (segundos de public/voz.wav). Los logos van clavados al mapa; la cámara salta de uno a otro al nombrarlos."""
import math, os, json, hashlib
from PIL import Image
import geo, capas
from caida import baja, polvo, CAIDAS
import engine
from engine import *
from engine import _agrupa
DATOS = HERE + "/../datos/"; PAL = json.load(open(DATOS + "palabras.json")); DUR = 51.2
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k; mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
MOR, VER, ROJ, AZU, MAG, NAR, TUR, CEL = (.42, .05, .98), (.02, .55, .10), (.95, .04, .03), (.06, .16, 1.), (.95, .03, .42), (1., .36, .0), (.0, .58, .62), (.02, .42, 1.)
# país: (código, color, rótulo, lon, lat, tamaño en grados, giro, vista general (lon, lat, ancho°), acercamiento°, [(logo, palabra que lo nombra, lon, lat, ancho del logo en grados)])
P = [
 ("COL", MOR, "COLOMBIA", -73.2, 3.9, 1.9, 0, (-73.2, 3.6, 25), 9.4, [("velez", "Vélez,", -75.0, 7.6, 4.6), ("arturocalle", "Arturo", -70.2, 5.7, 3.7), ("studiof", "Studio", -74.8, 2.3, 4.6), ("leonisa", "Leonisa.", -71.6, .7, 4.8)]),
 ("MEX", VER, "MÉXICO", -101.8, 24.6, 2.1, 0, (-102, 22.6, 40), 12.5, [("charly", "Charly,", -107.6, 28.6, 4.2), ("pirma", "Pirma,", -100.9, 27.0, 5.8), ("panam", "Panam,", -103.4, 21.5, 5.0), ("flexi", "Flexi", -99.6, 19.4, 5.2), ("cuidado", "Cuidado", -94.2, 17.2, 5.8)]),
 ("GTM", NAR, "GUATEMALA", -90.4, 14.72, .55, 0, (-90.3, 15.4, 9.5), 5.6, [("saul", "Saúl", -90.35, 15.85, 2.4)]),
 ("SLV", AZU, "EL SALVADOR", -88.86, 13.42, .27, 0, (-88.9, 13.7, 5.4), 4.2, [("adoc", "ADOC.", -88.92, 13.82, 1.75)]),
 ("CUB", ROJ, "CUBA", -80.2, 19.5, 1.2, 0, (-79.5, 21.4, 17), 9.5, [("clandestina", "Clandestina.", -79.3, 22.0, 3.4)]),
 ("VEN", MAG, "VENEZUELA", -65.6, 5.2, 1.5, 0, (-66.3, 6.8, 21), 10.5, [("ovejita", "Ovejita.", -66.2, 8.0, 4.4)]),
 ("ECU", NAR, "ECUADOR", -78.3, -1.15, .8, 0, (-78.4, -2.0, 11.5), 6.4, [("marathon", "Marathon,", -78.7, .15, 3.3), ("deprati", "De", -79.5, -2.6, 2.0), ("etafashion", "Etafashion.", -76.8, -2.4, 2.8)]),
 ("PER", TUR, "PERÚ", -81.0, -11.8, 2.1, 0, (-75, -10, 26), 10.5, [("topitop", "Topitop,", -77.4, -6.2, 3.7), ("platanitos", "Platanitos", -73.6, -10.6, 3.3), ("renzocosta", "Renzo", -73.2, -14.9, 5.4)]),
 ("CHL", AZU, "CHILE", -74.6, -33.0, 1.6, 83, (-71, -37, 32), 10.5, [("lippi", "Lippi,", -69.2, -22.4, 4.6), ("tricot", "Tricot", -70.4, -28.8, 5.2), ("guante", "Guante.", -71.5, -37.4, 5.4)]),
 ("ARG", CEL, "ARGENTINA", -63.6, -34.6, 1.7, 0, (-64.5, -37.5, 34), 13, [("topper", "Topper,", -63.2, -26.8, 4.8), ("lamartina", "La", -62.6, -32.2, 5.2), ("rapsodia", "Rapsodia,", -65.0, -37.2, 6.2), ("prune", "Prüne", -62.9, -39.9, 5.6), ("kosiuko", "Kosiuko.", -68.4, -44.6, 6.4)]),
 ("URY", MOR, "URUGUAY", -55.8, -33.55, .6, 0, (-55.9, -32.9, 11), 6.2, [("indian", "Indian", -57.0, -31.6, 1.7), ("manos", "Manos", -55.0, -33.3, 2.2)]),
 ("PRY", ROJ, "PARAGUAY", -58.2, -21.6, .95, 0, (-58.4, -23.8, 16), 8.6, [("martel", "Martel.", -58.0, -23.7, 4.6)]),
 ("BRA", VER, "BRASIL", -52.4, -10.6, 4.2, 0, (-53, -14, 52), 16.5, [("havaianas", "Havaianas,", -62.5, -5.2, 5.0), ("melissa", "Melissa,", -52.6, -4.6, 7.6), ("olympikus", "Olympikus,", -42.6, -8.6, 7.6), ("hering", "Hering,", -53.4, -14.6, 6.0), ("osklen", "Osklen", -44.4, -17.6, 5.2), ("farmrio", "Farm", -51.0, -23.6, 8.0)])]
COLS = [MOR, VER, NAR, CEL, ROJ, TUR, MAG, AZU]      # se encienden por colores: el motor admite 12 grupos distintos a la vez
OTROS = "HND NIC CRI PAN DOM HTI PRI BOL".split()
_w = [w for w, _ in PAL]
CORO = [("ovejita", -62.5, 8.6, 6.6), ("deprati", -84.6, -3.6, 6.4), ("platanitos", -75.4, -9.6, 6.2), ("havaianas", -52.5, -9.5, 10.5), ("clandestina", -71.5, 26.2, 6.6), ("charly", -102.6, 24.2, 7.8), ("topper", -64.2, -31.5, 9.4), ("lippi", -79.5, -33.0, 10.5)]
def cuando(w, desde): i = next(i for i in range(desde, len(_w)) if _w[i] == w); return PAL[i][1], i
NOM = {"COL": "Colombia", "MEX": "México", "GTM": "Guatemala", "SLV": "Salvador", "CUB": "Cuba", "VEN": "Venezuela", "ECU": "Ecuador", "PER": "Perú", "CHL": "Chile", "ARG": "Argentina", "URY": "Uruguay", "PRY": "Paraguay", "BRA": "Brasil"}
T = {}; i = 0      # segundo en que se nombra cada país y cada marca
for c, *_, M in P:
    T[c], i = cuando(NOM[c], i)
    if c == "SLV": T[c] = PAL[i - 1][1]
    if c == "BRA": T[c] = PAL[i - 1][1]
    for m in M: T[m[0]], i = cuando(m[1], i)
T_TODAS, _ = cuando("todas", 0); T_FIN, _ = cuando("¿Qué", 0); T_COM, _ = cuando("Escríbela", 0); T_COLB = next(t for w, t in PAL if w.startswith("colombiana")); CAIDAS[0] = (round(T_COLB + .16, 2), "COL")
TOT = (-74.0, 5.1, 3.3); JAP = (138.4 - 360, 36.4)      # Totto: primero sobre Japón y luego en su sitio

# ---------- cámara ----------
def enc(lo, la, w):
    """encuadre que deja el punto en el centro de la zona segura (x 502, y 810 px)"""
    y = float(geo.my(la)) + (150 / 1080 - engine.ALZA) * w / 360; return lo + (38 / 1080 - .035) * w, float(geo.inv(.5, y)[1]), w      # la cámara ya suma ALZA
K = [(-.6, *enc(*JAP, 25.5), 0, 0), (T["COL"] * 0 + .62, *enc(*JAP, 24), 0, 0, "l"), (T_COLB - .06, *enc(*TOT[:2], 17), 6, 0), (T_TODAS - .22, *enc(*TOT[:2], 15.5), 8, 0, "l"), (T_TODAS + .85, -76, -9.5, 100, 0, 0), (T["COL"] - .30, -76, -9.5, 97, 0, 0, "l")]
for c, _, _, _, _, _, _, v, z, M in P:
    a = T[c]; b = T[M[0][0]]; K += [(a + .30, *enc(*v), 3, 0)]
    if b - a > .85: K += [(b - .42, *enc(v[0], v[1], v[2] * .95), 4, 0, "l")]
    for j, (n, _, lo, la, _) in enumerate(M):
        t0 = T[n]; sig = T[M[j + 1][0]] if j + 1 < len(M) else (T[P[[q[0] for q in P].index(c) + 1][0]] if c != "BRA" else T_FIN); K += [(t0 + .08, *enc(lo, la, z), 9, 0), (max(t0 + .16, sig - (.36 if j + 1 < len(M) else .30)), *enc(lo, la, z * .955), 11, 0, "l")]
K += [(T_FIN + .75, -76, -9.5, 101, 0, 0), (DUR + 1, -76, -9.5, 95, 0, 0, "l")]
engine.Cam.VENT = .13; CAM = Cam(K); assert all(b[0] > a[0] for a, b in zip(K, K[1:])), [(a[0], b[0]) for a, b in zip(K, K[1:]) if b[0] <= a[0]]
def _cortes():
    """parte el recorrido en tomas cuyas texturas caben en memoria"""
    p = f"{geo.CACHE}/cortes_{hashlib.md5(repr((CAM.k, ESC)).encode()).hexdigest()[:10]}.json"
    if os.path.exists(p): return json.load(open(p))
    c = [0.]; t = 0.; A = lambda a, b: sum((q[3] - q[1]) * (q[4] - q[2]) for q in plan(CAM, a, b)) / 1e6; tope = 26 if ESC < .7 else 90
    while t < DUR:
        d = 4.
        while d > .3 and A(t, min(t + d, DUR + .1)) > tope: d *= .75
        t += d; c.append(round(min(t, DUR + .1), 2))
    json.dump(c, open(p + str(os.getpid()), "w")); os.replace(p + str(os.getpid()), p); return c
CORTES = _cortes()

# ---------- logos ----------
def _logo(n):
    """logo con una sombra suave para que se lea sobre cualquier color"""
    def mk():
        im = Image.open(HERE + f"/../public/logos/{n}.png").convert("RGBA"); a = np.asarray(im, np.float32) / 255; m = int(max(a.shape[:2]) * .09); a = np.pad(a, ((m, m), (m, m), (0, 0))); al = a[..., 3]; s = max(al.shape); claro = (a[..., :3].mean(2) * al).sum() / al.sum() > .6
        b = np.clip(cv2.GaussianBlur(np.roll(al, int(s * .008), 0), (0, 0), s * .018) * 1.15, 0, 1) * (.62 if claro else .42); o = al + b * (1 - al); c = a[..., :3] * (al / np.maximum(o, 1e-4))[..., None]; return Image.fromarray((np.dstack([c, o]) * 255).astype(np.uint8), "RGBA")
    return mk
def tam(n, ancho): w, h = Image.open(HERE + f"/../public/logos/{n}.png").size; m = int(max(w, h) * .09); return ancho / w * (h + 2 * m)      # alto en grados del dibujo con margen
CAJAS = []
def pinta(f, t):
    e = f.e; v = f.v; f.borders = 0.; f.dim, f.desat = .95, .02; f.fade = 1 - L(DUR - .45, DUR - .05, t); G = {}; CAJAS.clear(); polvo(f, t, CAM); gr = v.w * 360
    def pon(c, k, col, lift=0., edge=None, w=3.4):
        if k > .004: G[c] = dict(k=k, lift=lift, col=col, ecol=mez(col, (1, 1, 1), .82), edge=k if edge is None else edge, wpx=w, on=min(1., k))
    def logo(n, lo, la, ancho, a, esc=1., lift=0.):
        if a < .01: return
        h = tam(n, ancho) * esc / gr; f.spr(e.img(("logo", n), _logo(n)), lo, la, h, a, 0, lift=lift)
        p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); X, Y = (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H; an = ancho * esc / gr * W; al = an * tam(n, 1) ; CAJAS.append((n, X - an / 2, Y - al / 2, X + an / 2, Y + al / 2, a))
    coro = L(T_TODAS + .05, T_TODAS + .5, t) * (1 - L(T["COL"] - .05, T["COL"] + .35, t)); fin = L(T_FIN - .1, T_FIN + .5, t)
    for j, (c, col, st, lo, la, s, rot, vis_, z, M) in enumerate(P):      # el país se enciende al nombrarlo y se queda encendido
        a = T[c]; on = L(a - .28, a + .10, t); k = max(on, L(T_TODAS + .06 * COLS.index(col), T_TODAS + .35 + .06 * COLS.index(col), t) * (1 - L(T["COL"] - .05, T["COL"] + .35, t))); up = 0.
        if c == "COL": k = max(L(.75, 1.2, t) * (1 - L(T_TODAS + .6, T_TODAS + 1., t)), k, 0); up = .020 * L(1.0, 1.35, t) * baja(t, CAIDAS[0][0])
        pon(c, .92 * k, col, up); r = max(on, 0) * (1 - .0 * fin); rr = L(a - .1, a + .25, t)
        p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, 0., 1.]); ys = (.5 - p[1] / p[3] * .5) * H; hs = s / gr * W * .5
        if not rot: rr *= 1 - .85 * L(1190 - hs, 1225 - hs, ys) * (1 - L(1300 + hs, 1335 + hs, ys))      # no se cruza con los subtítulos (y 1262)
        if c == "URY": rr *= 1 - L(T["manos"] - .35, T["manos"] - .1, t)      # deja su sitio a la mano
        if rr > .01 and gr < 75: f.spr(e.text(st, track=.42, shadow=.12), lo, la, s / gr, .40 * rr * (1 - L(60, 75, gr)), 0, rot=math.radians(rot))
        for n, _, x, y, an in M:
            b = T[n] - .10; q = clamp((t - b) / .30); q = 1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2 if q > 0 else 0.; logo(n, x, y, an, L(b, b + .12, t) * (1 - L(56, 72, gr)), .55 + .45 * q)
    for j, (n, x, y, an) in enumerate(CORO):      # «todas estas marcas»: un logo grande por zona
        d = T_TODAS + .22 + .075 * j; q = clamp((t - d) / .32); q = 1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2; t < T["COL"] + .5 and logo(n, x, y, an, L(d, d + .12, t) * (1 - L(T["COL"] - .28, T["COL"] - .02, t)), .55 + .45 * q); logo(n, x, y, an, L(T_FIN + .3, T_FIN + .6, t))
    for j, (x, y, s) in enumerate(((-64.6, -17.2, 10), (-86.3, 10.2, 8.5), (-66.8, 20.6, 8.5))):      # ¿cuál falta?: Bolivia, Centroamérica y el Caribe
        d = T_COM - .85 + .16 * j; q = clamp((t - d) / .35); q = 1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2; f.spr(e.text("?", shadow=.7), x, y, s * (.5 + .5 * q) * (1 + .06 * math.sin((t - d) * 5)) / gr, L(d, d + .12, t), 0, (1., .84, .30))
    # ---------- el gancho: Totto sobre Japón, que se apaga; el logo viaja con la cámara y cae en Colombia ----------
    if t < T_TODAS + 1.2: no = L(.42, .70, t); pon("JPN_", .92 * (1 - .55 * no) * (1 - L(1.0, 1.4, t)), mez(ROJ, (.30, .33, .38), no))
    x0, y0 = JAP; lt = .020 * baja(t, CAIDAS[0][0]) * L(1.0, 1.35, t)
    if t < T_COLB + .3:      # viaja nítido por encima del mapa y aterriza con el país
        def px(lo, la, z=0.): p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, z, 1.]); return (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H
        s0 = ss(t, .50, .80); s1 = ss(t, T_COLB - .40, T_COLB + .12); A = px(x0, y0); B = px(TOT[0], TOT[1], lt); C = (502., 800.); X, Y = (li(li(A[i], C[i], s0), B[i], s1) for i in (0, 1)); an = li(li(10.5 / gr * W, 470., s0), 5.6 / gr * W, s1) * (1 + .12 * math.sin(math.pi * clamp((t - .5) / (T_COLB - .4))))
        f.spr(e.img(("logo", "totto"), _logo("totto")), 0, 0, tam("totto", 1) * an, 1., 2, px=(X, Y))
    else: logo("totto", TOT[0], TOT[1], li(5.6, li(12.5, TOT[2], L(T["COL"] - .25, T["COL"] + .25, t) * (1 - L(T_FIN, T_FIN + .5, t))), L(T_TODAS, T_TODAS + .5, t)), 1., 1., lt)
    for c in OTROS: pon(c, max(coro, fin) * .55, (.62, .66, .74), w=2.)      # los que faltan: apagados, para que la gente los reclame
    f.groups = _agrupa(G)
