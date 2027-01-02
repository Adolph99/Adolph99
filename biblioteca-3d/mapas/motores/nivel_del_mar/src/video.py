"""«El mar subiendo y bajando»: una sola toma sobre el globo. python3 src/video.py trozo t0 t1 salida.mp4 | foto t1,t2,... salida.jpg"""
import os, sys, math, subprocess, time, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.ndimage import gaussian_filter1d
from globo import Globo, Vista, marco, W, H
FPS = int(os.environ.get("FPS", 60)); DUR = 91.; AQUI = os.path.dirname(os.path.abspath(__file__))
def ss(t, a, b): x = max(0., min(1., (t - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10)
def s1(t, a, b): x = max(0., min(1., (t - a) / (b - a))); return x * x * (3 - 2 * x)
# ---------- cámara: (segundo, lat, lon, rumbo, ancho en km, inclinación, viaje) ----------
CAM = [(-2, 6, 84, 0, 12600, 0, 0), (13, 5, 121, 0, 10300, 6, 0), (19, 61.6, -171.5, -5, 2650, 30, 1), (28, 62.6, -168.5, 4, 2050, 41, 0), (34.4, 52.8, -3.0, -2, 1850, 27, 1), (44, 53.0, -.8, 6, 1500, 40, 0),
       (50, 27.4, -83.4, -4, 1400, 24, 1), (59.5, 27.2, -82.3, 4, 1180, 37, 0), (71.6, 28.2, -82.6, -2, 1650, 33, 0), (77, 53.0, 4.5, 2, 2250, 28, 1), (79.8, 53.4, 8, 5, 2250, 34, 0), (84.4, 26, 103, 0, 5600, 14, 1), (89, 12, 100, 0, 11800, 0, 2), (94, 10, 112, 0, 12600, 0, 0)]
NIVEL = [(0, 0), (4.0, 0), (11.4, -120), (13.3, -120), (18.2, 0), (20.0, 0), (26.3, -120), (28.2, -120), (33.2, 0), (35.6, 0), (42.0, -115), (44.2, -115), (49.0, 0), (51.0, 0), (57.2, -120), (59.6, -120), (66.0, 0), (67.0, 0), (72.6, 70), (95, 70)]
def nivel(t):
    for (a, x), (b, y) in zip(NIVEL[:-1], NIVEL[1:]):
        if a <= t <= b: u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return x + (y - x) * (.6 * u + .4 * (u * u * (3 - 2 * u)))
    return NIVEL[-1][1]
def hielo(t):
    L = nivel(t); g = max(0., min(1., -L / 118)); return g ** 1.1 * (1 if t < 30 or t > 47 else .74)      # Europa se cuenta hace 17.000 años, con el hielo ya en retirada
def zona(t):
    if t < 23: n, a, b = "bering", 14.5, 32
    elif t < 32: n, a, b = "bering", 14.5, 30.4
    elif t < 46.8: n, a, b = "europa", 31.4, 46.6
    elif t < 74.2: n, a, b = "florida", 46.9, 74.1
    else: n, a, b = "europa", 74.2, 82
    return n, ss(t, a, a + .7) * (1 - ss(t, b - .7, b))
class Camara:
    def __init__(s):
        f = 120; s.f = f; ts = np.arange(-1.5, DUR + 2.5, 1 / f); s.t0 = ts[0]; Q, A, I = [], [], []; M = [R.from_matrix(marco(k[1], k[2], k[3])) for k in CAM]; T = [k[0] for k in CAM]
        for t in ts:
            i = max(0, min(len(CAM) - 2, int(np.searchsorted(T, t, "right")) - 1)); a, b = CAM[i], CAM[i + 1]; u = max(0., min(1., (t - a[0]) / (b[0] - a[0]))); arco = (M[i].inv() * M[i + 1]).magnitude(); k = 0.
            if b[6]: u = u * u * (3 - 2 * u); k = 0. if b[6] == 2 else math.sin(math.pi * u) ** 1.4
            q = Slerp([0, 1], R.concatenate([M[i], M[i + 1]]))([u])[0].as_quat(); 
            if Q and np.dot(Q[-1], q) < 0: q = -q
            la = math.log(a[4]) * (1 - u) + math.log(b[4]) * u; alto = math.log(3200 + 3300 * arco); Q.append(q); A.append(la + k * max(0., alto - la)); I.append((a[5] * (1 - u) + b[5] * u) * (1 - .55 * k))
        G = lambda x, s_: gaussian_filter1d(np.array(x), s_ * f, axis=0, mode="nearest"); s.q, s.a, s.i = G(Q, .42), G(A, .42), G(I, .5)
    def en(s, t):
        x = (t - s.t0) * s.f; i = int(x); u = x - i; m = lambda v: v[i] * (1 - u) + v[i + 1] * u; q = m(s.q); return Vista(R.from_quat(q / np.linalg.norm(q)).as_matrix(), math.exp(m(s.a)), m(s.i))
# ---------- rótulos ----------
COND, MED, SERIF = "barlow-condensed-latin-600-normal", "barlow-condensed-latin-500-normal", "source-serif-4-latin-500-italic"; _txt = {}
def texto(st, fuente, px, sep=0.):
    k = (st, fuente, px, sep)
    if k not in _txt:
        E = 2; f = ImageFont.truetype(f"{AQUI}/../public/fonts/{fuente}.ttf", px * E); m = int(px * E * .5); wd = [f.getlength(c) + sep * px * E for c in st] if sep else [f.getlength(st)]; a, d = f.getmetrics(); im = Image.new("L", (int(sum(wd)) + 2 * m, a + d + 2 * m)); dr = ImageDraw.Draw(im); x = m
        if sep:
            for c, w in zip(st, wd): dr.text((x, m), c, 255, f); x += w
        else: dr.text((m, m), st, 255, f)
        g = np.asarray(im, np.float32) / 255; s = np.clip(cv2.GaussianBlur(g, (0, 0), px * E * .20) * 1.0 + cv2.GaussianBlur(g, (0, 0), px * E * .045) * .8, 0, 1); _txt[k] = (g, s, (int(sum(wd) - sep * px * E)) / E, (a + d) / E, m / E, E)
        if len(_txt) > 700: _txt.pop(next(iter(_txt)))
    return _txt[k]
def pon(img, st, x, y, fuente, px, alfa, sep=0., anc=.5, color=(1, .985, .95), sombra=.62, esc=1.):
    """texto con centro vertical en y; posición con precisión de subpíxel"""
    if alfa < .004: return
    g, s, w, h, m, E = texto(st, fuente, px, sep); k = esc / E; x0 = x - (w * anc + m) * esc; y0 = y - (h / 2 + m) * esc; X0, Y0 = int(math.floor(x0)), int(math.floor(y0)); w_, h_ = int(g.shape[1] * k) + 3, int(g.shape[0] * k) + 3
    A = np.float32([[k, 0, x0 - X0 + (k - 1) / 2], [0, k, y0 - Y0 + (k - 1) / 2]]); a = max(0, X0), max(0, Y0), min(W, X0 + w_), min(H, Y0 + h_)
    if a[2] <= a[0] or a[3] <= a[1]: return
    c = lambda q: cv2.warpAffine(q, A, (w_, h_), flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)[a[1] - Y0:a[3] - Y0, a[0] - X0:a[2] - X0, None]; r = img[a[1]:a[3], a[0]:a[2]]; r *= 1 - c(s) * sombra * alfa ** 1.5; q = c(g) * alfa; r *= 1 - q; r += q * np.array(color, np.float32)
def barra(img, x0, y0, x1, y1, color, alfa):
    """rectángulo con bordes suaves"""
    a = int(math.floor(x0)), int(math.floor(y0)), int(math.ceil(x1)), int(math.ceil(y1)); X, Y = np.arange(a[0], a[2]), np.arange(a[1], a[3]); cx = np.clip(np.minimum(X + 1, x1) - np.maximum(X, x0), 0, 1); cy = np.clip(np.minimum(Y + 1, y1) - np.maximum(Y, y0), 0, 1); q = (cy[:, None] * cx[None])[..., None] * alfa; r = img[a[1]:a[3], a[0]:a[2]]; r *= 1 - q; r += q * np.array(color, np.float32)
def vis(t, a, b, d=.7): return ss(t, a, a + d) * (1 - ss(t, b - d, b))
ANOS = [(-120, 21000), (-112, 17000), (-100, 15000), (-78, 14000), (-58, 11500), (-38, 10000), (-15, 8200), (-5, 7000), (-1.2, 5000), (0, 0)]      # deshielo real, simplificado de Lambeck et al. 2014
def hace(L): return float(np.interp(L, [a for a, _ in ANOS], [b for _, b in ANOS]))
# (texto, lat, lon, desde, hasta, px)
LUGARES = [("RUSIA", 66.6, 176.5, 18.6, 28.4, 46), ("ALASKA", 65.4, -153.5, 18.8, 28.4, 46), ("BERINGIA", 61.6, -170.5, 24.4, 28.4, 40),
           ("INGLATERRA", 52.5, -1.5, 34.2, 44.2, 34), ("FRANCIA", 48.3, 2.6, 34.4, 44.2, 36), ("DOGGERLAND", 54.6, 3.6, 40.2, 44.2, 30),
           ("FLORIDA", 28.1, -81.8, 49.8, 69.4, 36)]
CIUDADES = [("Miami", 25.77, -80.19, 68.4, 72.6), ("Orlando", 28.54, -81.38, 69.9, 72.6), ("Tampa", 27.95, -82.46, 69.0, 72.6), ("Londres", 51.51, -.12, 75.9, 80.6), ("Ámsterdam", 52.37, 4.90, 76.2, 80.6), ("Copenhague", 55.68, 12.57, 76.5, 80.6), ("Berlín", 52.52, 13.40, 76.8, 80.6), ("Shanghái", 31.23, 121.47, 82.9, 86.4), ("Calcuta", 22.57, 88.36, 82.6, 86.4), ("Bangkok", 13.75, 100.50, 82.8, 86.4), ("Pekín", 39.90, 116.40, 83.1, 86.4)]
FRASES = [("El puente entre Rusia y Alaska", 22.6, 28.2), ("Inglaterra se une a Europa", 38.4, 44.2), ("Florida se hace gigante", 53.6, 59.3), ("Y luego, el mar sube", 60.2, 65.8), ("Y se inunda todo", 69.2, 74.2)]
FECHAS = [("HACE 21.000 AÑOS", 8.2, 13.6), ("HOY", 18.4, 20.9), ("HACE 21.000 AÑOS", 22.4, 28.2), ("HOY", 34.0, 36.5), ("HACE 17.000 AÑOS", 38.2, 44.2), ("HOY", 49.4, 51.9), ("HACE 21.000 AÑOS", 53.4, 59.6), ("SI SE DERRITIERA TODO EL HIELO", 67.6, 85.0)]
YK, YF = 1392, 1462
def rotulos(img, t, v):
    L = nivel(t); f = np.asarray(img, np.float32) / 255
    # velo inferior muy leve para que se lea
    vl = max([vis(t, a, b) for _, a, b in FRASES] + [vis(t, a, b) for _, a, b in FECHAS] + [vis(t, 59.6, 67.4), vis(t, 85.6, 90.6)]); y = np.arange(H); f *= (1 - .34 * vl * np.exp(-((y - 1430) / 150.) ** 2))[:, None, None].astype(np.float32)
    for st, la, lo, a, b, px in LUGARES:
        al = vis(t, a, b, .8)
        if al > 0:
            x, yy, cara = v.proy(la, lo); al *= s1(cara, .15, .4)
            if -200 < x < W + 200 and -100 < yy < H + 100: pon(f, st, x, yy, COND, px, al * .95, .16)
    for st, la, lo, a, b in CIUDADES:      # ciudades de hoy que quedan bajo el agua
        al = vis(t, a, b, .6)
        if al > 0:
            x, yy, cara = v.proy(la, lo); al *= s1(cara, .2, .45)
            if 0 < x < W and 0 < yy < H: Y, X = np.ogrid[:H, :W]; y0, x0 = int(yy) - 12, int(x) - 12; r = f[max(0, y0):y0 + 25, max(0, x0):x0 + 25]; Y, X = np.mgrid[max(0, y0):max(0, y0) + r.shape[0], max(0, x0):max(0, x0) + r.shape[1]]; d = np.hypot(X + .5 - x, Y + .5 - yy); q = (np.clip(5.2 - d, 0, 1) * al)[..., None]; r *= 1 - (np.exp(-(d / 7) ** 2) * .45 * al)[..., None]; r *= 1 - q; r += q * np.array([1, .80, .45], np.float32); pon(f, st, x + 14, yy, MED, 30, al * .95, .03, 0.)
    # medidor: columna de agua que baja y sube
    m = vis(t, 3.0, 86.2, 1.0)
    if m > 0:
        x, y0, k = 74, 760., 3.15; yl = y0 - L * k; blanco = (.97, .96, .92); barra(f, x - 1, y0 - 74 * k, x + 1, y0 + 124 * k, blanco, .42 * m); barra(f, x - 3.5, yl, x + 3.5, y0 + 124 * k, (.36, .70, .88), .95 * m)
        for q in range(-120, 71, 10): lar = 13 if q in (-120, 0, 70) else 6; barra(f, x + 8, y0 - q * k - 1, x + 8 + lar, y0 - q * k + 1, blanco, (.75 if lar > 8 else .38) * m)
        cerca = min(1., abs(L) / 16); pon(f, "HOY", x + 32, y0, MED, 25, .8 * m * s1(cerca, .55, 1.), .10, 0.)
        barra(f, x - 13, yl - 2, x + 13, yl + 2, blanco, m); n = int(round(L)); pon(f, ("+" if n > 0 else "–" if n < 0 else "") + f"{abs(n)} m", x + 32, yl, COND, 62, m, .0, 0.)
    pon(f, "El mar subiendo y bajando", W / 2, 1400, SERIF, 74, vis(t, .5, 4.3, .9)); pon(f, "EN LA HISTORIA", W / 2, 1480, COND, 40, vis(t, .9, 4.3, .9), .30)
    pon(f, "120 metros más abajo", W / 2, YF, SERIF, 62, vis(t, 8.5, 13.5))
    for st, a, b in FECHAS: pon(f, st, W / 2, YK, COND, 38, vis(t, a, b), .20)
    for st, a, b in FRASES: pon(f, st, W / 2, YF, SERIF, 66, vis(t, a, b))
    if 59.4 < t < 67.6:
        h = hace(L); st = "HOY" if h < 60 else f"HACE {int(round(h / 100) * 100):,}".replace(",", ".") + " AÑOS"; pon(f, st, W / 2, YK, COND, 38, vis(t, 59.6, 67.5), .20)
    pon(f, "El mar nunca se ha quedado quieto", W / 2, 1430, SERIF, 60, vis(t, 86.0, 90.4, .9)); return (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)
def cuadro(G, C, t):
    v, v2 = C.en(t), C.en(t - 1 / FPS); n, w = zona(t); L = nivel(t); return rotulos(G.cuadro(v, v2, L, hielo(t), n, w, min(1., max(0., (abs(L) - 4) / 30)), ss(L, 15, 70), t, ss(t, -.1, 1.3) * (1 - ss(t, 89.6, 90.9)), .55), t, v)
if __name__ == "__main__":
    G, C = Globo(), Camara()
    if sys.argv[1] == "foto":
        r = [cv2.resize(cuadro(G, C, float(t)), None, fx=float(os.environ.get("RED", .5)), fy=float(os.environ.get("RED", .5)), interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(",")]; n = int(os.environ.get("COL", 5)); r += [r[0] * 0] * (-len(r) % n); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(r[i:i + n]) for i in range(0, len(r), n)])[..., ::-1])
    else:
        a, b = float(sys.argv[2]), float(sys.argv[3]); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", sys.argv[4]], stdin=subprocess.PIPE); t0 = time.time(); N = range(round(a * FPS), round(b * FPS))
        for i, f in enumerate(N):
            p.stdin.write(cuadro(G, C, f / FPS).tobytes())
            if i % 60 == 0: print(f, round((time.time() - t0) / (i + 1), 3), flush=True)
        p.stdin.close(); sys.exit(p.wait())
