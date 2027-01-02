"""Costa a 10 m sacada de Sentinel-2 (agua/tierra) para los planos muy cercanos: la de OpenStreetMap que usa el resto del vídeo va a 100 m y de cerca sale a escalones."""
import os, pickle, numpy as np, cv2, shapely, geo
# COSTA_FINA=1 activa estas dos cajas (descarga unos 3 GB la primera vez); para otra playa, añadir la suya: (lon0, lat0, lon1, lat1), países
CAJAS = {} if not os.environ.get("COSTA_FINA") else {"neum": ((17.38, 42.82, 17.78, 43.06), ("BIH", "HRV")), "ilo": ((-71.42, -17.90, -71.14, -17.62), ("PER",))}
Z = 14; N = 256 << Z
def _anillos(m, x0, y0):
    """contornos de una máscara, suavizados, en mercator"""
    M = cv2.copyMakeBorder((m * 255).astype(np.uint8), 4, 4, 4, 4, cv2.BORDER_REPLICATE); M[0], M[-1], M[:, 0], M[:, -1] = 0, 0, 0, 0
    M = cv2.resize(cv2.GaussianBlur(M, (0, 0), 1.3), None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR); cs, h = cv2.findContours((M > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); r = []
    for i, c in enumerate(cs):
        if h[0][i][3] >= 0 or cv2.contourArea(c) < 400: continue      # los charcos interiores no interesan
        a = c[:, 0].astype(np.float64); k = np.hanning(15)[1:-1]; k /= k.sum(); a = np.stack([np.convolve(np.r_[q[-6:], q, q[:6]], k, "valid") for q in a.T], 1)[::3]; p = shapely.Polygon((a / 2 + .25 - 4 + [x0, y0]) / N); r.append(shapely.make_valid(p.simplify(.25 / N)))
    return shapely.union_all(r)
def _caja(C, nom):
    b, who = CAJAS[nom]; x0, x1 = int(geo.mx(b[0]) * N), int(geo.mx(b[2]) * N); y0, y1 = int(geo.my(b[3]) * N), int(geo.my(b[1]) * N); H, W = y1 - y0, x1 - x0; r, _ = geo.s2(Z, x0, y0, x1, y1); g, n = r[..., 1], r[..., 3]
    nada = (r[..., :3].max(2) < 2).astype(np.uint8); n_, L, s, _ = cv2.connectedComponentsWithStats(nada); nada = np.isin(L, [i for i in range(1, n_) if s[i, 4] > 20000])      # sin imagen: mar adentro
    agua = (cv2.GaussianBlur((g - n) / (g + n + 1), (0, 0), 1.) > .05) | nada
    def mascara(q):
        m = np.zeros((H, W), np.uint8); q = shapely.clip_by_rect(shapely.make_valid(q), (x0 - 50) / N, (y0 - 50) / N, (x1 + 50) / N, (y1 + 50) / N)
        for y in getattr(q, "geoms", [q]):
            if y.geom_type == "Polygon": cv2.fillPoly(m, [np.round((np.array(c.coords)[:, :2] * N - [x0, y0]) * 16).astype(np.int32) for c in (y.exterior, *y.interiors)], 1, cv2.LINE_8, 4)
        return m
    if nom == "neum":      # el puente no es tierra
        q = (np.c_[geo.mx([17.5262, 17.5432]), geo.my([42.9228, 42.9408])] * N - [x0, y0]); d = q[1] - q[0]; l = np.zeros((H, W), np.uint8); cv2.line(l, tuple(int(v) for v in q[0] + .02 * d), tuple(int(v) for v in q[1] - .02 * d), 1, 15); agua |= l > 0
    else: agua = cv2.morphologyEx(cv2.morphologyEx(agua.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((21, 21))), cv2.MORPH_OPEN, np.ones((9, 9))) > 0      # la espuma de la rompiente no es tierra
    P = [mascara(C[c][0]) for c in who]; tierra = np.maximum.reduce(P); mar0 = tierra == 0
    dm = cv2.distanceTransform((~mar0).astype(np.uint8), cv2.DIST_L2, 5)      # solo cuenta como mar lo que está junto al mar conocido: ríos y lagunas quedan fuera
    agua &= dm < 45; n_, L, s, _ = cv2.connectedComponentsWithStats(agua.astype(np.uint8), connectivity=4); agua = np.isin(L, [i for i in range(1, n_) if s[i, 4] > 3000]); t = ~agua; n_, L, s, _ = cv2.connectedComponentsWithStats(t.astype(np.uint8)); t = np.isin(L, [i for i in range(1, n_) if s[i, 4] > 60])
    D = np.stack([cv2.distanceTransform(1 - p, cv2.DIST_L2, 5) for p in P]); q = D.argmin(0); B = shapely.box(x0 / N, y0 / N, x1 / N, y1 / N)
    return {c: shapely.make_valid(shapely.union_all([shapely.make_valid(C[c][0]).difference(B), _anillos(t & (q == i), x0, y0).intersection(B).buffer(.05 / N)])) for i, c in enumerate(who)}
def afina(C):
    """países con la costa fina en las cajas de CAJAS"""
    p = f"{geo.CACHE}/costafina6{len(CAJAS)}.pkl"
    if os.path.exists(p): r = pickle.load(open(p, "rb"))
    else:
        r = {}
        for nom in CAJAS: r.update(_caja(C, nom))
        pickle.dump(r, open(p, "wb"))
    return {**C, **{c: (g, *C[c][1:]) for c, g in r.items()}}
def toca(z, x0, y0, x1, y1):
    n = 256 << z; return z >= 11 and any(x0 / n < geo.mx(b[2]) and x1 / n > geo.mx(b[0]) and y0 / n < geo.my(b[1]) and y1 / n > geo.my(b[3]) for b, _ in CAJAS.values())
if __name__ == "__main__":
    import time; t = time.time(); C = geo.countries(); A = geo._countries0(); print(f"{time.time() - t:.0f} s")
    for nom, (b, who) in CAJAS.items():
        w = 1300; x0, x1, y0, y1 = geo.mx(b[0]), geo.mx(b[2]), geo.my(b[3]), geo.my(b[1]); k = w / (x1 - x0); im = np.full((int((y1 - y0) * k), w, 3), 255, np.uint8)
        for S, col in ((A, (0, 0, 255)), (C, (0, 120, 0))):
            for c in who:
                g = shapely.clip_by_rect(shapely.make_valid(S[c][0]), x0, y0, x1, y1)
                for y in getattr(g, "geoms", [g]):
                    if y.geom_type == "Polygon": cv2.polylines(im, [np.round((np.array(y.exterior.coords) - [x0, y0]) * k).astype(np.int32)], True, col, 1, cv2.LINE_AA)
        cv2.imwrite(f"out/costafina_{nom}.png", im)
