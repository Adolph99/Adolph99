"""prepara.py [códigos]: baja y hornea en cache/ los niveles de satélite, relieve, luces, siluetas, muros y edificios de cada país."""
import sys, os, math, json, pickle, numpy as np, cv2, shapely
import geo, lugares
from geo import mx, my, CACHE
N = 2048
def s2v(z, x0, y0, x1, y1):
    """Sentinel-2 leído solo en la ventana que hace falta"""
    import rasterio; from rasterio.vrt import WarpedVRT; from rasterio.transform import from_origin; from rasterio.enums import Resampling
    M = 256 << z; C = 40075016.68557849; r = C / M; tr = from_origin(x0 * r - C / 2, C / 2 - y0 * r, r, r); o = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
    lo0, la1 = geo.inv(x0 / M, y0 / M); lo1, la0 = geo.inv(x1 / M, y1 / M)
    def una(q):
        la, lo = q; b = f"{'N' if la >= 0 else 'S'}{abs(la):02d}"; t = f"{b}{'E' if lo >= 0 else 'W'}{abs(lo):03d}"
        for i in range(4):
            try:
                p = geo.S2.format(b=b, t=t); k = int(math.log2(max(1., 360 / M * 12000)) - .3)      # copia reducida que toca a este nivel
                with rasterio.open(p) as d: k = min(k, len(d.overviews(1)))
                with rasterio.open(p, **({"OVERVIEW_LEVEL": k - 1} if k > 0 else {})) as d, WarpedVRT(d, crs="EPSG:3857", transform=tr, width=x1 - x0, height=y1 - y0, resampling=Resampling.bilinear) as v:
                    u0, u1 = max(0, math.floor((float(mx(lo)) * M - x0))), min(x1 - x0, math.ceil(float(mx(lo + 1)) * M - x0)); v0, v1 = max(0, math.floor(float(my(la + 1)) * M - y0)), min(y1 - y0, math.ceil(float(my(la)) * M - y0))
                    if u1 <= u0 or v1 <= v0: return
                    a = v.read(window=((v0, v1), (u0, u1))).transpose(1, 2, 0).astype(np.float32); c = o[v0:v1, u0:u1]; c[:] = np.where(c[..., :1] > 0, c, a); return
            except rasterio.errors.RasterioIOError as e:
                if "404" in str(e) or "not recognized" in str(e) or "does not exist" in str(e): return
    with geo.ThreadPoolExecutor(10) as ex: list(ex.map(una, [(la, lo) for la in range(math.floor(la0), math.floor(la1) + 1) for lo in range(math.floor(lo0), math.floor(lo1) + 1)]))
    return o, (o[..., :3].min(2) > 1).astype(np.float32)
geo.s2 = s2v
NM = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png"
def noche(z, x0, y0, x1, y1):
    """luces de las ciudades (NASA Black Marble), sin el fondo azulado"""
    n = 1 << z; o = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    def una(a):
        i, j = a
        if not 0 <= j < n: return
        b = geo.get(NM.format(z=z, x=i % n, y=j), f"{CACHE}/nm/{z}/{i % n}_{j}")
        if not b: return
        im = cv2.imdecode(np.frombuffer(b, np.uint8), 1)[..., ::-1]; u, v = i * 256 - x0, j * 256 - y0; u0, v0, u1, v1 = max(u, 0), max(v, 0), min(u + 256, x1 - x0), min(v + 256, y1 - y0)
        if u1 > u0 and v1 > v0: o[v0:v1, u0:u1] = im[v0 - v:v1 - v, u0 - u:u1 - u]
    with geo.ThreadPoolExecutor(16) as ex: list(ex.map(una, [(i, j) for j in range(y0 // 256, (y1 - 1) // 256 + 1) for i in range(x0 // 256, (x1 - 1) // 256 + 1)]))
    l = np.clip((o[..., 0] * .6 + o[..., 1] * .4 - 38) / 200, 0, 1); return (255 * l ** .8).astype(np.uint8)
def silueta(k):
    if k in ("MCO", "VAT"):     # contorno exacto de OpenStreetMap
        g = json.load(open(f"{lugares.AQUI}/../datos/contorno_{k}.json")); return shapely.transform(shapely.from_geojson(json.dumps(g)), lambda a: np.c_[mx(a[:, 0]), my(a[:, 1])])
    g = geo.countries()[k]; g = g[0] if k not in ("BGD", "ESP") else g[1 if k == "BGD" else 2]; lo, la, w, *_ = lugares.casa(k); x, y = float(mx(lo)), float(my(la)); r = w * (1.1 if k != "ESP" else .5)
    q = [p for p in getattr(g, "geoms", [g]) if p.intersects(shapely.box(x - r, y - r * 1.3, x + r, y + r * 1.3))]
    if k == "ESP": q = [max(q, key=lambda p: p.area)]
    m = shapely.union_all([p.buffer(0) for p in shapely.make_valid(np.array(q))]); return m.buffer(w * .0022).buffer(-w * .0004) if k == "MDV" else m
def niveles(k):
    lo, la, w, *_ = lugares.casa(k); zm = lugares.P[k][6]; x, y = float(mx(lo)), float(my(la)); c, h, n = [], [], []
    for z in range(5, zm + 1):
        p = f"{CACHE}/lug/{k}_{z}.npz"
        if not os.path.exists(p) or os.environ.get("REHACE"):
            M = 256 << z; a, b = round(x * M) - N // 2, round(y * M) - N // 2; b0, b1 = max(0, b), min(M, b + N); C, H = geo.level(z, a // 2 * 2, b0 // 2 * 2, a // 2 * 2 + N, b0 // 2 * 2 + (b1 - b0) // 2 * 2)
            C2 = np.zeros((N, N, 4), np.uint8); H2 = np.zeros((N // 2, N // 2), np.float16); d = b0 - b; C2[d:d + C.shape[0]] = C; H2[d // 2:d // 2 + H.shape[0]] = H; L = noche(z, a // 2 * 2, b // 2 * 2, a // 2 * 2 + N, b // 2 * 2 + N) if z <= 8 else np.zeros((1, 1), np.uint8)
            os.makedirs(f"{CACHE}/lug", exist_ok=True); np.savez(p[:-4] + "_t.npz", c=C2, h=H2, n=L, o=np.array([(a // 2 * 2 + N / 2) / M - x, (b // 2 * 2 + N / 2) / M - y])); os.replace(p[:-4] + "_t.npz", p); print(k, z, flush=True)
def forma(k):
    """silueta: distancia con signo (textura), muros y tapa, todo en anchos de encuadre alrededor del centro"""
    lo, la, w, *_ = lugares.casa(k); x, y = float(mx(lo)), float(my(la)); g = shapely.transform(silueta(k), lambda a: (a - [x, y]) / w * [1, -1]); g = shapely.make_valid(g.simplify(.0006))
    P = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 2e-6]; T = 1536; ex = 2.4; im = np.zeros((T, T), np.uint8)
    for q in P: cv2.fillPoly(im, [np.round((np.array(r.coords)[:, :2] * [1, -1] / ex + .5) * T * 16).astype(np.int32) for r in (q.exterior, *q.interiors)], 255, cv2.LINE_8, 4)
    d = (cv2.distanceTransform(255 - im, cv2.DIST_L2, 5) - cv2.distanceTransform(im, cv2.DIST_L2, 5)) * ex / T; muros = []; s0 = 0
    for q in P:
        for r in (shapely.geometry.polygon.orient(q).exterior, *shapely.geometry.polygon.orient(q).interiors):
            a = np.array(r.coords)[:, :2]; e = np.diff(a, axis=0); l = np.hypot(*e.T); ok = l > 0; a0, a1, e, l = a[:-1][ok], a[1:][ok], e[ok], l[ok]; n = np.c_[e[:, 1], -e[:, 0]] / l[:, None]; s = np.r_[0, np.cumsum(l)] + s0; s0 = s[-1] + .37
            nv = n + np.roll(n, 1, 0); nv /= np.maximum(np.linalg.norm(nv, axis=1), .3)[:, None]; nb = np.roll(nv, -1, 0)      # normales suavizadas en las esquinas
            A, B = np.c_[a0, s[:-1], nv], np.c_[a1, s[1:], nb]; z0, z1 = np.zeros((len(A), 1)), np.ones((len(A), 1)); muros.append(np.stack([np.c_[A, z0], np.c_[B, z0], np.c_[A, z1], np.c_[B, z0], np.c_[B, z1], np.c_[A, z1]], 1).reshape(-1, 6))
    tapa = np.concatenate([np.array(t.exterior.coords)[:3, :2] for q in P for t in shapely.constrained_delaunay_triangles(q).geoms]); np.savez(f"{CACHE}/lug/{k}_forma.npz", sdf=cv2.GaussianBlur(d.astype(np.float32), (0, 0), .8), ex=ex, muros=np.concatenate(muros).astype("f4"), tapa=tapa.astype("f4"))
    c = np.array(shapely.union_all(P).bounds); print(k, "formas", len(P), "caja", c.round(3), "vértices", sum(len(m) for m in muros), flush=True); return shapely.union_all(P)
def edificios(k, dentro):
    """edificios reales (Overture/OSM): muros y azoteas; altura en metros, dada, por plantas o supuesta"""
    f = {"MCO": "monaco", "VAT": "vaticano", "MDV": "male"}.get(k)
    if not f: return
    lo, la, w, *_ = lugares.casa(k); x, y = float(mx(lo)), float(my(la)); m = 40075016.7 * math.cos(math.radians(la)) * w; V = []; rng = np.random.default_rng(4); shapely.prepare(dentro); n = 0; hd = 21 if k == "MCO" else 17 if k == "VAT" else 11
    for i, (b, h, pl) in enumerate(pickle.load(open(os.environ["EDIF"], "rb"))[f]):
        g = shapely.from_wkb(b); c = g.centroid; alto = h or (pl and pl * 3.2) or hd * rng.uniform(.6, 1.25); r1 = rng.random()
        am = g.area * (111320 ** 2) * math.cos(math.radians(la)); lj = math.hypot((c.x - lo) * math.cos(math.radians(la)), c.y - la) * 111.32
        if am < (25 if lj < 1.6 else 70 if lj < 3 else 130): continue
        g = shapely.transform(g, lambda a: (np.c_[mx(a[:, 0]), my(a[:, 1])] - [x, y]) / w * [1, -1]); cc = g.centroid; de = float(dentro.contains(cc)); n += 1; z = alto / m
        if k == "VAT" and de and alto > 60: z = 46 / m      # la basílica: nave de 46 m y la cúpula aparte
        for q in getattr(g, "geoms", [g]):
            if q.geom_type != "Polygon": continue
            q = shapely.geometry.polygon.orient(q.simplify((1. if lj < 1.6 else 2.5) / m)); t = [cc.x, cc.y, z, de, r1]
            for r in (q.exterior, *q.interiors):
                a = np.array(r.coords)[:, :2]; e = np.diff(a, axis=0); l = np.hypot(*e.T); ok = l > 0; A, B, e, l = a[:-1][ok], a[1:][ok], e[ok], l[ok]; nn = np.c_[e[:, 1], -e[:, 0], np.zeros(len(e))] / l[:, None]; T = np.tile(t, (len(A), 1)); s = rng.random() * 9; sA = np.r_[0, np.cumsum(l)[:-1]] + s; o, u = np.zeros((len(A), 1)), np.ones((len(A), 1))
                a0, b0, a1, b1 = np.c_[A, o, nn, sA, T], np.c_[B, o, nn, sA + l, T], np.c_[A, u, nn, sA, T], np.c_[B, u, nn, sA + l, T]; V.append(np.stack([a0, b0, a1, b0, b1, a1], 1).reshape(-1, 12))
            try: tr = np.concatenate([np.array(t_.exterior.coords)[:3, :2] for t_ in shapely.constrained_delaunay_triangles(q).geoms])
            except Exception: continue
            V.append(np.c_[tr, np.ones(len(tr)), np.tile([0, 0, 1, 0, *t], (len(tr), 1))])
    if k == "VAT":     # cúpula de San Pedro (136 m)
        o = (np.array([float(mx(12.45335)), float(my(41.90222))]) - [x, y]) / w * [1, -1]; pr = [(27, 40), (27, 68), (26.5, 78), (24, 90), (19, 101), (12, 110), (5, 115), (5, 125), (1, 134)]; A = np.linspace(0, 2 * np.pi, 29)
        for (r0, h0), (r1_, h1) in zip(pr, pr[1:]):
            for a0, a1 in zip(A, A[1:]):
                pt = lambda a, r, h: np.r_[o + np.array([math.cos(a), math.sin(a)]) * r / m, h / 136, math.cos(a) * .82, math.sin(a) * .82, .57, 0, o, 136 / m, 1, .5]; V.append(np.array([pt(a0, r0, h0), pt(a1, r0, h0), pt(a0, r1_, h1), pt(a1, r0, h0), pt(a1, r1_, h1), pt(a0, r1_, h1)]))
    V = np.concatenate(V).astype("f4"); np.save(f"{CACHE}/lug/{k}_edif.npy", V); print(k, "edificios", n, "vértices", len(V), "dentro", int(V[:, 10].mean() * n), flush=True)
def mar(k):
    """el mar abierto toma el color suave del nivel 8: sin el borde recto de las teselas de satélite"""
    zm = lugares.P[k][6]; b = np.load(f"{CACHE}/lug/{k}_8.npz")
    for z in range(9, zm + 1):
        p = f"{CACHE}/lug/{k}_{z}.npz"; d = dict(np.load(p))
        if "mar" in d: continue
        c = d["c"].astype(np.float32); e = 2 ** (z - 8); j = ((np.arange(N) + .5) / N - .5) / e + .5; o = (d["o"] - b["o"]) * (256 << 8) / N; X, Y = np.meshgrid((j + o[0]) * N - .5, (j + o[1]) * N - .5); f = cv2.remap(b["c"], X.astype(np.float32), Y.astype(np.float32), cv2.INTER_CUBIC).astype(np.float32); f = cv2.GaussianBlur(f, (0, 0), 1.5 * min(e, 8))
        g = cv2.GaussianBlur(c, (0, 0), 1.5); t = ((g[..., 2] - 1.12 * g[..., 0] < 12) | (g[..., :3].max(2) > 120)).astype(np.uint8); t = cv2.morphologyEx(t, cv2.MORPH_OPEN, np.ones((5, 5))); km = 40075 * math.cos(math.radians(lugares.P[k][2])) / (256 << z); q = np.clip((cv2.distanceTransform(1 - t, cv2.DIST_L2, 5) * km - .15) / (.7 if k != "MCO" else .35), 0, 1)[..., None]; q = q * q * (3 - 2 * q); d["c"] = np.clip(c * (1 - q) + f * q, 0, 255).astype(np.uint8); d["mar"] = np.ones(1); np.savez(p, **d)
    print(k, "mar", flush=True)
def mundo():
    p = f"{CACHE}/lug/mundo.npz"
    if not os.path.exists(p): c, h = geo.level(4, 0, 0, 4096, 4096); np.savez(p, c=c, n=noche(5, 0, 0, 8192, 8192)); print("mundo", flush=True)
if __name__ == "__main__":
    os.makedirs(f"{CACHE}/lug", exist_ok=True)
    for k in sys.argv[1:]:
        if k == "mundo": mundo(); continue
        if not os.environ.get("SOLOFORMA"): niveles(k)
        edificios(k, forma(k))
        if k in ("BRB", "MUS", "MLT", "SGP", "MCO"): mar(k)
