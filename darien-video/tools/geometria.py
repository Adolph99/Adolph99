"""Descargas de OpenStreetMap (carpeta OSM) + ruta continental -> datos/limites.json y datos/carretera.json. Uso: CACHE=… python3 tools/geometria.py CARPETA_OSM"""
import sys, os, json, math, glob, heapq, numpy as np, shapely; from collections import defaultdict; from scipy.spatial import cKDTree
O = sys.argv[1] + "/"; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "")
REL = dict(darien_pa=(5740656, "PAN"), embera=(5740657, "PAN"), wargandi=(16791070, "PAN"), darien_co=(11924323, "COL"), guna_yala=(16791166, "PAN"), madungandi=(16791102, "PAN")); L = {}
for k, (i, p) in REL.items():
    if not os.path.exists(f"{O}rel{i}.json"): print("falta", k); continue
    e = json.load(open(f"{O}rel{i}.json"))["elements"][0]; w = [shapely.LineString([(q["lon"], q["lat"]) for q in m["geometry"]]) for m in e["members"] if m["type"] == "way" and m["role"] in ("outer", "") and len(m.get("geometry", [])) > 1]
    P = list(shapely.polygonize([shapely.unary_union(w)]).geoms); L[k] = dict(pais=p, osm=i, nombre=e["tags"].get("name"), anillos=[[[round(x, 6), round(y, 6)] for x, y in q.exterior.coords] for q in P]); print(k, e["tags"].get("name"), len(w), "vías →", len(P), "polígonos,", sum(len(q.exterior.coords) for q in P), "vértices")
json.dump(L, open(R + "limites.json", "w"))
km = lambda a, b: math.hypot((a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)), a[1] - b[1]) * 111.2
def ruta(fs, a, b, salto=.0008):
    """camino más corto por las vías reales de OSM entre dos puntos"""
    G = defaultdict(list); peso = dict(motorway=1, trunk=1, primary=1.12)
    for f in fs:
        for e in json.load(open(O + f + ".json"))["elements"]:
            if e["type"] != "way" or "geometry" not in e: continue
            q = [(round(p["lon"], 6), round(p["lat"], 6)) for p in e["geometry"]]; w = peso.get(e["tags"]["highway"], 1.3)
            for x, y in zip(q, q[1:]): d = km(x, y) * w; G[x].append((y, d)); G[y].append((x, d))
    K = list(G); T = cKDTree(np.array(K)); n = lambda p: K[T.query(p)[1]]; s, t = n(a), n(b)
    for i, j in T.query_pairs(salto):
        if len(G[K[i]]) == 1 or len(G[K[j]]) == 1: d = km(K[i], K[j]) * 4; G[K[i]].append((K[j], d)); G[K[j]].append((K[i], d))
    D = {s: 0}; B = {}; h = [(0, s)]
    while h:
        d, u = heapq.heappop(h)
        if u == t: break
        if d > D[u]: continue
        for v, w in G[u]:
            if d + w < D.get(v, 1e9): D[v] = d + w; B[v] = u; heapq.heappush(h, (d + w, v))
    else: far = max(D, key=lambda q: -km(q, t)); print("sin camino", fs, a, b, "me quedo en", far); return None
    c = [t]
    while c[-1] != s: c.append(B[c[-1]])
    c = c[::-1]; print(fs, "→", len(c), "puntos,", round(sum(km(x, y) for x, y in zip(c, c[1:]))), "km; extremos", c[0], c[-1]); return c
def limpia(c):
    """quita las idas y vueltas por el mismo tramo que deja pasar por el centro de una ciudad"""
    o = []
    for p in c:
        p = tuple(p)
        if len(o) > 1 and o[-2] == p: o.pop()
        elif not o or o[-1] != p: o.append(p)
    return o
def fino(c, tol): return np.array(shapely.LineString(c).simplify(tol).coords)
N = json.load(open(R + "panamericana_ne.json")); nor, sur = limpia(N["norte"]), limpia(N["sur"]); hay = lambda *f: all(os.path.exists(O + q + ".json") for q in f)
cerca = lambda c, p: int(np.argmin([km(q, p) for q in c]))
if hay("alaska0", "alaska1"):
    a, b = (-122.70, 58.81), (-120.24, 55.76); r = ruta(["alaska0", "alaska1"], a, b, .01)
    if r: i, j = cerca(nor, a), cerca(nor, b); nor = limpia(nor[:i] + r + nor[j + 1:])
pan = [f for f in ("pan0", "pan1", "pan2", "pan3", "pan4") if hay(f)]; ini = {5: (-79.90, 8.82), 4: (-78.3, 8.6), 3: (-79.95, 8.80)}.get(len(pan), (-78.3, 8.6)); r = ruta(pan, ini, (-77.692, 8.157), .002)
if r: nor = limpia(nor[:cerca(nor, r[0])] + [tuple(q) for q in fino(r, .00004)])
col = [f for f in ("col0", "col1", "col2", "col3") if hay(f)]; r = ruta(col, (-76.729, 8.095), {4: (-75.60, 6.32)}.get(len(col), (-76.65, 7.95)), .002)
if r: sur = limpia([tuple(q) for q in fino(r, .00004)] + sur[cerca(sur, r[-1]) + 1:])
json.dump(dict(norte=[[round(float(x), 6), round(float(y), 6)] for x, y in nor], sur=[[round(float(x), 6), round(float(y), 6)] for x, y in sur]), open(R + "carretera.json", "w")); print("norte", len(nor), "sur", len(sur), "hueco", round(km(nor[-1], sur[0]), 1), "km")
