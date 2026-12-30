"""Un país levantado cae: polvo alrededor de su contorno y un temblor breve de cámara. CAIDAS = (segundo en que toca el suelo, quiénes)."""
import math, os, json, numpy as np, cv2
from PIL import Image
import geo
_W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "publicar", "palabras.json"))); _p = lambda w: next(t for q, t in _W if w in q.lower())
CAIDAS = [(_p("alemania") + 1.12, "ALE")]      # Alemania cae sobre el Caspio: una sola vez en todo el vídeo
GOLPES = [_p("ninguno.") + .12, _p("cerraron") + .30]      # solo temblor, sin polvo
DUR = 1.5; TAR = .36
def baja(t, t0):
    """1 mientras está arriba; cae acelerando y llega a 0 en t0"""
    u = min(1., max(0., (t - t0 + TAR) / TAR)); return 1 - u * u
def temblor(t):
    x = y = 0.
    for t0, r in [(c, 1.) for c, _ in CAIDAS] + [(c, .7) for c in GOLPES]:
        d = t - t0
        if 0 <= d < .6: a = r * .0052 * math.exp(-d * 6.5) * (1 - d / .6); x += a * .7 * math.sin(d * 58); y += a * math.cos(d * 47)
    return x, y
def _ruido(n=512):
    g = np.random.default_rng(7); r = np.zeros((n, n), np.float32)
    for k, a in ((6, 1.), (13, .6), (28, .38), (60, .22)): r += a * np.tile(cv2.resize(np.pad(g.random((k, k)).astype(np.float32), (0, 1), "wrap"), (n, n), interpolation=cv2.INTER_CUBIC), (1, 1))
    return (r - r.min()) / np.ptp(r)
RU = _ruido(); _m = {}
def _base(e, i, w):
    if i not in _m:
        g = [e.geom(q, 2) for q in CAIDAS[i][1].split()]; b = np.array([q.bounds for q in g]); m = .15 * w; x0, y0, x1, y1 = b[:, 0].min() - m, b[:, 1].min() - m, b[:, 2].max() + m, b[:, 3].max() + m; s = 340 / max(x1 - x0, y1 - y0); W, H = int((x1 - x0) * s), int((y1 - y0) * s); M = np.zeros((H, W), np.uint8)
        for q in g: cv2.fillPoly(M, [np.int32((r - [x0, y0]) * s) for r in e.rings(q)], 255)
        D = cv2.distanceTransform(255 - M, cv2.DIST_L2, 5) / (s * w); _m[i] = (x0, y0, x1, y1, D.astype(np.float32), cv2.GaussianBlur(M, (0, 0), 3).astype(np.float32) / 255, s * w)
    return _m[i]
def polvo(f, t, cam):
    for i, (t0, _) in enumerate(CAIDAS):
        d = t - t0
        if not 0 < d < DUR: continue
        x0, y0, x1, y1, D, M, px = _base(f.e, i, cam.at(t0).w)
        def mk():
            u = d / DUR; H, W = D.shape; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); z = 512 / (px * .42) / (1 + .45 * u)      # el humo se abre al crecer
            cx, cy = W / 2, H / 2; RM = lambda a, b: cv2.remap(RU, a.astype(np.float32), b.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); n = RM((X - cx) * z + 256 + 9 * d, (Y - cy) * z + 256 - 14 * d); n2 = RM((X - cx) * z * 2.3 + 90, (Y - cy) * z * 2.3 + 40 - 26 * d); q = .65 * n + .35 * n2
            r = .062 * (1 - math.exp(-d * 3.6)) * (.45 + 1.1 * n); an = .016 + .034 * u; a = np.where(D > r, np.exp(-((D - r) / an) ** 2), np.exp(-((D - r) / (an * 2.2)) ** 2)); a *= 1 - .72 * M
            a *= np.clip((q - .26 - .26 * u) * 2.6, 0, 1) * min(1, d / .07) * (1 - u) ** 1.35; k = np.clip(q * 1.25 - .1, 0, 1)[..., None]; C = np.array([.50, .41, .31]) * (1 - k) + np.array([.93, .84, .69]) * k
            return Image.fromarray((np.dstack([C, np.clip(a * .86, 0, 1)]) * 255).astype(np.uint8), "RGBA")
        lo, la = geo.inv((x0 + x1) / 2, (y0 + y1) / 2); f.spr(f.e.img(("polvo", i, round(d * 1000)), mk), float(lo), float(la), (y1 - y0) / f.v.w, 1., 0)
