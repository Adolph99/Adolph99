"""Cámara, resaltados y rótulos de cada momento. Todo va atado a las frases de guion.py."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from guion import T, F, FIN, PAL
from motor import P
Q = os.path.join(os.path.dirname(__file__), "../public/fonts/")
sm = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(np.clip((t - a) / (b - a), 0, 1))
vent = lambda a, b, t, e=.5: float(sm(a, a + e, t) * (1 - sm(b - e, b, t)))
# (segundo, lon, lat, distancia, elevación, rumbo, escala de altura); entre dos claves la cámara va suave y sube si el salto es largo
K = [(0, 81, 24, 50, 24, 10, .75), (F["a2"] + .1, 81, 23.5, 58, 28, 6, .75), (F["a3"], 79, 22, 92, 38, 2, .8),
     (T["b1"] + 1.3, 56, 21, 292, 60, 0, 1.15), (F["b1"] + .3, 56, 21, 284, 60, 0, 1.15),
     (T["c1"] + 1.3, 31, 28.6, 42, 50, -12, .38), (F["c2"], 31, 28.4, 37, 47, -4, .38), (T["c3"] + 1.2, 12, 23.5, 66, 54, 0, .42), (F["c3"], 9, 22, 66, 54, 0, .42),
     (T["d1"] + 1.4, 2.6, 7.2, 36, 42, 4, .42), (F["d2"], .6, 6.8, 31, 40, -4, .42),
     (T["e1"] + 1.5, 10, 47.5, 64, 46, -6, .62), (F["e1"], 15, 48.5, 62, 44, 0, .62),
     (T["f1"] + 1.6, 52, 55.5, 58, 44, 24, .75), (T["f1"] + 3.6, 85, 54, 62, 44, 28, .75), (F["f1"] + .2, 112, 51, 66, 44, 24, .75), (T["f2"] + 1.9, 88, 55, 164, 58, 12, .9), (F["f2"] + .2, 88, 55, 160, 58, 12, .9),
     (T["g1"] + 1.7, 110, -7.6, 34, 42, 8, .42), (F["g3"] + .2, 110, -7.4, 27, 36, -4, .42),
     (T["h1"] + 1.6, 83, 25.6, 45, 30, 6, .5), (F["h1"], 84.5, 26.2, 43, 32, 0, .5), (T["h2"] + 1.4, 87, 30.5, 48, 44, -4, .5), (F["h2"] + .2, 87, 31.5, 48, 46, -4, .5),
     (T["i1"] + 1.8, 98.5, 20.5, 170, 64, 0, 1.), (F["i3"], 98.5, 20.5, 160, 60, 0, 1.), (T["j1"] + 1.5, 56, 21, 296, 60, 0, 1.15), (FIN, 56, 21, 286, 60, 0, 1.15)]
assert all(a[0] < b[0] for a, b in zip(K, K[1:])), 'claves de cámara desordenadas'
def _pista():
    dt = 1 / 120; n = int((FIN + 4) / dt); tt = np.arange(n) * dt - 2; X = np.array([[k[0], *P(k[1], k[2]), np.log(k[3]), *k[4:]] for k in K]); o = np.zeros((n, 6))
    for i, t in enumerate(tt):
        j = np.clip(np.searchsorted(X[:, 0], t) - 1, 0, len(X) - 2); a, b = X[j], X[j + 1]; u = np.clip((t - a[0]) / (b[0] - a[0]), 0, 1); D = np.hypot(*(b[1:3] - a[1:3])); d = np.exp((a[3] + b[3]) / 2)
        lento = D < .35 * d and abs(b[3] - a[3]) < .55; s = u if lento else u * u * u * (u * (6 * u - 15) + 10); o[i] = a[1:] + (b[1:] - a[1:]) * s
        if not lento: h = np.log(1 + max(0, D / d - .5) * .42); o[i, 2] += h * np.sin(np.pi * s) ** 2; o[i, 3] += min(h * 10, 9) * np.sin(np.pi * s) ** 2
    g = np.exp(-.5 * (np.arange(-90, 91) * dt / .26) ** 2); g /= g.sum(); return tt, np.stack([np.convolve(np.pad(o[:, i], 90, "edge"), g, "valid") for i in range(6)], 1)
_tt, _o = _pista()
def camara(t): v = [np.interp(t, _tt, _o[:, i]) for i in range(6)]; return v[0], v[1], float(np.exp(v[2])), v[3], v[4], v[5]
VIA = [(37.6, 55.75), (39.9, 57.6), (49.7, 58.6), (56.25, 58), (60.6, 56.85), (65.5, 57.15), (69.5, 56.1), (73.4, 55), (78.35, 55.35), (82.9, 55.03), (86.1, 55.35), (92.9, 56.02), (98, 55.93), (101.6, 54.55), (104.3, 52.3), (105.9, 51.7), (107.6, 51.83), (113.5, 52.05), (117.7, 53.1), (123.9, 54), (128, 51.4), (132.9, 48.8), (135.07, 48.5), (133.7, 45.9), (131.9, 43.12)]
def lineas(M):
    from guion import T
    a = np.array([P(*q) for q in VIA]); x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; u = np.linspace(0, x[-1], 900); g = np.exp(-.5 * (np.arange(-12, 13) / 5) ** 2); g /= g.sum()
    M.linea("via", np.stack([np.convolve(np.pad(np.interp(u, x, a[:, i]), 12, "edge"), g, "valid") for i in (0, 1)], 1))
    r = 3500 / 6371; f0, l0 = np.radians(21.7), np.radians(99.4); b = np.linspace(-np.pi / 2, 1.5 * np.pi, 1200); f = np.arcsin(np.sin(f0) * np.cos(r) + np.cos(f0) * np.sin(r) * np.cos(b)); l = l0 + np.arctan2(np.sin(b) * np.sin(r) * np.cos(f0), np.cos(r) - np.sin(f0) * np.sin(f))
    M.linea("circ", [P(np.degrees(i), np.degrees(j)) for i, j in zip(l, f)])
ROSA = (.89, .10, .42); TINTA = (.24, .24, .30)
def estado(t):
    e = dict(egipto=vent(T["c1"] + .5, T["c3"] + .4, t), guinea=vent(T["d1"] + .6, F["d2"] + .4, t), europa=vent(T["e1"] + .4, F["e1"] + .4, t), rusia=vent(T["f1"] + .5, F["f2"] + .5, t), java=vent(T["g1"] + .8, F["g3"] + .4, t), ganges=vent(T["h1"] + .7, T["h2"] + .3, t))
    c = vent(T["i1"] + 2.2, F["i3"] + .3, t, .8); osc = max(*e.values(), c); L = []
    v = vent(T["f1"] + 1.2, F["f2"] + .3, t); q = sm(T["i1"] + .9, T["i1"] + 3.6, t); w = 1 - sm(F["i3"], F["i3"] + .6, t)
    if v > 0: L.append(("via", float(sm(T["f1"] + 1., F["f1"] + .2, t)), .9 * v, ROSA, 3.2, 0.))
    if q > 0 and w > 0: L.append(("circ", float(q), .95 * w, TINTA, 4., 0.))
    return dict(tcre=t * 1.5 + .75 if t < 6 else 99., ola=(*P(80, 21), 21.), osc=float(osc), grupos=[*e.values(), 0.], circ=c, lineas=L)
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
LUG = [("DELHI", 77.2, 28.6, .72, F["a2"] + .2, F["a3"]), ("BOMBAY", 72.9, 19.1, .95, F["a2"] + .2, F["a3"]), ("DACA", 90.4, 23.75, 1., F["a2"] + .2, F["a3"]),
       ("EL CAIRO", 31.23, 30.03, 1., T["c1"] + 1.1, T["c3"] + .5), ("NILO", 34.3, 25.6, 0, T["c2"] + .6, T["c3"] + .5), ("SÁHARA", 9, 23, 0, T["c3"] + .9, F["c3"] + .2),
       ("ABIYÁN", -4.0, 5.35, .55, T["d2"] - .4, F["d2"] + .3), ("ACRA", -.2, 5.6, .5, T["d2"], F["d2"] + .3), ("LAGOS", 3.35, 6.5, .78, T["d2"] + .4, F["d2"] + .3),
       ("PARÍS", 2.35, 48.86, .66, T["e1"] + 1.3, F["e1"] + .1), ("BERLÍN", 13.4, 52.5, .3, T["e1"] + 1.3, F["e1"] + .1),
       ("MOSCÚ", 37.6, 55.75, .48, T["f1"] + 1.2, F["f2"] + .3), ("NOVOSIBIRSK", 82.93, 55.02, .25, T["f1"] + 2.6, F["f2"] + .3), ("VLADIVOSTOK", 131.9, 43.12, .25, F["f1"] - .6, F["f2"] + .3),
       ("YAKARTA", 106.83, -6.2, .75, T["g1"] + 1.5, F["g3"] + .2), ("SURABAYA", 112.74, -7.27, .5, T["g1"] + 1.5, F["g3"] + .2),
       ("DELHI", 77.25, 28.65, .92, T["h1"] + 1.4, F["h2"]), ("CALCUTA", 88.4, 22.6, 1.02, T["h1"] + 1.4, T["h2"] + .4), ("DACA", 90.4, 23.75, 1, T["h1"] + 1.4, T["h2"] + .4), ("TÍBET", 88, 32.5, 0, T["h2"] + .7, F["h2"] + .3)]
ANC = {"CALCUTA": ("rs", 10), "DACA": ("ls", -18)}
GRA = [("86 de cada 100", "habitantes del planeta", T["b1"] + 1.2, F["b1"] + .6), ("95 %", "de la gente en el 4 % del territorio", T["c2"] + .3, F["c2"] + .4), ("144 millones", "Rusia", T["f2"] + 1.4, F["f2"] + .6),
       ("153 millones", "Java", T["g2"] + .2, F["g3"] + .4), ("+700 millones", "llanura del Ganges", T["h1"] + 1.9, T["h2"] + .3), ("Más de la mitad", "de la humanidad", T["i2"] + .5, F["i3"] + .3)]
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
            if w > 0 and 60 * u < x < W - 60 * u and 90 * u < y < 1400 * u: an, dx = ANC.get(s, ("ms", 0)); txt((x + dx * u, y - (16 if h else 0) * u), s, fu("Marcellus", (38 if h else 50) * u), INK, k, an, 6)
    for g, p, a, b in GRA:
        k = vent(a, b, t, .45)
        if k > 0: y = 330 - 24 * (1 - float(sm(a, a + .6, t))); txt((W / 2, y * u), g, fu("Cinzel", 104 * u, 700), INK, k, st=9); txt((W / 2, (y + 66) * u), p, fu("Marcellus", 50 * u), INK, k, st=7)
    for i, l in enumerate(SUB):
        a = l[0][1]; b = SUB[i + 1][0][1] if i + 1 < len(SUB) else FIN; b = min(b, l[-1][1] + 1.5)
        if a <= t < b:
            f = fu(BC, 92 * u); es = f.getlength(" "); w = sum(f.getlength(x[0]) for x in l) + es * (len(l) - 1); z = min(1, 960 * u / w); f = fu(BC, 92 * u * z); es = f.getlength(" "); w = sum(f.getlength(x[0]) for x in l) + es * (len(l) - 1); x = (W - w) / 2; k = 1. if i and a - min(a, SUB[i - 1][-1][1] + 1.5) < .01 else float(sm(a - .01, a + .09, t))
            for j, q in enumerate(l):
                sig = l[j + 1][1] if j + 1 < len(l) else b; txt((x, 1500 * u), q[0], f, ROS if q[1] <= t < sig else INK, k, "ls", 8); x += f.getlength(q[0]) + es
    return Image.alpha_composite(im.convert("RGBA"), capa).convert("RGB") if capa else im
