"""Geometrías propias: Paratetis, fondo del Caspio (GEBCO), mar Negro, Alemania a escala sobre el Caspio, ríos y lagos (Natural Earth)."""
import os, math, pickle, json, numpy as np, shapely, cv2
from shapely.geometry import shape
import geo
from datos import alturas
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "")
M = lambda a: np.c_[geo.mx(np.array(a)[:, 0]), geo.my(np.array(a)[:, 1])]
PBOX, FBOX = (5, 34, 75, 56), (46, 36, 56, 48)      # lon0, lat0, lon1, lat1
CEN = (51.0, 41.9); FONDO = 1.025
def _caja(b): return float(geo.mx(b[0])), float(geo.my(b[3])), float(geo.mx(b[2])), float(geo.my(b[1]))
def _rej(a, b, W, H):
    """de rejilla lon/lat (fila 0 = norte) a rejilla mercator de la misma caja"""
    x0, y0, x1, y1 = _caja(b); la = geo.inv(0, y0 + (np.arange(H) + .5) / H * (y1 - y0))[1]; fy = (b[3] - la) / (b[3] - b[1]) * a.shape[0] - .5; fx = (np.arange(W) + .5) / W * a.shape[1] - .5
    return cv2.remap(a.astype(np.float32), np.broadcast_to(fx.astype(np.float32), (H, W)).copy(), np.broadcast_to(fy.astype(np.float32)[:, None], (H, W)).copy(), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def _mask(g, b, W, H):
    x0, y0, x1, y1 = _caja(b); m = np.zeros((H, W), np.uint8)
    for q in getattr(g, "geoms", [g]): cv2.fillPoly(m, [np.round((np.array(r.coords)[:, :2] - [x0, y0]) / [x1 - x0, y1 - y0] * [W, H] * 16).astype(np.int32) for r in (q.exterior, *q.interiors)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255
def fondo():
    """(profundidad en km bajo el nivel del Caspio, máscara del lago) en rejilla mercator"""
    p = f"{geo.CACHE}/fondo3.npy"
    if os.path.exists(p): return np.load(p)
    W, H = 1400, 2160; a = _rej(alturas(46, 36, 56, 48, 1200, 1440), FBOX, W, H); m = _mask(geo.countries()["_CAS"][1], FBOX, W, H); d = np.clip(-28.5 - a, 0, None) / 1000
    b = (m > .5).astype(np.uint8); dist = cv2.distanceTransform(b, cv2.DIST_L2, 5); d = cv2.GaussianBlur(d, (0, 0), 7.) * np.clip(dist / 7, 0, 1); d = np.where(b, np.maximum(d, .0004 * np.clip(dist / 3, 0, 1)), 0)
    r = np.stack([d, cv2.GaussianBlur(m, (0, 0), 1.2)], -1).astype(np.float32); np.save(p, r); return r
def hondo():
    """lon, lat del punto más profundo y profundidad en km"""
    d = fondo()[..., 0]; j, i = np.unravel_index(np.argmax(d), d.shape); x0, y0, x1, y1 = _caja(FBOX); lo, la = geo.inv(x0 + (i + .5) / d.shape[1] * (x1 - x0), y0 + (j + .5) / d.shape[0] * (y1 - y0)); return float(lo), float(la), float(d[j, i])
def seca(km2=24000):
    """profundidad (km) por debajo de la cual queda seca esa superficie: 24.000 km² perdidos desde los noventa"""
    f = fondo(); d, m = f[..., 0], f[..., 1] > .5; H, W = d.shape; x0, y0, x1, y1 = _caja(FBOX); la = geo.inv(0, y0 + (np.arange(H) + .5) / H * (y1 - y0))[1]; px = (40075 * (x1 - x0) / W * np.cos(np.radians(la))) ** 2
    A = np.broadcast_to(px[:, None], d.shape)[m]; v = d[m]; o = np.argsort(v); c = np.cumsum(A[o]); return float(v[o][np.searchsorted(c, km2)]), float(c[-1])
# envolvente aproximada del Paratetis (dentro, el agua sigue el relieve actual); ver fuentes.md
ENV = [(15.3, 48.3), (17.0, 49.1), (20.0, 48.7), (22.5, 48.6), (23.6, 47.2), (22.8, 45.4), (24.6, 44.95), (26.6, 45.6), (27.6, 47.2), (29.5, 48.0), (33.0, 48.7), (36.5, 48.4), (40.0, 48.3), (43.5, 49.0), (46.5, 50.2), (50.5, 50.4), (54.5, 49.2), (57.5, 48.2), (61.0, 47.2), (64.5, 45.6), (65.0, 43.2), (63.0, 40.6), (62.0, 38.2), (58.5, 38.0), (54.5, 37.0), (52.5, 36.4), (49.3, 37.0), (48.3, 38.8), (46.5, 40.2), (44.3, 41.4), (41.4, 41.5), (38.0, 40.9), (34.0, 41.8), (31.2, 41.0), (28.6, 41.3), (27.4, 42.6), (27.0, 43.4), (24.0, 43.4), (22.4, 43.9), (20.6, 44.4), (17.8, 45.1), (15.6, 45.6), (15.4, 46.9)]
def paratetis():
    """(orden en que se inunda 0…1, lejanía de la orilla 0…1) en rejilla mercator"""
    p = f"{geo.CACHE}/paratetis4.npy"
    if os.path.exists(p): return np.load(p)
    W, H = 2800, 1290; x0, y0, x1, y1 = _caja(PBOX); H = int(W * (y1 - y0) / (x1 - x0)); e = _rej(alturas(5, 34, 75, 56, 2100, 660), PBOX, W, H); u = lambda a: np.int32((M(a) - [x0, y0]) / [x1 - x0, y1 - y0] * [W, H])
    k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [u(ENV)], 255); fu = cv2.distanceTransform(255 - k, cv2.DIST_L2, 5) * 70 / W; de = cv2.distanceTransform(k, cv2.DIST_L2, 5) * 70 / W; T = 215.
    agua = _mask(geo.countries()["_CAS"][1], PBOX, W, H); neg = _mask(zonas()["NEG"][1], PBOX, W, H); sea = np.maximum(agua, neg)
    s = cv2.GaussianBlur(np.clip(e, -40, 900), (0, 0), 4.) + 260 * np.clip(fu, 0, 6) ** .8 + 90 * np.exp(-de / .5) * (k > 0); s = np.where(sea > .5, np.minimum(s, -60), s); s = cv2.GaussianBlur(s, (0, 0), 3.)
    F = np.clip(1 - (s + 30) / (T + 30) * .9, 0, 1); n, L, st, _ = cv2.connectedComponentsWithStats((F > .1).astype(np.uint8)); ok = np.isin(L, [i for i in range(1, n) if st[i, 4] > 2600]); hue = (~ok).astype(np.uint8); n, L2, st2, _ = cv2.connectedComponentsWithStats(hue); isla = np.isin(L2, [i for i in range(1, n) if st2[i, 4] < 500]); F = np.where(isla, np.maximum(F, .16), np.where(ok, F, np.minimum(F, .06))); F = cv2.GaussianBlur(F.astype(np.float32), (0, 0), 1.6)
    d = np.clip(cv2.distanceTransform((F > .1).astype(np.uint8), cv2.DIST_L2, 5) / 60, 0, 1); r = np.stack([F, cv2.GaussianBlur(d, (0, 0), 3)], -1).astype(np.float32); np.save(p, r); return r
def orilla():
    """contorno del Paratetis en lon/lat, de más largo a más corto"""
    F = paratetis()[..., 0]; H, W = F.shape; x0, y0, x1, y1 = _caja(PBOX); c, _ = cv2.findContours((cv2.resize(F, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC) > .1).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); r = []
    for q in c:
        q = q[:, 0].astype(float)
        if len(q) < 160: continue
        n = 9; z = np.r_[q[-n:], q, q[:n]]; z = np.stack([np.convolve(z[:, i], np.ones(2 * n + 1) / (2 * n + 1), "valid") for i in (0, 1)], 1)[::2]; z = np.r_[z, z[:1]]; r.append(np.c_[geo.inv(x0 + (z[:, 0] + .5) / (2 * W) * (x1 - x0), y0 + (z[:, 1] + .5) / (2 * H) * (y1 - y0))])
    return sorted(r, key=len, reverse=True)
def zonas():
    p = f"{geo.CACHE}/zonas_caspio12.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    C = geo.countries(); z = {}
    caja = shapely.box(*_caja((26.5, 40.6, 42.2, 47.6))); tierra = shapely.union_all([shapely.make_valid(shapely.clip_by_rect(shapely.make_valid(q), *caja.bounds)) for c, g in C.items() if c != "_CAS" for q in [g[0]] if q.intersects(caja)] + [shapely.box(*_caja((28.92, 40.9, 29.3, 41.222)))])
    a = caja.difference(tierra); a = max(getattr(a, "geoms", [a]), key=lambda q: q.area); z["NEG"] = geo.niveles(a, 43)
    k = math.cos(math.radians(51.1)) / math.cos(math.radians(CEN[1])); c1 = np.array([float(geo.mx(10.4)), float(geo.my(51.1))]); c2 = np.array([float(geo.mx(CEN[0])), float(geo.my(CEN[1]))]); z["ALE"] = tuple(shapely.transform(q, lambda a: c2 + (a - c1) * k) for q in C["DEU"]); z["_ale"] = (tuple(c1), tuple(c2), 1 / k)
    cas = C["_CAS"][0]; cb = cas.buffer(6e-4); R = []
    L = []
    for n in ("ne_10m_rivers_lake_centerlines", "ne_10m_rivers_europe", "ne_10m_rivers_asia"):
        try: L += [(q, (f["properties"].get("name") or "")) for f in geo.ne(n) if f["geometry"] for q in getattr(shape(f["geometry"]), "geoms", [shape(f["geometry"])])]
        except Exception as e: print(n, e)
    L = [(shapely.transform(q, lambda a: M(a)), nm) for q, nm in L if q.length > .2 and q.bounds[2] > 30 and q.bounds[0] < 62 and q.bounds[3] > 34 and q.bounds[1] < 61]
    red, nivel = cb, 0; dentro = []      # se recorre la red río arriba desde el Caspio: solo quedan los que llegan a él
    while nivel < 22:
        ne_ = [(q, nm) for q, nm in L if q.distance(red) < 6e-5 and not any(q is x for x, _ in dentro)]
        if not ne_: break
        for q, nm in ne_:
            c = np.array(q.coords); pt = [shapely.Point(c[0]), shapely.Point(c[-1])]
            if pt[0].distance(red) < pt[1].distance(red): c = c[::-1]
            dentro.append((q, nivel)); o = shapely.LineString(c).difference(cas); o = max(getattr(o, "geoms", [o]), key=lambda y: y.length)
            if o.length > 4e-4 and (nivel < 4 or nm in ("Volga", "Kama", "Oka", "Vyatka", "Belaya", "Ural", "Kura")): c = np.array(o.coords); R.append((nivel, nm, np.c_[geo.inv(c[:, 0], c[:, 1])]))
        red = shapely.union_all([q for q, n in dentro if n == nivel]); nivel += 1
    z["_rios"] = R; lg = []
    for f in geo.ne("ne_10m_lakes"):
        g = shape(f["geometry"]); A = g.area * 111.3 ** 2 * math.cos(math.radians(g.centroid.y))
        if A > 2500 and f["properties"].get("featurecla") != "Reservoir": lg.append((g.centroid.x, g.centroid.y, A, f["properties"]["name"]))
    LG = {"Lake Superior": ("SUPERIOR", 62.0, 49.0), "Lake Victoria": ("VICTORIA", 59.0, 41.4), "Lake Huron": ("HURÓN", 64.6, 41.4), "Lake Michigan": ("MICHIGAN", 61.8, 36.6)}; z["_cmp"] = []      # los cuatro siguientes, a la misma escala que el Caspio
    for f in geo.ne("ne_10m_lakes"):
        q = f["properties"]["name"]
        if q in LG:
            n, lo, la = LG.pop(q); g = shapely.make_valid(shapely.transform(shape(f["geometry"]), M)); c = np.array([(g.bounds[0] + g.bounds[2]) / 2, (g.bounds[1] + g.bounds[3]) / 2]); l0 = float(geo.inv(0, c[1])[1]); k = math.cos(math.radians(l0)) / math.cos(math.radians(CEN[1])); d = np.array([float(geo.mx(lo)), float(geo.my(la))]); g = shapely.transform(g, lambda a: d + (a - c) * k); z["L_" + n] = geo.niveles(g, la); z["_cmp"].append((n, lo, float(geo.inv(0, g.bounds[3])[1])))
    z["_lagos"] = lg; pickle.dump(z, open(p, "wb")); return z
if __name__ == "__main__":
    z = zonas(); print(sorted({(nm, n, len(q)) for n, nm, q in z["_rios"] if nm})); print("ríos", len(z["_rios"]), [sum(n == i for n, *_ in z["_rios"]) for i in range(6)]); print("lagos", sorted([(round(a), n) for *_, a, n in z["_lagos"]])[-8:]); print("fondo", hondo(), "seca", seca()); o = orilla(); print("orillas", [len(q) for q in o][:12])
    a = lambda g, la: sum(q.area for q in getattr(g, "geoms", [g])) * (40075 * math.cos(math.radians(la))) ** 2
    print("Alemania sobre el Caspio", round(a(z["ALE"][0], CEN[1])), "km²; mar Negro", round(a(z["NEG"][0], 43.5)))
    F = paratetis()[..., 0]; H, W = F.shape; x0, y0, x1, y1 = _caja(PBOX); la = geo.inv(0, y0 + (np.arange(H) + .5) / H * (y1 - y0))[1]; print("Paratetis", round(float(((F > .1).sum(1) * (40075 * (x1 - x0) / W * np.cos(np.radians(la))) ** 2).sum())), "km²"); im = (np.dstack([F * 255] * 3)).astype(np.uint8); im[F > .1] = im[F > .1] // 2 + np.uint8([110, 60, 10]); cv2.imwrite(os.environ.get("SAL", "/tmp/p.png"), im[::2, ::2])
    d = fondo()[..., 0]; cv2.imwrite(os.environ.get("SAL", "/tmp/p.png")[:-4] + "_f.png", np.clip(d / d.max() * 255, 0, 255).astype(np.uint8)[::3, ::3])
