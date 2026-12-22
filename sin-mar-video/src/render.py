"""render.py preparar i … | foto salida.jpg t … | tramo salida.mp4 f0 f1 | (los tramos se unen con tools/montar.sh)"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np; from PIL import Image
from scenes import *; from tiempos import a_guion, a_voz, DUR, cam_guion
def toma(t): return next((i for i, q in enumerate(TOMAS) if q[0] <= t < q[1]), len(TOMAS) - 1)
def pinta(E, i, t, vista=None):
    v = CAM.at(t if vista is None else vista); f = Frame(E, v); TOMAS[i][3](f, t); s = ss(t, TOMAS[i][0], TOMAS[i][0] + RELEVO)
    if i and s < 1: g = Frame(E, v); TOMAS[i - 1][3](g, t); f = funde(g, f, s)
    else: f = funde(f, f, 1.)
    return E.frame(v, f, t)
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "preparar":
        for i in map(int, a):
            t = time.time(); pl = plan(TOMAS[i][2], TOMAS[i][0], TOMAS[i][1])
            for l in pl: geo.level(*l)
            print(f"toma {i + 1}: " + " ".join(f"z{z}:{x1 - x0}x{y1 - y0}" for z, x0, y0, x1, y1 in pl), f"{time.time() - t:.0f}s", flush=True)
    elif m == "foto":
        E = Engine(); preparar(E); ims = []; last = -1
        for t in sorted(a_guion(float(q)) for q in a[1:]):
            i = toma(t)
            if i != last: E.load(TOMAS[i][2], TOMAS[i][0], TOMAS[i][1]); last = i
            ims.append(Image.fromarray(pinta(E, i, t)))
        if len(ims) > 1: ims = [q.resize((432, 768), Image.LANCZOS) for q in ims]
        o = Image.new("RGB", (sum(q.width for q in ims), ims[0].height)); x = 0
        for q in ims: o.paste(q, (x, 0)); x += q.width
        o.save(a[0], quality=92)
    elif m == "tramo":
        p, f0, f1 = a[0], int(a[1]), int(a[2]); E = Engine(); preparar(E); last = -1; ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "superfast", "-crf", "9", "-pix_fmt", "yuv420p", "-threads", "2", p], stdin=subprocess.PIPE)
        t0 = time.time()
        for n in range(f0, f1):
            t = a_guion(n / FPS); i = toma(t)
            if i != last: E.load(TOMAS[i][2], TOMAS[i][0], TOMAS[i][1]); last = i
            ff.stdin.write(pinta(E, i, t, cam_guion(n / FPS)).tobytes())
        ff.stdin.close(); ff.wait(); print(p, f1 - f0, f"{time.time() - t0:.0f}s", flush=True)
