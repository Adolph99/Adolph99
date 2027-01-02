"""Temperatura del suelo en México, enero de 2026, de día y de noche (VIIRS/NOAA-20, 1 km, NASA GIBS): media de las pasadas despejadas → cache/lst.npz (kelvin, en mercator)"""
import os, re, sys, warnings, numpy as np, cv2; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import geo
B, n, MES, DIAS = (-108., 13., -90., 26.), 100, "2026-01", 31; w, h = int((B[2] - B[0]) * n), int((B[3] - B[1]) * n); CI, LL = (-97.268, 19.030), (-96.23, 19.17)      # Pico de Orizaba y punto cercano a la playa de Veracruz
u = lambda q: geo.get(q, f"{geo.CACHE}/lst/" + re.sub(r"\W+", "_", q)[-150:]); pix = lambda lo, la: (int((B[3] - la) * n), int((lo - B[0]) * n)); km = lambda a, b: np.hypot((a[0] - b[0]) * 111.3 * np.cos(np.radians(19.1)), (a[1] - b[1]) * 110.7)
def main():
    warnings.simplefilter("ignore"); x = u("https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_Land_Surface_Temp.xml").decode(); K = np.full(1 << 24, np.nan, np.float32)
    for r, g, b, v in re.findall(r'<ColorMapEntry rgb="(\d+),(\d+),(\d+)"[^>]*?value="\[([\d.]+)', x): K[int(r) << 16 | int(g) << 8 | int(b)] = float(v) + .3
    def pasada(a):
        dn, d = a; im = cv2.imdecode(np.frombuffer(u(f"https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&LAYERS=VIIRS_NOAA20_Land_Surface_Temp_{dn}&SRS=EPSG:4326&BBOX={B[0]},{B[1]},{B[2]},{B[3]}&WIDTH={w}&HEIGHT={h}&FORMAT=image/png&TRANSPARENT=true&TIME={MES}-{d:02d}"), np.uint8), cv2.IMREAD_UNCHANGED).astype(np.int64)
        t = K[im[..., 2] << 16 | im[..., 1] << 8 | im[..., 0]]; t[im[..., 3] < 250] = np.nan; return t
    X = [float(geo.mx(B[0])), float(geo.my(B[3])), float(geo.mx(B[2])), float(geo.my(B[1]))]; N = 2600; H = int(N * (X[3] - X[1]) / (X[2] - X[0])); Y, X_ = np.mgrid[0:H, 0:N]; lo, la = geo.inv((X_ + .5) / N * (X[2] - X[0]) + X[0], (Y + .5) / H * (X[3] - X[1]) + X[1]); mx, my = ((lo - B[0]) * n - .5).astype(np.float32), ((B[3] - la) * n - .5).astype(np.float32); sal = []
    for dn in ("Day", "Night"):
        with ThreadPoolExecutor(8) as ex: D = np.array(list(ex.map(pasada, [(dn, d) for d in range(1, DIAS + 1)])))
        M = np.nanmean(D, 0) - 273.15; c = np.isfinite(D).sum(0)
        for q, p in (("cima", CI), ("costa", LL)): i, j = pix(*p); print(f"{dn:5s} {q}: media {M[i, j]:.1f}, mediana {np.nanmedian(D[:, i, j]) - 273.15:.1f}, desviación {np.nanstd(D[:, i, j]):.1f} °C, {c[i, j]} pasadas; alrededor (5×5) {np.nanmean(M[i - 2:i + 3, j - 2:j + 3]):.1f}")
        ok = np.isfinite(M).astype(np.float32); f = np.nan_to_num(M); g = cv2.GaussianBlur(f, (0, 0), 3) / np.maximum(cv2.GaussianBlur(ok, (0, 0), 3), 1e-3); f = np.where(ok > 0, f, g).astype(np.float32); ok = cv2.morphologyEx(ok, cv2.MORPH_CLOSE, np.ones((5, 5)))      # se tapan solo los huecos de una o dos celdas
        ok[:, :40] *= np.linspace(0, 1, 40); ok[:, -40:] *= np.linspace(1, 0, 40); ok[:40] *= np.linspace(0, 1, 40)[:, None]; ok[-40:] *= np.linspace(1, 0, 40)[:, None]
        sal += [cv2.remap(f, mx, my, cv2.INTER_CUBIC), cv2.GaussianBlur(cv2.remap(ok, mx, my, cv2.INTER_LINEAR), (0, 0), 1.2)]
    np.savez(geo.CACHE + "/lst.npz", t=np.dstack(sal).astype(np.float32), b=np.array(X)); print("distancia %.0f km" % km(CI, LL), "playa–cima %.0f km" % km(CI, (-96.125, 19.19)), sal[0].shape)
if __name__ == "__main__": main()
