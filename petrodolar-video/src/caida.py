"""Un país levantado cae: baja acelerando, levanta polvo por todo su borde y la cámara tiembla un instante. Todo junto dura menos de 1 s."""
import math, numpy as np, shapely, geo, capas
from functools import lru_cache
def cae(t, ta, d=.20): return 1 - min(1., max(0., (t - ta + d) / d)) ** 2.4      # 1 = arriba, 0 = en el suelo justo en ta
def tiembla(t, golpes):
    """desplazamiento de la cámara en fracción del ancho; dura menos de medio segundo"""
    x = y = 0.
    for ta, f in golpes:
        q = t - ta
        if 0 <= q < .45: a = f * .013 * math.exp(-q * 5) * (1 - q / .45); x += a * math.sin(q * 71 + 1.1); y += a * math.cos(q * 83)
    return x, y
@lru_cache(None)
def borde(quien, n, semilla):
    """puntos repartidos por el contorno exterior y su dirección hacia fuera, en mercator"""
    Z = capas.zonas(); P = geo.countries(); g = shapely.union_all([shapely.make_valid((Z.get(c) or P[c])[3]).buffer(2e-5) for c in quien]).buffer(-1e-5); pz = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon"]; m = max(q.area for q in pz); pz = [q for q in pz if q.area > m * .012]; T = sum(q.exterior.length for q in pz); r = np.random.default_rng(semilla); o = []
    for q in pz:
        c = np.array(shapely.geometry.polygon.orient(q).exterior.simplify(1e-5).coords); d = np.diff(c, axis=0); l = np.hypot(*d.T); s = np.r_[0, np.cumsum(l)]; k = max(3, round(n * q.exterior.length / T)); u = (np.arange(k) + r.uniform(.1, .9, k)) / k * s[-1]; i = np.clip(np.searchsorted(s, u, "right") - 1, 0, len(l) - 1); e = d[i] / np.maximum(l[i], 1e-12)[:, None]; o.append(np.c_[c[i] + e * (u - s[i])[:, None], e[:, 1], -e[:, 0]])
    return np.vstack(o)
def polvo(f, t, ta, quien, f_=1.35, dura=.95):
    """nubes bajas que salen del borde al tocar suelo, se frenan y se deshacen"""
    q = t - ta
    if not 0 <= q < dura: return
    w = f.v.w; h = q / dura; av = 1 - math.exp(-q * 8.5); sale = min(1., q / .035); L = []
    for n, sem, largo, tam, crece, fuerza in ((240, 3, .085, .050, .125, .62), (170, 5, .035, .062, .085, .58), (220, 7, .135, .007, .007, .95)):
        B = borde(quien, n, sem); r = np.random.default_rng(sem + 50); m = len(B); a, b, c, s = r.uniform(.35, 1.25, m), r.normal(0, .35, (m, 2)), r.uniform(.7, 1.3, m), r.uniform(0, 1, m); x = B[:, 0] + (B[:, 2] + b[:, 0]) * largo * a * av * w; y = B[:, 1] + (B[:, 3] + b[:, 1]) * largo * a * av * w
        lo, la = geo.inv(x, y); al = np.minimum(1, f_ * fuerza * sale * np.clip(1 - h * (.8 + .5 * s), 0, 1) ** 1.6); L.append(np.c_[lo, la, 360 * w * (.004 + .010 * av * a), 360 * w * (tam + crece * av) * c, al, .80 + .35 * r.uniform(0, 1, m), s])
    f.aire.append(("nubes", np.vstack(L), (.98, .87, .70)))
