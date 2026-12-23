"""Pinta public/globo_latam.png: mapa plano (proyección equirrectangular) con América Latina en los colores de sus banderas."""
import json, sys, os, numpy as np, cv2, shapely
from shapely.geometry import shape
A = os.path.dirname(os.path.abspath(__file__)); W, H, K = 4096, 2048, 2; F = json.load(open(sys.argv[1])); B = sys.argv[2]
LA = dict(MEX="mx", BRA="br", ARG="ar", COL="co", PER="pe", VEN="ve", CHL="cl", ECU="ec", BOL="bo", PRY="py", URY="uy", GTM="gt", CUB="cu", DOM="do", HTI="ht", HND="hn", SLV="sv", NIC="ni", CRI="cr", PAN="pa")
im = np.zeros((H * K, W * K, 3), np.uint8); im[:] = (58, 128, 188); W *= K; H *= K
px = lambda a: np.c_[(a[:, 0] + 180) / 360 * W, (90 - a[:, 1]) / 180 * H]
G = []
for f in F["features"]:
    c = f["properties"].get("ADM0_A3") or f["properties"].get("A3"); g = shapely.make_valid(shape(f["geometry"])); G.append((c, g))
def rel(m, g):
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon": cv2.fillPoly(m, [np.round(px(np.array(r.coords)[:, :2])).astype(np.int32) for r in (q.exterior, *q.interiors)], 255, cv2.LINE_AA)
def lin(g, w, col):
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon" and q.area > .15:
            for r in (q.exterior, *q.interiors): cv2.polylines(im, [np.round(px(np.array(r.coords)[:, :2])).astype(np.int32)], True, col, w, cv2.LINE_AA)
for c, g in G:
    m = np.zeros((H, W), np.uint8); rel(m, g); a = (m / 255.)
    x0, y0, x1, y1 = [int(v) for v in (max(0, px(np.array([[g.bounds[0], g.bounds[3]]]))[0, 0]), max(0, px(np.array([[g.bounds[0], g.bounds[3]]]))[0, 1]), px(np.array([[g.bounds[2], g.bounds[1]]]))[0, 0] + 1, px(np.array([[g.bounds[2], g.bounds[1]]]))[0, 1] + 1)]
    if c in LA:
        if c == "ECU": x0 = int((180 - 81.2) / 360 * W)
        if c == "CHL": x0 = int((180 - 76) / 360 * W)
        fl = cv2.imread(f"{B}/{LA[c]}.png")[..., ::-1]; w, h = x1 - x0, y1 - y0; k = max(w / 1.5, h); fw = max(w * 1.1, k * 1.5 * (.62 if w / 1.5 < h else 1)); fl = cv2.resize(fl, (int(fw), int(k)), interpolation=cv2.INTER_AREA); ox, oy = int((fw - w) / 2), int((k - h) / 2); col = fl[oy:oy + h, ox:ox + w].astype(float)
        if col.shape[0] < h or col.shape[1] < w: col = cv2.resize(col, (w, h))
    else: col = np.array((196, 178, 132), float)
    s = im[y0:y1, x0:x1]; q = a[y0:y1, x0:x1][:s.shape[0], :s.shape[1], None]; im[y0:y1, x0:x1] = s * (1 - q) + (col[:s.shape[0], :s.shape[1]] if c in LA else col) * q
for c, g in G: lin(g, 9 if c in LA else 5, (24, 18, 26) if c in LA else (96, 82, 66))
cv2.imwrite(A + "/../public/globo_latam.png", cv2.resize(im, (W // K, H // K), interpolation=cv2.INTER_AREA)[..., ::-1])
