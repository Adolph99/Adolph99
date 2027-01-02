"""Geometrías propias: el Aral de 1960, el hielo del Báltico, costas de cada país, México a escala sobre el Congo, litoral boliviano, puente y playa."""
import os, math, pickle, numpy as np, shapely, cv2
from shapely.geometry import shape
from shapely.ops import linemerge
import geo
M = lambda a: np.c_[geo.mx(np.array(a)[:, 0]), geo.my(np.array(a)[:, 1])]
LL = lambda a: np.c_[geo.inv(np.array(a)[:, 0], np.array(a)[:, 1])]
PBOX, FBOX = (57.6, 42.9, 62.4, 47.3), (16.5, 57.5, 31, 66.3)      # lon0, lat0, lon1, lat1
MOY, AGUA = (59.030, 43.768), (58.30, 44.47)      # Moynaq y el agua más cercana en 2026 (MODIS, ver fuentes.md)
PUENTE = [(17.5262, 42.9228), (17.5432, 42.9408)]      # extremos medidos en Sentinel-2
def _caja(b): return float(geo.mx(b[0])), float(geo.my(b[3])), float(geo.mx(b[2])), float(geo.my(b[1]))
def _mask(g, b, W, H):
    x0, y0, x1, y1 = _caja(b); m = np.zeros((H, W), np.uint8)
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon": cv2.fillPoly(m, [np.round((np.array(r.coords)[:, :2] - [x0, y0]) / [x1 - x0, y1 - y0] * [W, H] * 16).astype(np.int32) for r in (q.exterior, *q.interiors)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255
def aral():
    """(orden en que se inunda 0…1, lejanía de la orilla) en rejilla mercator: el agua baja siguiendo el relieve real del fondo"""
    p = f"{geo.CACHE}/aral3.npy"
    if os.path.exists(p): return np.load(p)
    x0, y0, x1, y1 = _caja(PBOX); W = 1500; H = int(W * (y1 - y0) / (x1 - x0)); z = 9; N = 256 << z; X0, Y0, X1, Y1 = int(x0 * N), int(y0 * N), int(x1 * N), int(y1 * N)
    h = cv2.resize(geo.mosaic("te", z, X0, Y0, X1, Y1), (W, H), interpolation=cv2.INTER_AREA); G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r)
    g = next(shape(f["geometry"]) for f in geo.ne("ne_10m_lakes_historic") if f["properties"].get("name") == "Aral Sea"); m = _mask(shapely.transform(g, M), PBOX, W, H); d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)
    hondo = np.clip((53 - G(h, 3)) / 20, 0, 1) * .72 + .28 * np.clip(d / d.max(), 0, 1)      # cota de 1960: 53 m; lo que en 2000 aún era agua sale plano y se ordena por distancia a la orilla
    F = np.where(m > .5, .06 + .94 * np.clip(hondo, 0, 1), 0) * np.clip(m * 2 - .5, 0, 1); r = np.stack([G(F.astype(np.float32), 1.3), G(np.clip(d / 90, 0, 1).astype(np.float32), 3)], -1).astype(np.float32); np.save(p, r); return r
def hielo():
    """(orden en que se hiela 0…1, máscara de mar): primero el fondo del golfo de Botnia y el de Finlandia, y siempre antes junto a la costa"""
    p = f"{geo.CACHE}/hielo5.npy"
    if os.path.exists(p): return np.load(p)
    x0, y0, x1, y1 = _caja(FBOX); W = 1400; H = int(W * (y1 - y0) / (x1 - x0)); C = geo.countries(); t = np.zeros((H, W), np.float32)
    for c in ("FIN", "SWE", "EST", "RUS", "LVA", "NOR", "ALA", "AX"):
        if c in C: t = np.maximum(t, _mask(shapely.make_valid(shapely.clip_by_rect(shapely.make_valid(C[c][1]), x0, y0, x1, y1)), FBOX, W, H))
    lo = np.linspace(FBOX[0], FBOX[2], W)[None]; la = geo.inv(0, y0 + (np.arange(H) + .5) / H * (y1 - y0))[1][:, None]; mar = (1 - t) * (lo < 30.6)
    d = cv2.distanceTransform((t < .5).astype(np.uint8), cv2.DIST_L2, 5) * 14.5 / W      # grados hasta la costa
    bot = np.maximum((65.6 - la) / 5.5, 0) + 9 * (lo > 25.8); fin = np.maximum((30.2 - lo) / 8., 0) + 9 * (la > 60.8) + np.maximum(59.35 - la, 0) * 2.; o = np.minimum(bot, fin); o = .80 * o + .24 * np.clip(d / .9, 0, 1)
    o = o + .055 * np.sin(lo * 4.1 + 1.3 * np.sin(la * 6.3)) + .035 * np.sin(lo * 11.7 + la * 9.1)      # borde irregular, no una línea recta
    n, L, s, _ = cv2.connectedComponentsWithStats((mar > .5).astype(np.uint8)); k = np.isin(L, [i for i in range(1, n) if s[i, 4] > 9000])
    r = np.stack([cv2.GaussianBlur(np.clip(o, .001, 3).astype(np.float32), (0, 0), 5), cv2.GaussianBlur((mar * k).astype(np.float32), (0, 0), .9)], -1).astype(np.float32); np.save(p, r); return r
def placas():
    """aspecto del hielo visto desde el satélite, RGBA: color de cada placa y, en alfa, cuándo se cuaja. Hielo fijo liso junto a la costa, grandes placas partidas por canales mar adentro y trozos sueltos en el borde"""
    p = f"{geo.CACHE}/placas2.npy"
    if os.path.exists(p): return np.load(p)
    R = hielo(); W = 3000; H = int(W * R.shape[0] / R.shape[1]); o = cv2.resize(R[..., 0], (W, H), interpolation=cv2.INTER_LINEAR); m = cv2.resize(R[..., 1], (W, H), interpolation=cv2.INTER_LINEAR)
    rng = np.random.default_rng(7); G = lambda a, r: cv2.GaussianBlur(a.astype(np.float32), (0, 0), r); S = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
    def ruido(c):      # ruido suave de paso c píxeles, media 0 y desviación 1
        a = G(cv2.resize(rng.standard_normal((int(H / c) + 3, int(W / c) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), c * .18); return (a - a.mean()) / a.std()
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)
    def celdas(paso, quiebra):
        """rotura en polígonos irregulares: (ancho hasta la grieta, número de placa, centros)"""
        n = int(W * H / paso ** 2); q = np.c_[rng.uniform(0, W, n), rng.uniform(0, H, n)]; dx, dy = quiebra * ruido(paso * .30) + quiebra * .45 * ruido(paso * .10), quiebra * ruido(paso * .30) + quiebra * .45 * ruido(paso * .10)
        from scipy.spatial import cKDTree; D, I = cKDTree(q).query(np.c_[(X + dx).ravel(), (Y + dy).ravel()], k=2, workers=2); a, b = q[I[:, 0]], q[I[:, 1]]; e = (D[:, 1] ** 2 - D[:, 0] ** 2) / (2 * np.hypot(*(a - b).T) + 1e-6)      # distancia real a la grieta entre dos placas
        return e.reshape(H, W).astype(np.float32), I[:, 0].reshape(H, W), q
    N = [celdas(150, 9.), celdas(56, 4.), celdas(21, 1.8)]; suelto = S(.66, 1.06, o + .05 * ruido(90)); fijo = 1 - S(10, 34, d + 7 * ruido(40))      # suelto: cerca del borde del hielo; fijo: pegado a la costa
    zona = ruido(210); campo = ruido(85)
    abre = lambda e, w: S(w - 1.1, w + 1.1, e)      # 1 en la placa, 0 en la grieta
    g1 = abre(N[0][0], np.clip(1.3 + 1.0 * zona + 4.5 * suelto, 0, 9)); g2 = abre(N[1][0], np.clip(-.6 + .9 * campo + 3.6 * suelto, -2, 7)); g3 = abre(N[2][0], np.clip(-3.3 + .9 * campo + 4.8 * suelto, -2, 4.5))
    pl = g1 * np.where(N[1][0] > -9, g2, 1) * g3; pl = np.maximum(pl, fijo); c = [rng.uniform(0, 1, len(q[2]))[q[1]] for q in N]
    tono = .50 * c[0] + .32 * c[1] + .18 * c[2]; nieve = np.clip(.52 + .75 * (tono - .5) + .10 * zona + .05 * ruido(14) - .18 * suelto, 0, 1); nieve = nieve * (1 - fijo) + fijo * np.clip(.80 + .05 * ruido(30), 0, 1)
    joven = np.array([104, 143, 168], np.float32); vieja = np.array([236, 242, 245], np.float32); f = joven + (vieja - joven) * (.30 + .70 * nieve ** .8)[..., None]
    alto = G(pl * (.6 + .4 * nieve), 1.0) + .05 * ruido(5) + .10 * np.exp(-(N[1][0] / 2.2) ** 2) * (1 - suelto) * (c[1] > .45); gx, gy = cv2.Sobel(alto, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(alto, cv2.CV_32F, 0, 1, ksize=3); f *= np.clip(1 + .16 * (gx + gy), .78, 1.10)[..., None]      # canto de las placas y crestas de presión, con la luz del noroeste
    agua = np.array([24, 62, 92], np.float32); gris = np.array([62, 104, 132], np.float32); re = np.clip(.45 - .5 * suelto + .25 * campo, 0, .8)[..., None]; f = (agua * (1 - re) + gris * re) * (1 - pl[..., None]) + f * pl[..., None]
    k = o.copy()      # cada placa se cuaja de una vez, no a medio cortar
    for (e, i, q), w in zip(N[1:], (.55, .45)): yy, xx = np.clip(q[:, 1].astype(int), 0, H - 1), np.clip(q[:, 0].astype(int), 0, W - 1); k += w * ((o[yy, xx] + rng.normal(0, .035, len(q)))[i] - o)
    r = np.dstack([np.clip(f, 0, 255), np.clip(k / 1.6, 0, 1) * 255]).astype(np.uint8); np.save(p, r); return r
def _costa(C, c, n, vec):
    """línea de costa del trozo principal de un país: su contorno menos las fronteras con los vecinos"""
    g = max(getattr(C[c][n], "geoms", [C[c][n]]), key=lambda q: q.area); b = shapely.make_valid(g).bounds; v = shapely.union_all([shapely.make_valid(shapely.clip_by_rect(shapely.make_valid(C[x][n]), b[0] - 1e-3, b[1] - 1e-3, b[2] + 1e-3, b[3] + 1e-3)) for x in vec]).buffer((4e-6, 1.1e-5, 6e-5)[n])
    if c == "FIN":      # del río Tornio a la frontera rusa: se salta los cortes de un vértice
        a = np.array(g.exterior.coords)[:-1]; t = shapely.distance(shapely.points(a), v) > 2e-5; i = np.where(~t)[0]; h = np.diff(np.r_[i, i[0] + len(a)]); j = int(np.argmax([np.hypot(*np.diff(np.take(a, range(q, q + w + 1), 0, mode="wrap"), axis=0).T).sum() for q, w in zip(i, h)])); return shapely.LineString(np.take(a, range(i[j] + 1, i[j] + h[j]), 0, mode="wrap"))
    l = shapely.LineString(g.exterior.coords).difference(v); l = linemerge(l) if l.geom_type != "LineString" else l; return max(getattr(l, "geoms", [l]), key=lambda q: q.length)
def _km(l): a = LL(l.coords); d = np.diff(a, axis=0); return float(np.hypot(d[:, 0] * np.cos(np.radians(a[:-1, 1])), d[:, 1]).sum() * 111.2)
def zonas():
    p = f"{geo.CACHE}/zonas_costas10.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    C = geo.countries(); z = {}
    z["_costa"] = {c: LL(_costa(C, c, n, v).coords) for c, n, v in (("FIN", 1, ("SWE", "NOR", "RUS")), ("NAM", 1, ("AGO", "ZAF", "BWA")), ("COD", 0, ("AGO", "COG", "CAF", "SDS", "SDN", "UGA", "RWA", "BDI", "TZA", "ZMB")), ("BIH", 0, ("HRV", "MNE", "SRB")))}
    for c, a in z["_costa"].items(): z["_costa"][c] = a if a[0][1] > a[-1][1] else a[::-1]      # de norte a sur
    a = z["_costa"]["COD"]; i = int(np.argmax((a[:, 1] < -5.99) | (a[:, 0] > 12.42))); z["_costa"]["COD"] = a[:i + 1]      # solo el mar abierto: se corta en la punta de Banana, en la boca del río
    a = z["_costa"]["NAM"]; z["_costa"]["ESQ"] = a[(a[:, 1] < -17.2) & (a[:, 1] > -21.18)]      # parque de la Costa de los Esqueletos: del Kunene al Ugab
    l = _costa(C, "PER", 0, ("CHL", "BOL", "ECU", "COL", "BRA")); a = LL(shapely.segmentize(l, 2e-6).coords); a = a[(a[:, 1] < -17.60) & (a[:, 1] > -18.0)]; a = a if a[0][0] < a[-1][0] else a[::-1]; r = np.hypot((a[:, 0] + 71.345) * math.cos(math.radians(17.7)), a[:, 1] + 17.644) * 111.2; a = a[(a[:, 0] > -71.33) & (r > 14)]      # Boliviamar: de 14 a 17 km al sur del puerto de Ilo, según la prensa
    d = np.r_[0, np.cumsum(np.hypot(np.diff(a[:, 0]) * math.cos(math.radians(17.8)), np.diff(a[:, 1])) * 111.2)]; z["_costa"]["PLAYA"] = a[d <= 5.0]
    # México, con su superficie real, colocado sobre el Congo
    g = C["MEX"][1]; l0, d0 = 23.9, -3.6; c1 = np.array([float(geo.mx(-102.2)), float(geo.my(24.2))]); c2 = np.array([float(geo.mx(l0)), float(geo.my(d0))]); k = math.cos(math.radians(24.2)) / math.cos(math.radians(d0)); z["MEX_"] = tuple(shapely.transform(q, lambda a: c2 + (a - c1) * k) for q in C["MEX"]); z["_ale"] = (tuple(c1), tuple(c2), 1 / k)
    s = next(shape(f["geometry"]) for f in geo.ne("ne_10m_admin_1_states_provinces") if f["properties"]["adm0_a3"] == "CHL" and "ntofag" in (f["properties"]["name"] or "")); s = shapely.make_valid(shapely.clip_by_rect(s, -72, -24, -66, -20)); z["LIT"] = geo.niveles(shapely.transform(s, M), -22.5)      # litoral boliviano hasta 1879, aproximado: región de Antofagasta al norte del paralelo 24
    pickle.dump(z, open(p, "wb")); return z
if __name__ == "__main__":
    z = zonas(); [print(c, len(a), a[0].round(3), a[-1].round(3), round(_km(shapely.LineString(M(a)))), "km") for c, a in z["_costa"].items()]
    A = lambda g, la: sum(q.area for q in getattr(g, "geoms", [g])) * (40075 * math.cos(math.radians(la))) ** 2
    print("México sobre el Congo", round(A(z["MEX_"][1], -3.6)), "Congo", round(A(geo.countries()["COD"][1], -3))); a = np.hypot((MOY[0] - AGUA[0]) * math.cos(math.radians(44.1)), MOY[1] - AGUA[1]) * 111.2; print("Moynaq-agua", round(float(a)))
    cv2.imwrite("out/r.png", np.hstack([cv2.resize((np.clip(q[..., i], 0, 1) * 255).astype(np.uint8), (600, 800)) for q in (aral(), hielo()) for i in (0, 1)]))
