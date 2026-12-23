"""Dibujo a tinta: líneas de grosor variable, planos de color, tramas rayadas y cabezas esféricas con banderas."""
import math, os, functools, numpy as np, skia, cv2, shapely
from shapely import affinity
AQ = os.path.dirname(os.path.abspath(__file__)); TINTA = (22, 17, 24)
def rgb(c, a=1.): return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(255 * max(0, min(1, a))))
def mezcla(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def curva(pts, cerrada=False, paso=5.):
    """puntos (x, y) = paso suave; (x, y, 1) = esquina. Devuelve la línea densa."""
    P = [tuple(p) + (0,) * (3 - len(p)) for p in pts]; n = len(P); r = []; Q = lambda i: P[i % n] if cerrada else P[max(0, min(n - 1, i))]
    for i in range(n if cerrada else n - 1):
        a, b, c, d = (np.array(Q(i + k)[:2], float) for k in (-1, 0, 1, 2)); ea, eb = Q(i)[2], Q(i + 1)[2]; m = max(2, int(np.hypot(*(c - b)) / paso))
        if ea and eb: t = np.linspace(0, 1, m, False)[:, None]; r.append(b + (c - b) * t); continue
        if ea: a = b - (c - b) * .35 if eb else 2 * b - c + (d - c) * .3
        if eb: d = c + (c - b) * .35 if ea else 2 * c - b + (a - b) * .3
        t = np.linspace(0, 1, m, False)[:, None]; k = .5; t1, t2 = (c - a) * k, (d - b) * k; L = np.hypot(*(c - b)); t1 *= min(1, 1.6 * L / (np.hypot(*t1) + 1e-6)); t2 *= min(1, 1.6 * L / (np.hypot(*t2) + 1e-6))
        r.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * t1 + (-2 * t ** 3 + 3 * t ** 2) * c + (t ** 3 - t ** 2) * t2)
    if not cerrada: r.append(np.array([P[-1][:2]], float))
    return np.concatenate(r)
def camino(D, cerrado=True): p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in D], cerrado); return p
def _ruido(n, sem, lon=9.):
    r = np.random.default_rng(sem); k = max(4, int(n / lon) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), r.uniform(-1, 1, k))
def trazo(c, pts, w=7., col=TINTA, a=1., ini=.0, fin=.0, cerrada=False, densa=False, sem=None, var=.22):
    """línea de tinta; ini y fin = grosor relativo en las puntas"""
    D = np.asarray(pts, float) if densa else curva(pts, cerrada); n = len(D)
    if n < 2: return
    sem = int(abs(D[0, 0] * 7 + D[0, 1] * 13 + n)) if sem is None else sem; T = np.gradient(D, axis=0) if not cerrada else (np.roll(D, -1, 0) - np.roll(D, 1, 0)); T /= np.hypot(*T.T)[:, None] + 1e-6; N = np.c_[-T[:, 1], T[:, 0]]
    u = np.linspace(0, 1, n); g = 1 + var * _ruido(n, sem, 12)
    if cerrada: g *= 1 + .34 * np.clip(np.abs(N[:, 0] * .5 + N[:, 1] * .86), 0, 1) - .1
    else: g *= np.minimum(1, ini + (1 - ini) * np.clip(u / .35, 0, 1) ** .7) * np.minimum(1, fin + (1 - fin) * np.clip((1 - u) / .45, 0, 1) ** .8)
    h = (w / 2 * g)[:, None]; p = skia.Paint(AntiAlias=True, Color=rgb(col, a)); q = skia.Path()
    if cerrada:
        E, I = D + N * h, D - N * h
        for i in range(0, n): j = (i + 1) % n; q.addPoly([skia.Point(*map(float, v)) for v in (E[i], E[j], I[j], I[i])], True)
        q = skia.Path(); q.addPoly([skia.Point(*map(float, v)) for v in E], True); q.addPoly([skia.Point(*map(float, v)) for v in I], True); q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q, p); return
    q.addPoly([skia.Point(*map(float, v)) for v in np.r_[D + N * h, (D - N * h)[::-1]]], True); c.drawPath(q, p)
def raya(c, zona, ang=60, sep=13., w=4., col=TINTA, a=1., corta=.35, sem=1, dens=1.):
    """trama de rayas a mano: nace gruesa en un borde de la zona y muere afinada"""
    g = shapely.make_valid(shapely.Polygon(curva(zona, True, 9.))); r = np.random.default_rng(sem); R = affinity.rotate(g, -ang, origin=(0, 0)); x0, y0, x1, y1 = R.bounds; y = y0 + sep * .5
    while y < y1:
        for s in getattr(R.intersection(shapely.LineString([(x0 - 5, y), (x1 + 5, y + r.uniform(-2, 2))])), "geoms", [R.intersection(shapely.LineString([(x0 - 5, y), (x1 + 5, y)]))]):
            if s.is_empty or s.geom_type != "LineString" or s.length < 6 or r.random() > dens: continue
            q = np.array(affinity.rotate(s, ang, origin=(0, 0)).coords); e = q[0] + (q[-1] - q[0]) * (1 - r.uniform(0, corta)); trazo(c, [q[0], (q[0] + e) / 2 + r.uniform(-1.5, 1.5, 2), e], w * r.uniform(.7, 1.15), col, a, .75, 0.)
        y += sep * r.uniform(.78, 1.25)
def lineal(p0, p1, cs, pos=None): return skia.GradientShader.MakeLinear([skia.Point(*map(float, p0)), skia.Point(*map(float, p1))], [rgb(q[:3], q[3] if len(q) > 3 else 1) for q in cs], pos)
def radial(p, r, cs, pos=None): return skia.GradientShader.MakeRadial(skia.Point(*map(float, p)), float(r), [rgb(q[:3], q[3] if len(q) > 3 else 1) for q in cs], pos)
def pinta(c, D, col=None, sh=None, a=1., modo=None, blur=0.):
    p = skia.Paint(AntiAlias=True); 
    if sh is not None: p.setShader(sh); p.setAlphaf(a)
    else: p.setColor(rgb(col, a))
    if modo: p.setBlendMode(modo)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawPath(D if isinstance(D, skia.Path) else camino(D), p)
MULT, SUMA, PANT = skia.BlendMode.kMultiply, skia.BlendMode.kPlus, skia.BlendMode.kScreen
def forma(c, pts, col, w=8., sombras=(), rayas=(), sh=None, dentro=None, borde=TINTA):
    """figura entintada: color plano, sombras recortadas, tramas y contorno de grosor variable"""
    D = curva(pts, True); P = camino(D); pinta(c, P, col, sh); c.save(); c.clipPath(P, doAntiAlias=True)
    for q in sombras:
        z, k = q[0], q[1]; pinta(c, curva(z, True), k[:3], a=k[3] if len(k) > 3 else 1., modo=q[2] if len(q) > 2 else None)
    for q in rayas: raya(c, q[0], **q[1])
    if dentro: dentro(c)
    c.restore()
    if w: trazo(c, D, w, borde, cerrada=True, densa=True)
def elipse(cx, cy, a, b, rot=0., n=60): t = np.linspace(0, 2 * np.pi, n, False); x, y = a * np.cos(t), b * np.sin(t); r = math.radians(rot); return np.c_[cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)]

# ---------- cabezas ----------
def _bandera(n): return cv2.imread(f"{AQ}/../public/flags/{n}.png")[..., ::-1].astype(np.float32)
@functools.lru_cache(None)
def esfera(tex, giro=0., cab=0., luz=(-.52, -.62, .59), frio=(.56, .50, .68), hondo=(.33, .28, .46), R=560):
    """bola con la bandera (o el globo) envuelta y sombreada en planos, como un dibujo"""
    s = 2 * R + 8; y, x = np.mgrid[:s, :s].astype(np.float32); x = (x - s / 2 + .5) / R; y = (y - s / 2 + .5) / R; r2 = x * x + y * y; z = np.sqrt(np.clip(1 - r2, 0, 1)); k = np.sqrt(np.maximum(r2, 1)); x, y = x / k, y / k
    g, h = math.radians(giro), math.radians(cab); y1, z1 = y * math.cos(h) - z * math.sin(h), y * math.sin(h) + z * math.cos(h); x2, z2 = x * math.cos(g) - z1 * math.sin(g), x * math.sin(g) + z1 * math.cos(g)
    lon, lat = np.arctan2(x2, z2), np.arcsin(np.clip(y1, -1, 1))
    if tex == "latam":
        T = cv2.imread(f"{AQ}/../public/globo_latam.png")[..., ::-1].astype(np.float32); m = cv2.remap(T, ((lon / (2 * np.pi) + .5) * T.shape[1] - .5).astype(np.float32), ((lat / np.pi + .5) * T.shape[0] - .5).astype(np.float32), cv2.INTER_AREA if 0 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        T = _bandera(tex); u = lon / np.pi * (1.0 if tex != "eu" else 1.25) + .5; v = lat / np.pi * (1.02 if tex != "eu" else 1.12) + .5
        if tex == "cn": u, v = lon / np.pi * .74 + .30, lat / np.pi * .86 + .43      # las estrellas quedan en la frente
        m = cv2.remap(T, (u * T.shape[1] - .5).astype(np.float32), (v * T.shape[0] - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    m = m / 255; m = m * .93 + .03; rn = np.random.default_rng(5); n = cv2.GaussianBlur(rn.normal(size=(s, s)).astype(np.float32), (0, 0), 26); n = n / n.std() * .030; L = np.array(luz) / np.linalg.norm(luz); d = x * L[0] + y * L[1] + z * L[2] + n
    e = lambda a, w=.012: np.clip((d - a) / w + .5, 0, 1)[..., None]; som = np.array(hondo) + (np.array(frio) - np.array(hondo)) * e(-.12); som = som + (1 - som) * e(.24); m = m * som; m = m + (1 - m) * .16 * np.clip((d - .55) / .45, 0, 1)[..., None]; gr = cv2.GaussianBlur(rn.normal(size=(s, s)).astype(np.float32), (0, 0), 1.2); m = m * (1 + gr[..., None] * .05)
    a = np.clip((1 - np.sqrt(r2)) * R + .5, 0, 1); o = np.dstack([np.clip(m, 0, 1) * a[..., None], a]); return skia.Image.fromarray((o * 255).astype(np.uint8).copy(), colorType=skia.kRGBA_8888_ColorType)
def bola(c, r, tex, giro=0., cab=0., w=.055, brillo=1., rayas=True, **k):
    """cabeza centrada en (0, 0) con radio r"""
    im = esfera(tex, giro, cab, **k); q = r * im.width() / (im.width() - 8); c.drawImageRect(im, skia.Rect(-q, -q, q, q), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.save(); c.clipPath(camino(elipse(0, 0, r, r)), doAntiAlias=True); L = np.array(k.get("luz", (-.52, -.62, .59)))[:2]; an = math.atan2(-L[1], -L[0]); rn = np.random.default_rng(3)
    if rayas:
        for i in range(30):      # rayado curvo que sigue el borde de la sombra
            t = an + (i - 14.5) * .068 + rn.uniform(-.012, .012); a0, a1 = 1.0, .74 + rn.uniform(-.05, .09) + .10 * abs(i - 14.5) / 15
            trazo(c, [(math.cos(t + (1 - q_) * .20) * r * q_, math.sin(t + (1 - q_) * .20) * r * q_) for q_ in np.linspace(a0, a1, 5)], r * .020, a=.80, ini=.9, fin=0.)
    if brillo:
        b = an + math.pi; pinta(c, elipse(math.cos(b) * r * .66, math.sin(b) * r * .66, r * .20, r * .075, math.degrees(b) + 90), (255, 255, 255), a=.62 * brillo); pinta(c, elipse(math.cos(b + .42) * r * .70, math.sin(b + .42) * r * .70, r * .045, r * .032, 0), (255, 255, 255), a=.6 * brillo)
    c.restore(); trazo(c, elipse(0, 0, r, r, n=220), r * w * 1.15, cerrada=True, densa=True, sem=int(r) % 7)
