"""Geometrías propias de este vídeo: la isla Farsi (Sentinel-2) y los límites provinciales de Irán (Natural Earth)."""
import os, pickle, numpy as np, shapely, cv2
from shapely.geometry import shape
import geo
M = lambda a: np.c_[geo.mx(np.array(a)[:, 0]), geo.my(np.array(a)[:, 1])]
LL = lambda a: np.c_[geo.inv(np.array(a)[:, 0], np.array(a)[:, 1])]
PBOX = FBOX = (0., 0., 1., 1.)
FARSI = (50.1725, 27.9931)
def _caja(b): return float(geo.mx(b[0])), float(geo.my(b[3])), float(geo.mx(b[2])), float(geo.my(b[1]))
# el motor viene de otro vídeo y pide estas tres capas; aquí van vacías
def aral(): return np.zeros((8, 8, 2), np.float32)
def hielo(): return np.zeros((8, 8, 2), np.float32)
def placas(): return np.zeros((8, 8, 4), np.uint8)
def farsi():
    """contorno de la isla en mercator: no está en la costa vectorial de 100 m"""
    p = f"{geo.CACHE}/farsi.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    Z = 14; N = 256 << Z; x, y = int(geo.mx(FARSI[0]) * N), int(geo.my(FARSI[1]) * N); R = 120; r, ok = geo.s2(Z, x - R, y - R, x + R, y + R); g, n = r[..., 1], r[..., 3]
    t = (((g - n) / (g + n + 1) < .05) & (ok > .5)).astype(np.uint8) * 255; t = cv2.resize(cv2.GaussianBlur(t, (0, 0), .8), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC); t = cv2.GaussianBlur(t, (0, 0), 3)
    cs, _ = cv2.findContours((t > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)[:, 0][::2]; q = shapely.make_valid(shapely.Polygon((c / 4 + .125 + [x - R, y - R]) / N)); pickle.dump(q, open(p, "wb")); return q
def zonas():
    p = f"{geo.CACHE}/zonas_iran1.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    z = {}; f = farsi(); z["FARSI"] = (f,) * 4; P = [shape(q["geometry"]) for q in geo.ne("ne_10m_admin_1_states_provinces") if q["properties"]["adm0_a3"] == "IRN"]; z["_n"] = len(P)
    a = shapely.union_all([shapely.make_valid(q).boundary for q in P]).difference(shapely.union_all([shapely.make_valid(q).buffer(.004) for q in P]).boundary.buffer(.03)); z["_prov"] = [LL(M(np.array(l.coords)[:, :2])) for l in getattr(shapely.line_merge(a), "geoms", [a]) if l.length > .05]
    pickle.dump(z, open(p, "wb")); return z
if __name__ == "__main__": z = zonas(); print("provincias", z["_n"], "líneas", len(z["_prov"])); k = 40075 * np.cos(np.radians(28)); print("Farsi km2", z["FARSI"][0].area * k * k)
