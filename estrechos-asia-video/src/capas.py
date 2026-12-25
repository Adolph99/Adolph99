"""Geometrías propias del vídeo: el golfo Pérsico como superficie que se puede encender y lo mínimo que pide el motor."""
import os, pickle, numpy as np, shapely
from shapely.geometry import shape
import geo
def zonas():
    p = f"{geo.CACHE}/zonas_e1.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    f = next(q for q in geo.ne("ne_10m_geography_marine_polys") if q["properties"]["name"] == "Persian Gulf"); g = shapely.make_valid(shapely.transform(shape(f["geometry"]), lambda a: np.c_[geo.mx(a[:, 0]), geo.my(a[:, 1])]))
    P = geo.countries(); g = g.buffer(3e-5).difference(shapely.union_all([shapely.make_valid(P[c][2]) for c in "IRN IRQ KWT SAU BHR QAT ARE OMN".split()])); g = max(getattr(g, "geoms", [g]), key=lambda q: q.area); g = shapely.MultiPolygon([shapely.Polygon(g.exterior, [h for h in g.interiors if shapely.Polygon(h).area > 2e-7])])
    r = {"GOLFO": (g,) * 4}; pickle.dump(r, open(p, "wb")); return r
def costa_golfo():
    """la orilla del golfo Pérsico sin la raya recta que lo cierra en Ormuz ni en el fondo"""
    P = geo.countries(); g = zonas()["GOLFO"][0]; T = shapely.union_all([shapely.make_valid(P[c][2]) for c in "IRN IRQ KWT SAU BHR QAT ARE OMN".split()]).buffer(2e-6); q = shapely.line_merge(shapely.union_all([shapely.LineString(y.exterior.coords) for y in g.geoms]).intersection(T))
    return [np.c_[geo.inv(*np.array(l.coords).T[:2])] for l in getattr(q, "geoms", [q]) if l.length > 8e-4]
def todo(): return np.zeros((8, 8), np.uint8), np.zeros((8, 8, 4), np.uint8), np.zeros((8, 8, 2), np.float16), (0., 0., 1., 1.)
