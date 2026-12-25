"""render.py hoja salida.jpg t … | tramo salida.mp4 f0 f1   (ESC=.5 para la versión ligera, FPS=30|60)"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
from escenas import *; from caida import temblor
def motor(): e = Engine(ESC); e.extra = capas.zonas(); return e
def mira(t): v = CAM.at(t); x, y = temblor(t); return View(v.x + x * v.w, v.y + y * v.w, v.w, v.p, v.b) if x or y else v
def toma(t): return max(0, min(len(CORTES) - 2, sum(t >= c for c in CORTES) - 1))
def cuadro(E, t, u=[None]):
    i = toma(t)
    if u[0] != i: E.load(CAM, CORTES[i], CORTES[i + 1]); u[0] = i
    v = mira(t); f = Frame(E, v); pinta(f, t); return E.frame(v, f, t, mira(t + .55 / 30))
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]; E = motor()
    if m == "hoja":
        ims = [Image.fromarray(cuadro(E, float(q))) for q in a[1:]]; n = min(6, len(ims)); w = int(os.environ.get("ANCHO", 324)); h = w * 16 // 9; o = Image.new("RGB", (n * (w + 6), -(-len(ims) // n) * (h + 6)))
        for i, q in enumerate(ims): o.paste(q.resize((w, h), Image.LANCZOS), (i % n * (w + 6), i // n * (h + 6)))
        o.save(a[0], quality=92)
    else:
        p, f0, f1 = a[0], int(a[1]), int(a[2]); w, h = E.sal; t0 = time.time()
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(E, n / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print(p, f1 - f0, f"{time.time() - t0:.0f}s", flush=True)
