"""Geometrías propias del vídeo: las regiones que dan letras a Pakistán, Cachemira y las repúblicas soviéticas."""
import os, pickle, numpy as np, shapely
from shapely.geometry import shape
import geo
pol = lambda g: shapely.MultiPolygon([q for y in getattr(g, "geoms", [g]) for q in getattr(y, "geoms", [y]) if q.geom_type == "Polygon" and q.area > 1e-12])
STAN = "KAZ KGZ TJK TKM UZB AFG PAK".split(); CINCO = STAN[:5]
REG = dict(P_PUN=("Punjab", "F.C.T."), P_KPK=("K.P.", "F.A.T.A."), P_SIN=("Sind",), P_BAL=("Baluchistan",))
def merc(f): return shapely.make_valid(shapely.transform(shape(f["geometry"]), lambda a: np.c_[geo.mx(a[:, 0]), geo.my(a[:, 1])]))
def regiones():
    """provincias actuales de Pakistán (Natural Earth) ajustadas a la frontera fina, y la región entera de Cachemira"""
    r = {}; cas = []
    for f in geo.ne("ne_10m_admin_1_states_provinces"):
        p = f["properties"]; a, n = p["adm0_a3"], str(p["name"]); r.setdefault(a, {})[n] = f
    return r
def zonas():
    p = f"{geo.CACHE}/zonas_stan.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    R = regiones(); P = geo.countries(); r = {}
    en = lambda a, *n: [merc(f) for k, f in R.get(a, {}).items() if any(q.lower() in k.lower() for q in n)]
    cas = en("PAK", "Azad", "Gilgit", "Northern Areas") + en("IND", "Jammu", "Ladakh") + [merc(f) for f in R.get("KAS", {}).values()]
    C = shapely.union_all([q.buffer(8e-6) for q in cas]).buffer(-8e-6); C = pol(max(getattr(C, "geoms", [C]), key=lambda q: q.area)); C = pol(shapely.MultiPolygon([shapely.Polygon(q.exterior) for q in C.geoms]))
    r["P_CAS"] = geo.niveles(C, 35)
    G = {k: shapely.union_all(en("PAK", *n)) for k, n in dict(P_PUN=("Punjab", "F.C.T", "Islamabad"), P_KPK=("K.P", "Khyber", "F.A.T.A", "Federally"), P_SIN=("Sind",), P_BAL=("Baloch", "Baluch")).items()}
    pak = shapely.make_valid(P["PAK"][1]).difference(C); usado = shapely.union_all(list(G.values()))
    for k, g in G.items():      # el borde exterior es el de la frontera fina; el interior, el de la provincia
        o = shapely.union_all([q for j, q in G.items() if j != k]); q = pol(pak.intersection(g.buffer(6e-5).difference(o).union(g))); r[k] = geo.niveles(q, 30)
    pickle.dump(r, open(p, "wb")); return r
def todo():
    """lo que pide el motor: texturas que aquí no se usan"""
    return np.zeros((8, 8), np.uint8), np.zeros((8, 8, 4), np.uint8), np.zeros((8, 8, 2), np.float16), (0., 0., 1., 1.)
if __name__ == "__main__":
    P = geo.countries(); print(len(P), "países")
    for a, d in regiones().items():
        if a in ("PAK", "KAS", "SAH"): print(a, list(d))
        if a == "IND": print(a, [n for n in d if n[0] in "JLK"])
    for k, g in zonas().items(): b = g[1].bounds; print(k, [tuple(round(float(q), 2) for q in geo.inv(*b[i:i + 2])) for i in (0, 2)], len(g[1].geoms) if hasattr(g[1], "geoms") else 1)
