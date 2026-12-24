"""Pangea en bucle: 24 s, 1080×1920, 60 fps. Uso: video.py CARPETA cuadro1 cuadro2 …  |  video.py CARPETA --tramo a b salida.mp4"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
import placas as P
from globo import Globo
W, H, FPS, DUR = 1080, 1920, 60, 24.; NF = int(FPS * DUR); CG = (540, 845)
G = PchipInterpolator(*zip(*[(0, -250), (1.1, -240), (2.3, -205), (5.2, -150), (8.6, -95), (12, -42), (14.2, -6), (15, 0), (16.5, 0), (17.6, 22), (20.4, 215), (21.3, 250), (24, 250)]))
CAM = [(0, 24, 0, 496), (2.4, 12, 0, 500), (5.2, -6, 0, 512), (8.2, 6, -8, 516), (10.6, 56, -2, 516), (12.4, 58, 6, 512), (14.8, 12, 12, 502), (16.7, -48, 8, 497), (18.6, -32, 5, 500), (21.2, 6, 4, 498), (22, 4, 4, 496)]      # segundo, lon, lat, radio
K = [(t + DUR * k, lo - 360 * k, la, r) for k in (-1, 0, 1) for t, lo, la, r in CAM]; _c = [PchipInterpolator([k[0] for k in K], [k[i] for k in K]) for i in (1, 2, 3)]
def cam(t): x = np.linspace(-2.6, 2.6, 21); w = np.exp(-x * x / 2); return [float((c(t + x * .20) * w).sum() / w.sum()) for c in _c]
ss = lambda x, a, b: (lambda z: z * z * z * (z * (6 * z - 15) + 10))(min(1., max(0., (x - a) / (b - a))))
SW = (22.80, 23.02)       # cambio de Pangea Próxima a Pangea, con las dos escondidas detrás del globo
F = lambda n, p: ImageFont.truetype(os.path.join(os.path.dirname(__file__), f"../public/fonts/barlow-condensed-latin-{p}-normal.ttf"), n)
F_T, F_N, F_S, F_K = F(132, 700), F(168, 700), F(50, 500), F(44, 500)
def texto(im, x, y, s, f, a, tr=0, col=(255, 255, 255), fijo=False):
    """centrado, con letras separadas tr px; «fijo» da a todas las cifras el mismo ancho para que el contador no tiemble"""
    if a <= .003: return im
    an = [max(f.getlength(c) for c in "0123456789") if fijo and c.isdigit() else f.getlength(c) for c in s]; w = sum(an) + tr * (len(s) - 1); m = Image.new("L", (W, 260)); d = ImageDraw.Draw(m); q = x - w / 2
    for c, k in zip(s, an): d.text((q + (k - f.getlength(c)) / 2, 200), c, 255, f, anchor="ls"); q += k + tr
    m = np.asarray(m, np.float32) / 255; b = cv2.GaussianBlur(m, (0, 0), 12) * .55; z = im[y - 200:y + 60].astype(np.float32); z *= 1 - np.clip(b * a * a, 0, 1)[..., None]; k = (m * a)[..., None]; im[y - 200:y + 60] = np.clip(z * (1 - k) + np.array(col, np.float32) * k + .5, 0, 255); return im
def vis(t, a, b, e=.45): return ss(t, a, a + e) * (1 - ss(t, b - e, b))
def rotulos(im, t):
    c = (244, 240, 230); g = float(G(t)); s = lambda *q: vis(t, *q)
    ini = max(1 - ss(t, 2.5, 3.1), ss(t, 23.35, 23.85)); im = texto(im, 540, 262, "PANGEA", F_T, ini, 16, c)
    im = texto(im, 540, 262, "HOY", F_T, s(14.85, 17.0), 16, c); im = texto(im, 540, 262, "PANGEA PRÓXIMA", F_T, s(20.7, 22.7), 5, c); im = texto(im, 540, 322, "así podría ser el próximo supercontinente", F_K, s(20.9, 22.7) * .85, 1, c)
    n = 250 if t > 23.2 else round(abs(g)); y = 1600; pas = max(1 - ss(t, 14.35, 14.75), ss(t, 23.35, 23.85)); fut = s(17.0, 22.7); a = max(pas, fut)
    im = texto(im, 540, y - 150, "HACE" if pas > 0 else "DENTRO DE", F_S, a * .85, 6, c); im = texto(im, 540, y, str(n), F_N, a, 2, c, True); return texto(im, 540, y + 58, "MILLONES DE AÑOS", F_S, a * .85, 6, c)
def cuadro(g, i):
    t = (i % NF) / FPS; a, b = cam(t), cam(t + .5 / FPS); mv = abs(b[0] - a[0]) * math.pi / 180 * a[2]; n = min(8, max(1, math.ceil(mv / 2.2))); ac = 0
    for j in range(n):
        u = t + (j / n) * .5 / FPS if n > 1 else t; lo, la, r = cam(u); k = ss(u, *SW); kw = {}
        if k > 0:
            if k < 1: q0, q1 = P.todas(250.), P.todas(-250.); q = np.array([P.nlerp(x, y, k) for x, y in zip(q0, q1)])
            else: q = P.todas(-250.)
            kw = dict(q=q, om=[(0, 0, 0)] * len(P.PL), unido=.85 + .15 * k)
        rift = ss(u, 1.5, 2.4) * (1 - ss(u, 11, 14)); im = g.pinta(-250. if k >= 1 else float(G(u)), lo, la, r, CG, rift=rift, **kw); ac = ac + (im.astype(np.float32) / 255) ** 2.2
    im = ((ac / n) ** (1 / 2.2) * 255 if n > 1 else im.astype(np.float32)); im = np.clip(im + RUIDO[i % 7], 0, 255).astype(np.uint8); return rotulos(im.copy(), t)
RUIDO = [np.random.default_rng(j).uniform(0, 1, (H, W, 1)).astype(np.float32) for j in range(7)]     # tramado: evita bandas en los degradados oscuros
if __name__ == "__main__":
    S = sys.argv[1]; g = Globo(S, W, H, int(os.environ.get("ESC", 2)))
    if sys.argv[2] == "--tramo":
        a, b, o = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-threads", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", o], stdin=subprocess.PIPE)
        for i in range(a, b): p.stdin.write(cuadro(g, i).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    import time; L = []
    for x in sys.argv[3:]: q = time.time(); im = cuadro(g, round(float(x) * FPS)); print(x, round(time.time() - q, 2), flush=True); L.append(im)
    n = int(os.environ.get("COL", 4)); e = float(os.environ.get("RED", .42)); L = [cv2.resize(i, None, fx=e, fy=e, interpolation=3) for i in L]; L += [L[0] * 0] * (-len(L) % n); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(L[i:i + n]) for i in range(0, len(L), n)])[..., ::-1], [1, 92])
