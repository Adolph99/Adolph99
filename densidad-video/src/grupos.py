"""Grupos de celdas que se resaltan. Uso: python3 src/grupos.py TRABAJO → cache/grupos.npz"""
import sys, json, numpy as np, shapely
S = sys.argv[1]; z = np.load(S + "/cache/capas.npz"); lon, lat, d = z["lon"], z["lat"], z["d"]
fs = json.load(open(S + "/data/countries.geojson"))["features"]
def pais(f):
    g = shapely.unary_union([shapely.make_valid(shapely.geometry.shape(q["geometry"])) for q in fs if f(q["properties"])]).buffer(.06); shapely.prepare(g); return shapely.contains_xy(g, lon, lat)
CX, CY, R = 99.4, 21.7, 3500.
x, y, u, v = map(np.radians, (lon, lat, CX, CY)); dist = 6371 * 2 * np.arcsin(np.sqrt(np.sin((y - v) / 2) ** 2 + np.cos(y) * np.cos(v) * np.sin((x - u) / 2) ** 2)); circ = dist < R
G = dict(egipto=pais(lambda p: p["NAME"] == "Egypt"), guinea=(lon > -4.4) & (lon < 4.3) & (lat > 4.5) & (lat < 7.2), europa=pais(lambda p: p["CONTINENT"] == "Europe" and p["NAME"] != "Russia") & (lat > 34) & (lon > -25),
         rusia=pais(lambda p: p["NAME"] == "Russia") & ~((lon > 32.3) & (lon < 36.62) & (lat > 44.2) & (lat < 46.25)), java=(lat < -5.85) & (lat > -8.9) & (lon > 105.1) & (lon < 114.45),
         ganges=pais(lambda p: p["NAME"] in ("India", "Bangladesh", "Nepal")) & (lat > 22) & (lat < 31.5) & (lon > 75.5) & (lon < 92) & (lat > np.interp(lon, [75.5, 80, 84, 86.5, 87.6, 92], [27.6, 25.4, 24.4, 23.4, 22.1, 22.1])))
np.savez(S + "/cache/grupos.npz", nombres=list(G), m=np.array(list(G.values())), circ=circ)
C = np.load(S + "/data/cells.npz"); m = C["d"] > 1; p = C["pop"][m] / 1e6
print({k: round(p[g].sum(), 1) for k, g in G.items()}, "círculo", p[circ].sum(), p[circ].sum() / 8031.924)
