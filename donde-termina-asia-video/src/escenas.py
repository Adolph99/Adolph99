"""Todo el vídeo en una sola función de tiempo (segundos de public/voz.wav). Europa siempre en azul, Asia siempre en naranja y la línea en oro."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo, capas
from engine import *
from engine import _agrupa; from ritmo import escena as es; from caida import cae, polvo
DUR = 99.2
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
AZUL, NARA, ORO, CREMA, VERDE, TURQ = (.05, .30, 1.10), (1., .47, .07), (1., .80, .30), (.96, .90, .76), (.12, .50, .16), (.10, .80, .74)
PAZ, PVE = (.10, .38, .93), (.13, .55, .22)      # los mismos azul y verde en los rótulos
HOY, ANTES = capas.HOY, capas.ANTES; LI = capas.L
# ---------- la línea de hoy: dónde va la punta en cada segundo ----------
_m = np.c_[geo.mx(HOY[:, 0]), geo.my(HOY[:, 1])]; _d = np.r_[0, np.cumsum(np.hypot(*np.diff(_m, axis=0).T))]; _d /= _d[-1]; _c = np.cumsum([len(LI[k]) for k in ("ural", "rio", "caspio", "caucaso", "negro", "bosforo", "marmara")]) - 1
_T, _U = [38.7, 40.35, 41.45, 42.35, 43.85, 45.3, 45.75, 46.7], [0, *_d[_c]]
def punta(t): return float(np.interp(t, _T, _U))
def lugar(u): return float(np.interp(u, _d, HOY[:, 0])), float(np.interp(u, _d, HOY[:, 1]))
SIGUE = [(t, *lugar(punta(t)), li(27, 21, (t - 38.7) / 6.9), 22, 0, "l") for t in np.arange(39.0, 45.7, .55)]
# cámara: (t, lon, lat, ancho°, inclinación°, rumbo°[, "l" = deriva uniforme]). El punto nombrado cae en el centro de la zona segura
CAM = Cam([
 (-.6, 29.035, 41.095, .60, 14, 0), (5.7, 29.045, 41.09, .56, 16, 0, "l"), (7.5, 29.0505, 41.0685, .165, 0, 0), (8.8, 29.0505, 41.0685, .155, 0, 0, "l"),
 (10.5, 29.03, 41.08, .86, 10, 0), (12.6, 29.03, 41.08, 1.02, 8, 0, "l"),
 (15.6, 80, 61.5, 243, 0, 0), (22.2, 79, 61.5, 234, 0, 0, "l"),
 (24.3, 44, 57.5, 61, 0, 0), (30.8, 45, 57.5, 58, 0, 0, "l"), (33.9, 48.5, 59.5, 61, 0, 0), (36.8, 49, 59.5, 59, 0, 0, "l"),
 (38.7, *lugar(.012), 27, 22, 0), *SIGUE,
 (47.9, 104, 67, 214, 0, 0), (53.5, 102, 67, 206, 0, 0, "l"),
 (54.9, 34.9, 39.2, 27.5, 14, 0), (56.2, 34.7, 39.3, 26.5, 16, 0, "l"), (57.3, 28.75, 41.05, 5.2, 10, 0), (58.5, 28.75, 41.05, 4.9, 12, 0, "l"),
 (60.1, 66.5, 47.8, 56, 8, 0), (61.3, 66, 47.8, 54, 10, 0, "l"), (62.8, 55.2, 48.3, 31, 12, 0), (64.4, 55.4, 48.3, 29.5, 14, 0, "l"),
 (66.0, 45.3, 41.7, 15.2, 16, 0), (72.7, 45.4, 41.7, 14.2, 22, 0, "l"), (74.4, 42.5, 43.1, 9.4, 44, 0), (77.3, 42.5, 43.1, 8.9, 48, 0, "l"),
 (78.5, 43.6, 44.4, 17.5, 24, 0), (79.2, 43.4, 44.5, 17.8, 22, 0, "l"), (80.4, 15, 47.5, 44, 0, 0), (81.1, 14.6, 47.4, 43, 0, 0, "l"),
 (83.0, 31.0, 27.6, 21, 6, 0), (87.0, 31.6, 27.9, 18.5, 12, 0, "l"), (88.5, 122, -2, 76, 0, 0), (91.8, 123, -2, 73, 0, 0, "l"),
 (93.9, 80, 61.5, 242, 0, 0), (99.8, 79, 61.5, 234, 0, 0, "l")])
CORTES = [0, 5.8, 9.2, 12.6, 14.0, 17, 23.0, 25, 31, 37.4, 40.4, 43, 46.2, 48.2, 53.9, 55.4, 58.7, 60.6, 64.7, 66.4, 73, 77.6, 79.4, 81.3, 83.2, 87.1, 88.6, 91.9, 94, 99.3]
# país que cae: (segundo en que toca el suelo, fuerza, quiénes)
CAIDAS = dict(rus=(53.2, 1., ("RUS_E", "RUS_A")), tur=(56.0, 1., ("TUR",)), kaz=(64.35, 1., ("KAZ",)), cau=(72.6, .9, ("GEO", "ARM", "AZE")), egy=(86.8, 1., ("EGY",)), idn=(91.65, .9, ("IDN",)))
BOSF, _ = capas.estrecho(); MEDIO = capas.medio()

# ---------- rótulos ----------
FD = HERE + "/../public/fonts/montserrat-%d.ttf"
def _pill(st, col, tinta):
    def mk():
        f = ImageFont.truetype(FD % 800, 96); w = f.getlength(st) + 2 * 62; h = 168; m = 26; im = Image.new("RGBA", (int(w) + 2 * m, h + 2 * m), (0, 0, 0, 0)); s = Image.new("L", im.size, 0); ImageDraw.Draw(s).rounded_rectangle([m, m + 8, m + w, m + h + 8], h / 2, fill=170); s = s.filter(ImageFilter.GaussianBlur(9)); im.putalpha(s); c = tuple(int(255 * min(1, q)) for q in col)
        p = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle([m, m, m + w, m + h], h / 2, fill=(*c, 255), outline=(255, 255, 255, 235), width=6); d.text((m + w / 2, m + h / 2 - 1), st, tinta, f, anchor="mm"); return Image.alpha_composite(im, p)
    return mk
def persona():
    im = Image.new("L", (240, 420), 0); d = ImageDraw.Draw(im); d.ellipse([72, 12, 168, 108], fill=255); d.rounded_rectangle([42, 124, 198, 290], 58, fill=255); d.rounded_rectangle([66, 220, 174, 408], 34, fill=255); d.rectangle([116, 300, 124, 408], fill=0); a = np.asarray(im, np.float32) / 255; b = np.clip(cv2.GaussianBlur(a, (0, 0), 9) * 1.3, 0, 1) * .7; al = a + b * (1 - a); return Image.fromarray((np.dstack([np.repeat((a / np.maximum(al, 1e-3))[..., None], 3, 2), al]) * 255).astype(np.uint8), "RGBA")

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .86, .10; f.fade = 1 - L(98.5, 99.15, t); G = {}; dr = []
    def pon(who, k, lift=0., col=NARA, edge=None, ecol=None, w=3.2, crec=0.):
        if k > .004: G[who] = dict(k=k, lift=lift, col=col, ecol=ecol or tuple(li(q, 1., .45) for q in col), edge=k if edge is None else edge, wpx=w, on=min(1., k), crec=crec)
    def pill(st, lo, la, tam, a, b, col=ORO, tinta=(255, 255, 255), lift=0., d=.45, dy=0., px=0):
        k = vis(t, a, b, d)
        if k > .01: f.spr(e.img(("pill", st, col), _pill(st, col, tinta)), lo, la, tam * li(.75, 1, min(1.1, pop(t, a, d))) * 1.31, k, 2 if px else 1, lift=lift, pivot=(.5, .5 - dy), px=(lo, la) if px else None)
    def nom(st, lo, la, px, a, b, lift=0., pivot=(.5, .5)): f.spr(e.text(st, "montserrat-700", px=110, shadow=.9), lo, la, px, vis(t, a, b, .4), 1, lift=lift, pivot=pivot)
    def alto_(st, a, b, col=BLANCO, y=392, px=72): f.spr(e.text(st, "montserrat-800", px=150, shadow=.8), 0, 0, px, vis(t, a, b, .45), 2, col, px=(502, y + 14 * (1 - out(t, a, .45))))
    def raya(key, P, a, ini=0., fin=1., w=7., col=ORO, dash=None, lift=0.):
        if a < .01 or fin <= ini: return
        f.linea(key, P, (1., .66, .16), a, w=w, dash=None, ini=ini, fin=fin, halo=2, lift=lift); f.linea(key, P, (.10, .06, .0), a, w=w + 4, dash=dash, duty=.55, ini=ini, fin=fin, halo=0, lift=lift); f.linea(key, P, col, a, w=w, dash=dash, duty=.55, ini=ini, fin=fin, halo=0, lift=lift); f.linea(key, P, (1., .97, .86), a * .9, w=w * .38, dash=dash, duty=.55, ini=ini, fin=fin, halo=0, lift=lift)
    def brillo(lo, la, a, px=120):
        def mk(): X, Y = np.meshgrid(np.linspace(-1, 1, 128), np.linspace(-1, 1, 128)); r = np.hypot(X, Y); q = np.exp(-(r / .10) ** 2) + .45 * np.exp(-(r / .34) ** 2) * np.clip(1.6 - 1.6 * r, 0, 1); return Image.fromarray((np.dstack([np.full_like(q, 1), np.full_like(q, .93), np.full_like(q, .72), np.clip(q, 0, 1)]) * 255).astype(np.uint8), "RGBA")
        f.spr(e.img("brillo", mk), lo, la, px, a, 1)
    def corona(a, b, lif, k=.62, edge=.5): return dict(EUR=(a, lif), ASI=(b, lif))

    # ---------- 1 · Estambul ----------
    if t < 14.4:
        z = 1 - L(12.9, 14.2, t); f.dim = .95
        ke, ka = L(3.4, 4.3, t) * z, L(4.75, 5.6, t) * z; at = 1 - .45 * v_(t, 6.0, 9.2, .8, .8)
        pon("TUR_E", .52 * ke * at, 0, AZUL, edge=.9 * ke * (1 - v_(t, 6.0, 9.6, .8, .8)), w=4); pon("TUR_A", .42 * ka * at, 0, NARA, edge=.9 * ka * (1 - v_(t, 6.0, 9.6, .8, .8)), w=4)
        pill("EUROPA", 28.945, 41.10, 74, 3.65, 6.3, PAZ); pill("ASIA", 29.16, 41.075, 74, 4.95, 6.3, NARA)
        a = vis(t, 7.0, 9.35, .5); f.linea("700", BOSF, BLANCO, a, w=9, dash=None, fin=max(.01, L(7.1, 8.0, t)))
        for i in (0, 1): f.spr(e.img("punto", punto), *BOSF[i], 34, a * (1 if i == 0 else L(7.8, 8.1, t)), 1)
        pill("700 m", BOSF[:, 0].mean(), BOSF[0, 1], 84, 7.85, 9.35, (.08, .13, .20), dy=.85)
        pill("ESTAMBUL", 28.88, 41.17, 74, 10.1, 13.1, (.08, .13, .20))
        raya("bos", np.vstack([MEDIO[:1] + [.02, .05], MEDIO, MEDIO[-1:] + [-.05, -.08]]), vis(t, 11.6, 13.7, .5), 0, L(11.7, 12.9, t), 9)

    # ---------- 2 · un solo bloque ----------
    if 13.4 < t < 24.6:
        f.dim = .80; k = L(14.4, 15.6, t) * (1 - L(20.3, 21.4, t)); up = .012 * pop(t, 15.0, .9); baja = 1 - L(22.0, 23.3, t); pul = v_(t, 17.4, 18.7, .4, .8)
        pon("EURASIA", .85 * k, up * baja, ORO, edge=k, ecol=(1., .95, .75), w=3 + 3 * pul)
        s = L(20.3, 21.4, t) * baja; pon("EUR", .85 * s, up * baja, AZUL, edge=.8 * s, w=2.4); pon("ASI", .85 * s, up * baja, NARA, edge=.8 * s, w=2.4)
        alto_("UN SOLO BLOQUE", 16.1, 19.3); raya("hoy", HOY, vis(t, 19.0, 22.9, .6) * (1 - .5 * v_(t, 21.9, 22.5, .2, .2)), 0, L(19.1, 20.9, t), 7, lift=up * baja * 1.02)

    # ---------- 3 · del Don a los Urales ----------
    if 22.8 < t < 39.6:
        f.dim = .84; r = float(ss(t, 34.0, 36.5)); s = 1 - L(37.5, 39.0, t) * .62; a = 1 - L(33.8, 34.4, t)
        raya("don", LI["don"], vis(t, 24.1, 40, .5) * a, 0, L(24.2, 25.5, t), 9); raya("nor", np.vstack([LI["norte"]]), L(25.5, 26.0, t) * a * .85, 0, L(25.5, 26.4, t), 6, dash=.022); raya("azo", LI["azov"], L(25.4, 25.8, t) * a * .85, 0, L(25.4, 26.2, t), 6, dash=.022)
        pill("RÍO DON", 32.6, 50.0, 60, 25.2, 33.8, (.08, .13, .20))
        ke, ka = L(26.0, 26.9, t) * s, L(26.5, 27.5, t) * s; pon("EU_DON", .60 * ke, 0, AZUL, edge=0); pon("ASI", .60 * ka, 0, NARA, edge=0)
        fr = li(-.01, 1.012, r); pon("ZONA", .60 * ka, 0, NARA, edge=0, crec=-max(fr, 1e-4))
        if t > 33.8: G["ZONA "] = dict(k=.60 * s, lift=0., col=AZUL, ecol=AZUL, edge=0., wpx=1., on=1., crec=max(fr, 1e-4))
        pon("RUS", .012, 0, CREMA, edge=v_(t, 27.2, 29.0, .5, .7), ecol=(1, 1, 1), w=3.4)
        pill("EUROPA", 215, 640, 66, 26.4, 37.2, PAZ, px=1); pill("ASIA", 836, 880, 66, 26.9, 37.2, NARA, px=1)
        alto_("SIGLO XVIII", es(33.85), es(35.3), ORO, px=84); alto_("STRAHLENBERG", es(35.4), es(37.95), BLANCO, px=66); alto_("Y TATÍSHCHEV", es(36.4), es(37.95), BLANCO, y=464, px=66); pill("MONTES URALES", 47.3, 58.6, 60, 35.9, 37.35, (.08, .13, .20))

    # ---------- 4 · la línea de hoy, de punta a punta ----------
    a = L(36.3, 36.9, t) * (1 - L(38.2, 38.8, t)) if t < 38.8 else 0.
    if a: raya("hoy", HOY, a, 0, float(_d[_c[1]]), 7)
    if 38.6 < t < 48.6:
        u = punta(t); lo, la = lugar(u); a = 1 - L(47.4, 48.3, t); f.dim = .90
        if t >= 38.4: pon("EUR", .50 * L(38.6, 39.6, t) * a, 0, AZUL, edge=0); pon("ASI", .30 * L(38.6, 39.6, t) * a, 0, NARA, edge=0)
        raya("hoy", HOY, a, 0, max(u, .004), 9); t < 46.7 and brillo(lo, la, L(38.7, 39.0, t) * (1 - L(46.0, 46.6, t)), 170)
        for st, x, y, i, j in (("URALES", 65.6, 60.2, 39.3, 40.6), ("RÍO URAL", 57.4, 49.3, 40.85, 42.05), ("MAR CASPIO", 45.6, 44.2, 41.6, 43.0), ("CÁUCASO", 43.4, 40.1, 42.75, 43.8), ("MAR NEGRO", 34.6, 45.3, 44.2, 45.6), ("ESTAMBUL", 29.8, 39.4, 45.4, 46.9)): pill(st, x, y, 62, i, j, (.08, .13, .20), d=.35)

    # ---------- 5 · países partidos ----------
    if 46.0 < t < 65.4:
        f.dim = min(f.dim, .80) if t > 47.6 else f.dim; f.borders = .16 * v_(t, 46.8, 65.2, .8, .8)
        k = v_(t, 48.1, 54.4, .7, .8); up = .014 * pop(t, 48.3, .8) * cae(t, 53.2); pon("RUS_E", .95 * k, up, AZUL); pon("RUS_A", .95 * k, up, NARA)
        for c, a0 in (("TUR", 47.0), ("KAZ", 47.3)): 
            q = v_(t, a0, 48.6, .4, .6)
            if q > .01: pon(c, .6 * q, 0, ORO)
        pill("77 % DEL TERRITORIO", 103, 64.5, 58, 49.4, 53.9, NARA, lift=.014)
        for i in range(4):
            q = vis(t, 51.6 + .16 * i, 53.55, .4); f.spr(e.img("persona", persona), 0, 0, 140 * li(.7, 1, min(1.08, pop(t, 51.6 + .16 * i, .45))), q, 2, tuple(li(c, 1, .12) for c in (PAZ if i < 3 else NARA)), px=(502 + (i - 1.5) * 112, 430))
        k = v_(t, 54.0, 59.4, .7, .9); up = .014 * pop(t, 54.3, .8) * cae(t, 56.0); z = 1 - .45 * L(56.6, 57.4, t); pon("TUR_E", .95 * k * z, up, AZUL, edge=k); pon("TUR_A", .95 * k * z, up, NARA, edge=k)
        pill("3 %", 27.6, 43.5, 76, 55.3, 56.5, PAZ, lift=.014); pill("97 %", 34.6, 39.0, 76, 55.0, 56.4, NARA, lift=.014)
        f.spr(e.img("punto", punto), 28.96, 41.02, 40 * pop(t, 56.9, .5), vis(t, 56.8, 59.0, .5), 1); pill("ESTAMBUL", 28.96, 41.02, 58, 57.0, 58.9, (.08, .13, .20), dy=-.95); pill("65 % EN EUROPA", 28.7, 41.02, 62, 57.4, 58.9, PAZ, dy=1.1)
        k = v_(t, 58.8, 65.4, .7, .8); up = .015 * pop(t, 59.0, .8) * cae(t, 64.35); pon("KAZ_E", .95 * k, up, AZUL); pon("KAZ_A", .95 * k * (1 - .45 * L(62.2, 63.2, t)), up, NARA)
        pill("KAZAJISTÁN", 68.5, 48.2, 64, 60.0, 62.2, (.08, .13, .20), lift=.016); pill("148.000 km²", 50.4, 49.7, 56, 62.5, 64.7, PAZ, lift=.016, dy=1.0)
        q = pop(t, 63.35, .6) * cae(t, 64.35); pon("GRE2", .95 * v_(t, 63.3, 65.1, .4, .6), up + .016 * max(q, 0), CREMA, ecol=(1, 1, 1)); pill("GRECIA · 132.000 km²", 59.7, 45.1, 50, 63.7, 64.8, (.08, .13, .20), lift=.03, dy=-1.1)

    # ---------- 6 · el Cáucaso ----------
    if 64.6 < t < 82.6:
        f.dim = .90; fr = li(-.012, 1.012, float(ss(t, 78.0, 79.3))); g = L(65.0, 66.0, t) * (1 - L(81.3, 82.3, t)); b = li(.30, .52, L(73.2, 74.4, t)) * g; b = b * li(1, .35, v_(t, 67.0, 73.4, .6, .8))
        pon("EUR_KM", b, 0, AZUL, edge=0); pon("ASI", b, 0, NARA, edge=0); pon("C_Z", b, 0, AZUL, edge=0, crec=-(10 + fr) if t > 77.9 else 0.)
        if t > 77.9: G["C_Z "] = dict(k=b, lift=0., col=NARA, ecol=NARA, edge=0., wpx=1., on=1., crec=10 + fr)
        eu = L(70.9, 72.2, t); fu = 1 - L(72.9, 73.7, t)
        for c, a0, x, y, st in (("GEO", 68.05, 43.3, 42.15, "GEORGIA"), ("ARM", 68.55, 44.55, 40.78, "ARMENIA"), ("AZE", 69.1, 47.62, 40.42, "AZERBAIYÁN")):
            n = L(65.5, 66.3, t) * fu; o = L(a0, a0 + .5, t); col = tuple(li(li(p, q, o), s, eu) for p, q, s in zip(CREMA, NARA, AZUL)); up = (.012 * pop(t, 65.6, .8) + .010 * pop(t, a0, .6)) * cae(t, 72.6); pon(c, .92 * n, up, col, ecol=(1, 1, 1), w=3.4); nom(st, x, y, 37, a0 + .05, 73.3, lift=up + .004)
        alto_("¿EUROPA O ASIA?", 65.9, 67.5, BLANCO); alto_("SEGÚN LA ONU: ASIA", 67.8, 70.7, (1., .66, .32), px=62); alto_("CONSEJO DE EUROPA", 71.3, 73.4, (.55, .76, 1.), px=64)
        a = L(65.2, 66.2, t) * li(1, .35, v_(t, 67.0, 73.4, .6, .8)) * (1 - L(77.9, 78.3, t)); raya("cau", LI["caucaso"], a, 0, 1, 8)
        a = L(79.1, 79.4, t) * (1 - L(81.3, 82.0, t)); raya("man", np.vstack([LI["azov"][::-1], LI["manych"]]), a, 0, 1, 7)
        az = 1 - L(78.2, 78.6, t); x, y = 42.44, 43.35; NEG = (.08, .13, .20); pill("ELBRÚS · 5.642 m", x, y, 60, 74.3, 76.7, NEG, dy=1.25); pill("ELBRÚS · 5.642 m ", x, y, 60, 76.45, 78.3, PAZ, dy=1.25); pill("ELBRÚS", x, y, 56, 78.95, 80.1, NARA, dy=1.25)
        f.spr(e.img("punto", punto), x, y, 32, vis(t, 74.2, 80.2, .4), 1); alto_("LA MÁS ALTA DE EUROPA", 76.6, 78.3, (.55, .76, 1.), px=58)
        f.spr(e.img("punto", punto), 6.865, 45.833, 32, vis(t, 80.05, 81.5, .4), 1); pill("MONT BLANC", 6.865, 45.833, 62, 80.36, 81.5, PAZ, dy=1.25)

    # ---------- 7 · los otros bordes ----------
    if 81.2 < t < 93.4:
        f.dim = .84; f.borders = max(f.borders, .14 * v_(t, 82, 92.6, .8, .8)); k = v_(t, 82.9, 87.7, .6, .8); up = .014 * pop(t, 83.0, .8) * cae(t, 86.8); o = L(85.6, 86.2, t); pon("EGY_AF", .9 * k, up, VERDE); pon("SINAI", .9 * k, up + .006 * pop(t, 85.6, .6) * cae(t, 86.8), tuple(li(p, q, o) for p, q in zip(VERDE, NARA)))
        raya("suez", [(32.32, 31.4), (32.31, 31.0), (32.33, 30.7), (32.35, 30.45), (32.45, 30.3), (32.56, 30.0), (32.57, 29.9)], vis(t, 84.5, 87.2, .4), 0, L(84.6, 85.4, t), 9, lift=up * 1.02)
        pill("ÁFRICA", 29.3, 26.6, 62, 83.5, 87.0, PVE, lift=.014); pill("CANAL DE SUEZ", 31.2, 31.3, 50, 84.9, 87.0, (.08, .13, .20), lift=.014, dy=.9); pill("ASIA", 34.0, 29.35, 58, 86.0, 87.1, NARA, lift=.02)
        k = v_(t, 87.6, 92.9, .7, .8); up = .012 * pop(t, 87.8, .8) * cae(t, 91.65); o = L(89.0, 89.7, t); pon("IDN_A", .95 * k, up, NARA); pon("IDN_NG", .95 * k, up, tuple(li(p, q, o) for p, q in zip(NARA, TURQ))); q = v_(t, 90.0, 92.9, .7, .8); pon("PNG", .75 * q, up * L(90, 90.6, t), TURQ)
        pill("INDONESIA", 111, 5.0, 62, 87.95, 92.2, NARA, lift=.012, dy=.6); pill("NUEVA GUINEA", 138.5, 3.2, 54, 89.0, 91.2, (.08, .13, .20), lift=.012); pill("OCEANÍA", 141, 3.2, 58, 91.05, 92.4, TURQ, lift=.012)

    # ---------- 8 · ¿dos o uno? ----------
    if t > 91.8:
        f.dim = .80; f.borders = 0. if t > 93.4 else f.borders; k = L(92.4, 93.6, t); u = L(96.35, 97.4, t); up = .013 * pop(t, 93.0, .9); s = k * (1 - u); a, b = v_(t, 94.3, 95.0, .25, .35), v_(t, 94.9, 95.6, .25, .35)
        pon("EUR", .88 * s, up + .010 * a, AZUL, edge=.9 * s, w=2.6 + 2 * a); pon("ASI", .88 * s, up + .010 * b, NARA, edge=.9 * s, w=2.6 + 2 * b); pon("EURASIA", .88 * k * u, up, ORO, edge=k * u, ecol=(1., .95, .75), w=3.4)
        par = 1 if t < 96.0 else .5 + .5 * math.cos((t - 96.0) * 17) * (1 - L(96.2, 97.0, t)); raya("hoy", HOY, vis(t, 93.0, 97.1, .6) * max(par, 0), 0, 1, 7, lift=up * 1.02)
        alto_("¿DOS…", 95.5, 96.6, BLANCO, px=110); alto_("…O UNO SOLO?", 96.45, 99.6, px=88)
    for ta, fz, q in CAIDAS.values(): polvo(f, t, ta, q, fz)
    f.groups = _agrupa(G)
