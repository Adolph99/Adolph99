"""Datos reales → public/datos. Uso: python3 tools/datos.py <carpeta con egm96.tif, bump.jpg y ne_*.json>
Fuentes: EGM96 (NGA/NASA, vía PROJ-data), Natural Earth (dominio público), relieve de webgl-earth (NASA)."""
import sys, json, numpy as np, tifffile
from PIL import Image, ImageDraw, ImageFilter
D, O = sys.argv[1] + "/", "public/datos/"
Image.MAX_IMAGE_PIXELS = None
# ---------- geoide: 720×360, int16 en centímetros, fila 0 = norte, columna 0 = 180° O ----------
g = tifffile.imread(D + "egm96.tif").astype(np.float64)
lat = lambda r: 90 - r * .25
lon = lambda c: -180 + c * .25
for n, f in (("mínimo", np.argmin), ("máximo", np.argmax)):
    r, c = np.unravel_index(f(g), g.shape); print("geoide %s %.1f m en lat %.1f lon %.1f" % (n, g[r, c], lat(r), lon(c)))
h = (g[:720:2, ::2] + g[1:721:2, ::2] + g[:720:2, 1::2] + g[1:721:2, 1::2]) / 4
np.round(h * 100).astype("<i2").tofile(O + "geoide.bin")
# ---------- máscara: R = tierra, G = distancia a la costa (brillo), B = relieve ----------
W, H = 4096, 2048
def rings(f):
    for ft in json.load(open(D + f))["features"]:
        G = ft["geometry"]
        for p in (G["coordinates"] if G["type"] == "MultiPolygon" else [G["coordinates"]]): yield p
im = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(im); xy = lambda q: [((x + 180) / 360 * W * 2, (90 - y) / 180 * H * 2) for x, y in [a[:2] for a in q]]
for p in rings("ne_50m_land.json"):
    d.polygon(xy(p[0]), fill=255)
    for i in p[1:]: d.polygon(xy(i), fill=0)
land = im.resize((W, H), Image.LANCZOS)
edge = np.abs(np.asarray(land, float) / 255 - .5); a = np.asarray(land, float) / 255
line = 4 * a * (1 - a); glow = np.asarray(Image.fromarray((line * 255).astype("u1")).filter(ImageFilter.GaussianBlur(7)), float) / 255
rel = np.asarray(Image.open(D + "bump.jpg").convert("L").resize((W, H)), float)
rgb = np.stack([a * 255, np.clip(line * .75 + glow * 1.6, 0, 1) * 255, rel], -1).astype("u1")
Image.fromarray(rgb).save(O + "mapa.jpg", quality=90, subsampling=0)
# ---------- contornos para los dioramas ----------
from math import hypot
def simp(q, tol):
    out = [q[0]]
    for p in q[1:]:
        if hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > tol: out.append(p)
    return [[round(x, 3), round(y, 3)] for x, y in out]
def area(q): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2
C = json.load(open(D + "ne_50m_admin_0_countries.json"))["features"]
def pais(names, tol, amin):
    r = []
    for ft in C:
        if ft["properties"]["ADMIN"] in names:
            G = ft["geometry"]
            for p in (G["coordinates"] if G["type"] == "MultiPolygon" else [G["coordinates"]]):
                q = [c[:2] for c in p[0]]
                if area(q) > amin: r.append(simp(q, tol))
    return r
def clip(q, x0, y0, x1, y1):
    for ax, v, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        o = []
        for a, b in zip(q, q[1:] + q[:1]):
            ia, ib = s * (a[ax] - v) >= 0, s * (b[ax] - v) >= 0
            if ia: o.append(a)
            if ia != ib: k = (v - a[ax]) / (b[ax] - a[ax]); o.append([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k])
        q = o
        if not q: return q
    return q
istmo = []
for p in rings("ne_10m_land.json"):
    q = clip([c[:2] for c in p[0]], -83.2, 6.7, -76.8, 10.6)
    if len(q) > 3 and area(q) > .004: istmo.append(simp(q, .025))
cont = [simp([c[:2] for c in p[0]], .7) for p in rings("ne_50m_land.json") if area([c[:2] for c in p[0]]) > 6]
json.dump({"istmo": istmo, "tierra": cont, "india": pais(["India", "Sri Lanka"], .35, .8)}, open(O + "contornos.json", "w"), separators=(",", ":"))
print("istmo", [len(q) for q in istmo], "tierra", len(cont), sum(map(len, cont)))
