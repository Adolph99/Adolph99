"""Descarga y prepara lo que no trae el motor: fondo real del Caspio (GEBCO 2024), relieve para Paratetis, ríos y lagos (Natural Earth). Resultado en datos/."""
import os, json, math, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", AWS_NO_SIGN_REQUEST="YES", GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_TIMEOUT="60")
import numpy as np, geo
GEBCO = "/vsicurl/https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/alexgleith/gebco-2024/GEBCO_2024.tif"
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datos", "")
def alturas(lo0, la0, lo1, la1, W, H):
    import rasterio; from rasterio.windows import from_bounds; from rasterio.enums import Resampling
    p = f"{geo.CACHE}/gebco_{lo0}_{la0}_{lo1}_{la1}_{W}x{H}.npy"
    if not os.path.exists(p):
        with rasterio.open(GEBCO) as q: np.save(p, q.read(1, window=from_bounds(lo0, la0, lo1, la1, q.transform), out_shape=(H, W), resampling=Resampling.average))
    return np.load(p)
if __name__ == "__main__":
    c = alturas(46, 36, 56, 48, 1200, 1440); print("Caspio", c.min(), c.shape)
    e = alturas(5, 34, 75, 56, 2100, 660); print("Eurasia", e.min(), e.max())
    for n in ("ne_10m_rivers_lake_centerlines", "ne_10m_lakes"): print(n, len(geo.ne(n)))
