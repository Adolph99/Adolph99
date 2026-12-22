"""Desiertos y selvas reales: clima de Köppen-Geiger (~3 km, paquete kgcpy) recortado con las costas y fronteras de OpenStreetMap."""
import os, pickle, sys, numpy as np, cv2, shapely
from PIL import Image
import geo
Image.MAX_IMAGE_PIXELS = None; HERE = os.path.dirname(os.path.abspath(__file__))
# nombre: (clases, caja lon0 lat0 lon1 lat1, países, área mínima en km²)
D, F, E = (7, 8), (1, 2), (6, 7, 8)
Z = dict(
 SAH=(D, (-19, 10, 40, 38), "ESH SAH MAR DZA TUN LBY EGY MRT MLI NER TCD SDN SEN", 9000), HOR=(D, (33, -4, 52, 19), "SOM SOL DJI ETH KEN ERI", 6000),
 ARA=(D, (33, 11, 61, 38), "SAU YEM OMN ARE QAT BHR KWT IRQ JOR SYR ISR PSE PSX", 6000), IRA=(D, (46, 20, 78, 39), "IRN PAK AFG IND", 6000), TUR=(D, (48, 34, 84, 50), "TKM UZB KAZ KAB", 9000),
 GOB=(D, (73, 34, 120, 51), "CHN MNG", 12000), TAK=(D, (73, 34, 120, 51), "CHN MNG", 12000), SON=(D, (-121, 21, -99, 38), "USA MEX", 5000), GRA=(E, (-120, 37, -112, 42.5), "USA", 9000),
 ATA=(D, (-82, -31, -65, -3), "CHL", 2500), PCO=(D, (-82, -31, -65, -3), "PER BOL ARG", 2500), PAT=(E, (-72.5, -51, -62, -38), "ARG", 9000), MON=(D, (-71, -38, -64, -21), "ARG", 9000),
 KAL=(D, (10, -35, 30, -12), "NAM BWA ZAF AGO", 6000), AUS=(D, (110, -40, 156, -16), "AUS", 9000),
 AMA=(F, (-80, -19, -44, 9), "BRA PER COL VEN GUY SUR GUF FRA ECU BOL", 15000), CON=(F, (7, -8, 34, 8), "COD COG GAB CMR CAF GNQ NGA UGA RWA BDI", 9000), IDN=(F, (94, -12, 156, 20), "IDN MYS PNG BRN PHL SGP THA MMR TLS", 5000))
def _zona(a):
    n, (cl, (x0, y0, x1, y1), pa, amin) = a; K = 36; im = Image.open(HERE + "/../datos/koppen.png").crop((int((x0 + 180) * K), int((90 - y1) * K), int((x1 + 180) * K), int((90 - y0) * K))); k = np.asarray(im)
    m = np.isin(k, cl).astype(np.float32); mar = (k == 32); m = np.where(mar, cv2.dilate(m, np.ones((13, 13))), m); m = cv2.GaussianBlur(m, (0, 0), 1.6); m = cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    cs, h = cv2.findContours(np.pad((m > .5).astype(np.uint8), 1), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); km2 = (111.32 / K / 2) ** 2 * np.cos(np.radians((y0 + y1) / 2)); lit = lambda c: (lambda q: np.c_[geo.mx(int((x0 + 180) * K) / K - 180 + (q[:, 0] - .5) / K / 2), geo.my(90 - int((90 - y1) * K) / K - (q[:, 1] - .5) / K / 2)])(suav(c[:, 0].astype(float)))
    P = []
    for i, c in enumerate(cs):
        if h[0, i, 3] >= 0 or cv2.contourArea(c) * km2 < amin: continue
        hs = []; j = h[0, i, 2]
        while j >= 0:
            if cv2.contourArea(cs[j]) * km2 > amin: hs.append(lit(cs[j]))
            j = h[0, j, 0]
        P.append(shapely.make_valid(shapely.Polygon(lit(c), hs)))
    g = shapely.union_all(P); C = geo.countries(); r = []
    for c in pa.split():
        if c in C:
            q = shapely.make_valid(C[c][1]).buffer(2e-6)
            if q.intersects(g): r.append(q.intersection(g))
    if n in ("GOB", "TAK"):     # el Gobi empieza al este de Hami; al oeste quedan el Taklamakán y Dzungaria
        la = np.linspace(33, 52, 90); lo = 95.2 + 1.1 * np.sin(la * 1.3) + .5 * np.sin(la * 3.7 + 1) + .25 * np.sin(la * 8.3) + 7 / (1 + np.exp((la - 38.6) * 2.2)); c = np.c_[geo.mx(lo), geo.my(la)]; x = geo.mx(130 if n == "GOB" else 60); r = [q.intersection(shapely.Polygon([*c, (x, c[-1, 1]), (x, c[0, 1])])) for q in r]
    u = shapely.union_all(r).buffer(1e-6).buffer(-1e-6); esc = 40075 ** 2 * np.cos(np.radians((y0 + y1) / 2)) ** 2
    u = shapely.MultiPolygon([q for q in getattr(u, "geoms", [u]) if q.geom_type == "Polygon" and q.area * esc > amin * .5]); return n, geo.niveles(u, (y0 + y1) / 2)
def suav(p, s=2.2):
    """alisa el escalón de píxel de un anillo cerrado"""
    if len(p) < 12: return p
    r = int(s * 3); w = np.exp(-(np.arange(-r, r + 1) / s) ** 2 / 2); w /= w.sum(); q = np.vstack([p[-r:], p, p[:r]]); return np.c_[np.convolve(q[:, 0], w, "valid"), np.convolve(q[:, 1], w, "valid")][::2]
def zonas():
    p = f"{geo.CACHE}/zonas.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    geo.countries()
    from multiprocessing import get_context
    with get_context("spawn").Pool(4) as ex: r = dict(ex.map(_zona, Z.items(), chunksize=1))
    pickle.dump(r, open(p, "wb")); return r
if __name__ == "__main__":
    import time; t = time.time(); z = zonas(); print(f"{time.time() - t:.0f}s"); print({k: [shapely.get_num_coordinates(q) for q in v] + [len(v[1].geoms) if hasattr(v[1], "geoms") else 1] for k, v in z.items()}); print(sorted(geo.countries())[:400])
