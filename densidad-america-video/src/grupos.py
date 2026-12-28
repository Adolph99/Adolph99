"""Grupos de celdas que se resaltan (máximo 8) y líneas. Uso: python3 src/grupos.py TRABAJO → cache/grupos.npz (antes: paises.py y capas.py)"""
import sys, json, numpy as np, shapely
from scipy.spatial import cKDTree
S = sys.argv[1]; C = np.load(S + "/data/cells.npz"); m = C["d"] > 1; lon, lat, p = C["lon"][m], C["lat"][m], C["pop"][m] / 1e6; q = np.load(S + "/cache/nombres.npz"); N, R = q["N"][m], q["R"][m]
xyz = lambda lo, la: 6371 * np.stack([np.cos(np.radians(la)) * np.cos(np.radians(lo)), np.cos(np.radians(la)) * np.sin(np.radians(lo)), np.sin(np.radians(la))], 1)
cerca = lambda c: cKDTree(xyz(c[:, 0], c[:, 1])).query(xyz(lon, lat))[0]
fs = [f for f in json.load(open(S + "/data/rivers.geojson"))["features"] if f["geometry"] and (f["properties"]["scalerank"] or 9) <= 7]; caja = shapely.box(-76, -9.5, -49, 2.5)   # grandes ríos amazónicos
RI = [shapely.get_coordinates(g) for f in fs for g in shapely.get_parts(shapely.line_merge(shapely.intersection(shapely.geometry.shape(f["geometry"]), caja))) if g.geom_type == "LineString" and g.length > 1]
c = shapely.get_coordinates(shapely.segmentize(shapely.MultiLineString(RI), .03)); o = np.argsort(-C["d"][m]); medio = np.zeros(len(p), bool); medio[o[:np.searchsorted(np.cumsum(p[o]), C["pop"].sum() / 2e6)]] = True
ba = lambda lo, la, r: cerca(np.array([[lo, la]])) < r
# un mismo grupo puede llevar dos zonas que nunca salen juntas en pantalla
G = dict(medio=medio, sur_canada=(N == "Canada") & (lat < 47.6), boswash_lima=(N == "United States of America") & (lat > 38.6) & (lat < 43) & (lon > -77.8) & (lat > np.interp(lon, [-77.8, -75, -73, -70.5], [38.5, 38.9, 40.4, 41.2])) & (lat < np.interp(lon, [-77.8, -75.5, -73.5, -70.5], [39.6, 40.7, 41.8, 43])) | (N == "Peru") & ba(-77.03, -12.05, 60),
         mexico_bogota=(N == "Mexico") & (lat > 18.3) & (lat < 21.5) & (lon > -104) & (lon < -96.5) | (abs(lon + 74.12) < .2) & (abs(lat - 4.66) < .2), espanola=np.isin(N, ["Haiti", "Dominican Rep."]), manaus=(abs(lon + 60) < .45) & (abs(lat + 3.05) < .35),
         rios=(cerca(c) < 15) & (lon > -76) & (lon < -49) & (lat > -9.5) & (lat < 2.5), chaco=(N == "Paraguay") & (lon < np.interp(lat, [-27.5, -25.3, -23.4, -22, -19], [-58.6, -57.7, -57.45, -57.95, -58.1])))
n = np.load(S + "/cache/capas.npz")["ind"].sum(); np.savez(S + "/cache/grupos.npz", nombres=list(G), m=np.array([np.r_[g, np.zeros(n, bool)] for g in G.values()]), rios=np.array(RI, dtype=object))
print({k: round(p[g].sum(), 1) for k, g in G.items()}, len(RI), "ríos; mitad:", medio.mean())
