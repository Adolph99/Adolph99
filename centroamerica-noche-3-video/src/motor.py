"""Motor del mapa nocturno: cámara, capas de la NASA, fronteras, trazos, rótulos y subtítulos (numpy + OpenCV)."""
import os, sys, math, json, functools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, geo; from PIL import Image, ImageDraw, ImageFont, ImageFilter
from capas import D, R8, PARCHES
ESC = float(os.environ.get("ESC", .5)); FPS = int(os.environ.get("FPS", 30)); W, H = int(round(1080 * ESC)), int(round(1920 * ESC)); RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ORO, BLANCO, CIAN, ROJO, NARANJA = (1., .79, .25), (1., 1., 1.), (.38, .86, 1.), (1., .30, .22), (1., .55, .18); ANCLA = .425; OSC = float(os.environ.get("OSC", .50)); RAMPA = float(os.environ.get("RAMPA", .55))      # RAMPA: brillo a partir del cual ya no oscurece; OSC: cuánto queda del terreno oscuro (1 = como en la primera versión)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ss(t, a, b): x = clamp((t - a) / (b - a) if b != a else float(t >= a)); return x * x * x * (x * (6 * x - 15) + 10)
def vis(t, a, b, d=.5): return ss(t, a, a + d) * (1 - ss(t, b - d, b))
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s, .3))

# ---------- cámara ----------
def vuelo(a, b, u, rho=1.15):
    """van Wijk y Nuij: se aleja, viaja y se acerca a velocidad aparente constante"""
    d = math.hypot(b[0] - a[0], b[1] - a[1]); w0, w1 = a[2], b[2]
    if d < 1e-3 * min(w0, w1): return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, w0 * (w1 / w0) ** u
    r2 = rho * rho; b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d * d) / (2 * w0 * r2 * d); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d * d) / (2 * w1 * r2 * d); r0, r1 = -math.asinh(b0), -math.asinh(b1); q = r0 + (r1 - r0) * u
    f = w0 / r2 * (math.cosh(r0) * math.tanh(q) - math.sinh(r0)) / d; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, w0 * math.cosh(r0) / math.cosh(q)
class Cam:
    """keys: (t, lon, lat, ancho en grados, inclinación). Entre dos claves viaja; el promedio de ±VENT s quita tirones"""
    VENT = .55
    def __init__(s, keys): s.k = [(k[0], (float(geo.mx(k[1])), float(geo.my(k[2])), k[3] / 360, math.radians(k[4] if len(k) > 4 else 0))) for k in keys]
    def crudo(s, t):
        k = s.k; i = max(0, min(len(k) - 2, sum(t >= q[0] for q in k) - 1)); (t0, a), (t1, b) = k[i], k[i + 1]; u = clamp((t - t0) / (t1 - t0)); lejos = math.hypot(a[0] - b[0], a[1] - b[1]) / min(a[2], b[2]) + abs(math.log(a[2] / b[2]))
        if lejos > .35: u = u * u * (3 - 2 * u)
        x, y, w = vuelo(a, b, u); return x, y, w, a[3] + (b[3] - a[3]) * u
    def at(s, t):
        n = 12; g = [(math.cos(math.pi / 2 * j / (n + 1)) ** 2, s.crudo(t + s.VENT * j / n)) for j in range(-n, n + 1)]; S = sum(q for q, _ in g); I = sum(q / c[2] for q, c in g)
        return Vista(sum(q * c[0] / c[2] for q, c in g) / I, sum(q * c[1] / c[2] for q, c in g) / I, math.exp(sum(q * math.log(c[2]) for q, c in g) / S), sum(q * c[3] for q, c in g) / S)
class Vista:
    def __init__(s, x, y, w, p):
        s.x, s.y, s.w, s.p = x, y, w, p; d = 1.75; c, n = math.cos(p), math.sin(p)
        # (X,Y) en anchos de cuadro, Y hacia el sur -> píxel
        A = np.array([[1 / w, 0, -x / w], [0, 1 / w, -y / w], [0, 0, 1]]); P = np.array([[d, 0, 0], [0, d * c, 0], [0, -n, d]]); K = np.array([[W, 0, W / 2], [0, W, H * ANCLA], [0, 0, 1.]]); s.M = K @ P @ A; s.Mi = np.linalg.inv(s.M); s.z = math.log2(W / (256 * w))
    def px(s, m): q = np.c_[m, np.ones(len(m))] @ s.M.T; return q[:, :2] / q[:, 2:]
    def ll(s, lon, lat): return s.px(np.c_[np.atleast_1d(geo.mx(lon)), np.atleast_1d(geo.my(lat))])
    def caja(s): q = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1.]]) @ s.Mi.T; q = q[:, :2] / q[:, 2:]; return *q.min(0), *q.max(0)
    def px_grado(s): return W / (s.w * 360)

# ---------- capas ----------
class Capa:
    def __init__(s, orig, niveles): s.o, s.n = orig, niveles; s.z1, s.z0 = max(niveles), min(niveles)     # orig: mercator normalizada
    def saca(s, v, z):
        A = s.n[z]; N = 256 << z; a, b, c, d = v.caja(); ox, oy = s.o[0] * N, s.o[1] * N; x0, y0, x1, y1 = (int(max(0, math.floor(a * N - ox) - 3)), int(max(0, math.floor(b * N - oy) - 3)), int(min(A.shape[1], math.ceil(c * N - ox) + 3)), int(min(A.shape[0], math.ceil(d * N - oy) + 3)))
        if x1 - x0 < 2 or y1 - y0 < 2: return None
        T = np.array([[1 / N, 0, (ox + x0 + .5) / N], [0, 1 / N, (oy + y0 + .5) / N], [0, 0, 1]]); return cv2.warpPerspective(np.ascontiguousarray(A[y0:y1, x0:x1]), v.M @ T, (W, H), flags=cv2.INTER_CUBIC if v.z - z > .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    def pinta(s, v):
        z = min(max(v.z + .15, s.z0), s.z1); a = int(math.floor(z)); f = z - a; r = s.saca(v, a)
        if r is None: return None
        r = r.astype(np.float32)
        if f > .02 and a + 1 <= s.z1: q = s.saca(v, a + 1); r = r * (1 - f) + q.astype(np.float32) * f if q is not None else r
        return r
def mip(A, luz):
    B = cv2.resize(A, (A.shape[1] // 2, A.shape[0] // 2), interpolation=cv2.INTER_AREA)
    if luz: l = (A[:B.shape[0] * 2, :B.shape[1] * 2, 3].astype(np.float32) / 255) ** 2; l = l.reshape(B.shape[0], 2, B.shape[1], 2); B[..., 3] = np.sqrt(np.clip(.3 * l.max((1, 3)) + .72 * l.mean((1, 3)), 0, 1)) * 255
    return B
@functools.lru_cache(None)
def base(n): N = 256 << 8; return Capa((R8[0] / N, R8[1] / N), {z: np.load(f"{D}/{n}_{z}.npy", mmap_mode="r") for z in range(3, 9)})
@functools.lru_cache(4)
def parche(k):
    z, x0, y0, *_ = json.load(open(f"{D}/p_{k}.json")); N = 256 << z; r = []
    for n in "nd":
        A = np.load(f"{D}/p_{k}_{n}.npy"); q = {z: A}
        for u in range(z - 1, 7, -1): q[u] = A = mip(A, n == "n")
        r.append(Capa((x0 / N, y0 / N), q))
    h, w = r[0].n[8].shape[:2]; yy, xx = np.mgrid[:h, :w]; e = np.minimum(np.minimum(xx, w - 1 - xx) / (w * .16), np.minimum(yy, h - 1 - yy) / (h * .13)); e = np.clip(e, 0, 1); r.append(Capa((x0 / N, y0 / N), {8: (e * e * (3 - 2 * e) * 255).astype(np.uint8)[..., None].repeat(3, 2)})); return r
def en_vista(k, v):
    z, lo0, la1, lo1, la0 = PARCHES[k]; a, b, c, d = v.caja(); return not (geo.mx(lo1) < a or geo.mx(lo0) > c or geo.my(la0) < b or geo.my(la1) > d)

# ---------- fronteras ----------
SUR = "ARG BOL BRA CHL COL ECU GUF GUY PER PRY SUR URY VEN PAN TTO CRI NIC".split()
@functools.lru_cache(None)
def pais(c, n, suave=True):
    import shapely, pickle; p = f"{geo.CACHE}/ne/lim_{c}_{n}_{int(suave)}.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    g = shapely.make_valid(geo.countries()[c][n]); k = (.25, 1.4, 4, 9)[n] / 40000; g = g.buffer(k, 4).buffer(-k, 4) if suave else g; r = []      # cierra esteros y bocas para que el trazo no se empaste
    for q in getattr(g, "geoms", [g]):
        a = np.array(q.exterior.coords)[:, :2]; e = np.ptp(a, 0).max()
        if e * 40000 > (.5, 2, 5, 20)[n]: r.append(a)
    pickle.dump(r, open(p + str(os.getpid()), "wb")); os.replace(p + str(os.getpid()), p); return r
def nivel(gr): return 0 if gr < 2.2 else 1 if gr < 12 else 2 if gr < 40 else 3

# ---------- rótulos ----------
@functools.lru_cache(None)
def fuente(p, s): return ImageFont.truetype(f"{RAIZ}/public/fonts/montserrat-{p}.ttf", s)
def ancho_txt(t, f, tr): return sum(f.getlength(c) + tr for c in t) - tr
def pon_txt(d, x, y, t, f, col, tr=0):
    for c in t: d.text((x, y), c, font=f, fill=col, anchor="ls"); x += f.getlength(c) + tr
@functools.lru_cache(512)
def sprite_txt(t, tam, col, peso=800, tr=1.5, sombra=1.):
    f = fuente(peso, max(6, round(tam * ESC))); tr *= ESC; w = ancho_txt(t, f, tr); m = int(tam * ESC * .7) + 2; w_, h_ = int(w + 2 * m), int(tam * ESC * 1.1 + 2 * m); y = int(m + tam * ESC * .90); a = Image.new("L", (w_, h_)); pon_txt(ImageDraw.Draw(a), m, y, t, f, 255, tr); A = np.asarray(a, np.float32) / 255
    s = np.clip(G(A, tam * ESC * .16) * 1.5 + G(A, tam * ESC * .05) * .9, 0, 1) * .80 * sombra; al = A + s * (1 - A); rgb = np.array(col, np.float32) * A[..., None]; return np.dstack([rgb, al]).astype(np.float32)    # premultiplicado
@functools.lru_cache(None)
def sprite_pais(txt, banderas):
    """cápsula con bandera, como en la parte 1"""
    K = 2; e = ESC * K; f = fuente(800, round(35 * e)); tr = 1.6 * e; h = int(58 * e); bw, bh = int(50 * e), int(35 * e); w = int(ancho_txt(txt, f, tr) + (bw + 14 * e) * len(banderas) + 40 * e); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(9, 12, 24, 205), outline=(255, 255, 255, 38), width=max(1, int(1.6 * e))); x = 20 * e
    for b in banderas:
        q = Image.open(f"{RAIZ}/public/banderas/{b}.png").convert("RGB").resize((bw, bh), Image.LANCZOS); mk = Image.new("L", (bw, bh)); ImageDraw.Draw(mk).rounded_rectangle((0, 0, bw - 1, bh - 1), int(5 * e), fill=255); im.paste(q, (int(x), (h - bh) // 2), mk); x += bw + 14 * e
    pon_txt(d, x, h / 2 + 12.6 * e, txt, f, (255, 204, 68, 255), tr); im = im.resize((w // K, h // K), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
@functools.lru_cache(None)
def sprite_boton(txt):
    K = 2; e = ESC * K; f = fuente(800, round(42 * e)); tr = 2.4 * e; h = int(98 * e); m = int(26 * e); w = int(ancho_txt(txt, f, tr) + 92 * e); im = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0)); gl = Image.new("RGBA", im.size, (255, 201, 64, 0)); ImageDraw.Draw(gl).rounded_rectangle((m, m, m + w, m + h), h // 2, outline=(255, 201, 64, 200), width=int(6 * e)); im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(9 * e))); d = ImageDraw.Draw(im); d.rounded_rectangle((m, m, m + w, m + h), h // 2, fill=(8, 11, 24, 225), outline=(255, 201, 64, 255), width=int(3.2 * e)); pon_txt(d, m + 46 * e, m + h / 2 + 15 * e, txt, f, (255, 255, 255, 255), tr); im = im.resize((im.width // K, im.height // K), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
@functools.lru_cache(None)
def sprite_satelite():
    K = 4; e = ESC * K; im = Image.new("RGBA", (int(230 * e), int(110 * e)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = lambda a, b, c, q, **k: d.rectangle((a * e, b * e, c * e, q * e), **k)
    for x0 in (8, 146):
        r(x0, 32, x0 + 76, 74, fill=(24, 48, 104, 255), outline=(150, 172, 210, 255), width=int(1.6 * e))
        for i in range(1, 5): r(x0 + i * 15.2 - .5, 33, x0 + i * 15.2 + .5, 73, fill=(104, 134, 190, 255))
        r(x0, 52.5, x0 + 76, 53.5, fill=(104, 134, 190, 255)); r(x0 + 2, 34, x0 + 74, 41, fill=(66, 104, 176, 110))
    r(84, 50, 146, 56, fill=(178, 184, 196, 255)); r(95, 24, 135, 82, fill=(206, 160, 70, 255)); r(95, 24, 107, 82, fill=(238, 200, 118, 255)); r(124, 24, 135, 82, fill=(150, 108, 42, 255)); r(103, 82, 127, 90, fill=(70, 76, 90, 255)); d.ellipse((101 * e, 12 * e, 129 * e, 32 * e), fill=(226, 230, 238, 255)); d.ellipse((106 * e, 15 * e, 124 * e, 27 * e), fill=(170, 178, 194, 255))
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; return np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])

class Cuadro:
    """lo que se pinta encima del mapa en un instante"""
    def __init__(s, v, t): s.v, s.t = v, t; s.lineas = []; s.brillos = []; s.sp = []; s.dia = None; s.luz = None; s.gana = 1.
    # --- mapa ---
    def mancha(s, pts, rad, dur=1.):
        """campo suave 0..1 alrededor de unos puntos (lon, lat), radio en grados; sin bordes"""
        k = 4; q = s.v.ll([p[0] for p in pts], [p[1] for p in pts]) / k; r = rad * s.v.px_grado() / k; yy, xx = np.mgrid[:H // k, :W // k].astype(np.float32); m = np.zeros((H // k, W // k), np.float32)
        for a, b in q: m = np.maximum(m, np.exp(-((xx - a) ** 2 + (yy - b) ** 2) / (r * r)))
        return cv2.resize(G(m, max(1, r * .15)), (W, H), interpolation=cv2.INTER_LINEAR) * dur
    def onda(s, lon, lat, rad, suave):
        """1 dentro del radio (en grados), con borde ancho y difuminado"""
        a, b = s.v.ll(lon, lat)[0]; g = s.v.px_grado(); yy, xx = np.mgrid[:H, :W].astype(np.float32); r = np.sqrt((xx - a) ** 2 + ((yy - b) / math.cos(s.v.p)) ** 2) / g; x = np.clip((rad - r) / suave + .5, 0, 1); return x * x * (3 - 2 * x)
    def amanece(s, m): s.dia = m if s.dia is None else np.maximum(s.dia, m)
    def tinte(s, m, col, k): s.brillos.append((m[..., None] * np.array(col, np.float32) * k))
    def limite(s, c, a, traza=1., col=ORO):
        """solo el límite geográfico: el país no se ilumina y el resto del mapa no cambia"""
        if a > .003:
            for q in pais(c, nivel(s.v.w * 360)):
                q = s.v.px(q); d = np.ptp(q, 0).max() / ESC      # sin islotes que ensucien el trazo (salvo Galápagos)
                if d > 70 or c == "ECU": s.trazo(q, a, 2.5 if d > 200 else 1.5, col, traza, px=True, brillo=.8 if d > 200 else .4)
    def trazo(s, pts, a, ancho=4., col=ORO, hasta=1., desde=0., px=False, brillo=1., guion=None, fase=0.):
        if a <= .003 or hasta <= desde: return
        q = np.asarray(pts, float) if px else s.v.ll([p[0] for p in pts], [p[1] for p in pts]); s.lineas.append((corta(q, desde, hasta), a, ancho, col, brillo, guion, fase))
    def aro(s, lon, lat, r, a, col=ORO, ancho=3.2, pulso=None):
        """aro fijo + dos ondas que se abren y se apagan"""
        c = s.v.ll(lon, lat)[0]; s.circ(c, r, a, col, ancho, 1.)
        if pulso is not None:
            for k in (0, .5): u = ((s.t - pulso) / 2.6 + k) % 1; s.circ(c, r * (1 + 1.25 * u), a * .55 * (1 - u) ** 1.5 * min(1, u * 8) * clamp((s.t - pulso) / .4), col, 2., .4)
    def circ(s, c, r, a, col, ancho, br): an = np.linspace(0, 2 * np.pi, 120); s.lineas.append((np.c_[c[0] + np.cos(an) * r * ESC, c[1] + np.sin(an) * r * ESC], a, ancho, col, br, None, 0)) if a > .003 else None
    def punto(s, lon, lat, a, col=(1., .75, .22), r=6.5):
        if a <= .003: return
        c = s.v.ll(lon, lat)[0]; s.disco(c, r + 3.4, a, BLANCO); s.disco(c, r, a, col)
    def disco(s, c, r, a, col):
        r *= ESC; n = int(r + 4) * 2 + 1; x, y = c; ix, iy = math.floor(x), math.floor(y); yy, xx = np.mgrid[:n, :n]; m = np.clip(r + .5 - np.hypot(xx - n // 2 - (x - ix), yy - n // 2 - (y - iy)), 0, 1).astype(np.float32); s.sp.append((np.dstack([m[..., None] * np.array(col, np.float32), m]), ix - n // 2, iy - n // 2, a))
    # --- rótulos ---
    def sprite(s, im, x, y, a, e=1.):
        if a <= .003: return
        if abs(e - 1) > .002: im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_LINEAR)
        s.sp.append((im, x - im.shape[1] / 2, y - im.shape[0] / 2, a))
    def rotulo(s, txt, lon, lat, dx, dy, a, sub=None, tam=34, punto=True, col=BLANCO):
        """nombre con punto dorado y línea fina; dx, dy en píxeles de 1080"""
        if a <= .003: return
        c = s.v.ll(lon, lat)[0]; d = np.array([dx, dy]) * ESC; f = fuente(800, max(6, round(tam * ESC))); w = ancho_txt(txt, f, 1.5 * ESC)
        if punto:
            u = d / (np.linalg.norm(d) + 1e-6); fin = d - np.array([np.sign(dx) * 4 * ESC if abs(dx) > abs(dy) else 0, -np.sign(-dy) * 0]); l = max(0, np.linalg.norm(fin) - (6 if abs(dx) > abs(dy) else tam * .75) * ESC); s.lineas.append((np.array([c + u * 11 * ESC, c + u * max(11 * ESC, l)]), a * .75, 1.8, BLANCO, 0., None, 0)); s.punto(lon, lat, a)
        x = c[0] + d[0] + (w / 2 if dx > 30 else -w / 2 if dx < -30 else 0); y = c[1] + d[1]; s.sprite(sprite_txt(txt, tam, col), x, y, a)
        if sub: s.sprite(sprite_txt(sub, tam * .82, ORO, 700), x if abs(dx) <= 30 else c[0] + d[0] + np.sign(dx) * ancho_txt(sub, fuente(700, max(6, round(tam * .82 * ESC))), 1.5 * ESC) / 2, y + tam * 1.12 * ESC, a)
    def capsula(s, txt, bs, a): s.sprite(sprite_pais(txt, tuple(bs)), W / 2, H * .118 - (1 - a) * 14 * ESC, a)
def corta(q, a, b):
    if a <= 0 and b >= 1: return q
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = d[-1]; u, v = a * L, b * L; k = (d > u) & (d < v); return np.vstack([[np.interp(u, d, q[:, i]) for i in (0, 1)], q[k], [np.interp(v, d, q[:, i]) for i in (0, 1)]])
def guiones(q, g, fase):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; r = []; g *= ESC; x = -fase % (2 * g) - 2 * g
    while x < d[-1]:
        a, b = max(x, 0), min(x + g, d[-1]); x += 2 * g
        if b > a: k = (d > a) & (d < b); r.append(np.vstack([[np.interp(a, d, q[:, i]) for i in (0, 1)], q[k], [np.interp(b, d, q[:, i]) for i in (0, 1)]]))
    return r
def pega(o, im, x, y, a):
    ix, iy = math.floor(x), math.floor(y); fx, fy = x - ix, y - iy; h, w = im.shape[:2]
    if fx > .02 or fy > .02: im = cv2.warpAffine(cv2.copyMakeBorder(im, 0, 1, 0, 1, cv2.BORDER_CONSTANT), np.float32([[1, 0, fx], [0, 1, fy]]), (w + 1, h + 1)); h += 1; w += 1
    u0, v0, u1, v1 = max(0, ix), max(0, iy), min(W, ix + w), min(H, iy + h)
    if u1 <= u0 or v1 <= v0: return
    q = im[v0 - iy:v1 - iy, u0 - ix:u1 - ix] * a; o[v0:v1, u0:u1] = o[v0:v1, u0:u1] * (1 - q[..., 3:]) + q[..., :3]
YY, XX = np.mgrid[:H, :W].astype(np.float32); VIN = (1 - .42 * np.clip((np.hypot((XX / W - .5) * 1.0, (YY / H - .5) * 1.12) - .30) / .50, 0, 1) ** 1.6)[..., None]; del YY, XX
RUIDO = np.random.default_rng(3).normal(0, 1.25 / 255, (H + 64, W + 64, 1)).astype(np.float32)
CAL, FRI = np.array([1., .60, .26], np.float32), np.array([1., .93, .78], np.float32)
def compone(f, n=0):
    v = f.v; m = base("n").pinta(v); m = np.zeros((H, W, 4), np.float32) if m is None else m; hay = f.dia is not None and f.dia.max() > .004; dd = base("d").pinta(v) if hay else None; b8 = clamp((v.z - 7.9) / .9)
    if b8 > 0:
        for k in PARCHES:
            if en_vista(k, v):
                pn, pd, pa = parche(k); q, al = pn.pinta(v), pa.pinta(v)
                if q is None or al is None: continue
                al = al[..., :1] / 255 * b8; m = m * (1 - al) + q * al
                if hay: dd = dd * (1 - al) + pd.pinta(v) * al
    y0, y1 = v.ll(-75, 15.6)[0][1], v.ll(-75, 12.6)[0][1]
    if y1 > 0: r = np.clip((np.arange(H, dtype=np.float32) - y0) / (y1 - y0), 0, 1); m = m * (r * r * (3 - 2 * r))[:, None, None]
    o = np.clip(m[..., :3], 0, 255) / 255; o = o * o; o = o * (OSC + (1 - OSC) * np.clip(o.max(2, keepdims=True) / RAMPA, 0, 1)); L = np.clip(m[..., 3], 0, 255) / 255; L = L * L * f.gana
    if f.luz is not None: L = L * f.luz; o = o * (.72 + .28 * f.luz[..., None])
    if hay: k = f.dia[..., None]; d = np.clip(dd, 0, 255) / 255; o = o * (1 - k) + d * k; L = L * (1 - .93 * f.dia)
    n_ = 4; l = cv2.resize(L, (W // n_, H // n_), interpolation=cv2.INTER_AREA); e = ESC / n_; b = G(l, 5 * e) * .75 + G(l, 15 * e) * .62 + G(l, 46 * e) * .50; b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    c = np.sqrt(np.clip(L, 0, 1))[..., None]; o = o + (CAL * (1 - c) + FRI * c) * (L * (1.75 - .75 * b8))[..., None] + np.array([1., .70, .38], np.float32) * b[..., None] * (.80 - .42 * b8)
    for q in f.brillos: o = o + q
    g = v.w * 360; a = clamp((g - 5) / 5) * clamp((60 - g) / 14) * .15
    if a > .01 and n is not None:
        z = np.zeros((H, W), np.uint8); cv2.polylines(z, [np.round(v.px(q) * 16).astype(np.int32) for c in SUR for q in pais(c, nivel(g))], True, 255, 1, cv2.LINE_AA, 4); z = (z.astype(np.float32) / 255 * a)[..., None]; o = o * (1 - z) + np.array([.62, .68, .90], np.float32) * z
    # trazos: núcleo nítido + resplandor
    por = {}
    for q, a, an, col, br, gu, fa in f.lineas: por.setdefault((round(a, 2), an, col, br), []).extend(guiones(q, gu, fa) if gu else [q])
    gl = np.zeros((H // 2, W // 2, 3), np.float32)
    for (a, an, col, br), Q in por.items():
        z = np.zeros((H, W), np.uint8); g = max(1, an * ESC); gi = max(1, int(math.ceil(g))); cv2.polylines(z, [np.round(np.clip(q, -4e6, 4e6) * 16).astype(np.int32) for q in Q], False, 255, gi, cv2.LINE_AA, 4); z = z.astype(np.float32) / 255 * min(1, an * ESC / gi + .15); c = np.array(col, np.float32)
        if br: gl += cv2.resize(z, (W // 2, H // 2), interpolation=cv2.INTER_AREA)[..., None] * c * a * br
        k = (z * a)[..., None]; o = o * (1 - k) + c * k
    if gl.any(): gl = G(gl, 2.5 * ESC) * .42 + G(gl, 8 * ESC) * .55; o = o + cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)
    x = np.maximum(o - .74, 0); o = np.minimum(o, .74) + .26 * (1 - np.exp(-x / .26)); o = o * VIN
    for im, x, y, a in f.sp: pega(o, im, x, y, a)
    j, i = (n * 37) % 64, (n * 23) % 64; return (np.clip(o + RUIDO[j:j + H, i:i + W], 0, 1) * 255 + .5).astype(np.uint8)
