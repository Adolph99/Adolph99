"""render.py hoja salida.jpg t … | tramo salida.mp4 f0 f1   (ESC=.5 para la versión ligera, FPS=30|60; ZONA=1 dibuja la zona segura en las hojas)"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image, ImageDraw
from escenas import *; from caida import temblor
def motor(): e = Engine(ESC); e.extra = capas.zonas(); return e
def mira(t): v = CAM.at(t); x, y = temblor(t); return View(v.x + x * v.w, v.y + y * v.w, v.w, v.p, v.b) if x or y else v
def toma(t): return max(0, min(len(CORTES) - 2, sum(t >= c for c in CORTES) - 1))
_LZ = os.path.join(HERE, "luz.json"); LUZ = json.load(open(_LZ)) if os.path.exists(_LZ) else None      # lo escribe tools/revisa.py
def cuadro(E, t, u=[None]):
    i = toma(t)
    if u[0] != i: E.load(CAM, CORTES[i], CORTES[i + 1]); u[0] = i
    v = mira(t); f = Frame(E, v); pinta(f, t)
    if LUZ: f.dim, f.desat = (float(np.interp(t * 30, range(len(q)), q)) for q in LUZ)
    return E.frame(v, f, t, mira(t + .55 / 30))
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]; E = motor()
    if m == "hoja":
        T = [float(q) for q in a[1:]]; ims = [None] * len(T); n = min(6, len(T)); w = int(os.environ.get("ANCHO", 324)); h = w * 16 // 9; o = Image.new("RGB", (n * (w + 6), -(-len(T) // n) * (h + 6))); d = ImageDraw.Draw(o)
        for i, t in enumerate(T):
            q = Image.fromarray(cuadro(E, t)).resize((w, h), Image.LANCZOS); x, y = i % n * (w + 6), i // n * (h + 6); o.paste(q, (x, y)); d.text((x + 5, y + 4), f"{t:.1f}", (255, 255, 0))
            if os.environ.get("ZONA"): d.rectangle([x + .08 * w, y + .18 * h, x + .85 * w, y + .70 * h], outline=(255, 0, 255))
        o.save(a[0], quality=90)
    else:
        p, f0, f1 = a[0], int(a[1]), int(a[2]); w, h = E.sal; t0 = time.time()
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(E, n / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print(p, f1 - f0, f"{time.time() - t0:.0f}s", flush=True)
