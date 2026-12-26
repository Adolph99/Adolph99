"""Temperatura del suelo de día, media de mayo de 2024 (VIIRS/NOAA-20, NASA GIBS; 5 km, y 1 km en el Perú) → cache/lst.npz (kelvin, en mercator)"""
import os, re, sys, io, warnings, numpy as np, cv2, urllib.request; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import geo
CAPA, MES = "VIIRS_NOAA20_L3_Land_Surface_Temp_Monthly_Day", "2024-05-01"; W0, S0, E0, N0 = -92., -40., -44., 14.; N = 4096; R = 6378137 * np.pi; HU, LL = (-77.604, -9.122), (-78.105, -9.615)
u = lambda q: geo.get(q, f"{geo.CACHE}/lst/" + re.sub(r"\W+", "_", q)[-150:])
def main():
    x = u("https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_Land_Surface_Temp.xml").decode(); K = np.full(1 << 24, np.nan, np.float32)
    for r, g, b, v in re.findall(r'<ColorMapEntry rgb="(\d+),(\d+),(\d+)"[^>]*?value="\[([\d.]+)', x): K[int(r) << 16 | int(g) << 8 | int(b)] = float(v) + .3
    X = [float(geo.mx(W0)), float(geo.my(N0)), float(geo.mx(E0)), float(geo.my(S0))]; H = int(N * (X[3] - X[1]) / (X[2] - X[0])); T = np.full((H, N), np.nan, np.float32); q = 1024; m = lambda a: (a * 2 - 1) * R
    def una(a):
        i, j = a; w, h = min(q, N - i), min(q, H - j); e = (X[2] - X[0]) / N; b = (m(X[0] + i * e), -m(X[1] + (j + h) * e), m(X[0] + (i + w) * e), -m(X[1] + j * e))
        im = cv2.imdecode(np.frombuffer(u(f"https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS={CAPA}&SRS=EPSG:3857&BBOX={','.join('%.2f' % k for k in b)}&WIDTH={w}&HEIGHT={h}&FORMAT=image/png&TRANSPARENT=true&TIME={MES}"), np.uint8), cv2.IMREAD_UNCHANGED).astype(np.int64)
        t = K[im[..., 2] << 16 | im[..., 1] << 8 | im[..., 0]]; t[im[..., 3] < 250] = np.nan; T[j:j + h, i:i + w] = t
    with ThreadPoolExecutor(8) as ex: list(ex.map(una, [(i, j) for j in range(0, H, q) for i in range(0, N, q)]))
    # Perú: media de los días despejados del mismo mes, con celdas de 1 km
    B, n = (-81., -13., -74., -6.), 100; w = int((B[2] - B[0]) * n)
    def dia(d):
        im = cv2.imdecode(np.frombuffer(u(f"https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=VIIRS_NOAA20_Land_Surface_Temp_Day&SRS=EPSG:4326&BBOX={B[0]},{B[1]},{B[2]},{B[3]}&WIDTH={w}&HEIGHT={w}&FORMAT=image/png&TRANSPARENT=true&TIME=2024-05-{d:02d}"), np.uint8), cv2.IMREAD_UNCHANGED).astype(np.int64); t = K[im[..., 2] << 16 | im[..., 1] << 8 | im[..., 0]]; t[im[..., 3] < 250] = np.nan; return t
    with ThreadPoolExecutor(12) as ex: D = np.array(list(ex.map(dia, range(1, 32)))) - 273.15
    warnings.simplefilter("ignore"); M = np.nanmean(D, 0); c = np.isfinite(D).sum(0); pix = lambda lo, la: (int((B[3] - la) * n), int((lo - B[0]) * n)); a = pix(*HU)
    print("cima del Huascarán: media %.1f, mediana %.1f, desviación %.1f °C, %d días" % (M[a], np.nanmedian(D[:, a[0], a[1]]), np.nanstd(D[:, a[0], a[1]]), c[a]))
    km = lambda lo, la: np.hypot((lo - HU[0]) * 111.3 * np.cos(np.radians(9.2)), (la - HU[1]) * 110.6); S = cv2.blur(np.nan_to_num(M, nan=-99), (5, 5)); r = []
    for j in range(w):
        for i in range(w):
            lo, la = B[0] + (i + .5) / n, B[3] - (j + .5) / n
            if S[j, i] > 40.5 and c[j, i] >= 15 and lo < HU[0] - .35 and km(lo, la) < 125: r.append((round(float(S[j, i]), 1), round(lo, 2), round(la, 2), int(km(lo, la)), int(c[j, i])))
    print("costa, más cálidos:", sorted(r)[-6:], len(r)); q = pix(*LL); print("punto elegido: %.1f °C, %d km, %d días" % (S[q], km(*LL), c[q]))
    Y, X_ = np.mgrid[0:H, 0:N]; lo, la = geo.inv((X_ + .5) / N * (X[2] - X[0]) + X[0], (Y + .5) / H * (X[3] - X[1]) + X[1]); mx, my = ((lo - B[0]) * n - .5).astype(np.float32), ((B[3] - la) * n - .5).astype(np.float32); ok1 = np.isfinite(M).astype(np.float32)
    v = cv2.remap(np.nan_to_num(M).astype(np.float32), mx, my, cv2.INTER_LINEAR) + 273.15; o = cv2.remap(ok1, mx, my, cv2.INTER_LINEAR); e = np.clip(np.minimum(np.minimum(mx, w - mx), np.minimum(my, w - my)) / 60, 0, 1) * (o > .99)
    ok = (~np.isnan(T)).astype(np.float32); f = np.nan_to_num(T); g = cv2.GaussianBlur(f, (0, 0), 6) / np.maximum(cv2.GaussianBlur(ok, (0, 0), 6), 1e-3); T = cv2.GaussianBlur(np.where(ok > 0, f, g), (0, 0), 3.2)      # celdas de ~5 km fuera de esa zona: se suavizan solo para dibujarlas
    T = T * (1 - e) + v * e; ok = np.maximum(ok, (e > .5)); np.savez(geo.CACHE + "/lst.npz", t=T.astype(np.float32), a=cv2.GaussianBlur(ok.astype(np.float32), (0, 0), 1.2), b=np.array(X)); print(T.shape)
if __name__ == "__main__": main()
