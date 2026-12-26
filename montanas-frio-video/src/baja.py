"""Temperatura del suelo de día, media de mayo de 2024 (VIIRS/NOAA-20, 1 km, NASA GIBS) → cache/lst.npz (kelvin, en mercator)"""
import os, re, sys, io, numpy as np, cv2, urllib.request; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import geo
CAPA, MES = "VIIRS_NOAA20_L3_Land_Surface_Temp_Monthly_Day", "2024-05-01"; W0, S0, E0, N0 = 52., -2., 112., 50.; N = 4096; R = 6378137 * np.pi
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
    ok = (~np.isnan(T)).astype(np.float32); f = np.nan_to_num(T); g = cv2.GaussianBlur(f, (0, 0), 6) / np.maximum(cv2.GaussianBlur(ok, (0, 0), 6), 1e-3); T = np.where(ok > 0, f, g); a = cv2.GaussianBlur(ok, (0, 0), 1.2); C = T.copy(); T = cv2.GaussianBlur(T, (0, 0), 2.6)      # el dato viene en celdas de ~5 km: se suaviza solo para dibujarlo
    np.savez(geo.CACHE + "/lst.npz", t=T.astype(np.float32), a=a, b=np.array(X)); print(T.shape, "con dato", round(float(ok.mean()), 3))
    def zona(n, lo0, lo1, la0, la1, alt=None):
        s = lambda lo, la: (int((float(geo.mx(lo)) - X[0]) / (X[2] - X[0]) * N), int((float(geo.my(la)) - X[1]) / (X[3] - X[1]) * H)); (i0, j0), (i1, j1) = s(lo0, la1), s(lo1, la0); v = (C - 273.15)[j0:j1, i0:i1][ok[j0:j1, i0:i1] > 0]; print(n, "p5/50/95 °C", np.round(np.percentile(v, [5, 50, 95]), 1), len(v))
    zona("llanura del Ganges", 80, 85, 25.3, 27); zona("Himalaya, Everest y alrededores", 86.7, 87.2, 27.85, 28.1); zona("cima ±3 km", 86.90, 86.95, 27.96, 28.02); zona("punto de la llanura (86,60 E 26,40 N)", 86.57, 86.63, 26.37, 26.43)
if __name__ == "__main__": main()
