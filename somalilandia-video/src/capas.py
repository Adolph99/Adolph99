"""Geometrías propias del vídeo: Somalilandia (lo que reclama, antiguo protectorado británico) y el resto de Somalia."""
import os, pickle, numpy as np, shapely
from shapely.geometry import shape
import geo
pol = lambda g: shapely.MultiPolygon([q for y in getattr(g, "geoms", [g]) for q in getattr(y, "geoms", [y]) if q.geom_type == "Polygon" and q.area > 1e-10])
def merc(f): return shapely.make_valid(shapely.transform(shape(f["geometry"]), lambda a: np.c_[geo.mx(a[:, 0]), geo.my(a[:, 1])]))
def zonas():
    """costa y frontera con Etiopía de OpenStreetMap; la divisoria interior, de Natural Earth"""
    p = f"{geo.CACHE}/zonas_sol.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    F = geo.ne("ne_10m_admin_0_countries"); A = {f["properties"]["ADM0_A3"]: f for f in F if f["properties"]["ADM0_A3"] in ("SOM", "SOL")}
    S, R = merc(A["SOL"]), merc(A["SOM"]); som = shapely.make_valid(geo.countries()["SOM"][0]); s = pol(som.intersection(S.buffer(1.2e-4).difference(R))); r = pol(som.difference(s.buffer(1e-8)))
    q = max(s.geoms, key=lambda y: y.area); r = pol(r.union(shapely.union_all([y for y in r.geoms if y.area < 1e-9])))
    z = {"SOL": geo.niveles(s, 9.5), "SOMR": geo.niveles(r, 5)}; b = shapely.line_merge(q.exterior.intersection(max(r.geoms, key=lambda y: y.area).buffer(3e-7))); b = max(getattr(b, "geoms", [b]), key=lambda l: l.length); a = np.array(b.coords)
    z["_div"] = np.c_[geo.inv(a[:, 0], a[:, 1])]; e = np.array(q.exterior.coords)[:, :2]; z["_borde"] = np.c_[geo.inv(e[:, 0], e[:, 1])]; pickle.dump(z, open(p, "wb")); return z
def todo(): return np.zeros((8, 8), np.uint8), np.zeros((8, 8, 4), np.uint8), np.zeros((8, 8, 2), np.float16), (0., 0., 1., 1.)
if __name__ == "__main__":
    z = zonas(); P = geo.countries(); km = lambda g, la: g.area * (40075 * np.cos(np.radians(la))) ** 2
    for k in ("SOL", "SOMR"): b = z[k][0].bounds; print(k, round(km(z[k][0], 9.6 if k == "SOL" else 5)), "km²", len(z[k][0].geoms), geo.inv(b[0], b[3]), geo.inv(b[2], b[1]))
    print("divisoria", z["_div"][[0, -1]].round(2).tolist(), len(z["_div"])); print("borde", len(z["_borde"])); print([c for c in ("ISR", "PSE", "PSX", "ESH", "SAH", "TWN", "KOS", "VAT", "USA", "GBR", "YEM", "DJI") if c in P]); print(sorted(P))
