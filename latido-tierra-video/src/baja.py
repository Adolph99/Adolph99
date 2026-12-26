"""Descarga de NASA GIBS (dominio público) a cache/: foto Blue Marble, relieve, costa y fotosíntesis (GPP VIIRS, 8 días) de 2023."""
import os, sys, datetime as d, requests, concurrent.futures as c
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache"); os.makedirs(C, exist_ok=True)
B = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"; GPP = "VIIRS_SNPP_L4_Gross_Primary_Productivity_8Day"
def pide(a):
    n, capa, t, x0, y0, x1, y1, w, h, f = a; p = f"{C}/{n}"
    if os.path.exists(p): return 0
    q = dict(SERVICE="WMS", REQUEST="GetMap", VERSION="1.1.1", SRS="EPSG:4326", BBOX=f"{x0},{y0},{x1},{y1}", WIDTH=w, HEIGHT=h, FORMAT=f"image/{f}", LAYERS=capa, **({"TIME": t} if t else {}), **({"TRANSPARENT": "TRUE"} if f == "png" else {}))
    for _ in range(4):
        try:
            r = requests.get(B, params=q, timeout=30)
            if r.ok and r.headers["content-type"].startswith("image"): open(p + ".t", "wb").write(r.content); os.replace(p + ".t", p); return 0
        except requests.RequestException: pass
    print("falla", n, flush=True); return 1
def losas(n, capa, f, N=8):      # N×N/2 losas de 2048
    s = 360 / N; return [(f"{n}_{j}_{i}.{f}", capa, None, -180 + i * s, 90 - (j + 1) * s, -180 + (i + 1) * s, 90 - j * s, 2048, 2048, f) for j in range(N // 2) for i in range(N)]
T = dict(foto=losas("foto", "BlueMarble_ShadedRelief_Bathymetry", "jpeg"), relieve=losas("relieve", "ASTER_GDEM_Greyscale_Shaded_Relief", "jpeg"), costa=losas("costa", "OSM_Land_Mask", "png"),
         gpp=[(f"gpp_{k:02d}_{i}.png", GPP, (d.date(2023, 1, 1) + d.timedelta(8 * k)).isoformat(), -180 + 180 * i, -90, 180 * i, 90, 2048, 2048, "png") for k in range(46) for i in (0, 1)])
if __name__ == "__main__":
    L = [a for k in (sys.argv[1:] or T) for a in T[k]]
    with c.ThreadPoolExecutor(12) as p: print("fallos:", sum(p.map(pide, L)), "de", len(L))
