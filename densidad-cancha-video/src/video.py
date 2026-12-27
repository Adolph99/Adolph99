"""video.py hoja salida.jpg t… | tramo salida.mp4 f0 f1      (ESC=.5 FPS=30 ligera; ESC=1 FPS=60 final)"""
import sys, os, json, math, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
from motor import Motor, Vista, W, H, FOV, ASP
ESC = float(os.environ.get("ESC", .5)); FPS = int(os.environ.get("FPS", 30)); AQUI = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f"{AQUI}/../datos/densidad.json")); DEN, ORD = D["densidad"], D["orden"]
NOM = dict(MUS="Mauricio", BRB="Barbados", PSE="Palestina", VAT="Ciudad del Vaticano", BGD="Bangladés", MDV="Maldivas", MLT="Malta", BHR="Baréin", SGP="Singapur", MCO="Mónaco")
P = 60 / 140; b = lambda n: n * P; LADO = {k: 1000 / math.sqrt(d) for k, d in DEN.items()}; MUNDO = 1000 / math.sqrt(D["mundo"])
INI = {k: b(16 + 8 * i) for i, k in enumerate(ORD[:-1])}; APAGA = b(92); INI["MCO"] = b(96); TESIS = b(8); ABRE = b(14.6); CAMPO = b(112); FUERA = b(121); FIN = b(139)
miles = lambda n: f"{int(round(n)):,}".replace(",", "."); clamp = lambda x, a=0., c=1.: max(a, min(c, x))
def ss(t, a, c): x = clamp((t - a) / (c - a)); return x * x * x * (x * (6 * x - 15) + 10)
def sale(t, a, d=.5): return 1 - (1 - clamp((t - a) / d)) ** 3
mez = lambda a, c, u: a + (c - a) * u
# ---------- lado del cuadrado que te toca ----------
GOLPES = [(TESIS, MUNDO, LADO["MCO"], .62)] + [(INI["MUS"], 60., LADO["MUS"], .34)] + [(INI[k], LADO[ORD[i]] * 1.16, LADO[k], .30) for i, k in enumerate(ORD[1:])]
def lado(t):
    """las paredes toman impulso hacia fuera y se cierran de golpe en el pulso"""
    if t < TESIS: u = clamp((t - (TESIS - .62)) / .62); return mez(MUNDO, LADO["MCO"], u ** 2.6)
    if t < ABRE: r = LADO["MCO"]; return r * (1 + .05 * math.exp(-(t - TESIS) * 9) * math.sin((t - TESIS) * 34))
    if t < INI["MUS"]: u = clamp((t - ABRE) / (INI["MUS"] - .30 - ABRE)); s0 = mez(LADO["MCO"], 47., u * u * (3 - 2 * u)); v = clamp((t - INI["MUS"] + .30) / .30); return mez(s0, LADO["MUS"], v ** 2.4)
    k = [q for q in ORD if t >= INI[q]][-1]; i = ORD.index(k); r = LADO[k]; r *= 1 - .035 * math.exp(-(t - INI[k]) * 9) * math.sin((t - INI[k]) * 30 + .0)
    if i + 1 < len(ORD):
        t1 = INI[ORD[i + 1]]; d = .74; x = (t - t1 + d) / d
        if ORD[i + 1] == "MCO": x = (t - t1 + .5) / .5
        if x > 0: o = LADO[k] * (1.16 if k != "SGP" else 1.10); u = clamp(x / .58); r = mez(r, o, u * u * (3 - 2 * u)); v = clamp((x - .58) / .42); r = mez(r, LADO[ORD[i + 1]], v ** 2.6)
    return r
# ---------- cámara: la línea de gol queda siempre a la misma altura de pantalla ----------
def encuadre(w, p, giro, yb=985., alto=None):
    """w: metros que caben a lo ancho en la línea de gol; p: inclinación desde la vertical; giro alrededor de la portería"""
    p, g = math.radians(p), math.radians(giro); d = w * ASP / 2 / math.tan(FOV / 2); f = np.array([math.sin(g), math.cos(g), 0]); a = math.atan((yb - H / 2) / (H / 2) * math.tan(FOV / 2)); di = math.sin(p) * f - np.array([0, 0, math.cos(p)]); up = math.cos(p) * f + np.array([0, 0, math.sin(p)]); r = di * math.cos(a) - up * math.sin(a); return -r * d / math.cos(a) * 1., -r * d / math.cos(a) + di * d
W0 = lambda k: LADO[k] * 1.52 + 3.2
CL = [(-1., 226, 42, -14, 1000), (b(6.4), 204, 45, -6, 1000), (b(9.2), 14.5, 62, 6, 915), (ABRE - .1, 12.6, 63, 12, 915)]
for i, k in enumerate(ORD[:-1]): g = -9 if i % 2 == 0 else 9; fin = INI[ORD[i + 1]] - .42 if k != "SGP" else APAGA; CL += [(INI[k] + .12, W0(k) * 1.05, 51 + i * .7, -g, 985 if k != 'SGP' else 935), (fin, W0(k), 53 + i * .7, g * .2, 985 if k != 'SGP' else 935)]
CL += [(b(95.6), 14.0, 61, 5, 915), (b(97), 12.2, 62, 2, 915), (CAMPO - .5, 11.4, 66, -13, 915), (b(116), 112, 33, -4, 1085), (FUERA, 124, 33, 0, 1085), (b(131), 2350, 44, -6, 1020), (FIN + 1, 2650, 44, 0, 1020)]
CT = np.array([c[0] for c in CL]); CV = np.array([[math.log(c[1]), *c[2:]] for c in CL])
def crudo(t):
    i = int(clamp(np.searchsorted(CT, t, "right") - 1, 0, len(CT) - 2)); u = clamp((t - CT[i]) / (CT[i + 1] - CT[i])); lento = CT[i + 1] - CT[i] > 1.35 and abs(CV[i + 1][0] - CV[i][0]) < .3; u = u if lento else u * u * (3 - 2 * u); return CV[i] + (CV[i + 1] - CV[i]) * u
def camara(t, r=.20):
    n = 7; q = [(math.cos(math.pi * j / (2 * n + 2)) ** 2, crudo(t + r * j / n)) for j in range(-n, n + 1)]; m = sum(a * c for a, c in q) / sum(a for a, _ in q); return Vista(*encuadre(math.exp(m[0]), *m[1:]))
# ---------- colores: la misma rampa por densidad que el otro vídeo ----------
def rampa(d):
    d /= 1000; m = lambda a, c, u: np.array(a) * (1 - u) + np.array(c) * u; e = lambda a, c: (lambda x: x * x * (3 - 2 * x))(clamp((d - a) / (c - a))); k = m((1., .62, .16), (1., .40, .08), e(.4, 2.2)); k = m(k, (1., .16, .09), e(2.2, 8)); k = m(k, (1., .10, .42), e(8, 13)); return m(k, (.86, .20, 1.), e(13, 19.5))
AZUL = np.array([.42, .60, 1.])
def activo(t): return ([q for q in ORD if t >= INI[q] - .06] or [None])[-1]
def paredes(t, s, tu, red, col):
    h0 = clamp(s * .085, 1.15, 5.); L = []
    if tu > .003:
        x = s / 2; h = 2.44 if s < 12 else mez(2.44, h0 * 1.25, clamp((s - 12) / 12)); h += 30 * ss(s, 60, 120); h *= tu; c = col * 1.35
        for q in ((-x, 0, x, 0), (x, 0, x, s), (x, s, -x, s), (-x, s, -x, 0)): L.append([*q, h, 1.15 * min(tu, 1), *c])
    if red > .003 and s < 60:
        h = h0 * .55 * red; n = int(34 / s + 1.5) + 1
        for i in range(-n, n + 1):
            x = (i + .5) * s
            if abs(x) > 34: continue
            if abs(abs(x) - s / 2) < 1e-6: L.append([x, s, x, 105, h, .5 * red, *AZUL])
            else: L.append([x, 0, x, 105, h, .5 * red, *AZUL])
        for j in range(1, int(105 / s) + 1):
            y = j * s
            if j == 1: L += [[-34, y, -s / 2, y, h, .5 * red, *AZUL], [s / 2, y, 34, y, h, .5 * red, *AZUL]]
            else: L.append([-34, y, 34, y, h, .5 * red, *AZUL])
    return np.array(L).reshape(-1, 9)
AL = np.random.default_rng(12).random((41, 60, 4))
def gente(t, s):
    n = int(34 / s + .5); m = int(105 / s) + 1; o = []; e = 1 / 60; v = (lado(t + e) - lado(t - e)) / (2 * e)
    for j in range(m):
        for i in range(-n, n + 1):
            x, y = i * s, (j + .5) * s
            if abs(x) > 33.9 or y > 104.6: continue
            r = AL[(i + 20) % 41, j % 60]; yo = i == 0 and j == 0; q = math.hypot(i, j + .5); vel = q * abs(v); cor = clamp(vel / 7) if not yo else clamp(vel / 7) * .8; jx, jy = (0, 0) if yo else ((r[0] - .5) * .34 * s, (r[1] - .5) * .34 * s)
            an = math.atan2(-i * v, (j + .5) * v) if cor > .02 else 0.; an0 = 0. if yo else (r[2] - .5) * 2.4; g = (an - an0 + math.pi) % (2 * math.pi) - math.pi; g = an0 + g * clamp(cor * 1.6); fase = q * (MUNDO - s) * 1.9 + r[3] * 6
            o.append([x + jx, y + jy, g, fase, 2.0 if yo else r[0] * .999, r[1], r[2], cor])
    return np.array(o)
def polvo(t):
    for t0, s, f in ((TESIS, LADO["MCO"], .9), (INI["SGP"], LADO["SGP"], .55), (INI["MCO"], LADO["MCO"], 1.1)):
        x = t - t0
        if 0 < x < 1.6:
            r = np.random.default_rng(int(t0 * 10)); n = 900; u = r.random((n, 5)); la = r.integers(0, 4, n); q = (u[:, 0] - .5) * s; e = np.stack([np.where(la == 0, q, np.where(la == 1, s / 2, np.where(la == 2, q, -s / 2))), np.where(la == 0, 0, np.where(la == 2, s, q + s / 2))], 1); no = np.array([(0, -1), (1, 0), (0, 1), (-1, 0)])[la]; d = s * (.03 + .30 * u[:, 1] ** 1.4) * (1 - math.exp(-x * 3.2)); p = e + no * d[:, None] + (u[:, 2:4] - .5) * s * .08 * x; z = s * (.02 + .10 * u[:, 4]) * (1 - math.exp(-x * 2.6)) * (1 - .3 * x); i = f * .045 * min(1, x * 12) * (1 - x / 1.6) ** 1.7; return np.c_[p, z, np.tile([i, i * .92, i * .78], (n, 1)) * (.4 + u[:, 2:3]), s * (.035 + .07 * u[:, 3]) * (1 + 1.2 * x)]
    return None
def temblor(t):
    r = np.zeros(2)
    for t0, f in ((TESIS, .7), (INI["MCO"], 1.)):
        x = t - t0
        if 0 < x < .9: r += f * .0045 * math.exp(-x * 5) * np.array([math.sin(x * 61) + .5 * math.sin(x * 97 + 1), math.cos(x * 53) + .5 * math.sin(x * 83)])
    return r
# ---------- letras ----------
FU = {}
def letra(g, px): return FU.setdefault((g, px), ImageFont.truetype(f"{AQUI}/../public/fonts/barlow-condensed-latin-{g}-normal.ttf", px))
TX = {}
def sprite(s, g, px):
    k = (s, g, px)
    if k not in TX:
        if len(TX) > 400: TX.clear()
        E = ESC * 2; f = letra(g, round(px * E)); m = round(px * E * .45); im = Image.new("L", (int(f.getlength(s)) + 2 * m, round(px * E * 1.25) + 2 * m)); ImageDraw.Draw(im).text((m, m), s, 255, f); a = np.asarray(im, np.float32) / 255; so = np.clip(cv2.GaussianBlur(a, (0, 0), px * E * .10) * 1.1 + cv2.GaussianBlur(a, (0, 0), px * E * .025) * .5, 0, 1) * .72; TX[k] = (np.dstack([a, a + so * (1 - a)]), m / E, f.getlength(s) / E)
    return TX[k]
MARCAS = []
def rotulo(im, s, x, y, px, col=(1, 1, 1), a=1., g=600, piv=0.):
    if a <= .003 or not s: return 0
    t, m, w = sprite(s, g, px); f = letra(g, 100); asc = f.getbbox("H"); cy = (asc[1] + asc[3]) / 200 * px; X, Y = x - w * piv - m, y - cy - m; k = .5; hh, ww = t.shape[:2]; tw, th = int(ww * k) + 3, int(hh * k) + 3; x0, y0 = math.floor(X * ESC), math.floor(Y * ESC); q = cv2.warpAffine(t, np.float32([[k, 0, X * ESC - x0], [0, k, Y * ESC - y0]]), (tw, th), flags=cv2.INTER_LINEAR)
    if a > .4: MARCAS.append((s, x - w * piv, y - px * .38, x + w * (1 - piv), y + px * .38))
    u0, v0, u1, v1 = max(x0, 0), max(y0, 0), min(x0 + tw, im.shape[1]), min(y0 + th, im.shape[0])
    if u1 <= u0 or v1 <= v0: return w
    q = q[v0 - y0:v1 - y0, u0 - x0:u1 - x0]; al = q[..., 1:] * a; z = im[v0:v1, u0:u1]; im[v0:v1, u0:u1] = z * (1 - al) + q[..., :1] * a * 255 * np.array(col, np.float32); return w
ORO, GRIS = (1., .74, .30), (.80, .86, .94)
NOTA = {"MUS": "casi el ancho del área", "SGP": "justo hasta el punto de penalti", "MCO": "el ancho de una portería"}
def ficha(im, n, k, t, a, y0=1130):
    t0 = INI[k]; e = lambda d: sale(t, t0 + d, .35); dx = lambda d: -26 * (1 - e(d)); w = rotulo(im, str(n), 112, y0 + 62, 250, ORO, a * e(-.08), 700); x = 112 + w + 34; nom = NOM[k]; rotulo(im, nom, x + dx(0), y0, 92 if len(nom) < 14 else 70, (1, 1, 1), a * e(0), 600)
    m2 = 1e6 / DEN[k]; wn = rotulo(im, miles(m2 * mez(1.3, 1, sale(t, t0, .4))), x + dx(.06), y0 + 84, 84, ORO, a * e(.06), 700); rotulo(im, "m² por persona", x + dx(.06) + wn + 16, y0 + 92, 46, GRIS, a * e(.06), 500)
    c = ss(t, t0 + b(4), t0 + b(4.8)) if k in NOTA else 0.; rotulo(im, f"{miles(DEN[k])} hab./km²", x + dx(.12), y0 + 156, 50, (1, 1, 1), a * .92 * e(.12) * (1 - clamp(c * 2)), 500); rotulo(im, NOTA.get(k, ""), x, y0 + 156, 50, (1, 1, 1), a * clamp(c * 2 - 1), 600)
def dos(im, t, t0, t1, l1, l2, px=96, y=1100, r=0.): a = lambda d: sale(t, t0 + d, .3) * (1 - ss(t, t1 - .28, t1)); rotulo(im, l1, 502, y, px, (1, 1, 1), a(0), 600, .5); rotulo(im, l2, 502, y + px * 1.02, px, ORO, a(r), 700, .5)
def textos(im, t, v):
    MARCAS.clear(); dos(im, t, .12, b(7.6), "Reparte la Tierra entre todos", "y te tocan 2 campos de fútbol", 76, 1130, b(2.2)); dos(im, t, TESIS - .02, ABRE + .1, "En el país más apretado", "te toca solo esto", 92, 1130, b(1.2))
    for i, k in enumerate(ORD):
        f = INI[ORD[i + 1]] - .18 if i + 1 < 10 else CAMPO + .25
        if k == "SGP": f = APAGA + .1
        if INI[k] - .15 < t < f: ficha(im, 10 - i, k, t, 1 - ss(t, f - .22, f))
    
    for t0, t1 in ((TESIS + .35, ABRE - .2), (INI["MUS"] + .5, b(23.2)), (INI["SGP"] + .5, b(91.5)), (INI["MCO"] + .6, CAMPO - .5)):
        if t0 < t < t1 + .3: q = v.punto((0, lado(t) / 2, 2.0))[0]; rotulo(im, "tú", q[0], q[1] - 30, 54, (1, 1, 1), sale(t, t0, .3) * (1 - ss(t, t1, t1 + .25)), 700, .5)
    a = ss(t, b(92.5), b(93.1)) * (1 - ss(t, b(95.1), b(95.6))); rotulo(im, "¿Y el n.º 1?", 502, 1150, 110, (1, 1, 1), a, 600, .5)
    dos(im, t, b(114), FUERA + .2, "Así de apretados,", "132 personas en un campo", 80, 1175, b(1.2)); dos(im, t, b(127.5), FIN - .35, "Y este campo", "está en Mónaco", 96, 1130, b(1.5)); return im
# ---------- medida pintada en el suelo ----------
MED = {}
def medida(M, s):
    n = f"{s:.1f}".replace(".", ",") + " m" if s < 100 else f"{s:.0f} m"
    if n not in MED:
        if len(MED) > 40: MED.pop(next(iter(MED)))[0].release()
        im = Image.new("L", (2048, 300)); d = ImageDraw.Draw(im); f = letra(700, 230); l = f.getlength(n); d.text((1024 - l / 2, 150), n, 255, f, anchor="lm"); g = 9; d.rectangle((6, 150 - g, 1024 - l / 2 - 50, 150 + g), 255); d.rectangle((1024 + l / 2 + 50, 150 - g, 2042, 150 + g), 255); d.rectangle((0, 70, 2 * g, 230), 255); d.rectangle((2047 - 2 * g, 70, 2047, 230), 255); MED[n] = (M.tex(np.asarray(im)[::-1].copy(), 1),)
    return MED[n][0]
def estado(M, t):
    s = lado(t); k = activo(t); d = DEN[k] if k else (D["mundo"] if t < TESIS else DEN["MCO"]); col = rampa(max(d, 500)); v = camara(t)
    if TESIS - .1 < t < ABRE: col = rampa(DEN["MCO"])
    if k is None and t >= ABRE: u = ss(t, ABRE, INI["MUS"]); col = rampa(DEN["MCO"]) * (1 - u) + rampa(623) * u
    osc = ss(t, APAGA, APAGA + .12) * (1 - ss(t, INI["MCO"] - .03, INI["MCO"] + .05)); red = ss(t, TESIS - .15, TESIS + .2) * (1 - ss(t, b(124), b(128))); tu = ss(t, .1, .7); pul = max([math.exp(-(t - q) * 4) for q in (TESIS, *INI.values()) if t >= q] or [0])
    f = dict(t=t, marca=ss(t, b(124), b(130)), foco=(1 - .965 * osc) * (1 - .42 * ss(t, TESIS - .4, TESIS + .2) * (1 - ss(t, CAMPO, CAMPO + 1.2))) * (1 + .25 * pul * (osc < .5)), celda=(s, tu * (.85 + 1.1 * pul) * (1 + .5 * osc), red * (1 + 1.2 * osc), 1. if t < b(9) else 0.), colTu=col, colRed=AZUL, calor=.0, expo=ss(t, -.3, .2) * (1 - ss(t, FIN - .7, FIN - .05)), temblor=temblor(t), velo=1 - .45 * ss(t, b(113), b(116)) * (1 - ss(t, FUERA, FUERA + 2)))
    f["paredes"] = paredes(t, s, tu * (1 + .35 * pul), red, col); f["gente"] = gente(t, s)
    if t > b(125):
        q = M.fro; a = ss(t, b(126), b(130)); f["paredes"] = np.r_[f["paredes"], np.c_[q[:, 0], q[:, 1], q[:, 3], q[:, 4], np.full(len(q), 9.), np.full(len(q), 4.5 * a), np.tile(rampa(DEN["MCO"]) * .0 + np.array([1., .70, .28]), (len(q), 1))]]
    pa = []
    for i, c in enumerate(ORD):
        f1 = INI[ORD[i + 1]] - .42 if i < 9 else CAMPO + .3
        if c == "SGP": f1 = APAGA + .05
        if INI[c] - .02 < t < f1 + .2: x = t - INI[c]; pa.append((c, 0., s / 2, s * (.80 + .22 * math.exp(-x * 11)), (.97 - .12 * ss(x, 1.1, 2.4)) * ss(t, INI[c] - .02, INI[c] + .10) * (1 - ss(t, f1, f1 + .2))))
    f["pais"] = pa; al = .145 * s; y = -max(.03 * s, 0.35) if s > 12.5 else -2.35; am = ss(t, .5, 1.1) * (1 - ss(t, TESIS - .5, TESIS - .3)) + ss(t, TESIS + .15, TESIS + .4) * (1 - ss(t, ABRE - .1, ABRE + .1))
    for i, c in enumerate(ORD): f1 = INI[ORD[i + 1]] - .74 if i < 9 else CAMPO - .1; f1 = APAGA if c == "SGP" else f1; am += ss(t, INI[c] + .02, INI[c] + .16) * (1 - ss(t, f1, f1 + .15))
    r = LADO[k] if k else (MUNDO if t < TESIS - .3 else LADO["MCO"]); f["rotulo"] = [(medida(M, r), -s / 2, y - al, s / 2, y, am, (1., .92, .78))]; f["polvo"] = polvo(t); return v, f
E_ = None
def cuadro(t):
    global E_
    E_ = E_ or Motor(ESC); v, f = estado(E_, t); return np.clip(textos(E_.cuadro(v, f).astype(np.float32), t, v), 0, 255).astype(np.uint8)
def fuera(): return [m for m in MARCAS if m[1] < 86 or m[3] > 918 or m[2] < 346 or m[4] > 1344]
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "hoja":
        I = []
        for q in a[2:]: t0 = time.time(); I.append(Image.fromarray(cuadro(float(q)))); print(q, f"{time.time() - t0:.2f}s", *(["FUERA", fuera()] if fuera() else []), flush=True)
        n = min(6, len(I)); w, h = I[0].size; z = min(1., 1980 / n / w); w, h = int(w * z), int(h * z); o = Image.new("RGB", (n * w, -(-len(I) // n) * h))
        for i, q in enumerate(I): o.paste(q.resize((w, h), Image.LANCZOS), (i % n * w, i // n * h))
        o.save(a[1], quality=92)
    else:
        p, f0, f1 = a[1], int(a[2]), int(a[3]); r = (int(W * ESC), int(H * ESC)); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{r[0]}x{r[1]}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", p], stdin=subprocess.PIPE); t0 = time.time(); mal = set()
        for n in range(f0, f1): ff.stdin.write(cuadro(n / FPS).tobytes()); mal |= {z[0] for z in fuera()}
        ff.stdin.close(); assert ff.wait() == 0; print(p, f1 - f0, f"{time.time() - t0:.0f}s", "FUERA: " + str(mal) if mal else "", flush=True)
