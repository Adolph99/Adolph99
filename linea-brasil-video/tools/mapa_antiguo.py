"""Recreación de un mapamundi europeo de hacia 1490 (pergamino y tinta) -> public/mapa_antiguo.jpg.
Parte de costas reales y las deforma como entonces: India achatada, Taprobana enorme, sin América, Madagascar ni Australia."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np, cv2, shapely; from PIL import Image, ImageDraw, ImageFont
import geo, capas
W = 2600; LO0, LO1, LA1 = -78., 112., 83.6; K = W / (LO1 - LO0); Y0 = float(geo.my(LA1)); H = int((float(geo.my(-83.6)) - Y0) * 360 * K); rng = np.random.default_rng(7)
fuera = set(capas.AMERICA) | {"MDG", "AUS", "NZL", "ATA", "PNG", "GRL", "SJM", "MUS", "COM", "SYC", "REU", "FJI", "SLB", "VUT", "NCL", "ATF", "HMD", "IDN", "PHL", "TLS", "JPN", "SHN", "BVT", "IOT", "MDV", "_CAS", "ISL"}
n = [capas.fbm(360, 380, 130, s) * 5.5 + capas.fbm(360, 380, 26, s + 9) * 1.5 for s in (1, 2)]
def deforma(lo, la):
    x, y = np.clip(lo - LO0, 0, 379).astype(int), np.clip(la + 180, 0, 359).astype(int); med = np.exp(-(((lo - 14) / 26) ** 2 + ((la - 40) / 12) ** 2)); q = 1 - .8 * med
    a, b = lo + n[0][y, x] * q, la + n[1][y, x] * q; ind = np.exp(-(((lo - 78) / 11) ** 2)) * np.clip((24 - la) / 16, 0, 1.2); b = b + ind * 9.5       # India casi sin punta
    b = np.where(la > 60, 60 + (b - 60) * .62, b); a = np.where(lo > 60, 60 + (a - 60) * .90, a); return a, b
px = lambda lo, la: np.c_[(lo - LO0) * K, (geo.my(np.clip(la, -84, 84)) - Y0) * 360 * K]
tierra = np.zeros((H, W), np.uint8)
def rell(m, p): cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
for c, g in geo.countries().items():
    if c in fuera: continue
    for q in getattr(g[2], "geoms", [g[2]]):
        r = np.array(q.exterior.coords)[:, :2]; lo, la = geo.inv(r[:, 0], r[:, 1])
        if lo.mean() < -28 or la.mean() > 74 or la.mean() < -36: continue
        lo, la = deforma(np.asarray(lo), np.asarray(la)); P = px(lo, la)
        if c == "LKA": P = (P - P.mean(0)) * 3.1 + P.mean(0) + [70, 60]
        rell(tierra, P)
tierra = cv2.morphologyEx(tierra, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); cas = px(*deforma(np.array([47., 50, 54, 53, 50, 48]), np.array([44., 46.5, 45, 38, 37, 41]))); m2 = np.zeros_like(tierra); rell(m2, cas); m2 = cv2.GaussianBlur(m2, (0, 0), 9); tierra[m2 > 128] = 0
t = cv2.GaussianBlur(tierra.astype(np.float32) / 255, (0, 0), 1.4)
f = lambda s, k: capas.fbm(H, W, s, k); perg = np.array([214, 186, 134], np.float32) * (1 + .16 * f(700, 3) + .10 * f(90, 4) + .07 * f(12, 5))[..., None]
mar = np.array([168, 172, 140], np.float32) * (1 + .15 * f(520, 6) + .10 * f(60, 7) + .05 * f(9, 8))[..., None]; im = perg * t[..., None] * 1.05 + mar * (1 - t[..., None])
tin = np.zeros((H, W), np.float32); b = (t > .5).astype(np.uint8); d = cv2.distanceTransform(1 - b, cv2.DIST_L2, 5); di = cv2.distanceTransform(b, cv2.DIST_L2, 5); rug = 1 + .5 * f(7, 11)
tin = np.maximum(tin, np.clip(2.6 - (d + di) * .95, 0, 1) * .92)
for k, a in ((9, .42), (17, .30), (27, .20), (39, .12)): tin = np.maximum(tin, np.clip(1.5 - abs(d - k) * 1.1, 0, 1) * a * rug)
im *= (1 - .16 * np.exp(-di / 16) * b)[..., None]
cap = Image.new("L", (W, H), 0); D = ImageDraw.Draw(cap)
C = px(np.array([-26.]), np.array([20.]))[0]; anillo = [C + 1080 * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]; rumbos = Image.new("L", (W, H), 0); R = ImageDraw.Draw(rumbos)
for c0 in (C, *anillo[::2]):
    for a in np.linspace(0, 2 * math.pi, 32, endpoint=False): R.line([*c0, *(c0 + 4500 * np.array([math.cos(a), math.sin(a)]))], 255, 1)
tin = np.maximum(tin, np.asarray(rumbos, np.float32) / 255 * .20 * (1 - .75 * t))
import json
for q in geo.ne("ne_50m_rivers_lake_centerlines"):      # solo los ríos que un europeo dibujaba
    if q["properties"].get("name") in ("Nile", "Bahr el Jebel", "Albert Nile", "Victoria Nile", "Danube", "Donau", "Rhine", "Rhein", "Volga", "Euphrates", "Tigris", "Indus", "Ganges", "Don", "Dnipro", "Ebro", "Rhône", "Po", "Niger", "Loire", "Vistula"):
        for l in ([q["geometry"]["coordinates"]] if q["geometry"]["type"] == "LineString" else q["geometry"]["coordinates"]): a = np.array(l)[:, :2]; D.line([tuple(p) for p in px(*deforma(a[:, 0], a[:, 1]))], 210, 4, joint="curve")
def sierra(P, k=15, s=26):
    P = px(*deforma(np.array([p[0] for p in P], float), np.array([p[1] for p in P], float))); u = np.linspace(0, len(P) - 1, k); i = np.arange(len(P)); X, Y = np.interp(u, i, P[:, 0]), np.interp(u, i, P[:, 1])
    for x, y in zip(X, Y):
        x, y, h = x + rng.normal(0, 7), y + rng.normal(0, 7), s * rng.uniform(.75, 1.25); D.line([(x - h * .7, y), (x - h * .1, y - h), (x + h * .15, y - h * .82), (x + h * .75, y)], 235, 3, joint="curve")
        for j in range(4): D.line([(x + h * (.05 + .14 * j), y - h * (.78 - .20 * j)), (x + h * (.02 + .12 * j), y - h * .05)], 170, 2)
sierra([(6, 45), (10, 46.8), (15, 47)], 8); sierra([(-8, 31), (0, 34), (8, 35.5)], 9); sierra([(40, 43.5), (48, 41)], 6); sierra([(66, 35), (76, 34), (88, 29), (97, 28)], 17, 30); sierra([(-1, 42.7), (3, 42.4)], 4, 20); sierra([(24, 2), (31, 0), (36, -3)], 8, 34); sierra([(36, 38), (44, 38)], 6); sierra([(58, 62), (59, 55), (58, 50)], 7); sierra([(70, 43), (82, 45), (95, 49)], 10)
cap2 = np.asarray(cap, np.float32) / 255 * t; tin = np.maximum(tin, cap2 * .85)
let = Image.new("L", (W, H), 0); T = ImageDraw.Draw(let); F = lambda s: ImageFont.truetype(os.path.dirname(os.path.abspath(__file__)) + "/../public/fonts/source-serif-4-latin-500-italic.ttf", s)
def rot(s, lo, la, z, e=0.):
    x, y = px(np.array([lo]), np.array([la]))[0]; f_ = F(z); w = [f_.getlength(c) + e * z for c in s]; x -= (sum(w) - e * z) / 2
    for c, k in zip(s, w): T.text((x, y), c, 255, f_, anchor="lm"); x += k
rot("EVROPA", 19, 51.5, 78, .35); rot("AFRICA", 17, 13, 120, .5); rot("ASIA", 70, 50, 112, .45); rot("INDIA", 79, 25.5, 58, .3); rot("ARABIA", 46, 24, 44, .15); rot("Taprobana", 83.5, 3.2, 40); rot("OCEANVS", -35, 33, 78, .30); rot("OCCIDENTALIS", -36, 27, 52, .18); rot("MARE  INDICVM", 68, -16, 58, .22); rot("Æthiopia", 26, -9, 58, .1); rot("Hispania", -4.2, 40.3, 30); rot("Mare Mediterraneum", 18.5, 34.3, 24, .05)
l = np.asarray(let, np.float32) / 255; tin = tin * (1 - .8 * np.clip(cv2.GaussianBlur(l, (0, 0), 7) * 3, 0, 1)); tin = np.maximum(tin, l * .93)
# rosa de los vientos
ro = Image.new("RGBA", (W, H), (0, 0, 0, 0)); O = ImageDraw.Draw(ro); c0 = px(np.array([-34.]), np.array([-27.]))[0]
for r, w in ((190, 5), (178, 2), (110, 2)): O.ellipse([*(c0 - r), *(c0 + r)], outline=(62, 36, 18, 220), width=w)
for j, (R_, an) in enumerate(((165, 22.5), (205, 45), (255, 0))):
    for a in np.arange(0, 360, 45 if j == 0 else 90) + an: 
        v = lambda r, g: tuple(c0 + r * np.array([math.sin(math.radians(g)), -math.cos(math.radians(g))])); q = 45 if j else 22.5
        O.polygon([tuple(c0), v(46, a - q), v(R_, a)], fill=(140, 44, 26, 225) if j == 2 else (62, 74, 70, 215)); O.polygon([tuple(c0), v(46, a + q), v(R_, a)], fill=(226, 204, 158, 235)); O.line([tuple(c0), v(46, a - q), v(R_, a), v(46, a + q), tuple(c0)], fill=(52, 30, 16, 235), width=3)
im = im * (1 - tin[..., None] * .92) + np.array([58, 33, 17], np.float32) * tin[..., None] * .92; ro = np.asarray(ro, np.float32); a = ro[..., 3:] / 255 * .88; im = im * (1 - a) + ro[..., :3] * a
# dobleces, manchas y borde gastado
X, Y = np.meshgrid(np.arange(W), np.arange(H))
for c in (W * .34, W * .67): im *= (1 - .15 * np.exp(-((X - c) / 5) ** 2) + .06 * np.exp(-((X - c - 9) / 7) ** 2))[..., None]
for c in (H * .33, H * .60): im *= (1 - .13 * np.exp(-((Y - c) / 5) ** 2) + .06 * np.exp(-((Y - c - 9) / 7) ** 2))[..., None]
im *= (1 - .15 * np.clip(f(430, 21) * 2.0 - .35, 0, 1))[..., None]
cv2.imwrite(os.path.dirname(os.path.abspath(__file__)) + "/../public/mapa_antiguo.jpg", cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [1, 90]); print(W, H, "lon", LO0, LO1, "lat ±83.6")
