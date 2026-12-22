"""Capas del globo en proyección equirectangular, todas con datos reales. Uso: python3 src/datos.py color|noche|cultivos|paises|anillo|detalle"""
import os, sys, json, math, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo
HERE = os.path.dirname(os.path.abspath(__file__)); DATOS = os.path.join(HERE, "..", "datos"); B = geo.CACHE + "/base/"; os.makedirs(B, exist_ok=True)
W, H = 8192, 4096
GV = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/{}/{{z}}/{{y}}/{{x}}.{}"
NOCHE, CULT = GV.format("VIIRS_CityLights_2012/default/GoogleMapsCompatible_Level8", "jpeg"), GV.format("Agricultural_Lands_Croplands_2000/default/GoogleMapsCompatible_Level7", "png")
def remap(a, z, W, H, lo0=-180, lo1=180, la0=-90, la1=90, x0=0, y0=0):
    """mercator (nivel z, desde el píxel x0,y0) → equirectangular con el norte arriba"""
    N = 256 << z; lon = lo0 + (np.arange(W) + .5) / W * (lo1 - lo0); lat = la1 - (np.arange(H) + .5) / H * (la1 - la0)
    X = geo.mx(lon) * N - .5 - x0; Y = geo.my(np.clip(lat, -84.9, 84.9)) * N - .5 - y0
    return cv2.remap(a, np.broadcast_to(X.astype("f4"), (H, W)).copy(), np.broadcast_to(Y.astype("f4")[:, None], (H, W)).copy(), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def mosaico(url, tipo, z, N, modo=1):
    from concurrent.futures import ThreadPoolExecutor
    n = 1 << z; o = np.zeros((n * 256, n * 256, 4 if modo < 0 else 3), "u1")
    def f(a):
        x, y = a; b = geo.get(url.format(z=z, x=x, y=y), f"{geo.CACHE}/{tipo}/{z}/{x}_{y}")
        if not b: return
        im = cv2.imdecode(np.frombuffer(b, "u1"), cv2.IMREAD_UNCHANGED if modo < 0 else 1)
        if im is None: return
        if modo < 0 and im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, "u1")])
        o[y * 256:y * 256 + 256, x * 256:x * 256 + 256] = im
    with ThreadPoolExecutor(24) as ex: list(ex.map(f, [(x, y) for x in range(n) for y in range(n)]))
    return o
def bloque(z, x0, y0, x1, y1):
    c = np.zeros((y1 - y0, x1 - x0, 4), "u1"); h = np.zeros((y1 - y0, x1 - x0), "f4")
    for _, i, j in geo.losetas(z, x0, y0, x1, y1):
        a, b = geo.loseta(z, i, j); u, v = i * 512 - x0, j * 512 - y0; u0, v0, u1, v1 = max(u, 0), max(v, 0), min(u + 512, x1 - x0), min(v + 512, y1 - y0); c[v0:v1, u0:u1] = a[v0 - v:v1 - v, u0 - u:u1 - u]; h[v0:v1, u0:u1] = b[v0 - v:v1 - v, u0 - u:u1 - u]
    return c, h
def fondo(z, x0, y0, x1, y1): return geo.mosaic("te", z, x0, y0, x1, y1)
def color():
    N = 256 << 5; c, h = bloque(5, 0, 0, N, N); d = fondo(5, 0, 0, N, N); np.save(B + "color", remap(c, 5, W, H)); h = np.where(h > 0, h, np.minimum(d, 0)); np.save(B + "altura", remap(cv2.GaussianBlur(h, (0, 0), .8), 5, W // 2, H // 2).astype("f2"))
def noche():
    m = mosaico(NOCHE, "noche", 5, W).astype("f4"); r = np.clip(m[..., 2] - 14 - .35 * np.maximum(m[..., 0] - m[..., 2], 0), 0, 255) / 235; r[int(geo.my(66.5) * 0):int(geo.my(71.5) * 8192)] = 0; np.save(B + "noche", (np.clip(remap(r, 5, W, H), 0, 1) * 255).astype("u1"))
def cultivos():
    m = mosaico(CULT, "cultivos", 4, W, -1).astype("f4"); s = np.clip((250 - m[..., 0] - .0 * m[..., 1]) / 190, 0, 1) * (m[..., 3] > 0); np.save(B + "cultivos", (np.clip(remap(cv2.GaussianBlur(s, (0, 0), .7), 4, W, H), 0, 1) * 255).astype("u1"))
def anillos(g): 
    for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]): yield p
def pinta(gs, W, H, lo0=-180, lo1=180, la0=-90, la1=90, ss=2):
    m = np.zeros((H * ss, W * ss), "u1")
    for g in gs:
        for p in anillos(g): cv2.fillPoly(m, [np.round(np.c_[(np.array(r)[:, 0] - lo0) / (lo1 - lo0) * W * ss, (la1 - np.array(r)[:, 1]) / (la1 - la0) * H * ss] * 16 - 8).astype("i4") for r in p], 255, cv2.LINE_AA, 4)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)
def lineas(fs, W, H, w=1.1, ss=2):
    m = np.zeros((H * ss, W * ss), "u1")
    for f in fs:
        g = f["geometry"]
        for l in (g["coordinates"] if g["type"].startswith("Multi") else [g["coordinates"]]): cv2.polylines(m, [np.round(np.c_[(np.array(l)[:, 0] + 180) / 360 * W * ss, (90 - np.array(l)[:, 1]) / 180 * H * ss] * 16 - 8).astype("i4")], False, 255, max(1, round(w * ss)), cv2.LINE_AA, 4)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)
def paises():
    P = {f["properties"]["ADM0_A3"]: f["geometry"] for f in geo.ne("ne_10m_admin_0_countries")}; A = {f["properties"]["iso_3166_2"]: f["geometry"] for f in geo.ne("ne_10m_admin_1_states_provinces") if f["properties"].get("iso_3166_2") in ("US-AK", "US-NY")}
    np.save(B + "mascaras", np.dstack([pinta([g], W, H) for g in (P["CHL"], A["US-AK"], P["JPN"], P["IDN"])]))
    np.save(B + "ny", pinta([A["US-NY"]], W, H)); np.save(B + "fronteras", lineas(geo.ne("ne_10m_admin_0_boundary_lines_land"), W, H)); json.dump(A["US-NY"], open(B + "ny.json", "w"))
# recorrido del Cinturón, de Chile a Nueva Zelanda, para saber en qué orden rompe
EJE = [(-75.5, -47), (-74.5, -40), (-72.5, -32), (-71, -22), (-76, -15), (-81, -6), (-80, 1), (-78.5, 6), (-84, 8.5), (-92, 13), (-102, 17), (-106.5, 21), (-110, 25), (-115, 31), (-121, 36.5), (-125, 41), (-127, 48), (-133, 54), (-139, 58.5), (-147, 59.5), (-155, 56), (-165, 53), (-178, 50.8), (-190, 52), (-196, 54.5), (-201, 51), (-207, 46.5), (-214, 42), (-216.5, 37), (-219, 34), (-224, 31.5), (-230, 27), (-237, 23), (-239.5, 17), (-235, 12), (-233, 6), (-235, 2), (-231, -4), (-229, -8), (-238, -10.5), (-248, -10.5), (-257, -6.5), (-263, 1), (-267, 8)]
EJE2 = [(-219, 34), (-218, 28), (-215, 22), (-213, 15), (-221, 11), (-224, 7)]     # Izu-Bonin-Marianas
EJE3 = [(-229, -8), (-221, -3), (-212, -5.5), (-206, -7), (-198, -11), (-193, -17), (-188, -21), (-180, -24), (-176, -28), (-179, -35), (-183, -40), (-190, -45)]     # Papúa, Vanuatu, Tonga y Nueva Zelanda
def xyz(lo, la): lo, la = np.radians(lo), np.radians(la); return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
def densa(L, n=60): return np.concatenate([np.c_[np.linspace(a[0], b[0], n, False), np.linspace(a[1], b[1], n, False)] for a, b in zip(L, L[1:])] + [np.array(L[-1:])])
def eje():
    """puntos densos del recorrido con su posición 0…1: Chile 0, Alaska .42, Japón .60, Indonesia .85, Nueva Zelanda 1"""
    def arco(P): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xyz(P[:, 0], P[:, 1]), axis=0), axis=1))]; return d / d[-1]
    a, b, c = densa(EJE), densa(EJE2), densa(EJE3); ua = arco(a) * .92; ib = np.argmin(np.abs(a[:, 0] + 219) + np.abs(a[:, 1] - 34)); ic = np.argmin(np.abs(a[:, 0] + 229) + np.abs(a[:, 1] + 8)); ub = ua[ib] + arco(b) * .16; uc = ua[ic] + arco(c) * (1 - ua[ic]); return np.r_[a, b, c], np.r_[ua, ub, uc]
def anillo():
    from scipy.spatial import cKDTree
    P, u = eje(); T = cKDTree(xyz(P[:, 0], P[:, 1])); D = json.load(open(DATOS + "/placas.json"))["features"]
    S = []     # fosas y fallas reales (Bird 2003) que siguen el recorrido
    for f in D:
        n = f["properties"]["Name"]
        if any(q in n for q in ("AN-", "-AN", "EA", "JZ", "GP", "FT", "NI", "MN", "SW", "SL")) or n in ("NZ-PA", "PA-NZ", "CO-NZ", "RI-CO", "CO-PA", "PA-CO", "RI-PA", "PA-RI", "PA-JF", "AU-SO", "CA-SA", "CA-NA", "CA/SA", "NA-CA"): continue
        c = np.array(f["geometry"]["coordinates"]); q = [c[:1]]
        for a, b in zip(c, c[1:]): d = ((b - a + [180, 0]) % [360, 1e9] - [180, 0]) if abs(b[0] - a[0]) > 180 else b - a; m = max(1, int(np.hypot(*d) / .06)); q.append(a + d * (np.arange(1, m + 1) / m)[:, None])
        q = np.concatenate(q); d, _ = T.query(xyz(q[:, 0], q[:, 1])); S.append(q[np.degrees(d) < 3.4])
    S = np.concatenate(S); ds, js = T.query(xyz(S[:, 0], S[:, 1])); us = u[js]; TS = cKDTree(xyz(S[:, 0], S[:, 1])); print("puntos de falla", len(S)); np.save(B + "falla", np.c_[S, us])
    w, h = 4096, 2048; lo, la = np.meshgrid(-180 + (np.arange(w) + .5) / w * 360, 90 - (np.arange(h) + .5) / h * 180); X = xyz(lo, la).reshape(-1, 3); d, j = TS.query(X, workers=2); d = np.degrees(d).reshape(h, w); uu = us[j].reshape(h, w)
    V = volcanes(); vd, _ = cKDTree(xyz(V[:, 0], V[:, 1])).query(X, workers=2); np.save(B + "campo", np.dstack([d, uu, np.degrees(vd).reshape(h, w)]).astype("f2"))
def volcanes():
    """lon, lat, altura, orden 0…1 de los volcanes del Holoceno (Smithsonian) que pertenecen al Cinturón"""
    from scipy.spatial import cKDTree
    P, u = eje(); T = cKDTree(xyz(P[:, 0], P[:, 1])); r = []
    for f in json.load(open(DATOS + "/volcanes.json")):
        n, lo, la, e, reg = f; d, j = T.query(xyz(lo, la)); g = np.degrees(d)
        if reg in ("Eastern Africa", "Atlantic Ocean", "Arabia-Central Asia", "European", "Northern Africa", "Somalian-Antarctic", "Eastern Asia", "Eastern Australia", "Antarctic-Scotia", "Eastern Pacific", "Southern Pacific"): continue
        if g > 8.2 or (la > 9 and la < 20 and -65 < lo < -59): continue
        r.append((lo, la, e, u[j]))
    return np.array(r, float)
REC = {"andes": (7, -84, -56, -36, -8, 2816, 2816), "tambora": (8, 110, 126, -15, -2, 2816, 2304), "ny": (8, -83, -68, 36.5, 47.5, 2560, 2048)}
def detalle(q):
    z, a, b, c, d, w, h = REC[q]; N = 256 << z; x0, x1 = int(geo.mx(a) * N) - 8, int(geo.mx(b) * N) + 8; y0, y1 = int(geo.my(d) * N) - 8, int(geo.my(c) * N) + 8
    col, al = bloque(z, x0, y0, x1, y1); f = fondo(z, x0, y0, x1, y1); al = np.where(al > 0, al, np.minimum(f, 0)); k = dict(lo0=a, lo1=b, la0=c, la1=d, x0=x0, y0=y0)
    np.save(B + "d_" + q, remap(col, z, w, h, **k)); np.save(B + "h_" + q, remap(cv2.GaussianBlur(al, (0, 0), 1.), z, w, h, **k).astype("f2"))
    if q == "ny": np.save(B + "m_ny", pinta([json.load(open(B + "ny.json"))], w, h, a, b, c, d))
if __name__ == "__main__":
    for q in sys.argv[1:]: detalle(q) if q in REC else globals()[q](); print(q, "ok", flush=True)
