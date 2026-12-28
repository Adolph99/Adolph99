"""Precalcula la luz del mapa. Uso: python3 src/capas.py TRABAJO   (lee TRABAJO/data, escribe TRABAJO/cache/capas.npz)
Luz por barrido: para cada dirección se gira el relieve y se propaga la altura de la sombra; así salen sombras suaves de sol y de cielo."""
import sys, json, numpy as np, cv2, shapely
from multiprocessing import Pool
from prep import laea
S = sys.argv[1]
RES = .03                       # unidades (100 km) por píxel
X0, Y1 = -56., 76.; NX, NY = 3700, 5050
IND = (-25., -26.)               # dónde se coloca India (en el Pacífico), a la misma escala
HM, DM, HB = 15., 46200., .5     # altura máxima, densidad máxima, escala de altura con la que se calcula la luz
SOL = np.array([-.62, -.38, .9]); SOL /= np.linalg.norm(SOL)
px = lambda x, y: ((x - X0) / RES - .5, (Y1 - y) / RES - .5)

def india():
    """celdas de India con su propia proyección equivalente (centro 80° E, 22° N), llevadas a IND"""
    import h3, prep
    a = prep.LON0, prep.LAT0; prep.LON0, prep.LAT0 = np.radians(80), np.radians(22); r = json.load(open(S + "/data/india.json")); V = np.zeros((len(r), 6, 2), "f4"); d = np.zeros(len(r))
    for n, (h, p) in enumerate(r): b = np.array(h3.cell_to_boundary(h)); b = b[np.linspace(0, len(b) - 1, 6).astype(int)] if len(b) != 6 else b; V[n] = np.stack(laea(b[:, 1], b[:, 0]), 1) / 100; d[n] = p / h3.cell_area(h, "km^2")
    g = [shapely.geometry.shape(f["geometry"]) for f in json.load(open(S + "/data/countries10.geojson"))["features"] if f["properties"]["NAME"] == "India"][0]; g = max(shapely.get_parts(g), key=lambda q: q.area)
    c = shapely.get_coordinates(g.exterior); x, y = laea(c[:, 0], c[:, 1]); prep.LON0, prep.LAT0 = a; k = d > 1
    return V[k] + np.array(IND, "f4"), d[k].astype("f4"), np.stack([x, y], 1) / 100 + IND

def barrido(a):
    """visibilidad (0-1) media de unas direcciones con el mismo acimut; a = (acimut, [tangentes], [pesos])"""
    az, tans, pes = a; H = np.load(S + "/cache/alt.npy", mmap_mode="r")
    q = 2; H = np.asarray(H)[:NY // q * q, :NX // q * q].reshape(NY // q, q, NX // q, q).max((1, 3)) if len(tans) > 1 else np.asarray(H); esc = q if len(tans) > 1 else 1
    h, w = H.shape; D = int(np.hypot(h, w)) + 2
    M = cv2.getRotationMatrix2D((w / 2, h / 2), np.degrees(-az), 1); M[:, 2] += (D / 2 - w / 2, D / 2 - h / 2)   # la luz viene de la derecha
    R = cv2.warpAffine(H, M, (D, D), flags=cv2.INTER_LINEAR).T.copy(); out = np.zeros((D, D), "f4")
    for t, p in zip(tans, pes):
        s = np.zeros(D, "f4"); paso = t * RES * esc
        for i in range(D - 1, -1, -1):
            r = R[i]; out[i] += p * np.clip(1 - (s - r) / (.6 * paso), 0, 1); s = np.maximum(s, r) - paso
    o = cv2.warpAffine(out.T.copy(), M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=1)
    return cv2.resize(o, (NX, NY), interpolation=cv2.INTER_LINEAR) if esc > 1 else o

if __name__ == "__main__":
    cv2.setNumThreads(1); z = np.load(S + "/data/cells.npz"); m = z["d"] > 1; v = z["v"][m] / 100; d = z["d"][m]; lon, lat = z["lon"][m], z["lat"][m]
    Vi, di, ci = india(); ind = np.r_[np.zeros(len(d), bool), np.ones(len(di), bool)]; v = np.concatenate([v, Vi]); d = np.r_[d, di]; lon, lat = [np.r_[a, np.full(len(di), 999.)] for a in (lon, lat)]
    print("India: caja", ci.min(0), ci.max(0))
    ID = np.full((NY, NX), -1, "i4"); q = np.stack(px(v[..., 0], v[..., 1]), -1); q = np.round(q * 16).astype("i4")
    for i in range(len(d)): cv2.fillConvexPoly(ID, q[i], i, shift=4)
    dens = np.where(ID >= 0, d[ID], 0).astype("f4"); np.save(S + "/cache/alt.npy", dens / DM * HM * HB)
    az0 = np.arctan2(SOL[1], SOL[0]); t0 = SOL[2] / np.hypot(*SOL[:2])
    sol = [(az0 + a, [t0 * k], [1.]) for a in np.linspace(-.1, .1, 8) for k in (.9, 1.1)]
    el = np.radians([8, 22, 36, 52, 70]); pe = np.sin(el) * np.cos(el); pe /= pe.sum()
    cie = [(a, list(np.tan(el)), list(pe)) for a in np.arange(40) * np.pi / 20 + .05]
    with Pool(4) as p: r = p.map(barrido, sol + cie, chunksize=1)
    ls = np.mean(r[:16], 0); lk = np.mean(r[16:], 0)
    # tierra y mar: distancia a la costa
    T = np.zeros((NY, NX), "u1"); gs = shapely.from_geojson(open(S + "/data/land10.geojson").read())
    for g in [x for y in shapely.get_parts(gs) for x in shapely.get_parts(y)]:
        x0, y0, x1, y1 = g.bounds
        if y1 < -56.5 or x0 > -32 or (x0 < -154 and x0 > -161 and y1 < 24) or (x0 < -172 and y0 > 58): continue   # solo América y Groenlandia
        for n, an in enumerate([g.exterior, *g.interiors]):
            c = np.array(shapely.segmentize(an, .5).coords); x, y = laea(c[:, 0], np.clip(c[:, 1], -60, 89)); a, b = px(x / 100, y / 100)
            cv2.fillPoly(T, [np.round(np.stack([a, b], 1) * 16).astype("i4")], 0 if n else 1, shift=4)
    for f in json.load(open(S + "/data/lakes.geojson"))["features"]:      # grandes lagos
        if (f["properties"]["scalerank"] or 0) > 1 or not f["geometry"]: continue
        for g in shapely.get_parts(shapely.geometry.shape(f["geometry"])):
            if g.bounds[2] > -40: continue
            for n, an in enumerate([g.exterior, *g.interiors]): c = shapely.get_coordinates(an); x, y = laea(c[:, 0], c[:, 1]); a, b = px(x / 100, y / 100); cv2.fillPoly(T, [np.round(np.stack([a, b], 1) * 16).astype("i4")], 1 if n else 0, shift=4)
    TI = np.zeros((NY, NX), "u1"); a, b = px(ci[:, 0], ci[:, 1]); cv2.fillPoly(TI, [np.round(np.stack([a, b], 1) * 16).astype("i4")], 1, shift=4)
    dist = lambda T: np.clip((cv2.distanceTransform(T, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - T, cv2.DIST_L2, 5)) * 8 + 128, 0, 255).astype("u1"); TZ = np.zeros((NY, NX), "u1")      # superficie de Nunavut y del Chaco paraguayo, para teñirla
    for f in json.load(open(S + "/data/adm1.geojson"))["features"]:
        if f["properties"]["name"] != "Nunavut" and not (f["properties"]["admin"] == "Paraguay" and f["properties"]["name"] in ("Alto Paraguay", "Boquerón", "Presidente Hayes")): continue
        for g in shapely.get_parts(shapely.geometry.shape(f["geometry"])): c = shapely.get_coordinates(shapely.segmentize(g.exterior, .3)); x, y = laea(c[:, 0], c[:, 1]); a, b = px(x / 100, y / 100); cv2.fillPoly(TZ, [np.round(np.stack([a, b], 1) * 16).astype("i4")], 1, shift=4)
    TZ &= T; sd = np.dstack([dist(T), dist(TI), dist(TZ)])
    # atributos por celda
    c = v.mean(1); a, b = px(c[:, 0], c[:, 1]); a = np.clip(np.round(a), 0, NX - 1).astype(int); b = np.clip(np.round(b), 0, NY - 1).astype(int)
    G = lambda A: cv2.GaussianBlur(A.astype("f4"), (0, 0), 3.5); H = dens / DM * HM
    np.savez(S + "/cache/capas.npz", dens=dens.astype("f2"), ls=(ls * 255).astype("u1"), lk=(lk * 255).astype("u1"), sd=sd, ind=ind, c=c, v0=v[:, 0] - c, v1=v[:, 1] - c, d=d, lon=lon, lat=lat,
             top=np.stack([ls[b, a], lk[b, a]], 1), base=np.stack([G(ls)[b, a], G(lk)[b, a]], 1), hn=G(H)[b, a])
    cv2.imwrite(S + "/cache/luz.jpg", cv2.resize((np.dstack([ls, lk, dens > 1]) * 255).astype("u1"), None, fx=.3, fy=.3, interpolation=cv2.INTER_AREA)); print("celdas", len(d))
