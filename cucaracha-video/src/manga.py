"""Tinta de manga: contornos vivos, planos de gris, rayado y tramas. Coordenadas de 1080x1920."""
import numpy as np, skia, cv2
W, H = 1080, 1920
NEGRO, OSC, MED, CLA, BLA = 14, 62, 112, 186, 252
def col(v, a=1.): v = (v,) * 3 if np.isscalar(v) else v; return skia.Color(*[int(x) for x in v], int(255 * a))
def M(p): return [(W - q[0],) + tuple(q[1:]) for q in p]
def curva(pts, cerrada=False, paso=3.):
    """(x, y) suave; (x, y, 1) esquina."""
    P = [tuple(p) + (0,) * (3 - len(p)) for p in pts]; n = len(P); r = []
    Q = lambda i: P[i % n] if cerrada else P[max(0, min(n - 1, i))]
    for i in range(n if cerrada else n - 1):
        a, b, c, d = (np.array(Q(i + k)[:2], float) for k in (-1, 0, 1, 2)); ea, eb = Q(i)[2], Q(i + 1)[2]
        L = np.hypot(*(c - b)); m = max(2, int(L / paso)); t = np.linspace(0, 1, m, False)[:, None]
        t1 = (c - b) * .9 if ea else (c - a) * .5; t2 = (c - b) * .9 if eb else (d - b) * .5
        for v in (t1, t2): v *= min(1, 1.5 * L / (np.hypot(*v) + 1e-6))
        r.append((2*t**3-3*t**2+1)*b + (t**3-2*t**2+t)*t1 + (-2*t**3+3*t**2)*c + (t**3-t**2)*t2)
    if not cerrada: r.append(np.array([P[-1][:2]], float))
    return np.concatenate(r)
DEFORMA = [None]   # campo que tuerce la figura para romper la simetría
def camino(D, cerrar=True):
    D = np.asarray(D, float); D = D if DEFORMA[0] is None else DEFORMA[0](D); p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in D], cerrar); return p
def _ruido(n, sem, lon=10.):
    r = np.random.default_rng(sem); k = max(4, int(n / lon) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), r.uniform(-1, 1, k))
def semilla(D): return int(abs(D[0, 0] * 7 + D[0, 1] * 13 + D[-1, 0] * 3 + len(D)))
def trazo(c, pts, w=7., v=NEGRO, ini=0., fin=0., a=1., densa=False, var=.25, sombra=0.):
    """línea con presión: ini y fin = grosor relativo en las puntas; sombra engorda lo que mira abajo"""
    D = np.asarray(pts, float) if densa else curva(pts); n = len(D)
    if n < 3: return
    s = semilla(D); T = np.gradient(D, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-6; N = np.c_[-T[:, 1], T[:, 0]]
    D = D + N * (_ruido(n, s + 5, 16) * min(1.3, w * .12))[:, None]
    u = np.linspace(0, 1, n); g = 1 + var * _ruido(n, s, 14); g *= 1 + sombra * np.abs(N[:, 1])
    g *= np.minimum(1, ini + (1 - ini) * np.clip(u / .35, 0, 1) ** .7) * np.minimum(1, fin + (1 - fin) * np.clip((1 - u) / .45, 0, 1) ** .8)
    h = (w / 2 * g)[:, None]; c.drawPath(camino(np.r_[D + N * h, (D - N * h)[::-1]]), skia.Paint(AntiAlias=True, Color=col(v, a)))
def pinta(c, D, v, a=1., blur=0.):
    p = skia.Paint(AntiAlias=True, Color=col(v, a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawPath(D if isinstance(D, skia.Path) else camino(D), p)
def borde(c, pts, w, cerrada=True, abre=()):
    """contorno partido en trazos por las esquinas, con puntas que se pasan un poco"""
    n = len(pts); E = [i for i, p in enumerate(pts) if len(p) > 2 and p[2]]
    if not cerrada: tr = [pts]
    elif not E: tr = [list(pts[k:]) + list(pts[:k + 1]) for k in (0,)]
    else: tr = [[pts[(a + j) % n] for j in range((b - a) % n + 1 if b != a else n + 1)] for a, b in zip(E, E[1:] + E[:1])]
    for k, q in enumerate(tr):
        if k in abre: continue
        q = [tuple(p[:2]) for p in q]; D = curva(q)
        if len(D) > 12: t0, t1 = D[0] - D[5], D[-1] - D[-6]; f = lambda t: t / (np.hypot(*t) + 1e-6) * w * .7; D = np.r_[[D[0] + f(t0)], D, [D[-1] + f(t1)]]
        trazo(c, D, w, ini=.45, fin=.3, densa=True, sombra=.45, var=.32); r = np.random.default_rng(semilla(D)); n = len(D)
        for _ in range(int(n / 45) + 1 if w > 7 else 0):   # segunda pasada suelta, como de rotulador
            i = int(r.uniform(0, .75) * n); j = min(n, i + int(r.uniform(18, 60))); s = D[i:j]
            if len(s) > 10: trazo(c, s + r.uniform(-1, 1, 2) * w * .75 + np.linspace(0, 1, len(s))[:, None] * r.uniform(-1, 1, 2) * w * .6, w * .32, densa=True)
def forma(c, pts, v, w=8., sombras=(), luces=(), abre=(), halo=0):
    """plano + sombras y luces recortadas + contorno; abre = tramos sin línea"""
    D = curva(pts, True); q = camino(D)
    if halo: c.drawPath(q, skia.Paint(AntiAlias=True, Color=col(BLA), Style=skia.Paint.kStroke_Style, StrokeWidth=halo, StrokeJoin=skia.Paint.kRound_Join))
    pinta(c, q, v); c.save(); c.clipPath(q, doAntiAlias=True)
    for s in sombras: pinta(c, curva(s[0], True), s[1] if len(s) > 1 else OSC)
    for s in luces:   # la luz se deshace en plumilla por el lado de la sombra
        L = curva(s[0], True); pinta(c, L, s[1] if len(s) > 1 else CLA); m = L.mean(0); r = np.random.default_rng(semilla(L)); d = np.hypot(*np.ptp(L, axis=0)); paso = 3 if d > 60 else 5
        if d < 34: continue
        for k in range(0, len(L), paso):
            q = L[k]; e = q - m; z = np.hypot(*e) + 1e-6
            if (e[0] * .35 + e[1] * .94) / z > -.35: q = q + e / z * 3; trazo(c, [q, q - e * .3 + r.uniform(-2, 2, 2), q - e * r.uniform(.3, .85)], r.uniform(3.5, 7), v, ini=1, var=.1)
    c.restore()
    if w: borde(c, pts, w, True, abre)
def peine(c, a, b, n, w=4., v=NEGRO, sem=0, corta=.35):
    """n trazos cortos entre la guía a (raíz) y la guía b (punta)"""
    A, B = curva(a), curva(b); r = np.random.default_rng(sem + int(A[0, 0]))
    for k in range(n):
        u = (k + r.uniform(.2, .8)) / n; p = A[int(u * (len(A) - 1))]; q = B[int(u * (len(B) - 1))]; q = p + (q - p) * (1 - r.uniform(0, corta))
        m = (p + q) / 2 + np.array([-(q - p)[1], (q - p)[0]]) * r.uniform(-.04, .09); trazo(c, [p, m, q], w * r.uniform(.7, 1.25), v, ini=.8, fin=0.)
def ova(x, y, a, b=None):
    u = np.linspace(0, 2 * np.pi, 41)[:-1]; return np.c_[x + a * np.cos(u), y + (a if b is None else b) * np.sin(u)]
def nube(sem, esc=1., oct=4):
    r = np.random.default_rng(sem); o = np.zeros((H, W), np.float32)
    for k in range(oct): n = int(4 * 2 ** k / esc) + 2; o += cv2.resize(r.random((int(n * H / W) + 2, n)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / 2 ** k
    return (o - o.min()) / (o.max() - o.min())
def puntos(dens, paso=9., ang=45):
    """trama de puntos: dens (H, W) en 0..1 -> máscara de tinta 2x"""
    y, x = np.mgrid[0:H * 2, 0:W * 2] / 2.; a = np.radians(ang); u, v = (x * np.cos(a) + y * np.sin(a)) / paso, (-x * np.sin(a) + y * np.cos(a)) / paso
    f = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + .5; d = cv2.resize(dens.astype(np.float32), (W * 2, H * 2)); return np.clip((f - (1 - d)) * 7 + .5, 0, 1) * (d > .01)
def trama_x(dens, sem=1, paso=7.):
    """trama sucia en X: cuadrícula cruzada, comida por ruido"""
    y, x = np.mgrid[0:H * 2, 0:W * 2] / 2.; l = np.minimum(np.abs(((x + y) / paso) % 1 - .5), np.abs(((x - y) / paso) % 1 - .5)) * 2
    r = np.random.default_rng(sem); g = cv2.GaussianBlur(cv2.resize(r.random((H, W)).astype(np.float32), (W * 2, H * 2)), (0, 0), 1.6); g = (g - g.min()) / (g.max() - g.min()); d = cv2.resize(dens.astype(np.float32), (W * 2, H * 2))
    return np.clip((d * 1.25 - l * .55 - g * .75 + .12) * 6, 0, 1) * (d > .02)
def tinta_mascara(c, m, v=NEGRO, a=1.):
    b = np.zeros(m.shape + (4,), np.uint8); A = (m * 255 * a).astype(np.uint8); b[..., 3] = A
    for k in range(3): b[..., k] = (A.astype(int) * v // 255)
    c.drawImageRect(skia.Image.fromarray(np.ascontiguousarray(b), skia.kRGBA_8888_ColorType), skia.Rect(0, 0, W, H), skia.SamplingOptions(skia.FilterMode.kLinear))
