"""Grupos de celdas que se resaltan (máximo 8) y líneas. Uso: python3 src/grupos.py TRABAJO → cache/grupos.npz (antes: paises.py y capas.py)"""
import sys, json, numpy as np, shapely
from scipy.spatial import cKDTree
S = sys.argv[1]; C = np.load(S + "/data/cells.npz"); m = C["d"] > 1; lon, lat, p = C["lon"][m], C["lat"][m], C["pop"][m] / 1e6; q = np.load(S + "/cache/nombres.npz"); N, R = q["N"][m], q["R"][m]
xyz = lambda lo, la: 6371 * np.stack([np.cos(np.radians(la)) * np.cos(np.radians(lo)), np.cos(np.radians(la)) * np.sin(np.radians(lo)), np.sin(np.radians(la))], 1)
cerca = lambda c: cKDTree(xyz(c[:, 0], c[:, 1])).query(xyz(lon, lat))[0]
# frontera Canadá–EE. UU. (sin Alaska), ordenada de oeste a este
L = [shapely.geometry.shape(f["geometry"]) for f in json.load(open(S + "/data/fronteras.geojson"))["features"] if {f["properties"]["ADM0_LEFT"], f["properties"]["ADM0_RIGHT"]} == {"Canada", "United States of America"}]
P = [shapely.get_coordinates(g) for l in L for g in shapely.get_parts(l)]; P = sorted([a if a[0, 0] < a[-1, 0] else a[::-1] for a in P if a[:, 0].min() > -124], key=lambda a: a[0, 0]); fr = np.concatenate(P)
seg = shapely.get_coordinates(shapely.segmentize(shapely.MultiLineString(P), .05))
co = shapely.get_coordinates(shapely.segmentize(shapely.union_all(shapely.from_geojson(open(S + "/data/land10.geojson").read())).boundary, .05)); co = co[(co[:, 0] > -54) & (co[:, 0] < -34) & (co[:, 1] < 5) & (co[:, 1] > -34)]
G = dict(canada=N == "Canada", franja=(N == "Canada") & (cerca(seg) < 100), este=(N == "United States of America") & (lon > -100), mexico_bogota=(N == "Mexico") & (lat > 18.3) & (lat < 21.5) & (lon > -104) & (lon < -96.5) | (abs(lon + 74.12) < .2) & (abs(lat - 4.66) < .2),   # + Bogotá, para el arranque (nunca salen juntas)
         espanola=np.isin(N, ["Haiti", "Dominican Rep."]), manaus=(abs(lon + 60) < .45) & (abs(lat + 3.05) < .35), brasil=(N == "Brazil") & (cerca(co) < 150), baires=(N == "Argentina") & (lon > -59.1) & (lon < -57.7) & (lat > -35.2) & (lat < -34.2))
n = np.load(S + "/cache/capas.npz")["ind"].sum(); np.savez(S + "/cache/grupos.npz", nombres=list(G), m=np.array([np.r_[g, np.zeros(n, bool)] for g in G.values()]), frontera=fr)
print({k: round(p[g].sum(), 1) for k, g in G.items()}, "tramos de frontera", len(P), fr[0], fr[-1])
