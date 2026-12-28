"""Cámara, resaltados y rótulos de cada momento. Todo va atado a las frases de guion.py."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from guion import T, F, FIN, PAL
from motor import P
Q = os.path.join(os.path.dirname(__file__), "../public/fonts/")
sm = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(np.clip((t - a) / (b - a), 0, 1))
vent = lambda a, b, t, e=.5: float(sm(a, a + e, t) * (1 - sm(b - e, b, t)))
XY = lambda x, y: ("xy", x, y)       # posición directa en el mapa (India no está en su sitio)
# (segundo, lon, lat | XY, distancia, elevación, rumbo, escala de altura); entre dos claves la cámara va suave y sube si el salto es largo
K = [(0, -74.6, 7.4, 30, 24, -16, .6), (F["a2"], -74.2, 7.9, 34, 26, -4, .6), (F["a4"], -73.8, 7.5, 58, 34, 4, .8),
     (T["b1"] + 1.8, *XY(-1, -2), 262, 62, 0, 1.3), (F["b1"] + .4, *XY(0, -3), 252, 62, 0, 1.3),
     (T["c1"] + 1.6, -90, 68, 104, 54, 0, .6), (F["c1"] + .1, -90, 68.5, 96, 52, 0, .6), (T["c2"] + 2., -96, 51.5, 130, 50, 0, .8), (F["c2"] + .1, -94.5, 50, 120, 48, 0, .8),
     (T["d1"] + 1.5, -73.8, 43.6, 26, 38, 8, .42), (F["d1"] + .1, -73.9, 43.4, 24, 35, -2, .42),
     (T["e1"] + 1.8, -100.2, 21.4, 29, 40, 2, .5), (F["e1"] + .1, -99.9, 21.4, 26, 36, -6, .5),
     (T["f1"] + 1.7, -71.4, 19.9, 18, 40, 6, .24), (F["f1"] + .2, -71.2, 20.0, 16, 36, -4, .24),
     (T["g1"] + 1.7, -76.2, -9.8, 28, 34, 12, .55), (F["g1"] + .1, -76.2, -10.2, 24, 32, 4, .55),
     (T["h1"] + 1.8, -62, -2.2, 35, 48, 0, .5), (F["h1"], -60, -2.2, 34, 46, 0, .5), (T["h2"] + 1.5, -60.2, -1.6, 25, 32, -6, .6), (F["h2"] + .1, -60.1, -1.8, 21, 30, 4, .6),
     (T["k1"] + 1.7, -58.6, -21, 32, 46, 0, .4), (F["k1"] + .2, -58.4, -21.2, 28, 43, 3, .4),
     (T["i1"] + 1.8, *XY(2, -4), 262, 62, 0, 1.3), (F["i1"], *XY(1, -4), 258, 62, 0, 1.3), (T["i2"] + 2.4, *XY(0, -23), 208, 52, 0, 1.2), (F["i3"] + .4, *XY(-1, -22), 200, 50, 0, 1.2),
     (T["j1"] + 2., *XY(1, -4), 256, 60, 0, 1.3), (FIN, *XY(1, -4), 246, 58, 0, 1.3)]
K = [(k[0], *(k[2:4] if k[1] == "xy" else P(k[1], k[2])), *k[-4:]) for k in K]
assert all(a[0] < b[0] for a, b in zip(K, K[1:])), 'claves de cámara desordenadas'
def _pista():
    dt = 1 / 120; n = int((FIN + 4) / dt); tt = np.arange(n) * dt - 2; X = np.array([[*k[:3], np.log(k[3]), *k[4:]] for k in K]); o = np.zeros((n, 6))
    for i, t in enumerate(tt):
        j = np.clip(np.searchsorted(X[:, 0], t) - 1, 0, len(X) - 2); a, b = X[j], X[j + 1]; u = np.clip((t - a[0]) / (b[0] - a[0]), 0, 1); D = np.hypot(*(b[1:3] - a[1:3])); d = np.exp((a[3] + b[3]) / 2)
        lento = D < .35 * d and abs(b[3] - a[3]) < .55; s = u if lento else u * u * u * (u * (6 * u - 15) + 10); o[i] = a[1:] + (b[1:] - a[1:]) * s
        if not lento: h = np.log(1 + max(0, D / d - .5) * .42); o[i, 2] += h * np.sin(np.pi * s) ** 2; o[i, 3] += min(h * 10, 9) * np.sin(np.pi * s) ** 2
    g = np.exp(-.5 * (np.arange(-90, 91) * dt / .26) ** 2); g /= g.sum(); return tt, np.stack([np.convolve(np.pad(o[:, i], 90, "edge"), g, "valid") for i in range(6)], 1)
_tt, _o = _pista()
def camara(t): v = [np.interp(t, _tt, _o[:, i]) for i in range(6)]; return v[0], v[1], float(np.exp(v[2])), v[3], v[4], v[5]
NR = []; TR = next(q[1] for q in PAL if q[0] == "Son" and q[2] == "h1") - .1      # los ríos se dibujan al decir «Son ríos»
def lineas(M, rios):
    M.linea("seattle", [P(l, 47.6) for l in np.linspace(-124.5, -61, 400)])
    for i, r in enumerate(rios): M.linea(f"rio{i}", [P(*q) for q in np.asarray(r, float)]); NR.append(f"rio{i}")
TINTA = (.24, .24, .30); AZUL = (.20, .52, .80)
def estado(t):
    e = [vent(T["b1"] + 1.8, F["b1"] + .7, t, .8), vent(T["c2"] + 1.7, F["c2"] + .4, t), max(vent(T["d1"] + .7, F["d1"] + .4, t), vent(T["g1"] + .7, F["g1"] + .4, t)), max(vent(T["e1"] + .8, F["e1"] + .4, t), vent(T["a2"] + .3, F["a2"] + .55, t)),
         vent(T["f1"] + .8, F["f1"] + .5, t), vent(T["h2"] + .4, F["h2"] + .4, t), vent(T["h1"] + 1.4, T["h2"] + .5, t), vent(T["k1"] + .8, F["k1"] + .5, t)]
    L = []; q = vent(T["c2"] + 1.6, F["c2"] + .4, t); v = vent(TR, T["h2"] + .9, t)
    if q > 0: L.append(("seattle", float(sm(T["c2"] + 1.6, T["c2"] + 3.4, t)), .95 * q, TINTA, 4., 0.))
    if v > 0: L += [(r, float(sm(TR, TR + 1.6, t)), .6 * v, AZUL, 3., 0.) for r in NR]
    return dict(tcre=t * 1.6 + .55 if t < 9 else 99., ola=(*P(-74.1, 4.7), 14.), osc=float(max(e)), grupos=e, tind=float(max(0, t - T["i2"] - 1.1)), zona=max(vent(T["c1"] + .8, F["c1"] + .4, t, .7), .8 * vent(T["k1"] + 1., F["k1"] + .5, t, .7)), lineas=L)
# ---------- rótulos ----------
INK = (52, 54, 60); CREMA = (255, 247, 242); ROS = (214, 24, 104)
_c = {}
def fu(n, s, w=None):
    k = (n, round(s), w)
    if k not in _c:
        _c[k] = ImageFont.truetype(Q + n + ".ttf", max(6, round(s)))
        if w: _c[k].set_variation_by_axes([w])
    return _c[k]
BC = "barlow-condensed-latin-700-normal"
LUG = [("MEDELLÍN", -75.56, 6.25, 1, F["a2"] + .3, F["a4"]), ("CALI", -76.53, 3.47, 1, F["a2"] + .3, F["a4"]), ("BOGOTÁ", -74.08, 4.71, 1, F["a2"] + .5, F["a4"]), ("CARACAS", -66.89, 10.49, 1, F["a3"], F["a4"]),
       ("NUNAVUT", -95, 66.5, 0, T["c1"] + 1.2, F["c1"] + .3), ("SEATTLE", -122.3, 47.6, 1, T["c2"] + 2., F["c2"] + .3), ("TORONTO", -79.4, 43.7, 1, T["c2"] + 2., F["c2"] + .3), ("MONTREAL", -73.6, 45.5, 1, T["c2"] + 2., F["c2"] + .3),
       ("BOSTON", -71.1, 42.35, 1, T["d1"] + 1.3, F["d1"] + .3), ("NUEVA YORK", -73.92, 40.84, 1, T["d1"] + 1.3, F["d1"] + .3), ("WASHINGTON", -77.0, 38.9, 1, T["d1"] + 1.3, F["d1"] + .3),
       ("CIUDAD DE MÉXICO", -99.0, 19.36, 1, T["e1"] + 1.5, F["e1"] + .3), ("GUADALAJARA", -103.27, 20.64, 1, T["e1"] + 1.5, F["e1"] + .3), ("PUEBLA", -98.2, 19.04, 1, T["e1"] + 1.5, F["e1"] + .3),
       ("PUERTO PRÍNCIPE", -72.35, 18.53, 1, T["f1"] + 1.5, F["f1"] + .4), ("SANTO DOMINGO", -69.92, 18.48, 1, T["f1"] + 1.5, F["f1"] + .4),
       ("LIMA", -77.07, -12.03, 1, T["g1"] + 1.3, F["g1"] + .3), ("RÍO AMAZONAS", -57.2, -1.9, 0, TR + 1, F["h1"] + .3), ("RÍO NEGRO", -63.6, -.7, 0, TR + 1, F["h1"] + .3), ("MANAUS", -59.96, -3.05, 1, T["h2"] + 1.2, F["h2"] + .3),
       ("CHACO", -60.3, -21.8, 0, T["k1"] + 1.4, F["k1"] + .4), ("ASUNCIÓN", -57.6, -25.3, 1, T["k1"] + 1.4, F["k1"] + .4)]
ANC = {"MEDELLÍN": ("rs", 6), "PUEBLA": ("ls", 14), "MONTREAL": ("ms", 0), "TORONTO": ("rs", 10), "CALI": ("rs", 10), "BOSTON": ("rs", 20), "SEATTLE": ("ls", 0), "ASUNCIÓN": ("ls", 14)}
GRA = [("Bogotá", "más de 30 000 habitantes por km²", T["a2"] + .5, F["a2"] + .5), ("La mitad", "en menos del 1 % del suelo", T["b1"] + 2.6, F["b1"] + .6), ("40 000 personas", "en todo Nunavut", F["c1"] - 2.2, F["c1"] + .4),
       ("6 de cada 10", "canadienses, al sur de esta línea", T["c2"] + 2.4, F["c2"] + .4), ("48 millones", "de Boston a Washington", T["d1"] + 1.8, F["d1"] + .4), ("66 millones", "franja central de México", T["e1"] + 2.4, F["e1"] + .4),
       ("23 millones", "La Española", T["f1"] + 1.8, F["f1"] + .5), ("1 de cada 3", "peruanos vive en Lima", F["g1"] - 2., F["g1"] + .4), ("Más de la mitad", "del territorio de Paraguay", T["k1"] + .8, T["k1"] + 3.6), ("Menos del 4 %", "de su población", T["k1"] + 3.8, F["k1"] + .5),
       ("+1000 millones", "toda América", F["i1"] - 1.6, F["i1"] + .5), ("+1400 millones", "solo India", T["i3"] + .5, F["i3"] + .7)]
def _lineas_sub():
    R = []; cur = []
    n = lambda c: len(" ".join(x[0] for x in c))
    por = {}
    for w in PAL: por.setdefault(w[2], []).append(w)
    FL = set("a al con de del el en la las los un una y que por más su esta este no son es cada".split())
    for c, ws in por.items():
        N = len(ws); best = {0: (0, 0)}
        for b in range(1, N + 1):
            o = []
            for a in range(max(0, b - 6), b):
                if n(ws[a:b]) <= 24 or b - a == 1: u = ws[b - 1][0]; o.append((best[a][0] + (24 - n(ws[a:b])) ** 2 / 60 + 2 + (7 if b < N and u.lower() in FL else 0) - (4 if u[-1] in ".:,?" else 0) + 6 * sum(x[0][-1] in ".:?" for x in ws[a:b - 1]), a))
            best[b] = min(o)
        r = []; b = N
        while b: a = best[b][1]; r.append(ws[a:b]); b = a
        R += r[::-1]
    return R
SUB = _lineas_sub(); _p = {}
def pico(M, lo, la):
    if (lo, la) not in _p:
        j = np.flatnonzero((abs(M.lon - lo) < .4) & (abs(M.lat - la) < .35)); j = j[np.argmax(M.d[j])]; _p[lo, la] = (*M.c[j], M.d[j] / 46200 * 15)
    return _p[lo, la]
def rotula(im, t, M):
    """im: PIL RGB del tamaño final"""
    W, H = im.size; u = W / 1080; d = ImageDraw.Draw(im, "RGBA"); capa = None
    def txt(xy, s, f, col, a, an="ms", st=0): 
        nonlocal capa, dc
        if capa is None: capa = Image.new("RGBA", im.size, (*CREMA, 0)); dc = ImageDraw.Draw(capa)
        q = Image.new("L", im.size, 0) if False else None
        if st: dc.text(xy, s, font=f, fill=(*CREMA, int(235 * a)), anchor=an, stroke_width=max(1, round(st * u)), stroke_fill=(*CREMA, int(235 * a)))
        dc.text(xy, s, font=f, fill=(*col, int(255 * a)), anchor=an)
    dc = None; esc = camara(t)[5]
    for s, lo, la, h, a, b in LUG:
        k = vent(a, b, t, .4)
        if k > 0:
            q = pico(M, lo, la) if h else (*P(lo, la), 0); x, y, w = M.pantalla((q[0], q[1], q[2] * esc))
            an, dx = ANC.get(s, ("ms", 0)); f = fu("Marcellus", (38 if h else 50) * u); l = f.getlength(s) / u; x0 = x / u + dx - {"m": l / 2, "l": 0, "r": l}[an[0]]; y0 = y / u
            k *= min(1, max(0, min(x0 - 86, 918 - x0 - l, y0 - (552 if any(p <= t < q for *_, p, q in GRA) else 390), 1170 - y0) / 25))   # se desvanece al salir de la zona segura
            if w > 0 and k > 0: txt((x + dx * u, y - (16 if h else 0) * u), s, fu("Marcellus", (38 if h else 50) * u), INK, k, an, 6)
    for g, p, a, b in GRA:
        k = vent(a, b, t, .45)
        if k > 0: y = 432 - 24 * (1 - float(sm(a, a + .6, t))); z = min(1, 820 * u / fu("Cinzel", 104 * u, 700).getlength(g)); txt((502 * u, y * u), g, fu("Cinzel", 104 * u * z, 700), INK, k, st=9); txt((502 * u, (y + 66) * u), p, fu("Marcellus", 50 * u), INK, k, st=11)
    for i, l in enumerate(SUB):
        a = l[0][1]; b = SUB[i + 1][0][1] if i + 1 < len(SUB) else FIN; b = min(b, l[-1][1] + 1.5)
        if a <= t < b:
            f = fu(BC, 92 * u); es = f.getlength(" "); w = sum(f.getlength(x[0]) for x in l) + es * (len(l) - 1); z = min(1, 820 * u / w); f = fu(BC, 92 * u * z); es = f.getlength(" "); w = sum(f.getlength(x[0]) for x in l) + es * (len(l) - 1); x = 502 * u - w / 2; k = 1. if i and a - min(a, SUB[i - 1][-1][1] + 1.5) < .01 else float(sm(a - .01, a + .09, t))
            for j, q in enumerate(l):
                sig = l[j + 1][1] if j + 1 < len(l) else b; txt((x, 1296 * u), q[0], f, ROS if q[1] <= t < sig else INK, k, "ls", 8); x += f.getlength(q[0]) + es
    return Image.alpha_composite(im.convert("RGBA"), capa).convert("RGB") if capa else im
