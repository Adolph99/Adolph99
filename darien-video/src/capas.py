"""Geometrías propias: el Darién (provincia panameña, comarca Emberá-Wounaan y subregión colombiana), comarcas indígenas y la Panamericana. Todo de OpenStreetMap."""
import os, json, pickle, math, numpy as np, shapely
import geo
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "")
pol = lambda g: shapely.MultiPolygon([q for y in getattr(g, "geoms", [g]) for q in getattr(y, "geoms", [y]) if q.geom_type == "Polygon" and q.area > 1e-11])
M = lambda a: np.c_[geo.mx(np.array(a)[:, 0]), geo.my(np.array(a)[:, 1])]
def zonas():
    """los límites administrativos de OSM llegan hasta el mar territorial: se recortan con la costa"""
    p = f"{geo.CACHE}/zonas_darien.pkl"; L = json.load(open(D + "limites.json"))
    if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(D + "limites.json"): return pickle.load(open(p, "rb"))
    C = {c: shapely.make_valid(geo.countries()[c][0]) for c in ("PAN", "COL")}; g = {}
    for k, v in L.items():
        q = shapely.make_valid(shapely.union_all([shapely.Polygon(M(a)) for a in v["anillos"]])); g[k] = pol(q.intersection(C[v["pais"]]))
    lim = lambda q: pol(shapely.union_all([y for y in q.geoms if y.area > 2e-10]))
    dar = lim(pol(shapely.union_all([g["darien_pa"], *([g["embera"]] if "embera" in g else []), *([g["wargandi"]] if "wargandi" in g else []), g["darien_co"]]).buffer(2e-6).buffer(-2e-6)))
    z = {"DAR": geo.niveles(dar, 8), "DARP": geo.niveles(lim(g["darien_pa"]), 8), "DARC": geo.niveles(lim(g["darien_co"]), 8)}
    ind = [g[k] for k in ("embera", "wargandi", "guna_yala", "madungandi") if k in g]; z["COMAR"] = geo.niveles(lim(pol(shapely.union_all(ind))), 8.8) if ind else z["DARP"]
    k = 1.1e-5; e = dar.buffer(k).buffer(-k); e = max(getattr(e, 'geoms', [e]), key=lambda q: q.area).exterior.coords; e = np.array(shapely.LineString(e).simplify(4e-7).coords);      # los esteros de menos de ~900 m de ancho no se repasan con línea: de lejos solo harían un borrón
    z["_borde"] = np.c_[geo.inv(e[:, 0], e[:, 1])]; pickle.dump(z, open(p, "wb")); return z
def todo(): return np.zeros((8, 8), np.uint8), np.zeros((8, 8, 4), np.uint8), np.zeros((8, 8, 2), np.float16), (0., 0., 1., 1.)
if __name__ == "__main__":
    z = zonas(); km = lambda g: g.area * (40075 * math.cos(math.radians(8))) ** 2
    for k in z:
        if k[0] != "_": print(k, round(km(z[k][0])), "km²", [round(float(q), 2) for q in (*geo.inv(*z[k][0].bounds[:2]), *geo.inv(*z[k][0].bounds[2:]))], [sum(len(r.exterior.coords) for r in getattr(q, "geoms", [q])) for q in z[k]])
    print("borde", len(z["_borde"]))
