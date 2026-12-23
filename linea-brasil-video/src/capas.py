"""Capas propias de este vídeo: qué parte del mapa es América (para borrarla) y en qué orden avanza Brasil hacia el oeste."""
import os, numpy as np, cv2, shapely
import geo
L94, L93 = -46.6, -31.0     # Tordesillas (370 leguas al oeste de Cabo Verde) y la línea de 1493 (100 leguas), medidas desde el mismo punto
AMERICA = "GRL ARG BOL BRA CHL COL ECU GUY PER PRY SUR URY VEN FLK SGS MEX USA CAN GTM BLZ HND SLV NIC CRI PAN CUB HTI DOM JAM PRI BHS TCA CYM VIR VGB AIA ATG DMA GRD KNA LCA VCT TTO BRB MSR ABW CUW BES SXM MAF BLM GLP MTQ GUF SPM BMU".split()
def fbm(h, w, s, seed):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.
    while s >= 3: q = r.random((int(h / s) + 3, int(w / s) + 3), np.float32); o += a * (cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC) - .5); a *= .5; s /= 2
    return o
def pinta(m, g, k, org=(0, 0)):
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon": cv2.fillPoly(m, [np.round((np.array(r.coords)[:, :2] - org) * k * 16).astype(np.int32) for r in (q.exterior,)], 255, cv2.LINE_AA, 4)
def todo():
    p = f"{geo.CACHE}/capas5.npz"
    if os.path.exists(p): d = np.load(p); return d["h"], d["m"], d["c"], tuple(d["b"])
    P = geo.countries(); N = 4096; a, o = np.zeros((N, N), np.uint8), np.zeros((N, N), np.uint8)
    for c, g in P.items(): pinta(a if c in AMERICA else o, g[2] if c != "FRA" else shapely.difference(shapely.make_valid(g[2]), shapely.box(0, 0, .42, 1)), N)
    pinta(a, shapely.intersection(shapely.make_valid(P["FRA"][2]), shapely.box(0, 0, .42, 1)), N)     # Guayana Francesa y Antillas francesas
    km = 40075 / N * np.cos(np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(N) + .5) / N))))[:, None]; dist = lambda m: cv2.distanceTransform((m < 128).astype(np.uint8), cv2.DIST_L2, 5) * km
    s = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1)); h = 1 - s(280, 560, dist(a)); h = np.where(a > 128, 1, h * s(30, 260, dist(o))); lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(N) + .5) / N)))); h = h * s(-72, -62, lat)[:, None]
    # océano real (Pacífico Norte profundo, sin islas) que ocupa el hueco
    z = 6; n = 256 << z; x, y = int(geo.mx(-150) * n), int(geo.my(48) * n); m, _ = geo.level(z, x, y, x + 1024, y + 1024); m = m.astype(np.float32); q = m - cv2.GaussianBlur(m, (0, 0), 60, borderType=cv2.BORDER_REFLECT); m = q * np.array([.8, .8, .8, .85]) + np.array([*m[..., :3].mean((0, 1)), 128])
    # avance: 0 en la línea y 1 en el extremo occidental; sube antes por el Amazonas y los ríos del sur
    g = P["BRA"][1]; b = g.bounds; w = 1400; k = w / (b[2] - b[0]); H = int((b[3] - b[1]) * k); X, Y = np.meshgrid(b[0] + (np.arange(w) + .5) / k, b[1] + (np.arange(H) + .5) / k); lo, la = geo.inv(X, Y)
    t = (L94 - lo) / (L94 + 74.2); amz = np.exp(-((la + 2.6) / 2.6) ** 2); par = np.exp(-((la + 16) / 4.5) ** 2); t = t - (.20 * amz + .10 * par) * np.clip(t * 4, 0, 1) * np.clip((1 - t) * 3, 0, 1); t = t + fbm(H, w, 230, 4) * .16 * np.clip(t * 9, 0, 1)
    c = np.where(lo > L94, 0, np.clip(t, .003, 1)); c = cv2.GaussianBlur(c.astype(np.float32), (0, 0), 2.)
    B = (b[0], b[1], 1 / (b[2] - b[0]), 1 / (b[3] - b[1])); np.savez(p, h=(h * 255).astype(np.uint8), m=np.clip(m, 0, 255).astype(np.uint8), c=c.astype(np.float16), b=np.array(B)); return todo()
def zonas():
    """geometrías que no son países: las dos mitades de Brasil y las siluetas de Japón y China donde Colón las esperaba"""
    P = geo.countries(); x = float(geo.mx(L94)); f = lambda g, k: shapely.make_valid(g).intersection(shapely.box(0, 0, x, 1) if k else shapely.box(x, 0, 1, 1)); pol = lambda g: shapely.MultiPolygon([q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon"])
    r = {"BR_E": tuple(pol(f(g, 0)) for g in P["BRA"]), "BR_O": tuple(pol(f(g, 1)) for g in P["BRA"])}; mv = lambda c, d: tuple(pol(shapely.transform(g, lambda a: a + np.array([d / 360, 0]))) for g in P[c]); r["gJPN"] = mv("JPN", -218); r["gCHN"] = mv("CHN", -218); return r
if __name__ == "__main__": h, m, c, b = todo(); print(h.shape, m.shape, c.shape, b)
