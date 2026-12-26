"""Geometrías propias del vídeo: Transnistria y el resto de Moldavia, el Sáhara Occidental a un lado y otro del muro, Marruecos sin él, Cataluña y Euskadi, y Somalilandia."""
import os, pickle, numpy as np, shapely
from shapely.geometry import shape
import geo
pol = lambda g: shapely.MultiPolygon([q for y in getattr(g, "geoms", [g]) for q in getattr(y, "geoms", [y]) if q.geom_type == "Polygon" and q.area > 1e-11])
def merc(f): return shapely.make_valid(shapely.transform(shape(f["geometry"]), lambda a: np.c_[geo.mx(a[:, 0]), geo.my(a[:, 1])]))
def zonas():
    """costas y fronteras de OpenStreetMap; las líneas interiores (Dniéster, muro del Sáhara, regiones), de Natural Earth"""
    p = f"{geo.CACHE}/zonas_quien.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    P = geo.countries(); V = lambda c: shapely.make_valid(P[c][0]); F = {f["properties"]["ADM0_A3"]: f for f in geo.ne("ne_10m_admin_0_countries")}; z = {}
    def corta(pais, dentro, fuera, ancho=1.2e-4):
        """parte de `pais` (OSM) que cae en `dentro`, apurando hasta la frontera exacta"""
        s = pol(pais.intersection(dentro.buffer(ancho).difference(fuera))); s = pol(shapely.union_all([y for y in s.geoms if y.area > .002 * s.area])); return s, pol(pais.difference(s.buffer(1e-9)))
    T = [merc(f) for f in geo.ne("ne_10m_admin_0_disputed_areas") if f["properties"]["BRK_NAME"] == "Transnistria"][0]; m = merc(F["MDA"]).difference(T.buffer(1e-7)); s, r = corta(V("MDA"), T, m); z["TRN"], z["MDAR"] = geo.niveles(s, 47.2), geo.niveles(r, 47)
    q = max(s.geoms, key=lambda y: y.area); e = np.array(q.exterior.coords)[:, :2]; z["_trn"] = np.c_[geo.inv(e[:, 0], e[:, 1])]
    S = merc(F["SAH"]); esh = V("ESH"); este = pol(esh.intersection(S.buffer(1e-6))); z["ESHE"] = geo.niveles(este, 24.5); z["ESHW"] = geo.niveles(pol(esh.difference(este.buffer(1e-9))), 24.5); z["MARN"] = geo.niveles(pol(V("MAR").difference(esh.buffer(2e-7))), 30)
    R = {}
    for f in geo.ne("ne_10m_admin_1_states_provinces"):
        if f["properties"]["adm0_a3"] == "ESP": R.setdefault({"Cataluña": "CAT", "País Vasco": "EUS"}.get(f["properties"]["region"], "x"), []).append(merc(f))
    R = {k: shapely.union_all(v) for k, v in R.items()}
    for k, o in (("CAT", "EUS"), ("EUS", "CAT")): z[k] = geo.niveles(corta(V("ESP"), R[k], shapely.union_all([R["x"], R[o]]), 3e-5)[0], 42)
    o = f"{geo.CACHE}/zonas_sol.pkl"; A = {k: merc(F[k]) for k in ("SOM", "SOL")}; s, r = corta(V("SOM"), A["SOL"], A["SOM"]); z["SOL"], z["SOMR"] = geo.niveles(s, 9.5), geo.niveles(r, 5)
    pickle.dump(z, open(p, "wb")); return z
def todo(): return np.zeros((8, 8), np.uint8), np.zeros((8, 8, 4), np.uint8), np.zeros((8, 8, 2), np.float16), (0., 0., 1., 1.)
if __name__ == "__main__":
    z = zonas(); km = lambda g, la: round(g.area * (40075 * np.cos(np.radians(la))) ** 2)
    for k, la in (("TRN", 47.2), ("MDAR", 47), ("ESHW", 24.5), ("ESHE", 24.5), ("MARN", 31), ("CAT", 41.8), ("EUS", 43), ("SOL", 9.6)): b = z[k][0].bounds; print(k, km(z[k][0], la), "km²", len(getattr(z[k][0], "geoms", [0])), [round(float(x), 2) for x in (*geo.inv(b[0], b[3]), *geo.inv(b[2], b[1]))])
