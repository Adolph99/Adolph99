"""Saca una imagen limpia del mapa: foto.py salida.jpg lon lat ancho° [inclinación° [rumbo°]]   (ESC=1 → 1080×1920, ESC=2 → 2160×3840)
FRONTERAS=0…1 dibuja las fronteras; LEVANTA="CHL PER" levanta y contornea países (códigos ISO de 3 letras)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import geo
from engine import Cam, Engine, Frame, ESC, plan
def _una(a): return geo.loseta(*a) and None
def losetas(cam):
    """hornea a la vez, en varios procesos, los trozos de mapa que faltan (una sola vez por zona: quedan en cache/)"""
    from multiprocessing import get_context
    L = sorted({(z, i % ((256 << z) // 512), j) for z, x0, y0, x1, y1 in plan(cam, 0, 1) if z <= 8 for j in range(max(y0, 0) // 512, (min(y1, 256 << z) - 1) // 512 + 1) for i in range(x0 // 512, (x1 - 1) // 512 + 1)}); L = [a for a in L if not os.path.exists(f"{geo.CACHE}/fino9/{a[0]}_{a[1]}_{a[2]}.npz")]
    if len(L) < 2: return
    print(f"preparando {len(L)} trozos de mapa…", flush=True)
    with get_context("spawn").Pool(int(os.environ.get("P", os.cpu_count() or 2))) as p:
        for k, _ in enumerate(p.imap_unordered(_una, L), 1):
            if k % 20 == 0: print(k, "de", len(L), flush=True)
def foto(salida, lon, lat, ancho, incl=0., rumbo=0.):
    cam = Cam([(0, lon, lat, ancho, incl, rumbo), (1, lon, lat, ancho, incl, rumbo, "l")]); losetas(cam); e = Engine(ESC); e.load(cam, 0, 1); v = cam.at(.5); f = Frame(e, v)
    f.dim, f.desat, f.borders = .98, .04, float(os.environ.get("FRONTERAS", 0)); q = os.environ.get("LEVANTA", "").split()
    if q: f.grupo(q, 1, .02, w=2.8)
    Image.fromarray(e.frame(v, f, .5)).save(salida, quality=95)
if __name__ == "__main__": foto(sys.argv[1], *map(float, sys.argv[2:]))
