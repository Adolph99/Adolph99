"""Hornea la escena (metros; origen: centro de la portería, +y hacia dentro del campo) → cache/escena.npz
Usa el satélite, el relieve y los edificios ya descargados en ../densidad-top10-video/cache."""
import json, math, os, pickle, sys, numpy as np, cv2, shapely
from shapely import wkb; from shapely.geometry import Polygon, box
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); O = f"{A}/../densidad-top10-video"; sys.path.insert(0, f"{O}/src"); os.environ["CACHE"] = f"{O}/cache"
from geo import mx, my; import lugares
D = json.load(open(f"{A}/datos/estadio.json")); P = np.array(D["campo"]); LAT = P[:, 1].mean(); K = np.array([111412.84 * math.cos(math.radians(LAT)) - 93.5 * math.cos(3 * math.radians(LAT)), 111132.9 - 559.8 * math.cos(2 * math.radians(LAT))])
q = (P[:4] - P[:4].mean(0)) * K; L = [np.hypot(*(q[(i + 1) % 4] - q[i])) for i in range(4)]; i = int(np.argmin(L))      # lado corto = línea de fondo
fondos = [i, (i + 2) % 4]; f = min(fondos, key=lambda j: (q[j] + q[(j + 1) % 4])[1]); a, b = q[f], q[(f + 1) % 4]; O0 = (a + b) / 2; Y = -O0 / np.hypot(*O0); X = np.array([Y[1], -Y[0]]); C0 = P[:4].mean(0)
loc = lambda p: (lambda r: np.c_[r @ X, r @ Y])((np.asarray(p, float)[:, :2] - C0) * K - O0); geo = lambda r: (np.asarray(r)[:, :1] * X + np.asarray(r)[:, 1:2] * Y + O0) / K + C0
print("campo", [round(float(l), 1) for l in L], "rumbo", round(math.degrees(math.atan2(*Y)), 1)); S = {}
# ---------- suelo: satélite y relieve en una rejilla local ----------
lo, la, w, *_ = lugares.casa("MCO"); Rm = 4200; n = 1536
def nivel(z, k, r): d = np.load(f"{O}/cache/lug/MCO_{z}.npz")[k].astype(np.float32); s = d.shape[0]; u = (mx(r[..., 0]) - float(mx(lo))) * 2 ** z / 8 * s + s / 2; v = (my(r[..., 1]) - float(my(la))) * 2 ** z / 8 * s + s / 2; return cv2.remap(d, (u - .5).astype(np.float32), (v - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
g = (np.arange(n) + .5) / n * 2 * Rm - Rm; gx, gy = np.meshgrid(g, g); r = geo(np.c_[gx.ravel(), gy.ravel()]).reshape(n, n, 2); S["sat"] = np.clip(nivel(14, "c", r), 0, 255).astype(np.uint8)
m = 700; g = np.linspace(-Rm, Rm, m); hx, hy = np.meshgrid(g, g); h = np.maximum(nivel(14, "h", geo(np.c_[hx.ravel(), hy.ravel()]).reshape(m, m, 2)), 0); h = cv2.GaussianBlur(h, (0, 0), .8); d = np.hypot(np.maximum(np.abs(hx) - 95, 0), np.maximum(np.abs(hy - 52.5) - 130, 0)); k = np.clip(d / 90, 0, 1); k = k * k * (3 - 2 * k); base = 9.; S["alt"] = ((h - base) * k + np.minimum(h, base) * 0).astype(np.float32); S["Rm"] = Rm      # el césped queda en z = 0
alto = lambda p: cv2.remap(S["alt"], ((p[:, 0] + Rm) / (2 * Rm) * (m - 1)).astype(np.float32)[:, None], ((p[:, 1] + Rm) / (2 * Rm) * (m - 1)).astype(np.float32)[:, None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[:, 0]
# ---------- mallas: posición 3, normal 3, tipo/uv/semilla 4 ----------
V = []
def tri(p): return np.array([np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms]) if p.area > .01 else np.zeros((0, 3, 2))
def tapa(p, z, tipo, s):
    t = tri(p)
    if len(t): t = t.reshape(-1, 2); V.append(np.c_[t, np.full(len(t), z), np.tile([0, 0, 1.], (len(t), 1)), np.full(len(t), tipo), t, np.full(len(t), s)])
def muro(p, z0, z1, tipo, s):
    for R in (p.exterior, *p.interiors):
        c = np.array(shapely.geometry.polygon.orient(Polygon(R)).exterior.coords)[:, :2]; hueco = R is not p.exterior; c = c[::-1] if hueco else c; a, b = c[:-1], c[1:]; l = np.hypot(*(b - a).T); ok = l > .02; a, b, l = a[ok], b[ok], l[ok]; t = (b - a) / l[:, None]; no = np.c_[t[:, 1], -t[:, 0]]; u = np.r_[0, np.cumsum(l)[:-1]]
        f = lambda p_, z, uu: np.c_[p_, np.full(len(p_), z), no, np.zeros(len(p_)), np.full(len(p_), tipo), uu, np.full(len(p_), z - z0), np.full(len(p_), s)]
        q = np.stack([f(a, z0, u), f(b, z0, u + l), f(b, z1, u + l), f(a, z0, u), f(b, z1, u + l), f(a, z1, u)], 1); V.append(q.reshape(-1, 10))
rng = np.random.default_rng(5); ne = 0; campo = Polygon(loc(P)); est = None; TODOS = []
for w_, hh, pl in pickle.load(open(f"{O}/cache/edificios.pkl", "rb"))["monaco"]:
    g = wkb.loads(w_)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon": continue
        p = Polygon(loc(p.exterior.coords), [loc(r.coords) for r in p.interiors]); c = p.centroid
        if abs(c.x) > 3900 or abs(c.y) > 3900 or p.area < 12: continue
        if p.area > 9000 and p.centroid.distance(campo.centroid) < 40:      # herradura: abierta por detrás de esta portería
            est = p; continue
        TODOS.append((p, hh, pl))
assert est is not None; dentro = est.union(box(-45, -48, 45, 130))
for p, hh, pl in TODOS:
    if not p.is_valid: p = p.buffer(0)
    if p.geom_type != "Polygon" or p.area < 12 or p.intersection(dentro).area > .3 * p.area: continue
    c = np.array([p.centroid.coords[0]]); z = float(alto(c)[0]); hh = hh or (pl * 3.1 if pl else 6 + 10 * rng.random() + 14 * (p.area > 600)); lej = np.hypot(c[0, 0], c[0, 1]); p = p.simplify(.3 if lej < 700 else 1.5); s = rng.random(); muro(p, z - 8, z + hh, 1, s); tapa(p, z + hh, 2, s); ne += 1
# estadio: gradas en escalones desde el borde interior de la herradura hacia fuera
ext = est.buffer(0); hueco = box(-60, -47, 60, 135).difference(ext); hueco = max(getattr(hueco, "geoms", [hueco]), key=lambda e: e.area); hueco = hueco.buffer(-4, join_style=1).buffer(4, join_style=1); N = 30
def linea(l, z0, z1, tipo, s):
    c = np.array(l.coords)[:, :2]; a, b = c[:-1], c[1:]; q = np.hypot(*(b - a).T); ok = q > .02; a, b, q = a[ok], b[ok], q[ok]
    if not len(a): return
    t = (b - a) / q[:, None]; no = np.c_[t[:, 1], -t[:, 0]]; me = (a + b) / 2 + no * .05; no *= np.where(shapely.contains(s_hueco, shapely.points(me)), 1, -1)[:, None]; u = np.r_[0, np.cumsum(q)[:-1]]
    f = lambda p_, z, uu: np.c_[p_, np.full(len(p_), z), no, np.zeros(len(p_)), np.full(len(p_), tipo), uu, np.full(len(p_), z - z0), np.full(len(p_), s)]
    V.append(np.stack([f(a, z0, u), f(b, z0, u + q), f(b, z1, u + q), f(a, z0, u), f(b, z1, u + q), f(a, z1, u)], 1).reshape(-1, 10))
for j in range(N):
    s_hueco = hueco.buffer(.92 * j, join_style=1); m_ = hueco.buffer(.92 * (j + 1), join_style=1); z = 1.6 + .50 * j
    an = m_.difference(s_hueco).intersection(ext); bo = s_hueco.boundary.intersection(ext.buffer(.01))
    for p in getattr(an, "geoms", [an]):
        if p.geom_type == "Polygon" and p.area > .3: tapa(p, z, 3, j / N)
    for l in getattr(bo, "geoms", [bo]):
        if l.geom_type == "LineString": linea(l, z - .5 if j else 0, z, 4, j / N)
an = ext.difference(hueco.buffer(.92 * N, join_style=1))
for p in getattr(an, "geoms", [an]):
    if p.geom_type == "Polygon" and p.area > .5: tapa(p, 19., 6, .5); muro(p, 1.6 + .5 * N - 1, 19., 5, .4)
s_hueco = ext.buffer(0); bo = ext.boundary.difference(hueco.buffer(.92 * N - 1.5, join_style=1))
for l in getattr(bo, "geoms", [bo]): n0 = len(V); linea(l, -8, 19., 5, .3); V[n0:] = [np.c_[v[:, :3], -v[:, 3:6], v[:, 6:]] for v in V[n0:]]      # solo la fachada de fuera
S["malla"] = np.concatenate(V).astype(np.float32); print("edificios", ne, "vértices", len(S["malla"]), "hueco", [round(v) for v in hueco.bounds], "estadio", [round(v) for v in ext.bounds])
# máscara de lo que hay dentro del estadio (pista) a 25 cm: distancia con signo al borde del hueco
xs = np.linspace(-110, 110, 440); ys = np.linspace(-70, 175, 490); GX, GY = np.meshgrid(xs, ys); pt = shapely.points(GX, GY); S["pista"] = (shapely.distance(pt, hueco.exterior) * np.where(shapely.contains(hueco, pt), -1, 1)).astype(np.float32)
# contorno de Mónaco
co = json.load(open(f"{A}/datos/contorno_MCO.json")); cs = co if isinstance(co, list) else co.get("coordinates", co); 
def anillos(o):
    if isinstance(o, dict): o = o.get("geometry", o).get("coordinates")
    if isinstance(o[0][0], (int, float)): return [o]
    return sum((anillos(i) for i in o), [])
seg = []
for r in anillos(cs):
    p = loc(r); p = np.array(shapely.segmentize(shapely.LineString(p), 12).coords); seg.append(np.c_[p, alto(p)])
S["frontera"] = np.concatenate([np.c_[s[:-1], s[1:]] for s in seg]).astype(np.float32)
n = 1024; m_ = np.zeros((n, n), np.uint8); cv2.fillPoly(m_, [np.round((s[:, :2] + Rm) / (2 * Rm) * n * 16).astype(np.int32) for s in seg], 255, cv2.LINE_AA, 4); S["dentro"] = cv2.GaussianBlur(m_, (0, 0), 1.2)
# ---------- césped: hojas dibujadas una a una (2 m de lado, repetible) ----------
T = 2048; rng = np.random.default_rng(1); im = np.zeros((T, T), np.float32); tono = np.zeros((T, T), np.float32); nb = 150000; cx, cy = rng.random((2, nb)) * T; an = rng.normal(0, .75, nb) + np.where(rng.random(nb) < .5, 0, math.pi); lg = rng.uniform(16, 44, nb); br = np.sort(rng.random(nb)); to = rng.random(nb)
for x, y, a_, l, b_, t_ in zip(cx, cy, an, lg, br, to):
    dx, dy = math.sin(a_) * l, math.cos(a_) * l
    for ox in ((0, -T) if x > T - 60 else (0, T) if x < 60 else (0,)):
        for oy in ((0, -T) if y > T - 60 else (0, T) if y < 60 else (0,)):
            p0, p1 = (int((x + ox) * 8), int((y + oy) * 8)), (int((x + dx + ox) * 8), int((y + dy + oy) * 8)); cv2.line(im, p0, p1, float(.22 + .78 * b_), 2, cv2.LINE_AA, 3); cv2.line(tono, p0, p1, float(t_), 2, cv2.LINE_AA, 3)
r = np.stack([im, tono], -1); S["hoja"] = np.clip(r * 255, 0, 255).astype(np.uint8)
def ruido(n, oct_, s):
    o = np.zeros((n, n), np.float32); rg = np.random.default_rng(s); a_ = 1.
    for k in range(oct_): c = 4 << k; g = rg.random((c, c)).astype(np.float32); g = np.pad(g, ((2, 2), (2, 2)), mode="wrap"); z = cv2.resize(g, None, fx=n / c, fy=n / c, interpolation=cv2.INTER_CUBIC); e = int(2 * n / c); o += a_ * z[e:e + n, e:e + n]; a_ *= .62
    return (o - o.min()) / (o.max() - o.min())
S["manchas"] = (np.stack([ruido(1024, 8, 3), ruido(1024, 7, 9)], -1) * 255).astype(np.uint8)
# ---------- países recortados del satélite ----------
for k in json.load(open(f"{A}/datos/densidad.json"))["orden"]:
    lo, la, w, p_, gi = lugares.casa(k); f = np.load(f"{O}/cache/lug/{k}_forma.npz"); ti = f["tapa"].reshape(-1, 3, 2); ti = ti[(np.abs(ti).max((1, 2)) < {"MDV": .30, "BHR": .33}.get(k, 9))]; x0, y0 = ti.reshape(-1, 2).min(0); x1, y1 = ti.reshape(-1, 2).max(0); c = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); la_ = max(x1 - x0, y1 - y0) * 1.16; n = 768; u = ((np.arange(n) + .5) / n - .5) * la_; ux, uy = np.meshgrid(u, -u); ux, uy = ux + c[0], uy + c[1]
    zm = lugares.P[k][6]; z = zm
    while z > 5 and 8 / 2 ** z / 2 < (la_ / 2 + abs(c).max()) * w: z -= 1
    d = np.load(f"{O}/cache/lug/{k}_{z}.npz")["c"][..., :4].astype(np.float32); s = d.shape[0]; U = (ux * w * 2 ** z / 8 + .5) * s - .5; W_ = (-uy * w * 2 ** z / 8 + .5) * s - .5; rgb = cv2.remap(d, U.astype(np.float32), W_.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((n * 2, n * 2), np.uint8)
    for t in ti: cv2.fillPoly(m, [np.round(np.c_[(t[:, 0] - c[0]) / la_ + .5, .5 - (t[:, 1] - c[1]) / la_] * n * 2 * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); sd = (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)) / (2 * n); S["p_" + k] = np.clip(np.dstack([rgb[..., :3] * (rgb[..., 3:] / 128 if rgb[..., 3].mean() > 20 else 1)]), 0, 255).astype(np.uint8); S["d_" + k] = cv2.resize(sd.astype(np.float32), (n, n), interpolation=cv2.INTER_AREA); print(k, z, round(float((m > 0).mean()), 2), flush=True)
np.savez(f"{A}/cache/escena.npz", **S); print("listo")
