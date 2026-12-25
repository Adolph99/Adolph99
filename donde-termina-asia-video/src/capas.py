"""Geometrías propias del vídeo: los países partidos por la línea, los dos continentes y el orden en que avanza la línea al moverse."""
import os, pickle, numpy as np, cv2, shapely
import geo, linea
L = linea.todo(); M = lambda P: np.c_[geo.mx(np.asarray(P)[:, 0]), geo.my(np.asarray(P)[:, 1])]
HOY = np.vstack([L[k] for k in ("ural", "rio", "caspio", "caucaso", "negro", "bosforo", "marmara")])     # de norte a sur
ANTES = np.vstack([L["norte"][::-1], L["don"][::-1], L["azov"]])                                        # del mar Blanco a Kerch
NORTE = [(-30, 84), (62, 84), (75, 82), (72, 78), (69.5, 76.8), (64, 71.6), (64.5, 69.8)]       # Nueva Zembla y Tierra de Francisco José quedan en Europa
EUROPA = "ALB AND AUT BEL BGR BIH BLR CHE CZE DEU DNK ESP EST FIN FRA GBR GGY GRC HRV HUN IMN IRL ISL ITA JEY KOS LIE LTU LUX LVA MCO MDA MKD MLT MNE NLD NOR POL PRT ROU SMR SRB SVK SVN SWE UKR VAT FRO ALA GIB".split()
ASIA = "AFG ARE ARM BGD BHR BRN BTN CHN CYP IDN IND IRN IRQ ISR JOR JPN KGZ KHM KOR KWT LAO LBN LKA MDV MMR MNG MYS NPL OMN PAK PHL PRK PSE QAT SAU SGP SYR THA TJK TKM TLS TWN UZB VNM YEM HKG MAC".split()
PARTIDOS = "RUS KAZ GEO AZE TUR".split()
pol = lambda g: shapely.MultiPolygon([q for y in getattr(g, "geoms", [g]) for q in getattr(y, "geoms", [y]) if q.geom_type == "Polygon" and q.area > 1e-12])
FINO = ("TUR", "EGY")      # solo Estambul y Suez se ven tan de cerca como para pedir la versión de 100 m
def cuatro(f, g, fino=False): q = [pol(f(shapely.make_valid(x))) for x in (g if fino else g[1:])]; return tuple(q if fino else [q[0]] + q)
def funde(lst, e=4e-6): return pol(shapely.union_all([shapely.make_valid(q).buffer(e, quad_segs=1, join_style='mitre') for q in lst]).buffer(-e, quad_segs=1, join_style='mitre'))
def geometrias():
    p = f"{geo.CACHE}/partes3.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    P = geo.countries(); r = {}; sur = [(25.6, 39.7), (22, 34.5), (-30, 30)]
    eu = shapely.make_valid(shapely.Polygon(M(NORTE + HOY.tolist() + sur))); don = shapely.make_valid(shapely.Polygon(M([(-30, 84), (43, 84), (42, 68), (40.8, 65.4)] + ANTES.tolist() + [(36.2, 43.8), (29.7, 41.55)] + np.vstack([L["bosforo"], L["marmara"]]).tolist() + sur)))
    import time; t0 = time.time(); di = lambda n: print(n, round(time.time() - t0, 1), flush=True)
    for c in PARTIDOS: r[c + "_E"] = cuatro(lambda q: q.intersection(eu), P[c], c in FINO); r[c + "_A"] = cuatro(lambda q: q.difference(eu), P[c], c in FINO)
    # Chukotka cruza el meridiano 180: se repite a la derecha para que Rusia salga entera
    r["RUS_A"] = tuple(pol(shapely.union_all([g, shapely.transform(shapely.make_valid(g).intersection(shapely.box(0, 0, .06, 1)), lambda a: a + [1, 0])])) for g in r["RUS_A"])
    # Turquía ya viene separada por el estrecho: cada trozo entero va a su lado, sin cortar la orilla
    def lado(g, k): return pol(shapely.union_all([q for q in getattr(shapely.make_valid(g), "geoms", [g]) if q.geom_type == "Polygon" and (q.intersection(eu).area > .5 * q.area) == k]))
    r["TUR_E"], r["TUR_A"] = (tuple(lado(g, k) for g in P["TUR"]) for k in (True, False))
    di('partidos')
    fra = shapely.box(float(geo.mx(-12)), 0, float(geo.mx(40)), float(geo.my(34))); esp = fra
    def junta(e, a, n):
        E = [P[c][n] for c in EUROPA]; E = [shapely.make_valid(q).intersection(shapely.box(float(geo.mx(-32)), 0, 1, float(geo.my(34)))) for q in E]; return funde(E + [r[c + "_E"][n] for c in e]), funde([P[c][n] for c in ASIA if c != "IDN"] + [r[c + "_A"][n] for c in a] + [shapely.make_valid(P["IDN"][n]).intersection(shapely.box(0, 0, float(geo.mx(130.0)), 1)), r["SINAI"][n]])
    # canal de Suez y Nueva Guinea
    sue = [(32.33, 31.6), (32.31, 31.25), (32.33, 30.7), (32.35, 30.45), (32.45, 30.3), (32.56, 30.0), (32.58, 29.85), (32.7, 29.3), (33.6, 28.0), (34.4, 27.2), (37, 27), (37, 32)]
    s = shapely.Polygon(M(sue)); r["SINAI"] = cuatro(lambda q: q.intersection(s), P["EGY"], True); r["EGY_AF"] = cuatro(lambda q: q.difference(s), P["EGY"], True)
    x = shapely.box(float(geo.mx(129.6)), float(geo.my(1.6)), float(geo.mx(141.6)), float(geo.my(-9.6))); aru = shapely.box(float(geo.mx(129.6)), float(geo.my(-5.2)), float(geo.mx(136.4)), float(geo.my(-9.6))); x = x.difference(aru).difference(shapely.box(float(geo.mx(129.6)), float(geo.my(-2.6)), float(geo.mx(131.6)), float(geo.my(-5.3)))); r["IDN_NG"] = cuatro(lambda q: q.intersection(x), P["IDN"]); r["IDN_A"] = cuatro(lambda q: q.difference(x), P["IDN"])
    di('canal')
    e2, a2 = junta(PARTIDOS, PARTIDOS, 2); e3, a3 = junta(PARTIDOS, PARTIDOS, 3); r["EUR"], r["ASI"] = (e2, e2, e2, e3), (a2, a2, a2, a3); w2, w3 = funde([e2, a2], 1.2e-5), funde([e3, a3], 1.2e-5); r["EURASIA"] = (w2, w2, w2, w3)
    di('continentes')
    r["EU_DON"] = cuatro(lambda q: q.intersection(don), r["EUR"]); r["ZONA"] = cuatro(lambda q: q.difference(don), r["EUR"])
    di('zona')
    # Cáucaso de cerca: con las fronteras finas
    c = shapely.box(float(geo.mx(32)), float(geo.my(52)), float(geo.mx(57)), float(geo.my(35))); km = shapely.make_valid(shapely.Polygon(M([(36.0, 60), (36.0, 45.25), (36.5, 45.3)] + L["azov"][:-8][::-1].tolist() + L["manych"].tolist() + [(49, 44.6), (49, 60)])))
    E = funde([shapely.make_valid(q).intersection(c) for q in (P["UKR"][1], *[r[k + "_E"][1] for k in ("RUS", "KAZ", "GEO", "AZE")])]); A = funde([shapely.make_valid(q).intersection(c) for q in (*[r[k + "_A"][1] for k in ("RUS", "KAZ", "GEO", "AZE", "TUR")], *[P[k][1] for k in ("ARM", "IRN", "IRQ", "SYR", "TKM", "UZB")])])
    r["C_N"], r["C_Z"], r["C_S"] = (tuple([pol(q)] * 4) for q in (E.intersection(km), E.difference(km), A))
    di('caucaso')
    # Grecia al tamaño real que tendría junto a Kazajistán (la proyección agranda lo que está más al norte)
    k = np.cos(np.radians(39.0)) / np.cos(np.radians(GRE[1])); o = np.array([float(geo.mx(23.4)), float(geo.my(38.9))]); d = np.array([float(geo.mx(GRE[0])), float(geo.my(GRE[1]))]); r["GRE2"] = tuple(shapely.transform(q, lambda a: (a - o) * k + d) for q in P["GRC"])
    pickle.dump(r, open(p, "wb")); return r
GRE = (59.6, 47.6)
def area(g):
    """km² reales de una geometría mercator"""
    t = 0.
    for q in getattr(g, "geoms", [g]):
        for i, a in enumerate((q.exterior, *q.interiors)):
            a = np.array(a.coords)[:, :2]; lo, la = geo.inv(a[:, 0], a[:, 1]); lo, s = np.radians(lo), np.sin(np.radians(la)); t += (1 if i == 0 else -1) * abs(((lo[1:] - lo[:-1]) * (s[1:] + s[:-1]) / 2).sum()) * 6371.007 ** 2
    return t
def orden():
    """0 en la línea de partida y 1 en la de llegada. Canal 0: del Don a los Urales; canal 1: de la cresta del Cáucaso a Kuma-Mánich"""
    p = f"{geo.CACHE}/orden3.npz"
    if os.path.exists(p): d = np.load(p); return d["c"], tuple(d["b"])
    x0, x1, y0, y1 = float(geo.mx(30)), float(geo.mx(72)), float(geo.my(74)), float(geo.my(39)); w = 3600; k = w / (x1 - x0); h = int((y1 - y0) * k)
    def dist(P): m = np.full((h, w), 255, np.uint8); cv2.polylines(m, [np.round((M(P) - [x0, y0]) * k * 16).astype(np.int32)], False, 0, 1, 8, 4); return cv2.distanceTransform(m, cv2.DIST_L2, 5) + .3
    a = dist(np.vstack([[(41, 72)], [(40.8, 65.4)], ANTES])); b = dist(np.vstack([NORTE[2:], np.vstack([L[q] for q in ("ural", "rio", "caspio", "caucaso", "negro")])])); c = dist(np.vstack([L["caucaso"]])); d = dist(np.vstack([L["azov"][::-1], L["manych"]]))
    o = np.dstack([a / (a + b), c / (c + d)]).astype(np.float16); np.savez(p, c=o, b=np.array([x0, y0, 1 / (x1 - x0), 1 / (y1 - y0)])); return orden()
def todo():
    """lo que pide el motor: dos texturas que aquí no se usan, el orden de avance y su caja"""
    c, b = orden(); return np.zeros((8, 8), np.uint8), np.zeros((8, 8, 4), np.uint8), c, tuple(float(q) for q in b)
def zonas():
    p = f"{geo.CACHE}/zonas3.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    r = geometrias(); r["C_Z"] = tuple([pol(max(shapely.make_valid(r["C_Z"][0]).geoms, key=lambda q: q.area))] * 4)      # solo la franja entre la cresta y Kuma-Manych
    z = shapely.make_valid(r["C_Z"][0]); d = [pol(shapely.make_valid(q).difference(z.buffer(3e-6))) for q in r["EUR"][2:]]; r["EUR_KM"] = (d[0], d[0], *d); pickle.dump(r, open(p, "wb")); return r
def medio():
    """la línea por el centro del Bósforo, a igual distancia de las dos orillas"""
    p = f"{geo.CACHE}/medio.npy"
    if os.path.exists(p): return np.load(p)
    r = geometrias(); c = shapely.box(float(geo.mx(28.8)), float(geo.my(41.35)), float(geo.mx(29.3)), float(geo.my(40.9))); E, A = (shapely.make_valid(r[k][0]).intersection(c) for k in ("TUR_E", "TUR_A")); o = []
    for la in np.linspace(41.225, 41.005, 60):
        a, b = 28.9, 29.25
        for _ in range(22):
            m = (a + b) / 2; q = shapely.Point(float(geo.mx(m)), float(geo.my(la))); a, b = (m, b) if E.distance(q) < A.distance(q) else (a, m)
        o.append((a, la))
    o = np.array(o); o[1:-1, 0] = (o[:-2, 0] + 2 * o[1:-1, 0] + o[2:, 0]) / 4; np.save(p, o); return o
def estrecho():
    """los dos puntos más cercanos de las orillas del Bósforo"""
    P = geo.countries()["TUR"][0]; c = lambda a, b, u, v: shapely.make_valid(P).intersection(shapely.box(float(geo.mx(a)), float(geo.my(v)), float(geo.mx(b)), float(geo.my(u)))); g = c(28.99, 29.11, 41.03, 41.17); G = sorted([q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon"], key=lambda q: -q.area)[:2]; l = np.array(shapely.shortest_line(*G).coords); lo, la = geo.inv(l[:, 0], l[:, 1]); return np.c_[lo, la], float(np.hypot(*(l[1] - l[0])) * 40075016 * np.cos(np.radians(la.mean())))
if __name__ == "__main__":
    r = geometrias(); c, b = orden(); print(c.shape, b)
    for k in ("KAZ_E", "KAZ_A", "RUS_E", "RUS_A", "TUR_E", "TUR_A", "GRE2", "GEO_E", "AZE_E", "SINAI", "IDN_NG"): print(k, round(area(r[k][1])))
    zonas(); print("Bósforo", *estrecho())
    print("Grecia", round(area(geo.countries()["GRC"][1])))
