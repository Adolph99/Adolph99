"""render.py hoja salida.jpg t … | tramo salida.mp4 f0 f1     ESC=.5 versión ligera, ESC=1 final; FPS, SUB = pasadas por fotograma (suavizado y desenfoque)"""
import os, sys, math, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
from globo import Globo, Vista, vec, exagera; import escenas as X; from escenas import D
ESC = float(os.environ.get("ESC", .5)); FPS = int(os.environ.get("FPS", 30)); SUB = int(os.environ.get("SUB", 4)); W, H = round(1080 * ESC), round(1920 * ESC)
_F = {}
def fuente(p, s): return _F.setdefault((p, s), ImageFont.truetype(f"{X.RAIZ}/public/fonts/barlow-condensed-latin-{p}-normal.ttf", max(6, round(s * ESC))))
def sm(a, b, x): u = min(1, max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
_T = {}
def texto(s, p, tam, esp=0., mono=False):
    """alfa del texto (y de su sombra) recortado; esp = espacio entre letras"""
    k = s, p, tam, esp, mono
    if k in _T: return _T[k]
    f = fuente(p, tam); a = [f.getlength(c) for c in s]; d = max(f.getlength(c) for c in "0123456789")
    if mono: a = [d if c.isdigit() else q for c, q in zip(s, a)]
    e = esp * tam * ESC; m = round(26 * ESC) + 2; an = f.getlength(s) if not (esp or mono) else sum(a) + e * (len(s) - 1); im = Image.new("L", (int(an) + 2 * m + 2, int(tam * ESC * 1.3) + 2 * m)); g = ImageDraw.Draw(im); x = m; y = m + tam * ESC
    if not (esp or mono): g.text((x, y), s, 255, f, "ls")
    else:
        for c, q in zip(s, a): g.text((x + (q - f.getlength(c)) / 2, y), c, 255, f, "ls"); x += q + e
    t = np.asarray(im, np.float32) / 255; so = np.clip(cv2.GaussianBlur(t, (0, 0), 7 * ESC) * 1.3 + cv2.GaussianBlur(t, (0, 0), 2.2 * ESC) * .7, 0, 1); _T[k] = t, so, an, m, y
    if len(_T) > 400: _T.pop(next(iter(_T)))
    return _T.get(k, (t, so, an, m, y))
def pega(im, s, x, y, tam, p=600, al=1., col=(1, 1, 1), anc="c", esp=0., mono=False, som=.62):
    """texto con la línea base en (x, y) en unidades de 1080; posición con subpíxel"""
    if al <= .003: return 0
    t, so, an, m, by = texto(s, p, tam, esp, mono); X0 = x * ESC - (an / 2 if anc == "c" else an if anc == "d" else 0) - m; Y0 = y * ESC - by; ix, iy = int(np.floor(X0)), int(np.floor(Y0)); M = np.float32([[1, 0, X0 - ix], [0, 1, Y0 - iy]]); h, w = t.shape
    t, so = (cv2.warpAffine(q, M, (w + 1, h + 1)) for q in (t, so)); a, b, c, d = max(ix, 0), max(iy, 0), min(ix + w + 1, W), min(iy + h + 1, H)
    if c <= a or d <= b: return an / ESC
    z = im[b:d, a:c]; q = lambda r: (r[b - iy:d - iy, a - ix:c - ix] * al)[..., None]; z *= 1 - som * q(so); z += (np.array(col, np.float32) - z) * q(t); return an / ESC
AMB = np.array([1., .80, .36], np.float32)
def ruta(im, v, n, u, al):
    r = np.array(X.U[n]["ruta"]); ex = exagera(v.ancho) / 6371000; P = np.array([vec(a, b, 1 + z * ex) for a, b, z in r]); q, _ = v.pantalla(P, W); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = L[-1] * u
    if t < 1: return
    paso, hueco = 19 * ESC, 13 * ESC; m = np.zeros((H, W), np.float32); at = lambda s: (np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])); S = 16; x = 0
    c = np.zeros((H, W), np.uint8)
    while x < t:
        s = np.linspace(x, min(x + paso, t), 8); p = np.stack(at(s), 1); cv2.polylines(c, [np.round(p * S).astype(np.int32)], False, 255, max(1, round(6.5 * ESC)), cv2.LINE_AA, 4); x += paso + hueco
    hx, hy = at(t); cv2.circle(c, (round(hx * S), round(hy * S)), round(11 * ESC * S), 255, -1, cv2.LINE_AA, 4); m = c.astype(np.float32) / 255
    g = cv2.GaussianBlur(m, (0, 0), 11 * ESC); so = cv2.GaussianBlur(m, (0, 0), 4 * ESC); im *= 1 - (.55 * np.clip(so * 1.5, 0, 1) * al)[..., None]; im += (g * 1.1 * al)[..., None] * AMB * .5; im += (AMB - im) * (m * al)[..., None]
def rotulos(im, t, v):
    # sombra suave arriba y abajo para que se lean los textos sobre tierra clara
    y = np.arange(H, dtype=np.float32) / H; im *= (1 - .50 * np.clip(1 - y / .27, 0, 1) ** 1.2 - .34 * np.clip((y - .66) / .16, 0, 1) * np.clip((1.02 - y) / .20, 0, 1))[:, None, None]
    for n, a, b, c in X.RUTAS:
        if a < t < c: ruta(im, v, n, sm(a, b, t), 1 - sm(c - .35, c, t))
    for s, lo, la, a, b, tipo, an in X.SITIOS:
        if a < t < b:
            q, vis = v.pantalla(np.array([vec(lo, la)]), W); x, y_ = q[0] / ESC; al = sm(a, a + .45, t) * (1 - sm(b - .35, b, t))
            if tipo == "g": pega(im, s, x, y_, 46, 600, al * .95, esp=.20)
            else:
                m = np.zeros((H, W), np.uint8); [cv2.circle(m, (round(x * ESC * 16), round(y_ * ESC * 16)), round(r * ESC * 16), k, -1, cv2.LINE_AA, 4) for r, k in ((13, 90), (8, 255))]; im += (1 - im) * (m.astype(np.float32) / 255 * al)[..., None]
                if an == "b": pega(im, s, x, y_ + 62, 44, 600, al)
                else: pega(im, s, x + (24 if an == "d" else -24), y_ + 14, 44, 600, al, anc="i" if an == "d" else "d")
    if 35.6 < t < 37.7:      # señala el charco
        q, _ = v.pantalla(np.array([vec(142.42, 11.37, 1 - 10700 * exagera(v.ancho) / 6371000)]), W); al = sm(35.6, 36.1, t) * (1 - sm(37.35, 37.65, t)); m = np.zeros((H, W), np.uint8); ra = 235 * (140 / v.ancho) ** .5 * (1 + .25 * (1 - sm(35.6, 36.3, t))) * ESC
        cv2.ellipse(m, (round(q[0, 0] * 16), round(q[0, 1] * 16)), (round(ra * 16), round(ra * .42 * 16)), 0, 0, 360, 255, max(1, round(5 * ESC)), cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; g = cv2.GaussianBlur(m, (0, 0), 9 * ESC); im += (g * .5 * al)[..., None] * AMB; im += (AMB - im) * (m * al)[..., None]
    # contador y agua que queda
    n = X.nivel(t); r = round(-n); r = r if r < 400 else round(r / 10) * 10; num = ("−" if r else "") + (f"{r:,}".replace(",", ".")); al = 1.
    pega(im, "NIVEL DEL MAR", 540, 236, 34, 600, .86 * al, esp=.16); w = pega(im, num + " m", 540, 356, 132, 700, al, mono=True)
    f = X.queda(n); x0, x1, y0, h = 300, 780, 392, 12; bar = np.zeros((H, W), np.float32); yy, xx = np.mgrid[round((y0 - 6) * ESC):round((y0 + h + 6) * ESC), round((x0 - 10) * ESC):round((x1 + 10) * ESC)]; px, py = (xx + .5) / ESC, (yy + .5) / ESC
    def barra(a, b): return np.clip((h / 2 - np.hypot(px - np.clip(px, a + h / 2, max(b - h / 2, a + h / 2)), py - y0 - h / 2)) * ESC + .5, 0, 1)
    z = im[yy[0, 0]:yy[-1, 0] + 1, xx[0, 0]:xx[0, -1] + 1]; b = barra(x0, x1); z += (1 - z) * (b * .30)[..., None]
    if f > .0004: z += (np.array([.30, .72, .96], np.float32) - z) * (barra(x0, x0 + max(h, (x1 - x0) * f)))[..., None]
    pc = f * 100; s = "100" if pc > 99.95 else f"{pc:.0f}" if pc >= 1.5 else f"{pc:.1f}".replace(".", ",") if pc >= .05 else "0"; s = "99" if s == "100" and n < -1 else s; pega(im, ("Casi no queda agua" if s in ("0",) or pc < .1 else f"Queda el {s} % del agua"), 540, 446, 38, 600, .95)
    for a, b, g, p in X.TEXTOS:
        if a < t < b:
            al = sm(a, a + .4, t) * (1 - sm(b - .35, b, t)); dy = 14 * (1 - sm(a, a + .5, t))
            if "|" in g: [pega(im, q, 540, 1400 + i * 124 + dy, 122, 700, al) for i, q in enumerate(g.split("|"))]
            else:
                L = [g]
                if len(g) > 27: c = g.split(); k = min(range(1, len(c)), key=lambda i: abs(len(" ".join(c[:i])) - len(" ".join(c[i:])))); L = [" ".join(c[:k]), " ".join(c[k:])]
                y0_ = 1430 - (len(L) - 1) * 38 + dy; [pega(im, q, 540, y0_ + i * 78, 76, 700, al) for i, q in enumerate(L)]
                if p: pega(im, p, 540, y0_ + (len(L) - 1) * 78 + 60, 44, 500, al * sm(a + .3, a + .8, t), col=(1, .90, .66))
JIT = [(.125, .375), (-.375, .125), (.375, -.125), (-.125, -.375)]
def cuadro(G, t):
    ac = 0; a, b = X.camara(t - .25 / FPS), X.camara(t + .25 / FPS); px = max(np.linalg.norm(vec(*a[:2]) - vec(*b[:2])) * 6371 / a[2] * W, abs(math.log(a[2] / b[2])) * H / 2); SU = SUB if SUB == 1 else int(np.clip(px / 2.5, SUB, 14))   # más pasadas cuanto más rápido va
    for i in range(SU):
        ts = t + ((i + .5) / SU - .5) * .5 / FPS; lo, la, w, inc = X.camara(ts); v = Vista(lo, la, w, inc, 0, dy=0.02); jx, jy = JIT[i % 4] if SU > 1 else (0, 0); J = np.eye(4); J[0, 3], J[1, 3] = jx * 2 / W, jy * 2 / H; v.M = J @ v.M
        ac = ac + G.dibuja(v, X.nivel(ts), mojado=max(12, -X.nivel(ts) * .16))
    im = np.ascontiguousarray(ac / SU); lo, la, w, inc = X.camara(t); v = Vista(lo, la, w, inc, 0, dy=0.02); im = np.clip(im, 0, 1.2); rotulos(im, t % D, v)
    rng = np.random.default_rng(int(t * FPS)); im += (rng.random((H, W, 1), np.float32) - .5) / 255; return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__":
    G = Globo(W, H); m, a = sys.argv[1], sys.argv[2:]
    if m == "hoja":
        I = [cuadro(G, float(t)) for t in a[1:]]; n = min(6, len(I)); I += [I[0] * 0] * (-len(I) % n); cv2.imwrite(a[0], np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)])[..., ::-1])
    else:
        f0, f1 = int(a[1]), int(a[2]); t0 = time.time(); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", a[0]], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(G, n / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print(a[0], f1 - f0, f"{time.time() - t0:.0f}s", flush=True)
