"""Todo el vídeo en una función de tiempo (segundos de public/voz.wav). Los platos van clavados al mapa; la cámara salta de uno a otro al nombrarlos."""
import math, os, json, hashlib
from PIL import Image
import geo, capas
from caida import baja, polvo, CAIDAS
import engine
from engine import *
from engine import _agrupa
DATOS = HERE + "/../datos/"; PAL = json.load(open(DATOS + "palabras.json")); DUR = 57.6
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k; mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
MOR, VER, ROJ, AZU, MAG, NAR, TUR, CEL = (.42, .05, .98), (.02, .55, .10), (.95, .04, .03), (.06, .16, 1.), (.95, .03, .42), (1., .36, .0), (.0, .58, .62), (.02, .42, 1.)
# país: (código, color, palabra, rótulo, lon, lat, tamaño en grados, giro, vista (lon, lat, ancho°), acercamiento° o 0 si todo cabe en la vista, [(plato, palabra que lo nombra, lon, lat, ancho en grados)])
P = [
 ("PER", ROJ, "Perú", "PERÚ", -83.2, -9.4, 1.7, 0, (-75, -10, 27), 13, [("ceviche", "ceviche,", -78.4, -5.6, 5.8), ("lomo", "lomo", -73.8, -10.2, 5.8), ("aji", "ají", -71.8, -16.0, 5.8)]),
 ("BOL", NAR, "Bolivia", "BOLIVIA", -64.8, -20.8, 1.05, 0, (-64, -16.8, 22), 0, [("saltena", "salteñas.", -64.2, -15.8, 8.4)]),
 ("CHL", AZU, "Chile", "CHILE", -77.4, -31.0, 1.7, 83, (-71.5, -31, 27), 13, [("pastel", "pastel", -70.6, -25.0, 5.8), ("completo", "completos.", -72.0, -36.4, 5.8)]),
 ("ARG", CEL, "Argentina", "ARGENTINA", -64.6, -30.4, 1.4, 0, (-64.5, -36, 33), 14.5, [("asado", "asado,", -63.6, -26.0, 6.4), ("milanesa", "milanesas", -64.4, -34.8, 6.4), ("choripan", "choripán.", -68.4, -41.6, 6.4)]),
 ("URY", MOR, "Uruguay", "URUGUAY", -56.0, -32.7, .72, 0, (-53.9, -33.6, 13), 0, [("chivito", "chivito.", -52.0, -35.3, 4.8)]),
 ("PRY", MAG, "Paraguay", "PARAGUAY", -58.9, -20.7, .8, 0, (-58.4, -23.4, 17), 0, [("sopa", "sopa", -56.9, -24.2, 5.7)]),
 ("BRA", VER, "Brasil", "BRASIL", -52.0, -11.9, 2.6, 0, (-53, -14, 50), 22, [("feijoada", "feijoada", -58.0, -6.2, 9.6), ("queso", "pan", -47.6, -17.6, 9.6)]),
 ("VEN", MAG, "Venezuela", "VENEZUELA", -66.3, 12.3, 1.15, 0, (-66.2, 7.6, 16), 0, [("pabellon", "pabellón", -68.7, 8.0, 5.2), ("hallaca", "hallacas.", -63.6, 6.0, 5.2)]),
 ("COL", MOR, "Colombia", "COLOMBIA", -69.5, 4.9, .9, 0, (-73.2, 4.2, 17), 0, [("bandeja", "bandeja", -75.0, 7.2, 5.9), ("ajiaco", "ajiaco.", -72.0, 1.7, 5.9)]),
 ("ECU", TUR, "Ecuador", "ECUADOR", -78.2, -1.2, .8, 0, (-80.6, -1.8, 15), 0, [("encebollado", "encebollado.", -83.3, -2.6, 5.2)]),
 ("PAN", AZU, "Panamá", "PANAMÁ", -80.0, 10.6, .9, 0, (-80.2, 7.6, 14), 0, [("sancocho", "sancocho.", -80.2, 5.3, 4.8)]),
 ("CRI", ROJ, "Costa", "COSTA RICA", -84.1, 10.05, .42, 0, (-84.9, 9.2, 10), 0, [("casado", "casado.", -86.6, 8.3, 3.5)]),
 ("NIC", TUR, "Nicaragua", "NICARAGUA", -85.1, 13.1, .6, 0, (-86.2, 12.2, 12), 0, [("nacatamal", "nacatamales.", -88.2, 10.9, 4.1)]),
 ("HND", NAR, "Honduras", "HONDURAS", -86.6, 14.75, .62, 0, (-86.5, 16.0, 12), 0, [("baleada", "baleadas.", -86.4, 17.8, 4.1)]),
 ("SLV", AZU, "El", "EL SALVADOR", -88.9, 13.75, .27, 0, (-88.9, 12.9, 7), 0, [("pupusa", "pupusas.", -88.9, 11.8, 2.5)]),
 ("GTM", MAG, "Guatemala", "GUATEMALA", -90.3, 15.1, .5, 0, (-91.6, 15.0, 11), 0, [("kakik", "kak'ik.", -93.7, 13.6, 3.8)]),
 ("MEX", VER, "México", "MÉXICO", -97.6, 24.6, 1.6, 0, (-102, 22.6, 40), 17, [("pastor", "tacos", -105.8, 26.4, 7.6), ("pozole", "pozole", -101.4, 19.9, 7.4), ("mole", "mole.", -93.9, 17.2, 7.4)]),
 ("CUB", ROJ, "Cuba", "CUBA", -79.2, 24.2, 1.1, 0, (-79.5, 20.6, 17), 0, [("ropavieja", "ropa", -79.6, 17.7, 5.9)]),
 ("DOM", AZU, "República", "REPÚBLICA DOMINICANA", -70.2, 20.6, .5, 0, (-70.3, 18.2, 10), 0, [("mangu", "mangú.", -70.3, 16.55, 3.5)]),
 ("PRI", NAR, "Puerto", "PUERTO RICO", -66.4, 18.85, .3, 0, (-66.4, 17.8, 5.5), 0, [("mofongo", "mofongo.", -66.4, 16.95, 1.95)])]
COLS = [MOR, VER, NAR, CEL, ROJ, TUR, MAG, AZU]      # se encienden por colores: el motor admite 12 grupos distintos a la vez
_w = [w for w, _ in PAL]
CORO = [("pastor", -104, 25, 15.6), ("ropavieja", -70.5, 27.5, 14.4), ("pupusa", -95.5, 8.0, 14.4), ("bandeja", -74.2, 5.6, 11.0), ("hallaca", -56.0, 13.5, 13.2), ("ceviche", -87.5, -9.5, 15.6), ("feijoada", -51, -9, 16.8), ("saltena", -65.2, -16.6, 9.5), ("pastel", -83.5, -33, 15.6), ("asado", -64.5, -34.5, 14.4)]
def cuando(w, desde): i = next(i for i in range(desde, len(_w)) if _w[i] == w); return PAL[i][1], i
T = {}; i = 0      # segundo en que se nombra cada país y cada plato
for c, _, pal, *_, M in P:
    T[c], i = cuando(pal, i)
    for m in M: T[m[0]], i = cuando(m[1], i)
for m in ("PRI",): T[m] = PAL[next(k for k, w in enumerate(_w) if w == "Puerto") - 1][1]
T_TODAS, _ = cuando("estas", 0); T_FIN, _ = cuando("¿Qué", 0); T_COM, _ = cuando("Escríbelo", 0); T_PER = next(t for w, t in PAL if w.startswith("peruana")); CAIDAS[0] = (round(T_PER + .16, 2), "PER"); T1 = T["PER"]
PAPA = (-75.0, -9.4, 9.0); IRL = (-8.0, 53.4)      # la papa: primero sobre Irlanda y luego cae en Perú

# ---------- cámara ----------
def enc(lo, la, w):
    """encuadre que deja el punto en el centro de la zona segura (x 502, y 810 px)"""
    y = float(geo.my(la)) + (150 / 1080 - engine.ALZA) * w / 360; return lo + (38 / 1080 - .035) * w, float(geo.inv(.5, y)[1]), w      # la cámara ya suma ALZA
K = [(-.6, *enc(*IRL, 12.5), 0, 0), (.60, *enc(*IRL, 11.8), 0, 0, "l"), (T_PER - .06, *enc(*PAPA[:2], 30), 6, 0), (T_TODAS - .16, *enc(*PAPA[:2], 28), 8, 0, "l"), (T_TODAS + .85, -76, -7.5, 100, 0, 0), (T1 - .30, -76, -7.5, 95, 0, 0, "l")]
for c, *_, v, z, M in P:
    a = T[c]; b = T[M[0][0]]; n_ = [q[0] for q in P].index(c); fin_ = T[P[n_ + 1][0]] if c != "PRI" else T_FIN; K += [(a + .30, *enc(*v), 3, 0)]
    if not z: K += [(fin_ - .30, *enc(v[0], v[1], v[2] * .92), 7, 0, "l")]; continue
    if b - a > .85: K += [(b - .42, *enc(v[0], v[1], v[2] * .95), 4, 0, "l")]
    for j, (n, _, lo, la, _) in enumerate(M):
        t0 = T[n]; sig = T[M[j + 1][0]] if j + 1 < len(M) else fin_; K += [(t0 + .08, *enc(lo, la, z), 9, 0), (max(t0 + .16, sig - (.36 if j + 1 < len(M) else .30)), *enc(lo, la, z * .955), 11, 0, "l")]
K += [(T_FIN + .75, -76, -7.5, 100, 0, 0), (DUR + 1, -76, -7.5, 92, 0, 0, "l")]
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

# ---------- platos ----------
def _plato(n):
    """foto recortada del plato con su sombra sobre el mapa"""
    def mk():
        a = np.asarray(Image.open(HERE + f"/../public/platos/{n}.png").convert("RGBA"), np.float32) / 255; m = int(max(a.shape[:2]) * .09); a = np.pad(a, ((m, m), (m, m), (0, 0))); al = a[..., 3]; s = max(al.shape); a[..., :3] = a[..., :3] ** 1.12 * .80      # el acabado del vídeo aclara: se compensa para no quemar los blancos
        b = np.clip(cv2.GaussianBlur(np.roll(al, (int(s * .022), int(s * .012)), (0, 1)), (0, 0), s * .022) * 1.1, 0, 1) * .62; o = al + b * (1 - al); c = a[..., :3] * (al / np.maximum(o, 1e-4))[..., None]; return Image.fromarray((np.dstack([c, o]) * 255).astype(np.uint8), "RGBA")
    return mk
def tam(n, ancho): w, h = Image.open(HERE + f"/../public/platos/{n}.png").size; m = int(max(w, h) * .09); ancho *= 1.12 * clamp((w / h) ** .5, .95, 1.22); return ancho / w * (h + 2 * m)      # alto en grados del dibujo con margen
CAJAS = []
def brote(t, b, d=.32): q = clamp((t - b) / d); return 1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2 if q > 0 else 0.
CHICO, CHICO_CORO = .64, .70
def talla(t, b, chico, d0=.44, d1=.88):
    """el plato entra grande, se ve grande mientras se nombra y se encoge a su sitio para no amontonarse con los demás"""
    return (.55 + .50 * brote(t, b)) * li(1., chico / 1.05, float(ss(t, b + d0, b + d1)))
def pinta(f, t):
    e = f.e; v = f.v; f.borders = 0.; f.dim, f.desat = .95, .02; f.fade = 1 - L(DUR - .45, DUR - .05, t); G = {}; CAJAS.clear(); polvo(f, t, CAM); gr = v.w * 360
    def px(lo, la, z=0.): p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, z, 1.]); return (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H
    def pon(c, k, col, lift=0., edge=None, w=3.4):
        if k > .004: G[c] = dict(k=k, lift=lift, col=col, ecol=mez(col, (1, 1, 1), .82), edge=k if edge is None else edge, wpx=w, on=min(1., k))
    def plato(n, lo, la, ancho, a, esc=1., lift=0.):
        if a < .01: return
        f.spr(e.img(("plato", n), _plato(n)), lo, la, tam(n, ancho) * esc / gr, a, 0, lift=lift); X, Y = px(lo, la, lift); an = ancho * esc / gr * W; al = an * tam(n, 1); CAJAS.append((n, X - an / 2, Y - al / 2, X + an / 2, Y + al / 2, a))
    cor = lambda h: L(T_TODAS + h, T_TODAS + .35 + h, t) * (1 - L(T1 - .05, T1 + .35, t)); lejos = 1 - L(56, 72, gr)
    for c, col, _, st, lo, la, s, rot, v_, z, M in P:      # el país se enciende al nombrarlo y se queda encendido
        a = T[c]; k = max(L(a - .28, a + .10, t), cor(.06 * COLS.index(col))); up = 0.
        if c == "PER": k = max(L(.75, 1.2, t) * (1 - L(T_TODAS + .6, T_TODAS + 1., t)), k); up = .020 * L(1.0, 1.35, t) * baja(t, CAIDAS[0][0])
        pon(c, .92 * k, col, up); rr = L(a - .1, a + .25, t) * (1 - L(60, 75, gr)); ys = px(lo, la)[1]; hs = s / gr * W * .5
        if not rot: rr *= 1 - .85 * L(1190 - hs, 1225 - hs, ys) * (1 - L(1300 + hs, 1335 + hs, ys))      # no se cruza con los subtítulos (y 1262)
        if rr > .01: f.spr(e.text(st, track=.42 if len(st) < 12 else .22, shadow=.3), lo, la, s / gr, .62 * rr, 0, rot=math.radians(rot))
        i_ = [q[0] for q in P].index(c); sale = T[P[i_ + 1][0]] if c in ("PAN", "CRI", "NIC", "HND", "SLV", "GTM") else T["PAN"] if c == "COL" else 99.      # en Centroamérica no caben todos a la vez
        for n, _, x, y, an in M: b = T[n] - .10; plato(n, x, y, an, L(b, b + .10, t) * lejos * (1 - L(sale - .05, sale + .30, t)), talla(t, b, CHICO))
    for j, (n, x, y, an) in enumerate(CORO):      # vista de toda Latinoamérica: un plato grande por zona
        d = T_TODAS + .22 + .06 * j; t < T1 + .5 and plato(n, x, y, an, L(d, d + .10, t) * (1 - L(T1 - .28, T1 - .02, t)), talla(t, d, CHICO_CORO))
        d = T_FIN + .28 + .05 * j; u = T_COM + .12 * j; plato(n, x, y, an, L(d, d + .10, t), talla(t, d, CHICO_CORO) * (1 + .13 * math.sin(math.pi * clamp((t - u) / .45))))
    # ---------- el gancho: la papa sobre Irlanda, que se apaga; viaja con la cámara y cae en Perú ----------
    if t < T_TODAS: no = L(.45, .75, t); pon("IRL", .92 * (1 - .55 * no) * (1 - L(1.1, 1.5, t)), mez(VER, (.30, .33, .38), no))
    lt = .020 * baja(t, CAIDAS[0][0]) * L(1.0, 1.35, t)
    if t < T_PER + .3:      # viaja nítida por encima del mapa y aterriza con el país
        s0 = ss(t, .55, .85); s1 = ss(t, T_PER - .40, T_PER + .12); A = px(*IRL); B = px(PAPA[0], PAPA[1], lt); C = (502., 800.); X, Y = (li(li(A[i], C[i], s0), B[i], s1) for i in (0, 1)); an = li(li(4.6 / gr * W, 430., s0), PAPA[2] / gr * W, s1) * (1 + .14 * math.sin(math.pi * clamp((t - .55) / (T_PER - .45))))
        f.spr(e.img(("plato", "papa"), _plato("papa")), 0, 0, tam("papa", 1) * an, 1., 2, px=(X, Y))
    else: plato("papa", *PAPA, 1 - L(T_TODAS + .10, T_TODAS + .45, t), 1., lt)
    f.groups = _agrupa(G)
