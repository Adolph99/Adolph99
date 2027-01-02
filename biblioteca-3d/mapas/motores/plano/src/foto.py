"""Saca una imagen limpia del mapa: foto.py salida.jpg lon lat ancho° [inclinación° [rumbo°]]   (ESC=1 → 1080×1920, ESC=2 → 2160×3840)
FRONTERAS=0…1 dibuja las fronteras; LEVANTA="CHL PER" levanta y contornea países (códigos ISO de 3 letras)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from engine import Cam, Engine, Frame, ESC
def foto(salida, lon, lat, ancho, incl=0., rumbo=0.):
    cam = Cam([(0, lon, lat, ancho, incl, rumbo), (1, lon, lat, ancho, incl, rumbo, "l")]); e = Engine(ESC); e.load(cam, 0, 1); v = cam.at(.5); f = Frame(e, v)
    f.dim, f.desat, f.borders = .98, .04, float(os.environ.get("FRONTERAS", 0)); q = os.environ.get("LEVANTA", "").split()
    if q: f.grupo(q, 1, .02, w=2.8)
    Image.fromarray(e.frame(v, f, .5)).save(salida, quality=95)
if __name__ == "__main__": foto(sys.argv[1], *map(float, sys.argv[2:]))
