"""Prepara los mapas con imágenes REALES de la NASA (GIBS): color = Blue Marble con relieve y fondo marino; alturas = Terrain Tiles.
Uso: python3 tools/mapas.py CARPETA_TEMPORAL bajar | python3 tools/mapas.py CARPETA_TEMPORAL REGION
Escribe public/datos/<region>.jpg (mapa), <region>_m.png (tierra) y <region>_h.bin (alturas)."""
import sys, os, io, json, math, numpy as np
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, urlretrieve
from PIL import Image, ImageDraw
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
T, que = sys.argv[1], sys.argv[2]; OUT = "public/datos/"
#         lon0  lon1  lat0  lat1  zoom  ancho  corrientes
REG = {"indico": (44, 156, -36, 36, 7, 8192, 46000), "hueco": (64, 96, -10, 26, 7, 2816, 30000), "panama": (-84.5, -75.5, 4.5, 12.5, 9, 3072, 16000), "mundo": (-180, 180, -85, 85, 5, 8192, 40000), "ny": (-90, -58, 30, 50, 7, 6144, 0), "monte": (157, 180, 30, 52, 6, 4096, 0), "placas": (-20, 156, -62, 62, 5, 3520, 0), "libre": (0, 40, 0, 40, 4, 2048, 22000)}
def tiles(r):
    lo0, lo1, la0, la1, z, *_ = REG[r]; n = 2 ** z; ty = lambda la: (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    return z, range(int((lo0 + 180) / 360 * n), min(n - 1, int((lo1 + 180) / 360 * n)) + 1), range(max(0, int(ty(la1))), min(n - 1, int(ty(la0))) + 1)
def baja(a):
    z, x, y = a; f = f"{T}/t/{z}_{x}_{y}.png"
    if os.path.exists(f) and os.path.getsize(f): return 0
    for k in range(4):
        try: open(f, "wb").write(urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", timeout=30).read()); return 1
        except Exception as e: err = e
    raise err
GIBS = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&SRS=EPSG:4326&STYLES="
def gibs(capa, r, W, fecha=None, mx=1024):
    """Descarga una capa de la NASA para lon0, lon1, lat0, lat1 al ancho W (por trozos, con caché)."""
    lo0, lo1, la0, la1 = r[:4]; H = round(W * (la1 - la0) / (lo1 - lo0)); f = f"{T}/nasa/{capa}_{lo0}_{lo1}_{la0}_{la1}_{W}_{fecha}.png"
    if os.path.exists(f): return Image.open(f).convert("RGB")
    o = Image.new("RGB", (W, H)); C = [(x, y, min(mx, W - x), min(mx, H - y)) for y in range(0, H, mx) for x in range(0, W, mx)]; X = lambda p: lo0 + (lo1 - lo0) * p / W; Y = lambda p: la1 - (la1 - la0) * p / H
    def una(c):
        x, y, w, h = c; u = f"{GIBS}&LAYERS={capa}&FORMAT=image/{'jpeg' if 'OSCAR' not in capa else 'png'}&WIDTH={w}&HEIGHT={h}&BBOX={X(x)},{Y(y + h)},{X(x + w)},{Y(y)}" + (f"&TIME={fecha}" if fecha else "")
        for k in range(5):
            try: return c, Image.open(io.BytesIO(urlopen(u, timeout=60).read())).convert("RGB")
            except Exception as e: err = e
        raise err
    with ThreadPoolExecutor(6) as ex:
        for (x, y, w, h), i in ex.map(una, C): o.paste(i, (x, y))
    o.save(f); return o
lineal = lambda i: (lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4))(np.asarray(i).astype(np.float32) / 255)
os.makedirs(T + "/nasa", exist_ok=True)
if que == "bajar":
    os.makedirs(T + "/t", exist_ok=True); L = [(z, x, y) for r in REG if r in ("ny", "monte") for z, X, Y in [tiles(r)] for x in X for y in Y]
    with ThreadPoolExecutor(24) as ex: print(len(L), "teselas,", sum(ex.map(baja, L)), "nuevas")
    if False and not os.path.exists(T + "/ne1.tif"):
        urlretrieve("https://naturalearth.s3.amazonaws.com/10m_raster/NE1_HR_LC.zip", T + "/ne1.zip"); import zipfile
        Z = zipfile.ZipFile(T + "/ne1.zip"); n = [x for x in Z.namelist() if x.endswith(".tif")][0]; open(T + "/ne1.tif", "wb").write(Z.read(n)); os.remove(T + "/ne1.zip")
    if not os.path.exists(T + "/paises.json"): urlretrieve("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson", T + "/paises.json")
    sys.exit()
if que != "libre":
    lo0, lo1, la0, la1, z, W, NL = REG[que]; H = round(W * (la1 - la0) / (lo1 - lo0)); n = 2 ** z; _, X, Y = tiles(que)
    # ---- alturas: mosaico Mercator → rejilla lon/lat
    M = np.zeros((len(Y) * 256, len(X) * 256), np.float32)
    for i, y in enumerate(Y):
        for j, x in enumerate(X): a = np.asarray(Image.open(f"{T}/t/{z}_{x}_{y}.png").convert("RGB")).astype(np.float32); M[i * 256:i * 256 + 256, j * 256:j * 256 + 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    lon = lo0 + (np.arange(W) + .5) / W * (lo1 - lo0); lat = la1 - (np.arange(H) + .5) / H * (la1 - la0)
    px = (lon + 180) / 360 * n * 256 - X[0] * 256 - .5; py = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n * 256 - Y[0] * 256 - .5
    h = nd.map_coordinates(M, np.meshgrid(py, px, indexing="ij"), order=1, mode="nearest"); del M
    # ---- tierra/mar
    if que == "panama": tierra = nd.gaussian_filter((h > .5).astype(np.float32), .8)
    else:
        im = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(im); f = lambda r: [((x - lo0) / (lo1 - lo0) * W * 2, (la1 - y) / (la1 - la0) * H * 2) for x, y in r]
        for g in json.load(open(T + "/../datos/ne_10m_land.json"))["features"]:
            for p in ([g["geometry"]["coordinates"]] if g["geometry"]["type"] == "Polygon" else g["geometry"]["coordinates"]):
                d.polygon(f(p[0]), fill=255); [d.polygon(f(q), fill=0) for q in p[1:] if len(q) > 3]
        tierra = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    h = np.where(tierra > .5, np.maximum(h, 2), np.minimum(h, -4))
    # ---- aspecto de foto aérea (como mapa-realista/): la luz se calcula sobre el relieve medido, a varias escalas EN KILÓMETROS, para que todos los mapas casen entre sí
    import cv2
    if que == "mundo": h = np.where(tierra > .5, np.maximum(h, 2), np.minimum(cv2.GaussianBlur(h, (0, 0), 1.2), -4))
    h = h.astype(np.float32); pk = 111.2 * (la1 - la0) / H; cosl = np.cos(np.radians(np.clip(lat, -80, 80)))[:, None].astype(np.float32)  # km por píxel
    G = lambda a, km: a if km / pk < .35 else cv2.GaussianBlur(a, (0, 0), km / pk) if km / pk < 24 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), km / pk / 8), (W, H), interpolation=cv2.INTER_CUBIC)
    def luz(a, e):
        gx, gy = cv2.Sobel(a, cv2.CV_32F, 1, 0, scale=e / 8000 / pk) / cosl, cv2.Sobel(a, cv2.CV_32F, 0, 1, scale=e / 8000 / pk); n = np.sqrt(gx * gx + gy * gy + 1); s = 0
        for az, al, w in ((-45, 40, .62), (0, 45, .20), (-90, 45, .18)): A, L = math.radians(az), math.radians(al); lx, ly, lz = math.sin(A) * math.cos(L), -math.cos(A) * math.cos(L), math.sin(L); s = s + w * np.clip((-gx * lx - gy * ly + lz) / n / lz, 0, 1.9)
        return s
    def oclusion(a, e):
        t = r = 0
        for q, w in ((3, .20), (9, .26), (26, .30), (75, .34)): u = (G(a, q) - a) / (q * 1000) * e; t = t + w * np.clip(u, 0, 1.2); r = r + w * np.clip(-u, 0, .6)
        return np.exp(-2.6 * t) * (1 + .38 * r)
    def caida(a, e, n=14):  # sombra ancha que echan las cordilleras hacia el sureste
        k = max(1, int(6 / pk)); b = cv2.resize(cv2.GaussianBlur(a, (0, 0), max(.6, k * .5)), (W // k, H // k), interpolation=cv2.INTER_AREA); o = np.zeros_like(b)
        for i in range(1, n + 1): d = i * 11 / (pk * k); M_ = np.float32([[1, 0, d * .72], [0, 1, d * .69]]); q = cv2.warpAffine(b, M_, (b.shape[1], b.shape[0]), borderMode=cv2.BORDER_REPLICATE); o = np.maximum(o, np.clip((q - b) / 1000 * e - i * 11 * .62, 0, None) / (i * 5 + 8))
        return cv2.resize(np.clip(cv2.GaussianBlur(o, (0, 0), 1.2), 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)
    ht, hs = np.maximum(h, 0), np.minimum(h, 0); E = {"panama": 4.5}.get(que, 11.) # exageración de la luz
    st = .50 * luz(ht, E * .62) + .30 * luz(G(ht, 5), E) + .20 * luz(G(ht, 16), E * 1.5); st = np.clip((.16 + .84 * st) * oclusion(ht, E * 1.5) * (1 - .62 * caida(ht, {"panama": 14}.get(que, 34.))), .08, 1.85)
    sm = np.clip(np.clip(.25 + .75 * luz(G(hs, 6), E * 1.35), .4, 1.55) * oclusion(hs, E), .42, 1.6)
    # ---- color: Blue Marble (NASA). Tierra: su foto con más nitidez; mar: azul acero según la luz de su batimetría
    f = np.asarray(gibs("BlueMarble_ShadedRelief_Bathymetry", REG[que], W)).astype(np.float32); l = f @ np.array([.3, .55, .15], np.float32)
    d = .60 * (l - G(l, 26)) + .55 * (l - cv2.GaussianBlur(l, (0, 0), 1.6)); hielo = np.clip((l - 185) / 40, 0, 1); f *= (1 + np.clip(d / (l + 26), -.45, .55) * (1 - .6 * hielo))[..., None]
    lago = np.clip((26 - np.abs(np.asarray(gibs("BlueMarble_ShadedRelief_Bathymetry", REG[que], W)).astype(np.float32) - np.array([3, 6, 22], np.float32)).sum(2)) / 12, 0, 1) * tierra
    f = 255 * np.clip(f / 255, 0, 1.2) ** .84 * np.array([1., 1.02, .93], np.float32); f = f * (1 - .16 * hielo[..., None]); g = f @ np.array([.3, .55, .15], np.float32); f = g[..., None] + (f - g[..., None]) * 1.10
    f = f * (np.where(st < 1, st ** 1.05, st))[..., None]; so = np.clip(1 - st, 0, 1)[..., None]; f *= 1 + so * (np.array([.86, .98, 1.22], np.float32) - 1); f = f * (1 - lago[..., None]) + np.array([12, 42, 62], np.float32) * lago[..., None]
    MAR = np.array([[3, 15, 35], [5, 21, 46], [8, 30, 60], [13, 45, 80], [20, 62, 98], [28, 81, 117], [44, 108, 138]], np.float32); la = cv2.GaussianBlur(l, (0, 0), .8); LU = [2, 8, 18, 32, 50, 68, 110]
    ma = np.dstack([np.interp(la, LU, MAR[:, i]) for i in range(3)]).astype(np.float32) * sm[..., None]; t = tierra[..., None]
    o = f * t + ma * (1 - t); Image.fromarray(np.clip(o + .5, 0, 255).astype(np.uint8)).save(OUT + que + ".jpg", quality=91, subsampling=0)
    # ---- alturas reducidas
    q = (1000, round(1000 * H / W)); a = np.asarray(Image.fromarray(nd.gaussian_filter(h, W / 1440).astype(np.float32)).resize(q, Image.BILINEAR)); a.astype("<i2").tofile(OUT + que + "_h.bin")
    if que == "panama":  # R tierra, G 1 = Pacífico … 0 = Caribe (gradual sobre la tierra)
        lb, _ = nd.label(tierra < .5); en = lambda la, lo: lb[int((la1 - la) / (la1 - la0) * H), int((lo - lo0) / (lo1 - lo0) * W)]; dp = nd.distance_transform_edt(lb != en(6, -80)); dc = nd.distance_transform_edt(lb != en(11.5, -79)); G = dc / (dp + dc + 1e-6)
        Image.fromarray(np.stack([tierra * 255, G * 255, G * 0], 2).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + que + "_m.png")
print(que, W, H, "listo")
