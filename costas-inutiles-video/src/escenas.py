"""Todo el vídeo en una sola función de tiempo. Cada escena se ancla a una palabra de la voz (publicar/palabras.json): con otra voz, todo se recoloca solo."""
import math, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import geo, capas
from engine import *
from engine import _agrupa
from tiempos import A, DUR
from caida import baja, polvo, CAIDAS
v_ = lambda t, a, b, e=.6, s=.6: float(liso(a, a + e, t) * (1 - liso(b - s, b, t)))
L = lambda a, b, t: float(liso(a, b, t)); li = lambda a, b, k: a + (b - a) * k
mez = lambda a, b, k: tuple(li(p, q, k) for p, q in zip(a, b))
ORO, AZUL, ROJ = (1., .66, .14), (.10, .50, 1.05), (.92, .18, .12)
BL, OR, CEL, SAL = (.97, .96, .93), (1., .80, .40), (.60, .84, 1.), (1., .50, .40)
CUATRO = ["FIN", "NAM", "COD", "BIH"]
g = type("T", (), dict(ya=A("Lo que"), esmar=A("es mar."), moy=A("Es Moynaq"), fue=A("se fue"), km0=A("casi cien"), pero=A("Pero hay"), tienen=A("tienen"), casi=A("casi no"),
 fin=A("Finlandia"), costa1=A("mil kilómetros de"), inv=A("Pero en un"), cong=A("congelar"), todos=A("todos los"), mas=A("Y más del"), viaja=A("viaja"), sin=A("Sin barcos"), romp=A("rompehielos,"), enc=A("encerrada."),
 nam=A("Namibia"), frente=A("quinientos"), prob=A("El problema es"), des=A("un desierto"), orilla=A("orilla."), tramo=A("A este tramo"), esq=A("Esqueletos,"), hue=A("huesos"), bar=A("los barcos que"), arena=A("arena."),
 rep=A("La República"), congo=A("Congo"), grande=A("más grande"), mex=A("México."), ysu=A("¿Y su"), ray=A("Esta rayita."), tre=A("Treinta"), ang=A("Angola"), dos=A("dos lados."),
 bos=A("Bosnia"), menos=A("menos:"), vein=A("veinte,"), rod=A("rodeados"), cro=A("Croacia."), justo=A("Y justo"), puente=A("un puente."), todo=A("Todo barco"), pasar=A("pasar por"), deb=A("debajo."),
 bol=A("Y Bolivia"), perd=A("la perdió"), chile=A("Chile."), en92=A("Pero en 1992,"), peru=A("Perú"), playa=A("playa."), cinco=A("Cinco kilómetros"), nov=A("por noventa y"), hoy=A("Hoy…"), aban=A("abandonada."),
 ento=A("Entonces,"), no=A("no tener"), ten=A("tenerlo"), fin_=A("usarlo?")))
MO, AG = capas.MOY, capas.AGUA; PU = np.array(capas.PUENTE); PC = PU.mean(0)
CAM_ = [
 (-1.2, 59.036, 43.806, .195, 34, -4), (g.ya + .5, 59.036, 43.804, .168, 36, 0, "l"), (g.esmar + .55, 59.75, 44.62, 6.0, 0, 0), (g.fue - .1, 59.70, 44.58, 5.6, 0, 0, "l"), (g.km0 + 1.0, 59.0, 44.35, 3.5, 0, 0, "l"),
 (g.tienen - .45, 17, 19.5, 140, 0, 0), (g.fin - .45, 17.5, 20.5, 133, 0, 0, "l"),
 (g.fin + .75, 24.6, 63.6, 19.5, 0, 0), (g.cong, 24.2, 63.0, 18.5, 0, 0, "l"), (g.mas, 23.9, 62.7, 17.2, 0, 0, "l"), (g.sin + .2, 23.2, 61.6, 14.2, 0, 0), (g.enc + .25, 23.3, 61.7, 13.2, 0, 0, "l"),
 (g.nam + .9, 17.2, -22.6, 21, 0, 0), (g.prob, 17.0, -22.7, 19.5, 0, 0, "l"), (g.des + .9, 14.95, -24.35, 2.5, 42, 14), (g.orilla + .25, 14.90, -24.15, 2.2, 46, 8, "l"), (g.tramo + 1.2, 13.35, -19.5, 7.6, 0, 0), (g.hue - .1, 13.3, -19.4, 7.2, 0, 0, "l"), (g.bar + .7, 12.55, -18.75, 2.9, 30, 0), (g.arena + .45, 12.50, -18.62, 2.7, 34, -4, "l"),
 (g.congo + .1, 22.6, -3.6, 37, 0, 0), (g.ysu - .05, 22.6, -3.7, 36, 0, 0, "l"), (g.ray + .15, 12.55, -5.87, 2.5, 0, 0), (g.ang - .1, 12.55, -5.87, 2.35, 0, 0, "l"), (g.dos + .45, 12.75, -5.95, 3.3, 0, 0, "l"),
 (g.bos + .8, 17.8, 43.95, 8.4, 0, 0), (g.menos - .25, 17.8, 43.9, 7.4, 0, 0, "l"), (g.vein + .40, 17.618, 42.925, .150, 16, -4), (g.cro + .15, 17.614, 42.926, .158, 22, -8, "l"), (g.justo + .9, 17.604, 42.9225, .066, 55, -40), (g.puente - .75, 17.598, 42.9255, .061, 57, -43, "l"),
 (g.puente + .55, 17.5352, 42.9322, .054, 54, -30), (g.todo + .3, 17.5350, 42.9324, .051, 56, -26, "l"), (g.deb + .45, 17.5320, 42.9335, .056, 52, -14, "l"),
 (g.bol + 1.0, -66.5, -19.6, 23, 0, 0), (g.chile + .4, -66.9, -20.0, 21.5, 0, 0, "l"), (g.en92 + 1.1, -73.2, -13.0, 26, 0, 0), (g.peru + .1, -73.0, -13.2, 25, 0, 0, "l"), (g.playa + .4, -71.246, -17.748, .205, 26, 0), (g.hoy, -71.243, -17.750, .175, 32, 5, "l"), (g.aban + .6, -71.241, -17.752, .160, 34, 8, "l"),
 (g.no - .55, 2, 19.5, 152, 0, 0), (DUR + .5, 4, 20.5, 143, 0, 0, "l")]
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
CORTES = _cortes(); Z = capas.zonas(); CO = Z["_costa"]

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
def _tarjeta(nom, w=700, h=440):
    """foto real recortada, con borde fino y sombra suave; (nombre en public/fotos, centro vertical del recorte 0…1)"""
    def mk():
        f, cy = FOTOS[nom][:2]; m = Image.open(HERE + f"/../public/fotos/{f}").convert("RGB"); k = max(w / m.width, h / m.height) * 2; m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS); x, y = (m.width - 2 * w) // 2, int((m.height - 2 * h) * cy); m = m.crop((x, y, x + 2 * w, y + 2 * h)); M_ = 70; W_, H_ = 2 * w + 2 * M_, 2 * h + 2 * M_
        R = Image.new("L", (W_, H_), 0); ImageDraw.Draw(R).rounded_rectangle([M_, M_, W_ - M_, H_ - M_], 20, 255); B = Image.new("L", (W_, H_), 0); ImageDraw.Draw(B).rounded_rectangle([M_ - 5, M_ - 5, W_ - M_ + 5, H_ - M_ + 5], 24, 255); a = np.asarray(B, np.float32) / 255; sm = cv2.GaussianBlur(np.roll(a, 10, 0), (0, 0), 24) * .62; i = np.full((H_, W_, 3), .965, np.float32); g_ = np.zeros((H_, W_, 3), np.float32); g_[M_:M_ + 2 * h, M_:M_ + 2 * w] = np.asarray(m, np.float32) / 255 * (1 - .62 * np.clip((np.linspace(0, 1, 2 * h) - .70) / .24, 0, 1) ** 1.2)[:, None, None]; q = (np.asarray(R, np.float32) / 255)[..., None]; i = i * (1 - q) + g_ * q; al = a + sm * (1 - a); return Image.fromarray((np.clip(np.dstack([i * (a / np.maximum(al, 1e-4))[..., None], al]), 0, 1) * 255).astype(np.uint8), "RGBA")
    return mk
# foto, centro del recorte, rótulo
FOTOS = {"neum": ("neum.jpg", .55, "NEUM, BOSNIA"), "namibia": ("namibia.jpg", .5, "COSTA DE NAMIBIA"), "finlandia": ("finlandia.jpg", .5, "FÄBODA, FINLANDIA")}
FOTOS = {k: q for k, q in FOTOS.items() if os.path.exists(HERE + "/../public/fotos/" + q[0])}
CAJAS = []      # rectángulos de los rótulos del último fotograma, para tools/revisa.py
def _igual(Q, n=600):
    """la misma línea con puntos a distancias iguales: las luces la recorren a velocidad constante"""
    P = capas.M(Q); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, d[-1], n); return np.c_[geo.inv(np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1]))]
def en(C, u):
    u = np.clip(u, 0, 1) * (len(C) - 1); i = np.minimum(u.astype(int), len(C) - 2); f = (u - i)[..., None]; return C[i] * (1 - f) + C[i + 1] * f
def _barco(casco, cubierta, cabina, oxido=0., hielo=False):
    """barco visto desde arriba, con luz del noroeste; proa hacia arriba"""
    def mk():
        k = 8; w, h = 40 * k, 120 * k; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = w / 2; u = np.linspace(0, 1, 60)
        def silueta(m, y0, y1): a = m * np.sin(np.clip(u / .42, 0, 1) * math.pi / 2) ** .8 * (1 - .14 * np.clip((u - .8) / .2, 0, 1) ** 2); y = y0 + (y1 - y0) * u; return [(c + q, r) for q, r in zip(a, y)] + [(c - q, r) for q, r in zip(a[::-1], y[::-1])]
        R = lambda *q, f: d.rectangle([v * k for v in q], fill=(*f, 255)); d.polygon(silueta(14 * k, 5 * k, 115 * k), fill=(*casco, 255)); d.polygon(silueta(11.2 * k, 11 * k, 112 * k), fill=(*cubierta, 255)); dk = tuple(int(q * .62) for q in cubierta)
        for y in (34, 50, 66): R(13, y, 27, y + 11, f=dk); R(13, y, 26, y + 10, f=tuple(int(q * .84) for q in cubierta))
        R(12, 82, 30, 104, f=(22, 20, 20)); R(10.5, 80, 28, 101, f=cabina); R(12.5, 83, 26, 87, f=tuple(int(q * .45) for q in cabina)); R(16, 91, 23, 98, f=tuple(int(q * .72) for q in cabina)); R(19.2, 18, 20.6, 80, f=dk)
        a = np.asarray(im, np.float32).copy(); X = np.linspace(-1, 1, w)[None, :, None]; a[..., :3] *= 1.06 - .22 * X
        if oxido: n = cv2.resize(np.random.default_rng(3).random((15, 5)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(np.random.default_rng(4).random((60, 20)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .4; q = np.clip((n - .38) * 3.4, 0, 1)[..., None] * oxido; a[..., :3] = a[..., :3] * (1 - q) + np.array([104, 62, 40]) * (.6 + .7 * n[..., None]) * q
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); o = Image.new("RGBA", (w + 24 * k, h + 24 * k), (0, 0, 0, 0)); s_ = Image.new("RGBA", im.size, (0, 0, 0, 0)); s_.putalpha(im.getchannel("A").point(lambda q: int(q * .62))); o.paste(s_, (16 * k, 16 * k), s_); b = np.asarray(o).copy(); b[..., 3] = cv2.GaussianBlur(b[..., 3], (0, 0), 1.6 * k); o = Image.fromarray(b, "RGBA"); o.alpha_composite(im, (12 * k, 12 * k)); return o.resize((o.width // 3, o.height // 3), Image.LANCZOS)
    return mk
OXI, CARGA, ROMPE = ("oxi", _barco((70, 58, 54), (122, 106, 94), (160, 150, 140), .62)), ("carga", _barco((38, 58, 92), (150, 84, 58), (236, 236, 230))), ("rompe", _barco((186, 40, 30), (70, 120, 104), (244, 244, 240)))
def _ballena():
    """esqueleto de ballena desde arriba: cráneo, espinazo y costillas"""
    k = 6; im = Image.new("RGBA", (70 * k, 150 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); H_ = (238, 230, 210, 255); c = 35
    for dx, f in ((2.2, (20, 12, 6, 130)), (0, H_)):
        P = lambda q: [((x + dx) * k, (y + dx) * k) for x, y in q]; d.polygon(P([(c, 2), (c + 2.6, 8), (c + 4.6, 20), (c + 6.4, 30), (c + 9, 37), (c + 7.5, 43), (c, 47), (c - 7.5, 43), (c - 9, 37), (c - 6.4, 30), (c - 4.6, 20), (c - 2.6, 8)]), fill=f)
        for y in range(48, 142, 5): r = 2.5 * (1 - (y - 48) / 150); d.ellipse([(c - r + dx) * k, (y - 1.9 + dx) * k, (c + r + dx) * k, (y + 1.9 + dx) * k], fill=f)
        for n in range(9):
            y = 51 + n * 6; r = 17 * math.sin(math.pi * (.34 + .58 * n / 9)); u = np.linspace(0, 1, 16)
            for s in (-1, 1): d.line(P([(c + s * r * math.sin(q * math.pi / 2), y + 9 * q ** 1.6) for q in u]), fill=f, width=int(2.6 * k), joint="curve")
        for s in (-1, 1): d.line(P([(c, 139), (c + s * 11, 146)]), fill=f, width=int(2 * k))
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
# barcos varados alrededor del antiguo puerto de Moynaq (símbolos, no a escala): lon, lat, giro, tamaño
VARADOS = [(59.003, 43.8040, .55, 1.), (59.034, 43.8085, -.9, .9), (59.066, 43.8020, .35, .96), (59.017, 43.8265, -1.25, .84), (59.050, 43.8290, .15, .9), (59.041, 43.7895, 1.45, 1.02)]
_n = lambda Q, u: en(Q, np.array([u]))[0]
NE_, FE = _igual(CO["ESQ"]), _igual(CO["FIN"])
ESQ_B = [(_n(NE_, u), r, k) for u, r, k in ((.20, .5, 1.), (.305, -.8, .85), (.405, 1.2, .95), (.50, .2, .8))]; ESQ_H = [(_n(NE_, u), r) for u, r in ((.14, -.3), (.36, .7), (.60, .2), (.84, -.6))]
PUERTOS = [(24.52, 65.73), (25.40, 65.01), (23.00, 63.88), (21.50, 63.10), (21.45, 61.60), (21.40, 61.13), (22.20, 60.42), (22.95, 59.83), (24.95, 60.13), (26.95, 60.45)]      # Kemi, Oulu, Kokkola, Vaasa, Pori, Rauma, Turku, Hanko, Helsinki, Kotka
def _suave(Q):
    Q = np.array(Q, float); Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]]); r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; r += [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in np.linspace(0, 1, 14, endpoint=False)]
    return np.array(r + [Q[-2]])
RUTAS = [_igual(_suave(q), 300) for q in ([(25.1, 65.0), (23.4, 64.4), (21.6, 63.6), (20.2, 62.9), (19.5, 61.6), (19.2, 60.5), (19.7, 59.6), (20.2, 58.6)], [(21.3, 61.6), (20.3, 61.2), (19.4, 60.5), (19.7, 59.6), (20.2, 58.6)], [(26.9, 60.35), (25.9, 60.0), (24.4, 59.72), (22.6, 59.45), (21.2, 59.0), (20.2, 58.4)], [(24.95, 60.05), (24.3, 59.7), (22.6, 59.45), (21.2, 59.0), (20.2, 58.4)])]
def _px(q):      # de píxel de la imagen de satélite medida (620 px = 0,34°) a lon/lat
    N = 256 << 13; w = int(.34 / 360 * N) // 8 * 8; x, y = int(geo.mx(17.58) * N) - w // 2, int(geo.my(42.93) * N) - int(w * 1.3) // 2; return [tuple(float(v) for v in geo.inv((x + a / 620 * w) / N, (y + b / 806 * int(w * 1.3)) / N)) for a, b in q]
SALE = _igual(_suave(_px([(352, 416), (330, 404), (300, 392), (272, 383), (250, 385), (228, 399), (196, 392), (166, 356), (130, 300), (84, 246), (40, 208)])))
K_PU = float(np.argmin(np.hypot(*(SALE - PC).T)) / (len(SALE) - 1))

def pinta(f, t):
    e = f.e; f.borders = 0.; f.dim, f.desat = .92, .04; f.fade = L(-.3, -.05, t) * (1 - L(DUR - .45, DUR - .02, t)); G = {}; CAJAS.clear(); polvo(f, t, CAM); v = f.v; wd = v.w * 360; f.marx = li(1., .45, L(12, 70, wd)); fino = min(1., max(.27, (wd / 6) ** .32))      # cuanto más cerca, más fino el perímetro
    def pon(who, k, lift=0., col=ORO, edge=None, ecol=None, w=3.2):
        for c in (who.split() if isinstance(who, str) else who):
            if k > .004 or (edge or 0) > .01:
                o = G.get(c); G[c] = q_ = dict(k=max(k, .003), lift=lift, col=col, ecol=ecol or mez(col, (1, 1, 1), .45), edge=k if edge is None else edge, wpx=w * fino, on=min(1., max(k, .003)))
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
    def barco(tipo, lo, la, px, a, rot=0.): f.spr(e.img(tipo[0], tipo[1]), lo, la, px, a, 1, rot=rot)
    def rumbo(Q, u, d=.012):
        """giro en pantalla para que la proa mire hacia donde avanza"""
        p, q = _n(Q, max(0, u - d)), _n(Q, min(1, u + d)); a, b = xy(*p), xy(*q); return math.atan2(-(b[1] - a[1]), b[0] - a[0]) - math.pi / 2
    def foto(nom, a, b, y=572, h=440):
        """foto de la playa real en la mitad alta de la zona segura; el mapa sigue vivo debajo"""
        k = v_(t, a, b, .35, .3)
        if nom not in FOTOS or k < .01: return
        z_ = .965 + .035 * out(t, a, .5) + .012 * L(a, b, t); f.spr(e.img(("foto", nom), _tarjeta(nom, 700, h)), 0, 0, (h + 70) * z_, k, 2, px=(502, y + 14 * (1 - out(t, a, .5)))); CAJAS.append(("FOTO " + nom, 502 - 352 * z_, y - h / 2 * z_, 502 + 352 * z_, y + h / 2 * z_, k)); duo([(FOTOS[nom][2], BL)], 502, y + h / 2 - 44, 44, k, geo_=False, caja=False)
    def litoral(c, a, col, fin=1., w=6.): raya("c_" + c, CO[c], a, 0, max(.001, fin), w * fino, col)

    # ---------- 1 · un puerto sin mar ----------
    if t < g.tienen:
        z = 1 - L(g.pero - .1, g.pero + .6, t); k = min(1.15, (.165 / wd) ** .8); f.dim = li(1.02, .86, L(.3, 3, wd)); f.desat = .04
        for lo, la, r, s in VARADOS: barco(OXI, lo, la, 196 * s * k, L(24, 50, 196 * k) * z, r)
        sube = L(g.esmar - .55, g.esmar + .15, t); f.nivel = .955 * (sube * (1 - L(g.fue - .25, g.km0 + .1, t))) * z      # el Aral de 1960 aparece y se va
        q = v_(t, g.moy - .25, g.pero + .4, .35, .5); punto_(MO, q, OR, 26); pill("MOYNAQ", MO[0], MO[1], 74, g.moy - .2, g.pero + .3, BL, dy=.95); alto_("MAR DE ARAL, 1960", g.esmar + .25, g.fue - .1, CEL, y=420, px=84)
        u = L(g.km0 - .25, g.km0 + .6, t); a = v_(t, g.km0 - .25, g.pero + .4, .2, .5); raya("dist", np.array([MO, AG]), a, 0, max(.002, u), 6, BL, dash=.022); punto_(AG, a * L(.85, 1, u), CEL, 24); duo([("97 KM", OR)], (MO[0] + AG[0]) / 2 + .62, (MO[1] + AG[1]) / 2 + .03, 104, a * L(.3, .8, u))
    # ---------- 2 · cinco países con el mar delante ----------
    if g.pero + .2 < t < g.fin + .6:
        z = 1 - L(g.fin - .35, g.fin + .35, t); r = L(g.casi - .15, g.casi + .35, t); f.dim = .90
        for n, c in enumerate(CUATRO): b = g.tienen - .55 + .16 * n; k = L(b, b + .5, t) * z; pon([c], .9 * k, 0, mez(ORO, ROJ, r), edge=k, w=3.); 
    # ---------- 3 · Finlandia ----------
    if g.fin - .2 < t < g.nam + .5:
        z = 1 - L(g.nam - .4, g.nam + .2, t); k = L(g.fin - .1, g.fin + .7, t) * z; r = L(g.enc - .35, g.enc + .15, t); f.dim = .92; pon(["FIN"], li(.50, .72, r) * k, 0, mez(ORO, ROJ, r), edge=.55 * k, w=2.6)
        u = L(g.costa1 - .5, g.inv - .3, t); litoral("FIN", k * (1 - .5 * L(g.cong, g.todos + .6, t)), mez(OR, (1., .36, .26), r), u, 3.4); pill("FINLANDIA", 26.5, 62.75, 78, g.fin + .3, g.costa1 if "finlandia" in FOTOS else g.mas, BL); foto("finlandia", g.costa1 - .1, g.inv + .25)
        f.seca = (1.06 * L(g.inv + .1, g.mas + .15, t) ** .9) * (1 - .0 * r) * (1 if t < g.nam + .25 else 0)
        for n, q in enumerate(PUERTOS): a = L(g.cong - .5 + .06 * n, g.cong - .1 + .06 * n, t) * z; f_ = L(g.todos - .2 + .05 * n, g.todos + .25 + .05 * n, t); punto_(q, a * .95, mez(OR, (1., .30, .22), f_), 20)
        for n, Q in enumerate(RUTAS):      # los barcos salen, y se quedan donde empieza el hielo
            a = v_(t, g.mas + .15, g.sin + .7, .4, .5); u = .03 + .22 * L(g.mas + .2 + .12 * n, g.viaja + .9, t); q = _n(Q, u); barco(CARGA, float(q[0]), float(q[1]), 150, a, rumbo(Q, u)); raya(f"ruta{n}", Q, a * .8, u + .02, 1., 3.6, BL, dash=.016, halo=False)
        a = L(g.sin + .1, g.sin + .5, t) * z; Q = RUTAS[0]; u = .88 - .70 * L(g.sin + .25, g.enc + 1.0, t); [f.linea("canal", Q, c_, a * k_, w=w_, dash=None, ini=u, fin=.97, halo=0, lift=.0015) for w_, c_, k_ in ((30, (.60, .76, .86), .55), (21, (.045, .17, .27), 1.))]; q = _n(Q, u); p_ = rumbo(Q, u) + math.pi; barco(ROMPE, float(q[0]), float(q[1]), 190, a, p_)      # el rompehielos abre el canal
    # ---------- 4 · Namibia ----------
    if g.nam - .1 < t < g.rep + .8:
        z = 1 - L(g.rep - .3, g.rep + .4, t); k = L(g.nam, g.nam + .8, t) * z; cer = 1 - L(g.prob + .2, g.des + .2, t); f.dim = li(1.02, .94, cer); pon(["NAM"], .55 * k * cer, 0, ORO, edge=k * li(.25, .9, cer), w=3.); pill("NAMIBIA", 17.4, -21.9, 92, g.nam + .35, g.prob + .3, BL)
        u = L(g.nam + .9, g.prob - .3, t); litoral("NAM", k * (1 - L(g.tramo + .5, g.tramo + 1.2, t) * .75), OR, u, li(6, 5, cer))
        a = L(g.tramo + .7, g.tramo + 1.3, t) * z; litoral("ESQ", a, (1., .34, .22), L(g.tramo + .6, g.esq, t), 8.); pill("COSTA DE LOS", 14.60, -18.95, 64, g.esq - .7, g.hue + .75, BL); pill("ESQUELETOS", 14.60, -18.95, 64, g.esq - .7, g.hue + .75, BL, dy=1.02)
        for n, (q, r) in enumerate(ESQ_H): b = g.hue - .15 + .10 * n; f.spr(e.img("ballena", _ballena), float(q[0]) + .42 * wd / 7.4, float(q[1]), 225 * (.6 + .4 * pop(t, b, .4)), v_(t, b, g.arena + .9, .2, .5), 1, rot=r)
        for n, (q, r, s) in enumerate(ESQ_B): b = g.bar - .1 + .13 * n; barco(OXI, float(q[0]) + .035, float(q[1]), 185 * s * (.7 + .3 * pop(t, b, .4)), v_(t, b, g.rep + .3, .2, .4), r)
        foto("namibia", g.des + .2, g.tramo + .15)
    # ---------- 5 · Congo ----------
    if g.rep < t < g.bos + .7:
        z = 1 - L(g.bos - .35, g.bos + .3, t); k = L(g.rep + .2, g.congo, t) * z; T0 = CAIDAS[0][0]; cer = L(g.ysu, g.ray, t); f.dim = .95; pon(["COD"], li(.62, .34, cer) * k, 0, ORO, edge=.9 * k, w=3.); pill("R. D. DEL CONGO", 23.6, 7.9, 82, g.congo - .1, g.ysu + .1, BL)
        w_ = L(g.grande - .55, T0 - .22, t); m = L(g.grande - .55, g.grande - .2, t) * (1 - L(g.ysu - .05, g.ysu + .4, t))      # México, con su superficie real, cae encima
        if m > 0: G["MEX_"] = dict(k=.90 * m, lift=max(2e-4, .034 * baja(t, T0)), col=(.16, .78, .42), ecol=(.72, 1., .80), edge=m, wpx=3., on=m, off=min(1., max(.0001, w_)))
        u = L(g.ysu + .35, g.ray + .35, t); a = L(g.ysu + .3, g.ysu + .7, t) * z; litoral("COD", a, (1., .78, .30), u, 11.); duo([("37 KM", OR)], 11.98, -6.17, 118, v_(t, g.tre - .1, g.dos + .45, .3, .3))
        b = L(g.ang - .35, g.ang + .25, t) * z; pon(["AGO"], .78 * b, 0, ROJ, edge=b, ecol=SAL, w=4.); pill("ANGOLA", 12.62, -5.20, 74, g.ang - .1, g.dos + .45, BL); pill("ANGOLA", 13.25, -6.75, 74, g.ang + .15, g.dos + .45, BL)
    # ---------- 6 · Bosnia ----------
    if g.bos - .1 < t < g.bol + .8:
        z = 1 - L(g.bol - .2, g.bol + .5, t); k = L(g.bos, g.bos + .7, t) * z; cer = L(g.menos, g.vein + .3, t); f.dim = li(.92, 1.08, cer); f.desat = 0.; pu = L(g.justo + .3, g.puente, t); pon(["BIH"], li(.62, .46, cer) * k * (1 - .45 * pu), 0, ORO, edge=.95 * k, w=3.6); pill("BOSNIA Y HERZEGOVINA", 17.8, 45.72, 70, g.bos + .25, g.menos - .2, BL)
        u = L(g.vein - .35, g.vein + .45, t); litoral("BIH", L(g.menos + .2, g.vein, t) * z, (1., .80, .34), u, 10.); duo([("20 KM", OR)], 17.645, 42.953, 104, v_(t, g.vein + .1, g.justo - .25, .25, .3))
        b = L(g.rod - .2, g.cro + .1, t) * z; pon(["HRV"], .62 * b * (1 - .62 * pu), 0, ROJ, edge=.8 * b, ecol=SAL, w=3.4); pill("CROACIA", 17.578, 42.958, 66, g.rod + .2, g.justo + .1, BL, d=.3); pill("CROACIA", 17.588, 42.889, 66, g.rod + .35, g.justo + .1, BL, d=.3)
        a = L(g.justo + .55, g.puente - .1, t) * z; u = L(g.puente - .55, g.puente + .28, t); ps = L(.4, .2, wd); uu = .05 + .62 * L(g.todo - .1, g.deb + 1.1, t) ** .95; bq = _n(SALE, uu)
        raya("sale", SALE, a * L(g.todo - .3, g.todo + .3, t) * .9, min(uu + .02, .97), 1., 4.5, CEL, dash=.018, halo=False); barco(CARGA, float(bq[0]), float(bq[1]), 158, a * L(g.todo - .3, g.todo + .1, t), rumbo(SALE, uu))
        raya("pu_s", PU + [.0010, -.0010], a * .55, 0, max(.002, u), 15, (.01, .03, .05), halo=False)
        raya("puente", PU, a, 0, max(.002, u), 13, (1., .96, .88)); raya("puente", PU, a, 0, max(.002, u), 3, (.55, .55, .58), halo=False)      # el barco pasa por debajo: el puente se dibuja después
        pill("ABIERTO EN 2022", float(PC[0]), float(PC[1]), 62, g.puente + .5, g.bol - .15, BL, dy=-3.3)
        foto("neum", g.justo, g.puente - .5)
    # ---------- 7 · Bolivia ----------
    if g.bol < t < g.ento + .9:
        z = 1 - L(g.ento - .1, g.ento + .6, t); k = L(g.bol + .1, g.bol + .9, t) * z; lej = 1 - L(g.peru + .5, g.playa, t); f.dim = .94; pon(["BOL"], .62 * k * lej, 0, ORO, edge=.95 * k * lej, w=3.2); pill("BOLIVIA", -65.0, -16.9, 92, g.bol + .4, g.en92 + .3, BL)
        a = v_(t, g.perd - .75, g.en92 + .6, .5, .6) * z; r = L(g.chile - .35, g.chile + .1, t); pon(["LIT"], .85 * a, 0, mez(ORO, ROJ, r), edge=a, ecol=mez(OR, SAL, r), w=3.6); pon(["CHL"], .55 * r * a, 0, ROJ, edge=.8 * r * a, ecol=SAL, w=2.6); duo([("1879", SAL)], -73.3, -22.4, 92, v_(t, g.perd - .1, g.en92 + .1, .3, .4))
        b = L(g.en92 + .5, g.en92 + 1.2, t) * z; pon(["PER"], .55 * b * lej, 0, (.16, .78, .42), edge=.9 * b * lej, ecol=(.72, 1., .80), w=3.); pill("PERÚ", -74.9, -10.9, 96, g.en92 + .9, g.peru + .3, BL)
        ol = L(g.hoy - .1, g.aban + .1, t); u = L(g.playa - .1, g.cinco + .35, t); a = L(g.playa - .25, g.playa + .1, t) * z; litoral("PLAYA", a, mez((1., .78, .30), (.50, .52, .55), ol), u, 12.); m = CO["PLAYA"][len(CO["PLAYA"]) // 2]; duo([("5 KM", mez(OR, (.72, .74, .77), ol))], float(m[0]) - .020, float(m[1]) - .016, 108, v_(t, g.cinco - .05, g.ento, .3, .4)); pill("BOLIVIAMAR", float(m[0]) + .012, float(m[1]) + .026, 74, g.playa + .2, g.ento, BL)
        f.desat = li(f.desat, .62, ol * z); f.dim = li(f.dim, .58, ol * z)
    # ---------- 8 · ¿qué es peor? ----------
    if t > g.ento + .2:
        f.dim = .88; a = L(g.no - .5, g.no + .1, t); b = L(g.ten - .3, g.ten + .25, t); pon([c for c in geo.SINMAR if c in e.paises], .80 * a * (1 - .62 * b), 0, (.62, .30, 1.), edge=.8 * a * (1 - .5 * b), ecol=(.84, .70, 1.), w=1.8)
        pon(CUATRO, .95 * b, 0, ORO, edge=b, w=3.2)
    f.groups = _agrupa(G)
