"""Todo el vídeo en una sola función de tiempo. Los momentos salen de las palabras de la voz (tiempos.A). Arriba, un contador: el año en el que está el país al que llega la cámara."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo, capas, dibujo
from tiempos import A, DUR
from caida import baja, polvo, CAIDAS
from engine import *
from engine import _agrupa
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
v_ = lambda t, a, b, e=.6, s=.6: L(a, a + e, t) * (1 - L(b - s, b, t))
mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
OROV, ORO, PIZ, ROJ, LUNA = (1.75, 1.18, .22), (1., .70, .16), (.34, .46, .60), (.88, .16, .11), (.04, .42, 1.30)
BL, OR, CEL, GRIS = (.97, .96, .93), (1., .80, .40), (.66, .84, 1.), (.72, .78, .86)
MUNDO = [c for c in geo.countries() if c not in ("ATA", "_CAS")]
HIJRI = "SAU YEM OMN ARE QAT BHR KWT IRQ JOR SYR EGY LBY TUN DZA MAR MRT SDN SOM DJI PAK AFG ESH PSE".split()      # mayoría musulmana: aquí el calendario islámico marca las fiestas (no es su calendario civil único)
COLOR = dibujo.colores(geo.countries(), geo) if dibujo.E == 3 else {}
if dibujo.E == 5: OR, ORO, OROV, LUNA = (1., 1., 1.), (1., 1., 1.), (1., 1., 1.), dibujo.ISLAM
BASE = {c: dibujo.cal(c, HIJRI) for c in MUNDO} if dibujo.E == 5 else None; GREG = [c for c in MUNDO if BASE and BASE[c] == dibujo.GREG]
# ---------- momentos ----------
T = dict(avion=A("subirte"), dd=A("2019."), eti=A("en Etiopía todavía"), pais=A("Y hay un país"), m70=A("2570."), et2=A("Etiopía calculó"), jes=A("la fecha"), det=A("Por eso va entre"), tre=A("13 meses"), rel=A("su reloj"), sie=A("las siete"), una=A("es la una"),
    tai=A("El país del futuro"), tl=A("Tailandia. Cuenta"), bud=A("desde la muerte"), v543=A("nos lleva 543"), nep=A("Nepal va"), n83=A("2083."), ene=A("no cambia en enero"), abr=A("cambia en abril"), ira=A("En Irán"), i05=A("1405."), med=A("no llega a medianoche"), ins=A("llega en el instante"), pri=A("la primavera"),
    afg=A("Su vecino"), tal=A("Hasta que los talibanes"), lun=A("impusieron"), sal=A("y el país saltó"), gol=A("de golpe"), isl=A("El calendario islámico"), once=A("unos 11"), d30=A("en 2030 habrá"), ram=A("dos ramadanes"), jap=A("En Japón"), j9=A("9. Cuando"), emp=A("la cuenta vuelve"), cor=A("Corea del Norte"), fun=A("desde el nacimiento"), c24=A("en 2024"), des=A("empezó a desaparecer"),
    ent=A("Entonces,"), nos=A("Nosotros tampoco"), uno=A("Nuestro año"), mon=A("lo calculó un monje"), equ=A("se equivocó"), jn=A("Jesús habría"), cta=A("Con la cuenta"), pico=A("ya estaríamos"), ult=A("Ahora haz"), suma=A("súmale"), dime=A("y dime"), fin=A("según Tailandia"))
# ---------- cámara ----------
def q_(t, lo, la, w, p=0, *m): return (t, lo + .035 * w, float(geo.inv(0, geo.my(la) + .050 * w / 360)[1]), w, p, 0, *m)      # el sitio queda en el centro de la zona segura, no del cuadro
def para(llega, sale, lo, la, w, p=8, cerca=.94): return [q_(llega, lo, la, w, p), q_(max(llega + .3, sale), lo, la, w * cerca, p + 4, "l")]
BOG, ADD, ROMA, BEL = (-74.1, 4.7), (38.75, 9.0), (12.48, 41.9), (35.2, 31.7)
CAM = Cam([q_(-.6, -58, 2, 74), q_(T["avion"] + .6, -52, 3, 78, 0, "l"), *para(T["dd"] + .5, T["pais"] - .1, 40, 9.2, 25, 6), *para(T["m70"] + .2, T["et2"] - .4, 84, 22, 92, 0),
    *para(T["et2"] + 1.2, T["tai"] - .1, 40, 9.2, 24, 6, .84), *para(T["tl"] + .4, T["nep"] - .6, 101.2, 13.6, 27, 6, .9), *para(T["n83"] + .1, T["ira"] - .5, 84, 28.3, 15.5), *para(T["i05"] + .2, T["afg"] - .4, 53.8, 32.6, 36, 6),
    *para(T["afg"] + 1.1, T["isl"] - .3, 66, 33.9, 24, 6), *para(T["isl"] + 1.6, T["jap"] - .8, 35, 25, 74, 0), *para(T["j9"] + .5, T["cor"] - .2, 137, 37.6, 33, 4), *para(T["cor"] + 1.2, T["ent"] - .3, 127.2, 40.2, 15.5),
    *para(T["nos"] + .2, T["mon"] - .8, 20, 22, 128, 0), *para(T["mon"] + .9, T["jn"] - .5, 12.48, 42.2, 19, 6), *para(T["jn"] + 1.1, T["cta"] - .2, 35.2, 31.9, 15), *para(T["pico"] + .3, T["ult"] - .3, 20, 24, 126, 0), q_(T["suma"] + .9, 85.5, 27, 156), q_(DUR + 1, 85.5, 27, 151, 0, "l")])
def _cortes():
    """parte el recorrido en tomas cuyas texturas caben en memoria"""
    import hashlib; p = f"{geo.CACHE}/cortes_{hashlib.md5(repr((CAM.k, ESC)).encode()).hexdigest()[:10]}.json"
    if os.path.exists(p): return json.load(open(p))
    c = [0.]; t = 0.; P = lambda a, b: sum((q[3] - q[1]) * (q[4] - q[2]) for q in plan(CAM, a, b)) / 1e6; tope = 26 if ESC < .7 else 90
    while t < DUR:
        d = 6.
        while d > .4 and P(t, min(t + d, DUR + .5)) > tope: d *= .8
        t += d; c.append(round(min(t, DUR + .5), 2))
    json.dump(c, open(p + str(os.getpid()), "w")); os.replace(p + str(os.getpid()), p); return c
CORTES = _cortes(); Z = capas.zonas()
# ---------- contador: (empieza a girar, llega, año) ----------
ANOS = [(-2, -1, 2027), (T["avion"] + .9, T["dd"] + .25, 2019), (T["pais"] + .6, T["m70"] + .5, 2570), (T["et2"] - .1, T["et2"] + 1.1, 2019), (T["tai"] + .2, T["tl"] + .5, 2570), (T["nep"] - .1, T["n83"] + .35, 2083), (T["ira"] - .1, T["i05"] + .35, 1405), (T["isl"] - .1, T["isl"] + 1.5, 1448), (T["jap"] - .1, T["j9"] + .3, 9),
        (T["ent"] - .1, T["nos"], 2027), (T["ult"] - .1, T["suma"] + .9, 2570)]
def ano(t):
    i = max(j for j, k in enumerate(ANOS) if t >= k[0]); a, b, y = ANOS[i]
    if i == 0: return y
    o = ANOS[i - 1][2]; return int(round(li(o, y, L(a, b, t))))
# ---------- rótulos ----------
FT = "barlow-condensed-latin-600-normal"; FD = HERE + f"/../public/fonts/{FT}.ttf"; TR = .035
def _duo(partes, px=150):
    """texto a varios colores con sombra suave: [(texto, rgb), …]"""
    def mk():
        f = ImageFont.truetype(FD, px); w = sum(f.getlength(c) + TR * px for s, _ in partes for c in s); a, d = f.getmetrics(); m = int(px * .35); k = np.zeros((a + d + 2 * m, int(w) + 2 * m), np.float32); C = np.ones((*k.shape, 3), np.float32); x = m
        for s, c in partes:
            x0 = x; u = Image.new("L", k.shape[::-1], 0); D = ImageDraw.Draw(u)
            for q in s: D.text((x, m), q, 255, f); x += f.getlength(q) + TR * px
            C[:, int(x0):int(x) + 1] = c; k = np.maximum(k, np.asarray(u, np.float32) / 255)
        if dibujo.E:      # contorno grueso de tinta en vez de sombra
            r = int(px * .075); b = cv2.GaussianBlur(cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), (0, 0), 1.); al = k + b * (1 - k); q = (k / np.maximum(al, 1e-4))[..., None]; return Image.fromarray((np.dstack([C * q + np.array(dibujo.NOCHE) * (1 - q), al]) * 255).astype(np.uint8), "RGBA")
        b = np.clip(cv2.GaussianBlur(k, (0, 0), px * .10) * 1.7 + cv2.GaussianBlur(k, (0, 0), px * .022) * .6, 0, 1) * .86; al = k + b * (1 - k); return Image.fromarray((np.dstack([C * (k / np.maximum(al, 1e-4))[..., None], al]) * 255).astype(np.uint8), "RGBA")
    return mk
_f = ImageFont.truetype(FD, 100); an = lambda s: _f.getlength(s) / 100 + TR * len(s)
def _luz(): X, Y = np.meshgrid(np.linspace(-1, 1, 128), np.linspace(-1, 1, 128)); r = np.hypot(X, Y); q = np.exp(-(r / .10) ** 2) + .50 * np.exp(-(r / .34) ** 2) * np.clip(1.6 - 1.6 * r, 0, 1); c = np.exp(-(r / .13) ** 2)[..., None]; return Image.fromarray((np.dstack([.72 + .28 * np.repeat(c, 3, 2), np.clip(q, 0, 1)]) * 255).astype(np.uint8), "RGBA")
def _aro(): X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 256)); r = np.hypot(X, Y); q = np.exp(-((r - .86) / .035) ** 2) + .25 * np.exp(-((r - .80) / .10) ** 2); return Image.fromarray((np.dstack([np.ones((256, 256, 3)), np.clip(q, 0, 1) * (r < .99)]) * 255).astype(np.uint8), "RGBA")
CAJAS = []      # rectángulos de los rótulos del último fotograma, para tools/revisa.py
def _curva(a, b, h, n=90): return [(li(a[0], b[0], u), li(a[1], b[1], u) + h * math.sin(math.pi * u)) for u in np.linspace(0, 1, n)]
VUELO = _curva(BOG, ADD, 13)
MAPA = [("2019", 39.5, 8.6), ("1448", 44.5, 23.6), ("1405", 54.5, 32.4), ("2083", 83.5, 29.3), ("9", 138.6, 36.9), ("2570", 101.5, 14.5)]      # años del plano final
NY, NP = 425, 190      # contador: altura y cuerpo
def acento(t):
    """con la paleta del post, los rótulos destacados van en el color (aclarado) del calendario del que se habla"""
    c = [(-9, "ETH"), (T["pais"] + .6, "THA"), (T["et2"], "ETH"), (T["tai"] + .2, "THA"), (T["nep"], "NPL"), (T["ira"], "IRN"), (T["isl"], "SAU"), (T["jap"], "JPN"), (T["cor"], "PRK"), (T["ent"], "MEX"), (T["ult"], "THA")]
    return dibujo.claro(dibujo.cal(next(q for a, q in reversed(c) if t >= a), HIJRI), .45)
def pinta(f, t):
    OR = acento(t) if dibujo.E == 5 else globals()["OR"]
    e = f.e; f.borders = 0.; f.dim, f.desat = .80, .12; f.fade = L(-.2, .0, t) * (1 - L(DUR - .55, DUR - .05, t)); G = {}; CAJAS.clear(); polvo(f, t, CAM); v = f.v
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2):
        if dibujo.E == 5 and len(who) > 100 and k > 0: return      # el mundo ya lleva sus colores
        for c in (who.split() if isinstance(who, str) else who):
            if k > .004 or (edge or 0) > .01:
                o = G.get(c); G[c] = g = dict(k=max(k, .003), lift=lift, col=col, ecol=ecol or mez(col, (1, 1, 1), .45), edge=k if edge is None else edge, wpx=w, on=min(1., max(k, .003)))
                if o: q = g["k"] / (g["k"] + o["k"]); g.update(k=max(g["k"], o["k"]), edge=max(g["edge"], o["edge"]), lift=max(lift, o["lift"]), on=max(g["on"], o["on"]), col=mez(o["col"], g["col"], q), ecol=mez(o["ecol"], g["ecol"], q), wpx=li(o["wpx"], w, q))
    def xy(lo, la, lift=0.): p = v.vp @ np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, lift, 1.]); return (p[0] / p[3] * .5 + .5) * W, (.5 - p[1] / p[3] * .5) * H
    def duo(partes, x, y, px, k, lift=0., geo_=True, dy=0., caja=True):
        if k < .01: return
        X, Y = xy(x, y, lift) if geo_ else (x, y); w = an("".join(s for s, _ in partes)) * px; Y += dy * px; caja and CAJAS.append(("".join(s for s, _ in partes), X - w / 2, Y - px * .40, X + w / 2, Y + px * .40, k)); f.spr(e.img(("duo", tuple(partes)), _duo(partes)), 0, 0, px * 1.9, k, 2, px=(X, Y))
    def pill(st, lo, la, px, a, b, col=BL, lift=0., d=.4, dy=0.): duo([(st, col)], lo, la, px, vis(t, a, b, d), lift, dy=dy)
    def alto_(st, a, b, col=BL, y=570, px=78, d=.4): duo([(st, col)] if isinstance(st, str) else st, 502, y + 10 * (1 - out(t, a, d)), px, vis(t, a, b, d), geo_=False)
    def numero(st, k, col=OR, x=502, y=NY, px=NP):
        """cifras de ancho fijo: al girar no bailan"""
        if k < .01: return
        c = .47 * px; n = len(st); CAJAS.append((st, x - n * c / 2, y - px * .40, x + n * c / 2, y + px * .40, k)); [duo([(s, col)], x + (i - (n - 1) / 2) * c, y, px, k, geo_=False, caja=False) for i, s in enumerate(st)]
    def raya(key, P, a, ini=0., fin=1., w=6., col=ORO):
        if a < .01 or fin <= ini + 1e-4: return
        f.linea(key, P, tuple(q * .9 for q in col), a, w=w, dash=None, ini=ini, fin=fin, halo=2); f.linea(key, P, mez(col, (1, 1, 1), .35), a, w=w, dash=None, ini=ini, fin=fin, halo=0)
    def luz(lo, la, a, px=150, col=(1., .93, .72)): f.spr(e.img("luz", _luz), lo, la, px, a, 1, col)
    def aro(lo, la, a0, px=260, col=BL, d=1.1):
        u = (t - a0) / d
        if 0 < u < 1: f.spr(e.img("aro", _aro), lo, la, px * (.15 + .85 * (1 - (1 - u) ** 2)), (1 - u) ** 1.2 * .95, 1, col)
    def protagonista(who, a, b, lift=0., col=OROV, m=.80): k = L(a, a + .9, t) * (1 - L(b - .8, b, t)); pon(who, m * k, lift, col, edge=k, w=3.2)
    if dibujo.E: pon(MUNDO, 0, 0, PIZ, edge=dibujo.BORDE[1], ecol=dibujo.BORDE[0], w=dibujo.BORDE[2])
    else: f.velo(470, 900, 420, .62 * L(-.1, .5, t)); pon(MUNDO, 0, 0, PIZ, edge=.34, w=1.4)
    # ---------- contador ----------
    gira = any(a < t < b for a, b, _ in ANOS[1:]); casi = T["pico"] + .1; oculto = max(L(T["cor"] - .1, T["cor"] + .4, t) * (1 - L(T["ent"], T["ent"] + .4, t)), L(casi, casi + .3, t) * (1 - L(T["ult"], T["ult"] + .4, t)), L(T["afg"] + .1, T["afg"] + .5, t) * (1 - L(T["isl"], T["isl"] + .4, t)), L(T["sie"] - .5, T["sie"] - .2, t) * (1 - L(T["tai"], T["tai"] + .3, t)), L(T["emp"] + .2, T["emp"] + .45, t) * (1 - L(T["ent"], T["ent"] + .4, t)))
    dud = L(T["equ"], T["equ"] + .4, t) * (1 - L(T["ult"], T["ult"] + .5, t)); numero(str(ano(t)), L(-.1, .35, t) * (1 - oculto), mez(mez(OR, BL, .35 if gira else 0), (1., .48, .40), dud))
    # ---------- 1 · el avión ----------
    if t < T["pais"] + 2.4:
        u = L(T["avion"] - .1, T["dd"] + .1, t); q = 1 - L(T["eti"] + .2, T["eti"] + 1., t); luz(*BOG, .8 * q, 120); raya("vuelo", VUELO, q, max(0., u - .55), max(.001, u), 5, ORO); j = u * (len(VUELO) - 1); a, b = VUELO[int(j)], VUELO[min(len(VUELO) - 1, int(j) + 1)]; luz(li(a[0], b[0], j % 1), li(a[1], b[1], j % 1), q, 210)
        aro(*BOG, .1, 300, OR); aro(*ADD, T["dd"] + .05, 420, OR); up = .016 * pop(t, T["eti"] + .05, .6) * baja(t, CAIDAS[0][0]); protagonista("ETH", T["dd"] - .2, T["pais"] + 1.6, up); pill("ETIOPÍA", 39.6, 8.6, 92, T["eti"] + .3, T["pais"] + .1, lift=up)
    if T["pais"] + .3 < t < T["et2"] + 1.4:      # no se dice todavía qué país es
        k = L(T["pais"] + .6, T["m70"], t) * (1 - L(T["et2"] + .1, T["et2"] + 1., t)); pon([c for c in MUNDO if c != "RUS"], .12 * k, 0, PIZ, edge=.55 * k, w=1.5); duo([("¿DÓNDE?", BL)], 502, 575, 84, k * L(T["m70"] + .2, T["m70"] + .6, t), geo_=False)
    # ---------- 2 · Etiopía ----------
    if T["et2"] < t < T["tai"] + 1.6:
        protagonista("ETH", T["et2"] + .1, T["tai"] + 1.3); pill("ETIOPÍA", 39.6, 8.6, 92, T["et2"] + 1., T["det"]); alto_("7 A 8 AÑOS POR DETRÁS", T["det"] + .3, T["tre"] - 1.5, y=570, px=70)
        m = 1 + int(12 * L(T["tre"] - 1.3, T["tre"] + .25, t)); duo([("MES ", BL), (str(m), OR if m == 13 else BL)], 502, 575, 110 if m == 13 else 96, v_(t, T["tre"] - 1.5, T["rel"] + 1.3, .3, .4), geo_=False)      # doce meses de treinta días y uno de cinco o seis
        s_ = v_(t, T["sie"] - .25, T["tai"] + .2, .35, .4); w_ = L(T["una"] - .1, T["una"] + .3, t); duo([("PARA TI", GRIS)], 300, 375, 54, s_, geo_=False); duo([("7:00", mez(BL, GRIS, w_))], 300, 480, 150, s_, geo_=False); duo([("ALLÍ", GRIS)], 706, 375, 54, s_ * w_, geo_=False); duo([("1:00", OR)], 706, 480, 150, s_ * w_, geo_=False); luz(*ADD, s_ * .8, 200)
    # ---------- 3 · Tailandia ----------
    if T["tai"] + .2 < t < T["nep"] + 1.6:
        protagonista("THA", T["tl"] - .5, T["nep"] + 1.3); pill("TAILANDIA", 101.3, 14.4, 78, T["tl"] + .5, T["nep"] - .4); alto_("+543 AÑOS", T["v543"] + .2, T["nep"] - .3, y=575, px=84); [aro(101.3, 15.2, T["bud"] + .5 * n, 560, OR, 1.5) for n in range(3)]
    # ---------- 4 · Nepal ----------
    if T["nep"] < t < T["ira"] + 1.6:
        protagonista("NPL", T["n83"] - .5, T["ira"] + 1.3); pill("NEPAL", 84.9, 29.9, 76, T["n83"] + .15, T["ene"] + .1); x = L(T["abr"] - .05, T["abr"] + .35, t); a = v_(t, T["ene"] - .1, T["ira"] + .2, .35, .4); duo([("ENERO", mez(BL, (.58, .63, .70), x))], 350, 575, 78, a * (1 - .25 * x), geo_=False); duo([("ABRIL", OR)], 654, 575, 78, a * x, geo_=False)
    # ---------- 5 · Irán ----------
    if T["ira"] < t < T["tal"] + 2:
        protagonista("IRN", T["i05"] - .6, T["afg"] + 1.3); pill("IRÁN", 54.4, 32.2, 100, T["i05"] + .2, T["afg"] - .1); alto_("EMPIEZA LA PRIMAVERA", T["ins"] + .3, T["afg"] + .2, y=575, px=78); [aro(53.9, 32.5, T["pri"] - .5 + .35 * n, 620, (.72, 1., .62), 1.4) for n in range(3)]
    # ---------- 6 · Afganistán ----------
    if T["afg"] < t < T["isl"] + 2:
        up = .016 * pop(t, T["sal"] - .2, .6) * baja(t, CAIDAS[1][0]); h = L(T["lun"], T["lun"] + .8, t); protagonista("AFG", T["afg"] + .5, T["isl"] + 1.4, up, mez(OROV, LUNA, h * .0)); pill("AFGANISTÁN", 66.2, 34.0, 84, T["afg"] + 1., T["isl"], lift=up)
        k = v_(t, T["sal"] + .1, T["isl"] + .1, .25, .4); numero("+" + str(int(round(42 * L(T["sal"] + .2, CAIDAS[1][0], t)))), k, OR); alto_("AÑOS DE GOLPE", CAIDAS[1][0] - .1, T["isl"] + .1, y=575, px=78)
    # ---------- 7 · calendario islámico ----------
    if T["isl"] < t < T["jap"] + 1.6:
        k = L(T["isl"] + .5, T["isl"] + 1.5, t) * (1 - L(T["jap"] + .2, T["jap"] + 1.1, t)); pon(HIJRI, .66 * k, 0, LUNA, edge=.9 * k, w=2.); alto_("CALENDARIO ISLÁMICO", T["isl"] + .7, T["once"] - .2, y=570, px=70); alto_("11 DÍAS MÁS CORTO", T["once"], T["d30"] - .25, y=570, px=78); alto_([("2030: ", BL), ("2 RAMADANES", OR)], T["d30"], T["jap"] + .2, y=570, px=78)
    # ---------- 8 · Japón ----------
    if T["jap"] < t < T["cor"] + 1.8:
        protagonista("JPN", T["j9"] - .7, T["cor"] + 1.3); pill("JAPÓN", 132.5, 39.6, 88, T["j9"] + .5, T["cor"] + .05); k = v_(t, T["emp"] + .3, T["cor"] + .15, .3, .3); numero("1", k, BL); aro(139.75, 35.7, T["emp"] + .3, 560, OR, 1.3); aro(139.75, 35.7, T["emp"] + .7, 560, OR, 1.3); alto_("EMPERADOR NUEVO, AÑO 1", T["emp"] + .4, T["cor"] + .15, y=570, px=70)
    # ---------- 9 · Corea del Norte ----------
    if T["cor"] < t < T["ent"] + 1.8:
        d = L(T["des"] + .1, T["des"] + 1.6, t); protagonista("PRK", T["cor"] + .3, T["ent"] + 1.3, 0., mez(OROV, PIZ, .8 * d)); pill("COREA DEL NORTE", 127.3, 40.3, 70, T["cor"] + 1.1, T["ent"] - .05); numero("113", v_(t, T["fun"], T["ent"] + .1, .4, .5) * (1 - .97 * d), OR); alto_("1912 = AÑO 1", T["fun"] + .5, T["c24"] - .1, y=575, px=78); alto_("2024", T["c24"], T["ent"] + .1, y=575, px=100)
    # ---------- 10 · ¿y nosotros? ----------
    if T["ent"] < t < T["ult"] + 2:
        k = L(T["ent"] + .3, T["nos"] + .2, t) * (1 - L(T["mon"] - .2, T["mon"] + .8, t)); pon(MUNDO, .26 * k, 0, ORO, edge=.7 * k, w=1.5); a = v_(t, T["mon"] + .4, T["jn"] + .9, .6, .6); luz(*ROMA, a, 230); [aro(*ROMA, T["mon"] + .7 + .5 * n, 420, OR, 1.3) for n in range(3)]; pill("ROMA", 12.48, 41.9, 76, T["mon"] + .9, T["jn"] - .2, dy=1.1); alto_("SIGLO VI", T["mon"] + .6, T["equ"] - .3, y=575, px=84); alto_("MAL CALCULADO", T["equ"], T["jn"] + .4, (1., .55, .46), y=575, px=84)
        a = v_(t, T["jn"] + .3, T["cta"] + 1., .6, .6); luz(*BEL, a, 240); [aro(*BEL, T["jn"] + .8 + .5 * n, 420, OR, 1.3) for n in range(3)]; pill("BELÉN", 35.2, 31.7, 76, T["jn"] + 1.1, T["cta"] + .1, dy=1.1); alto_("VARIOS AÑOS ANTES", T["jn"] + 1.1, T["cta"] + .5, y=575, px=78)
        k = L(T["cta"] + .6, T["pico"] + .6, t) * (1 - L(T["ult"] + .3, T["ult"] + 1.3, t)); pon(MUNDO, .30 * k, 0, ORO, edge=.7 * k, w=1.5); numero("203?", v_(t, casi + .1, T["ult"] + .1, .3, .3), OR, y=440, px=210)
    # ---------- 11 · tu año ----------
    if t > T["ult"]:
        k = L(T["ult"] + .6, T["suma"] + .8, t); pon("ETH IRN NPL JPN SAU", .62 * k, 0, ORO, edge=.9 * k, w=2.); z = .5 + .5 * math.sin((t - T["fin"]) * 5); pon("THA", .9 * k, 0, OROV, edge=k, w=3.); luz(101.3, 15.2, k * (.35 + .35 * z), 260)
        for n, (st, lo, la) in enumerate(MAPA): duo([(st, OR if st == "2570" else BL)], lo, la, 62 if st == "2570" else 52, L(T["suma"] + .5 + .13 * n, T["suma"] + .9 + .13 * n, t))
        alto_("TU AÑO + 543", T["suma"] + .2, DUR + 2, y=575, px=92); [aro(101.3, 15.2, T["fin"] + .5 * n, 420, OR, 1.3) for n in range(3)]
    if dibujo.E:
        for c, g in G.items():
            a = min(1., g["k"] / .5); g["ecol"] = mez(dibujo.BORDE[0], dibujo.PROTA[0], a); g["wpx"] = li(dibujo.BORDE[2], dibujo.PROTA[1] if g["wpx"] > 2.5 else dibujo.BORDE[2] * 1.2, a); g["edge"] = max(g["edge"], dibujo.BORDE[1])
            if dibujo.E == 3: col = g["col"]; col = (1., .72, .10) if col[0] > 1.2 else (.30, .42, .92) if col[2] > 1.2 else col; g["col"] = mez(dibujo.PASTEL[COLOR[c]], col, a); g["k"] = .9
    if dibujo.E == 5:
        k = L(T["ent"] + .3, T["nos"] + .2, t) * (1 - L(T["mon"] - .2, T["mon"] + .8, t)) + L(T["cta"] + .6, T["pico"] + .6, t) * (1 - L(T["ult"] + .3, T["ult"] + 1.3, t))
        if k > .01: [G[c].update(k=.8 * k, on=1.) for c in GREG]
        f.base = dict(BASE)
        if t > T["ult"]: [g.update(wpx=min(g["wpx"], 2.2)) for g in G.values()]
        if T["afg"] - 3 < t < T["isl"]: f.base["AFG"] = mez(dibujo.CAL["IRN"], dibujo.ISLAM, L(T["lun"], T["lun"] + .8, t))      # antes usaba el mismo calendario que Irán
        for c, g in G.items(): g["col"] = f.base[c] if g["k"] > .01 else dibujo.GREG
        if T["cor"] < t < T["ent"] + 1.8: q = L(T["des"] + .1, T["des"] + 1.6, t) * (1 - L(T["ent"] + .3, T["ent"] + 1.6, t)); f.base["PRK"] = G["PRK"]["col"] = mez(dibujo.CAL["PRK"], dibujo.GREG, q)      # su cuenta desaparece
        f.dim = 1 - .36 * min(1., max(g["k"] for g in G.values()) / .62) * (1 - min(1, k))
    f.groups = _agrupa(G)
