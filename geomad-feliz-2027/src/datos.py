"""Descarga las capas reales de la zona (NASA Black Marble y Blue Marble con relieve) y las une: cache/noche.npy y cache/dia.npy"""
import os, io, sys, time, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)) + "/.."; C = os.environ.get("CACHE", AQ + "/cache")
Z, X0, X1, Y0, Y1 = 6, 2, 39, 8, 47       # teselas de América en el nivel 6 (ambos extremos dentro)
URL = dict(noche="https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png",
           dia="https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg")
S = requests.Session()
def baja(a):
    n, x, y = a
    for i in range(6):
        try:
            r = S.get(URL[n].format(z=Z, x=x, y=y), timeout=30); r.raise_for_status(); return a, np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB"))
        except Exception as e: err = e; time.sleep(1 + 2 * i)
    raise err
os.makedirs(C, exist_ok=True)
for n in URL:
    A = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256, 3), np.uint8)
    with ThreadPoolExecutor(12) as ex:
        for (_, x, y), t in ex.map(baja, [(n, x, y) for y in range(Y0, Y1 + 1) for x in range(X0, X1 + 1)]): A[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = t
    np.save(f"{C}/{n}.npy", A); print(n, A.shape, A.mean())
