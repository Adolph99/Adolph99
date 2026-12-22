"""Prepara los mapas con imágenes REALES de la NASA (GIBS): color = Blue Marble con relieve y fondo marino; nubes = VIIRS/NOAA-20 del 12-02-2023;
corrientes = OSCAR (velocidad medida, 12-02-2020). Alturas = Terrain Tiles.
Uso: python3 tools/mapas.py CARPETA_TEMPORAL bajar | python3 tools/mapas.py CARPETA_TEMPORAL REGION
Escribe public/datos/<region>.jpg (mapa), <region>_f.jpg (corrientes: R brillo, G y B fase) y <region>_h.bin (alturas)."""
import sys, os, io, json, math, numpy as np
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, urlretrieve
from PIL import Image, ImageDraw
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
T, que = sys.argv[1], sys.argv[2]; OUT = "public/datos/"
#         lon0  lon1  lat0  lat1  zoom  ancho  corrientes
REG = {"indico": (44, 156, -36, 36, 6, 4096, 46000), "hueco": (64, 96, -10, 26, 7, 2816, 30000), "panama": (-84.5, -75.5, 4.5, 12.5, 9, 3072, 16000), "mundo": (-180, 180, -85, 85, 4, 4096, 40000), "placas": (-20, 156, -62, 62, 5, 3520, 0), "libre": (0, 40, 0, 40, 4, 2048, 22000)}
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
def oscar():
    """Corriente medida (m/s) en rejilla mundial de 1/4°: se descodifica la paleta oficial."""
    import re; out = []
    for c in ("Zonal", "Meridional"):
        capa = "OSCAR_Sea_Surface_Currents_" + c; a = np.asarray(gibs(capa, (-180, 180, -90, 90), 1440, "2020-02-12", 1440)).astype(int); x = urlopen(f"https://gibs.earthdata.nasa.gov/colormaps/v1.3/{capa}.xml", timeout=60).read().decode(); tab = {}
        for rgb, v in re.findall(r'rgb="([\d,]+)" transparent="false"[^>]*? value="([^"]+)"', x):
            n = [float(q) for q in re.findall(r"-?\d+\.?\d*", v.replace("INF", ""))]
            if n: tab[tuple(map(int, rgb.split(",")))] = sum(n) / len(n)
        K = np.array(list(tab)); V = np.array(list(tab.values())); cod = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]; u, inv = np.unique(cod, return_inverse=True); q = np.stack([u >> 16, u >> 8 & 255, u & 255], 1); d = np.abs(q[:, None] - K[None]).sum(2); val = np.where(d.min(1) < 9, V[d.argmin(1)], np.nan)[inv].reshape(cod.shape)
        ix = nd.distance_transform_edt(np.isnan(val), return_distances=False, return_indices=True); out.append(nd.gaussian_filter(val[ix[0], ix[1]], 1.1, mode=("nearest", "wrap")))
    return out
os.makedirs(T + "/nasa", exist_ok=True)
if que == "nubes":  # nubes reales: lo blanco de la foto, menos el reflejo del sol y la nieve
    for n, R, W in (("mundo", (-180, 180, -85, 85), 4096), ("indico", (44, 156, -36, 36), 4096), ("panama", (-84.5, -75.5, 4.5, 12.5), 1536)):
        a = np.asarray(gibs("VIIRS_NOAA20_CorrectedReflectance_TrueColor", R, W, "2023-02-12")).astype(np.float32).min(2) / 255; f = nd.gaussian_filter(a, W / 90); b = np.clip((a - np.maximum(.40, np.minimum(f, .5) * .9)) / .52, 0, 1); b = b * b * (3 - 2 * b)
        if n != "panama":
            q = np.fromfile(OUT + n + "_h.bin", "<i2").reshape(-1, 1000).astype(np.float32); q = np.asarray(Image.fromarray(q).resize((a.shape[1], a.shape[0]), Image.BILINEAR)); b *= 1 - np.clip((q - 1800) / 1200, 0, 1)
        Image.fromarray((b * 255).astype(np.uint8)).save(OUT + n + "_n.jpg", quality=88); print(n, b.mean())
    sys.exit()
if que == "bajar":
    os.makedirs(T + "/t", exist_ok=True); L = [(z, x, y) for r in REG if r != "libre" for z, X, Y in [tiles(r)] for x in X for y in Y]
    with ThreadPoolExecutor(24) as ex: print(len(L), "teselas,", sum(ex.map(baja, L)), "nuevas")
    if not os.path.exists(T + "/ne1.tif"):
        urlretrieve("https://naturalearth.s3.amazonaws.com/10m_raster/NE1_HR_LC.zip", T + "/ne1.zip"); import zipfile
        Z = zipfile.ZipFile(T + "/ne1.zip"); n = [x for x in Z.namelist() if x.endswith(".tif")][0]; open(T + "/ne1.tif", "wb").write(Z.read(n)); os.remove(T + "/ne1.zip")
    if not os.path.exists(T + "/paises.json"): urlretrieve("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson", T + "/paises.json")
    sys.exit()
if que == "libre":
    lo0, lo1, la0, la1, z, W, NL = REG[que]; H = W; tierra = np.zeros((H, W), np.float32); h = tierra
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
    # ---- luz: sombreado de relieve desde el noroeste a tres escalas
    km = 111.2 * (la1 - la0) / H * 1000
    def luz(a, ex, az=315, al=42):
        gy, gx = np.gradient(a * ex / km); s = np.sqrt(1 + gx ** 2 + gy ** 2); A, L = math.radians(az), math.radians(al); return np.clip((-gx * math.sin(A) * math.cos(L) + gy * math.cos(A) * math.cos(L) + math.sin(L)) / s, 0, 1) / math.sin(L)
    e = {"indico": 26, "hueco": 15, "panama": 5, "mundo": 60, "placas": 40}[que]; ht = np.maximum(h, 0); hs = np.minimum(h, 0)
    if que == "mundo": h = np.where(tierra > .5, np.maximum(h, 2), np.minimum(nd.gaussian_filter(h, 2), -4)); hs = np.minimum(h, 0)
    S = .55 * luz(ht, e) + .3 * luz(nd.gaussian_filter(ht, 3), e * 1.6) + .15 * luz(nd.gaussian_filter(ht, 9), e * 2.4, 350); hue = np.clip((nd.gaussian_filter(ht, 5) - ht) / 260, -.4, .4)
    B = .6 * luz(nd.gaussian_filter(hs, 1), e * .9) + .4 * luz(nd.gaussian_filter(hs, 5), e * 1.4)
    # ---- color: Blue Marble (NASA) tal cual; en tierra se refuerza la luz con el relieve medido
    c = lineal(gibs("BlueMarble_ShadedRelief_Bathymetry", REG[que], W)); t = tierra[..., None]; o = c * (1.55 * t * np.clip(S, .25, 1.9)[..., None] ** 1.15 + 1.9 * (1 - t))
    o = np.clip(o, 0, 1); s = np.where(o < .0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - .055); Image.fromarray((s * 255 + .5).astype(np.uint8)).save(OUT + que + ".jpg", quality=92, subsampling=0)
    # ---- alturas reducidas
    q = (1000, round(1000 * H / W)); a = np.asarray(Image.fromarray(nd.gaussian_filter(h, W / 1440).astype(np.float32)).resize(q, Image.BILINEAR)); a.astype("<i2").tofile(OUT + que + "_h.bin")
    if que == "panama":  # R tierra, G 1 = Pacífico … 0 = Caribe (gradual sobre la tierra)
        lb, _ = nd.label(tierra < .5); en = lambda la, lo: lb[int((la1 - la) / (la1 - la0) * H), int((lo - lo0) / (lo1 - lo0) * W)]; dp = nd.distance_transform_edt(lb != en(6, -80)); dc = nd.distance_transform_edt(lb != en(11.5, -79)); G = dc / (dp + dc + 1e-6)
        Image.fromarray(np.stack([tierra * 255, G * 255, G * 0], 2).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + que + "_m.png")
# ---- corrientes: líneas de un campo rotacional suave que rodea la tierra
if NL:
    r = np.random.default_rng(5); sm = 4; w2, h2 = W // sm, H // sm; tt = np.asarray(Image.fromarray(tierra).resize((w2, h2), Image.BILINEAR)); mar = nd.gaussian_filter(1 - tt, 5); psi = np.zeros((h2, w2)); u = w2 / (12 if que != "panama" else 5)
    if que == "libre":  # océano desaparecido: aquí no hay medidas posibles, es un dibujo
        for es, am in ((1, 1), (.42, .42), (.17, .16)): x = nd.gaussian_filter(r.normal(size=(h2, w2)), u * es, mode="wrap"); psi += am * x / x.std()
        psi *= np.clip(mar * 1.6 - .5, 0, 1); vy, vx = np.gradient(psi); vx, vy = vy, -vx
    else:
        U, V = oscar(); la = la1 - (np.arange(h2) + .5) / h2 * (la1 - la0); lo = lo0 + (np.arange(w2) + .5) / w2 * (lo1 - lo0); G = np.meshgrid((90 - la) * 4 - .5, (lo + 180) * 4 - .5, indexing="ij"); vx = nd.map_coordinates(U, G, order=1, mode="nearest") / np.cos(np.radians(np.clip(la, -80, 80)))[:, None]; vy = -nd.map_coordinates(V, G, order=1, mode="nearest")
    v = np.hypot(vx, vy) + 1e-9; vx = vx / v; vy = vy / v; vv = np.clip(v / np.percentile(v, 85), 0, 1); im = Image.new("RGB", (W, H), (0, 128, 128)); d = ImageDraw.Draw(im)
    P = np.stack([r.random(NL) * w2, r.random(NL) * h2], 1); ok = tt[P[:, 1].astype(int), P[:, 0].astype(int)] < .3; P = P[ok]; K = 46; tr = [P]
    for _ in range(K): i = np.clip(P.round().astype(int), 0, [w2 - 1, h2 - 1]); P = P + np.stack([vx[i[:, 1], i[:, 0]], vy[i[:, 1], i[:, 0]]], 1) * 1.15; tr.append(P)
    tr = np.stack(tr, 1); f0 = r.random(len(tr)); br = .35 + .65 * r.random(len(tr)); i = np.clip(tr.round().astype(int), 0, [w2 - 1, h2 - 1]); L = vv[i[..., 1], i[..., 0]] * (tt[i[..., 1], i[..., 0]] < .4)
    for a in range(len(tr)):
        for k in range(K):
            b = br[a] * math.sin(math.pi * (k + .5) / K) * (.3 + .7 * L[a, k])
            if L[a, k] > .01: ph = 2 * math.pi * (f0[a] + 1.0 * k / K); d.line([tuple(tr[a, k] * sm), tuple(tr[a, k + 1] * sm)], fill=(int(255 * b), int(128 + 127 * math.cos(ph)), int(128 + 127 * math.sin(ph))), width=2 if br[a] > .8 else 1)
    im.save(OUT + que + "_f.jpg", quality=78, subsampling=0)
print(que, W, H, "listo")
