"""video.py hoja salida.jpg t… | tramo salida.mp4 f0 f1 | zona      (ESC=.5 FPS=30 ligera; ESC=1 FPS=60 final)"""
import sys, os, json, math, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, shapely; from PIL import Image, ImageDraw, ImageFont
import lugares; from lugares import casa, P; from camara import *; from motor import Motor, W, H, ESC
from geo import CACHE
FPS = int(os.environ.get("FPS", 30)); AQUI = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f"{AQUI}/../datos/densidad.json")); DEN, ORD = D["densidad"], D["orden"]
PULSO = .7792; b = lambda n: n * PULSO; KH = .545 / 8291      # altura (anchos de encuadre) por hab/km²: la misma escala para los diez
INI = {k: b(8 + 5 * i) for i, k in enumerate(ORD)}; INI[ORD[8]] = b(48); INI["MCO"] = b(58); LANZA = b(59); CIMA = b(68); GLOBO = b(70.5); FIN = b(86)
assert ORD[-1] == "MCO" and ORD[-2] == "SGP"
SUBE = {k: INI[k] - .06 for k in ORD}; SUBE["MCO"] = LANZA - .05
miles = lambda n: f"{int(round(n)):,}".replace(",", ".")
# ---------- cámara ----------
def al_lado(lo, la, w, g, dx):
    """punto de mira que deja el país dx anchos de cuadro a la derecha del centro"""
    from geo import mx, my, inv; a = math.radians(g); X, Y = inv(float(mx(lo)) - math.cos(a) * dx * w, float(my(la)) - math.sin(a) * dx * w); return float(X), float(Y)
def claves():
    lo, la, w, p, g = casa("ESP"); K = [(-1, 5, 34, w * 1.12, 30, 4, 0, "l"), (b(5.4), lo + 1.0, la - 3.6, w * .70, 40, -6, 0, "l")]
    for i, k in enumerate(ORD[:-1]):
        lo, la, w, p, g = casa(k); alto = -.13 * w if DEN[k] < 4000 else -.06 * w; f = (INI[ORD[i + 1]] - b(1.95)) if k != "SGP" else b(54.8)
        K += [(INI[k] + .10, lo, la, w * 1.03, p, g - 9, alto, "v"), (f, lo, la, w * .93, p + 2.5, g + 12, alto, "l")]
    lo, la, w, p, g = casa("MCO"); h = KH * DEN["MCO"] * w
    for t, dx, z, p_, g_, alto, q in ((b(58), .0, 1.04, p, g - 6, -.10 * w, "v"), (LANZA, .0, 1., p, g, -.10 * w, "l"), (LANZA + b(1.8), .09, 1.15, 66, g + 10, .20 * h, "v"), (CIMA - b(3.4), .10, 1.32, 77, g + 50, .84 * h, "v"), (CIMA - b(.6), .09, 1.95, 78, g + 74, .40 * h, "v"), (CIMA + b(.6), .09, 2.0, 78, g + 80, .40 * h, "l")): K.append((t, *al_lado(lo, la, w * z, g_, dx), w * z, p_, g_, alto, q))
    K += [(GLOBO + b(2.0), 54, 5, .47, 0, 0, 0, "v"), (FIN + 1, 63, 5, .455, 0, 0, 0, "l")]
    return K
CAM = Camara(claves())
def torre(k, t):
    """altura de la torre: golpe rápido con un rebote mínimo; la de Mónaco sube sin parar"""
    a = SUBE[k]; h = KH * DEN[k]
    if t <= a: return 0., 0.
    if k == "MCO": u = clamp((t - a) / (CIMA - b(2.3) - a)); e = u * u * (3 - 2 * u) * .55 + .45 * (1 - (1 - u) ** 2); return h * e, math.exp(-(t - a) * 1.3) * .8 + .25 * (u < 1)
    d = .55 + .5 * (k == "SGP"); x = (t - a) / d; e = 1 - math.exp(-5.2 * x) * math.cos(4.4 * x) if x < 2.2 else 1.; return h * max(e, 0), math.exp(-(t - a) * 3.2)
# ---------- gente que viaja a España (principio) ----------
def gente():
    n = np.load(f"{CACHE}/lug/mundo.npz")["n"][::4, ::4].astype(float) ** 1.25; h, w = n.shape; y = (np.arange(h) + .5) / h; lat = np.arctan(np.sinh(np.pi * (1 - 2 * y))); n *= np.cos(lat)[:, None] ** 2; rng = np.random.default_rng(7); N = 15000
    i = rng.choice(h * w, N, p=(n / n.sum()).ravel()); la = lat[i // w]; lo = ((i % w + rng.random(N)) / w - .5) * 2 * np.pi; d = lambda lo, la: np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]
    f = np.load(f"{CACHE}/lug/ESP_forma.npz")["tapa"].reshape(-1, 3, 2).astype(float); ar = np.abs(np.cross(np.c_[f[:, 1] - f[:, 0], np.zeros(len(f))], np.c_[f[:, 2] - f[:, 0], np.zeros(len(f))])[:, 2]); j = rng.choice(len(f), N, p=ar / ar.sum()); u, v = rng.random((2, N)); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]; q = f[j, 0] + (f[j, 1] - f[j, 0]) * u[:, None] + (f[j, 2] - f[j, 0]) * v[:, None]
    from geo import mx, my, inv; lo0, la0, w0, *_ = casa("ESP"); X, Y = inv(float(mx(lo0)) + q[:, 0] * w0, float(my(la0)) - q[:, 1] * w0); A, B = d(lo, la), d(np.radians(X), np.radians(Y)); an = np.arccos(np.clip((A * B).sum(1), -1, 1)); e = np.c_[-1.0 + 2.6 * rng.random(N) + .35 * an, rng.random((N, 2))]; return np.c_[A, B, e]
GENTE = gente(); TAPA = np.load(f"{CACHE}/lug/MCO_forma.npz")["tapa"][::3]
# ---------- polvo al arrancar una torre importante ----------
def polvo(v, k, t, t0, fuerza=1.):
    x = t - t0
    if not 0 < x < 2.2: return None
    lo, la, w, *_ = casa(k); f = np.load(f"{CACHE}/lug/{k}_forma.npz")["muros"].reshape(-1, 6, 6); rng = np.random.default_rng(3); n = 1500; l = np.hypot(*(f[:, 1, :2] - f[:, 0, :2]).T); j = rng.choice(len(f), n, p=l / l.sum()); u = rng.random(n)[:, None]; q = f[j, 0, :2] * (1 - u) + f[j, 1, :2] * u; no = f[j, 0, 3:5]
    a = rng.random((n, 4)); r = (.015 + .10 * a[:, 0] ** 1.5) * (1 - math.exp(-x * 2.6)); q = q + no * r[:, None] + (a[:, 1:3] - .5) * .03 * x; z = (.004 + .045 * a[:, 3] * (1 - math.exp(-x * 2.2))) * (1 - .25 * x); c = w / v.w; from geo import mx, my
    P_ = v.esf(np.c_[q[:, 0] * c + (float(mx(lo)) - v.x) / v.w, q[:, 1] * c + (v.y - float(my(la))) / v.w, z * c]); i = fuerza * .16 * min(1, x * 9) * max(0, 1 - x / 2.2) ** 1.6; return np.c_[P_, np.tile([i, i * .62, i * .30], (n, 1)) * (.4 + a[:, 1:2]), (10 + 26 * a[:, 2]) * (1 + x)]
def temblor(t):
    r = np.zeros(2)
    for t0, f in ((SUBE_ESP, .5), (LANZA, 1.)):
        x = t - t0
        if 0 < x < 1: r += f * .0042 * math.exp(-x * 4.2) * np.array([math.sin(x * 61) + .5 * math.sin(x * 97 + 1), math.cos(x * 53) + .5 * math.sin(x * 83)])
    return r
SUBE_ESP = b(4)
def estado(t):
    o = ["ESP", *ORD]; ini = [-9, *(INI[k] for k in ORD)]; i = max(j for j in range(len(o)) if t >= ini[j]); a = o[i]
    if a != "MCO" and t > (b(6.2) if a == "ESP" else (b(54.8) if a == "SGP" else INI[o[i + 1]] - b(1.95))): i2 = i + 1
    else: i2 = max(i - 1, 0)
    if i2 == i: i2 = 1
    def q(k):
        if k == "ESP": h, p = (.022 * sale(t, SUBE_ESP, .5), math.exp(-max(0, t - SUBE_ESP) * 3)) if t > SUBE_ESP else (0., 0.); h *= 1 - ss(t, b(6.4), b(7.2)); return (k, h, 9000., .6 * ss(t, .2, 2), .42 * ss(t, .6, b(4)), .5 * ss(t, 0, b(4)), p * .5)
        h, p = torre(k, t); T0 = SUBE[k]; y = ss(t, T0 - (.55 if k != 'MCO' else 1.5), T0) * (1 - .55 * ss(t, T0, T0 + .6)); return (k, h, DEN[k], y, .10 * y + .55 * min(1., h / .05) ** .5 * (1 + .5 * p), .25 * y, p)
    A, B = q(a), q(o[i2]); v = CAM.at(t); lw = math.log(v.w)
    from geo import mx, my; lejos = lambda k: (lambda c: math.hypot((v.x - float(mx(c[0])) + .5) % 1 - .5, v.y - float(my(c[1]))))(casa(k))
    if lejos(B[0]) < lejos(A[0]): A, B = B, A      # manda el suelo del país más cercano: sus fotos finas
    f = dict(t=t, A=A, B=B, porH=1 / KH, nlu=.05 + 1.5 * ss(lw, math.log(.004), math.log(.03)), dia=.14 + .16 * ss(t, b(56), b(58)) * (1 - ss(t, LANZA + 1, LANZA + 3)), hmax=1500 if P[a][6] >= 9 or P[o[i2]][6] >= 9 else 0, exag=1.7, temblor=temblor(t), velo=1. + ss(t, LANZA + .4, LANZA + 1.6) * (1 - ss(t, GLOBO - .5, GLOBO + .3)) + .9 * ss(t, INI["MDV"] - .3, INI["MDV"] + .3) * (1 - ss(t, INI["MDV"] + b(3.3), INI["MDV"] + b(4))), expo=ss(t, -.25, .25) * (1 - ss(t, FIN - .7, FIN - .05)))
    if t < b(7.4): f["gente"] = (GENTE, t, 2.0, 1.); f["apaga"] = 1 - .80 * ss(t, .6, b(4)) * (1 - ss(t, b(5.5), b(7))); f["solo"] = 1.
    if t > GLOBO - .3: u = lambda i: 1 - (1 - clamp((t - GLOBO - .45 - .12 * i) / 1.0)) ** 3; fi = min(1., v.w / .40); esc = 1.0 / DEN["MCO"]; f["haces"] = [(P[k][1], P[k][2], esc * DEN[k] * u(i) + 1e-4, DEN[k] * u(i) + 1, (.013 + .006 * (k == "MCO")) * fi) for i, k in enumerate(ORD)]; f["velo"] += (.6 - f["velo"]) * ss(t, GLOBO - .3, GLOBO + .8); f["nlu"] = min(f["nlu"], 1.55 - .75 * ss(t, GLOBO - .3, GLOBO + .8))
    if LANZA < t < LANZA + 2.2: f["polvo"] = polvo(v, "MCO", t, LANZA)
    if SUBE_ESP < t < SUBE_ESP + 2: f["polvo"] = polvo(v, "ESP", t, SUBE_ESP, .7)
    return v, f
# ---------- rótulos ----------
FU = {}
def letra(g, px): return FU.setdefault((g, px), ImageFont.truetype(f"{AQUI}/../public/fonts/barlow-condensed-latin-{g}-normal.ttf", px))
TX = {}
def sprite(s, g, px, esp=0.):
    k = (s, g, px, esp)
    if k not in TX:
        if len(TX) > 400: TX.clear()
        E = ESC * 2; f = letra(g, round(px * E)); m = round(px * E * .45); an = [f.getlength(c) + esp * px * E for c in s]; im = Image.new("L", (int(sum(an)) + 2 * m, round(px * E * 1.25) + 2 * m)); d = ImageDraw.Draw(im); x = m
        if esp:
            for c, q in zip(s, an): d.text((x, m), c, 255, f); x += q
        else: d.text((m, m), s, 255, f)
        a = np.asarray(im, np.float32) / 255; so = np.clip(cv2.GaussianBlur(a, (0, 0), px * E * .10) * 1.1 + cv2.GaussianBlur(a, (0, 0), px * E * .025) * .5, 0, 1) * .72; TX[k] = (np.dstack([a, a + so * (1 - a)]), m / E, (f.getlength(s) if not esp else sum(an) - esp * px * E) / E, px)
    return TX[k]
MARCAS = []
def rotulo(im, s, x, y, px, col=(1, 1, 1), a=1., g=600, piv=0., esp=0., corte=None):
    """y: línea central de las mayúsculas; x según piv (0 izquierda, .5 centro, 1 derecha)"""
    if a <= .003 or not s: return 0
    t, m, w, _ = sprite(s, g, px, esp); f = letra(g, 100); asc = f.getbbox("H"); cy = (asc[1] + asc[3]) / 200 * px; X, Y = x - w * piv - m, y - cy - m; k = .5; hh, ww = t.shape[:2]; tw, th = int(ww * k) + 3, int(hh * k) + 3; x0, y0 = math.floor(X * ESC), math.floor(Y * ESC); q = cv2.warpAffine(t, np.float32([[k, 0, X * ESC - x0], [0, k, Y * ESC - y0]]), (tw, th), flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
    if corte is not None: q = q * np.clip((corte - (np.arange(tw) + x0) / ESC) / 40, 0, 1)[None, :, None]
    if a > .4: MARCAS.append((s, x - w * piv, y - px * .38, x + w * (1 - piv), y + px * .38))
    u0, v0, u1, v1 = max(x0, 0), max(y0, 0), min(x0 + tw, im.shape[1]), min(y0 + th, im.shape[0])
    if u1 <= u0 or v1 <= v0: return w
    q = q[v0 - y0:v1 - y0, u0 - x0:u1 - x0]; al = q[..., 1:] * a; z = im[v0:v1, u0:u1]; im[v0:v1, u0:u1] = z * (1 - al) + q[..., :1] * a * 255 * np.array(col, np.float32); return w
def linea(im, x0, y0, x1, y1, col, a, gr=2.):
    if a <= .01: return
    m = np.zeros(im.shape[:2], np.uint8); cv2.line(m, *[(round(x * ESC * 16), round(y * ESC * 16)) for x, y in ((x0, y0), (x1, y1))], 255, max(1, round(gr * ESC)), cv2.LINE_AA, 4); k = (m.astype(np.float32) / 255 * a)[..., None]; im[:] = im * (1 - k) + 255 * k * np.array(col, np.float32)
ORO, GRIS = (1., .74, .30), (.80, .86, .94)
def ficha(im, n, k, t, a, dens=None, y0=1130):
    """número, país, densidad y espacio por persona, alineados a la izquierda"""
    t0 = SUBE[k]; e = lambda d: sale(t, t0 + d, .45); dx = lambda d: -26 * (1 - e(d)); d = DEN[k] * sale(t, t0, .75) if dens is None else dens
    w = rotulo(im, str(n), 112, y0 + 62, 250, ORO, a * e(-.05), 700); x = 112 + w + 34
    nom = P[k][0]; px = 92 if len(nom) < 14 else 70; rotulo(im, nom, x + dx(.05), y0, px, (1, 1, 1), a * e(.05), 600)
    v = miles(d); wn = rotulo(im, v, x + dx(.12), y0 + 84, 84, ORO, a * e(.12), 700); rotulo(im, "hab./km²", x + dx(.12) + max(wn, 0) + 16, y0 + 92, 46, GRIS, a * e(.12), 500)
    rotulo(im, f"{miles(1e6 / DEN[k])} m² por persona", x + dx(.30), y0 + 156, 50, (1, 1, 1), a * .92 * e(.30) * (1 if dens is None else ss(t, CIMA - b(2.2), CIMA - b(1.6))), 500)
def textos(im, t, v):
    MARCAS.clear(); a = ss(t, .05, .4) * (1 - ss(t, b(4) - .45, b(4) - .1)); rotulo(im, "Toda la humanidad", 502, 1070, 104, (1, 1, 1), a, 600, .5); rotulo(im, "cabría en España", 502, 1174, 104, ORO, ss(t, .55, .95) * (1 - ss(t, b(4) - .45, b(4) - .1)), 700, .5)
    a = ss(t, b(4) - .1, b(4) + .25) * (1 - ss(t, b(7.1), b(7.6))); rotulo(im, "…si viviéramos tan apretados", 502, 1070, 74, (1, 1, 1), a, 600, .5); rotulo(im, "como en el país n.º 1", 502, 1154, 74, ORO, a, 700, .5)
    for i, k in enumerate(ORD[:-1]):
        f = INI[ORD[i + 1]] - b(.95) if k != "SGP" else b(55.4)
        if SUBE[k] - .1 < t < f + .1: ficha(im, 10 - i, k, t, 1 - ss(t, f - .35, f))
    rotulo(im, "¿Y el n.º 1?", 502, 1140, 110, (1, 1, 1), ss(t, b(56.1), b(56.7)) * (1 - ss(t, b(58.4), b(58.9))), 600, .5)
    h, _ = torre("MCO", t)
    if LANZA - .1 < t < GLOBO + .5: ficha(im, 1, "MCO", t, 1 - ss(t, GLOBO - .4, GLOBO + .1), h / KH)
    if LANZA + .3 < t < GLOBO:      # alturas de los demás, marcadas en la torre
        lo, la, w, *_ = casa("MCO")
        for k in ("BHR", "SGP"):
            hk = KH * DEN[k]; an = clamp((h - hk) / .10); c = w / v.w; from geo import mx, my
            q = v.esf(np.c_[TAPA[:, 0] * c + (float(mx(lo)) - v.x) / v.w, TAPA[:, 1] * c + (v.y - float(my(la))) / v.w, np.full(len(TAPA), hk * c)]); q = np.c_[q, np.ones(len(q))] @ v.vp.T; X = (q[:, 0] / q[:, 3] * .5 + .5) * 1080; Y = (.5 - q[:, 1] / q[:, 3] * .5) * 1920; j = int(np.argmin(X)); x, y = X[j], Y[j]
            a = an * (1 - ss(t, GLOBO - 1.0, GLOBO - .5)) * ss(y, 350, 395) * (1 - ss(y, 1000, 1040)); 
            if k == "BGD": a *= 1 - ss(v.w / w, 1.35, 1.7)
            if a > .01: linea(im, x - 8, y, x - 62, y, (1, 1, 1), a * .8); rotulo(im, P[k][0], x - 76, y, 50, (1, 1, 1), a, 600, 1.)
    if t > GLOBO:
        a = ss(t, GLOBO + b(2.9), GLOBO + b(3.6)) * (1 - ss(t, FIN - .9, FIN - .4))
        for k, dy in (("MCO", 0), ("SGP", 0)):
            esc = 1.0 / DEN["MCO"]; R = 1 / (2 * math.pi); la = P[k][2]; x, y, ok = v.punto(P[k][1], la, esc * DEN[k] / (2 * math.pi * math.cos(v.lat))); vis = ss(v.punto(P[k][1], la, 0)[0], 60, 140) * (1 - ss(v.punto(P[k][1], la, 0)[0], 860, 930))
            q = clamp(x, 200, 800); y = max(y, 462) - 12 * (k == "SGP"); rotulo(im, P[k][0], q, y - 88, 54, (1, 1, 1), a * vis, 600, .5); rotulo(im, miles(DEN[k]), q, y - 42, 46, ORO, a * vis, 700, .5)
        a2 = ss(t, GLOBO + b(3.8), GLOBO + b(4.6)) * (1 - ss(t, FIN - .9, FIN - .4)); rotulo(im, f"El mundo promedia {D['mundo']} hab./km²", 502, 1190, 62, (1, 1, 1), a2, 600, .5); a3 = ss(t, GLOBO + b(5.6), GLOBO + b(6.4)) * (1 - ss(t, FIN - .9, FIN - .4)); rotulo(im, "Mónaco, casi 300 veces eso", 502, 1268, 62, ORO, a3, 700, .5)
    return im
E_ = None
def cuadro(t):
    global E_
    E_ = E_ or Motor(); v, f = estado(t); v2 = CAM.at(t + .5 / 30); im = E_.cuadro(v, f, v2).astype(np.float32); im = textos(im, t, v); return np.clip(im, 0, 255).astype(np.uint8)
def fuera(): return [m for m in MARCAS if m[1] < 86 or m[3] > 918 or m[2] < 346 or m[4] > 1344]
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "hoja":
        I = []
        for q in a[1:]: t0 = time.time(); I.append(Image.fromarray(cuadro(float(q)))); print(q, f"{time.time() - t0:.2f}s", *(["FUERA", fuera()] if fuera() else []), flush=True)
        n = min(int(os.environ.get("COL", 6)), len(I)); w = int(os.environ.get("ANCHO", 324)); h = w * 16 // 9; o = Image.new("RGB", (n * (w + 6), -(-len(I) // n) * (h + 6)))
        for i, q in enumerate(I): o.paste(q.resize((w, h), Image.LANCZOS), (i % n * (w + 6), i // n * (h + 6)))
        o.save(a[0], quality=92)
    elif m == "tramo":
        p, f0, f1 = a[0], int(a[1]), int(a[2]); w, h = int(W * ESC), int(H * ESC); t0 = time.time(); mal = set()
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(n / FPS).tobytes()); mal |= {z[0] for z in fuera()}
        ff.stdin.close(); assert ff.wait() == 0; print(p, f1 - f0, f"{time.time() - t0:.0f}s", "FUERA: " + str(mal) if mal else "", flush=True)
