"""render.py hoja salida.jpg t … | tramo salida.mp4 f0 f1   (ESC=.5 para la versión ligera, FPS=30|60)"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image
import marte; from escenas import *
class Mundo:
    """una cámara, sus texturas y su función de dibujo"""
    def __init__(s, e, cam, cortes, fn, fuente=None): s.e, s.cam, s.cortes, s.fn, s.fuente, s.i, s.est = e, cam, cortes, fn, fuente, None, {}; s.vacio = dict(lev=[], tri={}, lin={}, org=(0., 0.), caja={}, exo=fuente is not None)
    def cuadro(s, t):
        e = s.e; [setattr(e, k, v) for k, v in s.vacio.items()]; i = max(0, min(len(s.cortes) - 2, sum(t >= c for c in s.cortes) - 1))
        if s.i != i: e.load(s.cam, s.cortes[i], s.cortes[i + 1], s.fuente); s.i = i
        v = s.cam.at(t); f = Frame(e, v); f.h0 = e.suelo(v); s.fn(f, t); r = e.frame(v, f, t, s.cam.at(t + .55 / 30)); s.vacio = {k: getattr(e, k) for k in s.vacio}; return r
def motor(): e = Engine(ESC); e.extra = {}; return Mundo(e, CAM, CORTES, pinta), Mundo(e, CAM_M, CORTES_M, pinta_m, marte.level)
def cuadro(E, t):
    """la apertura ya lleva puesto el título de vidrio (apertura/titulo.py); el resto sale directo del motor"""
    p = f"{carpeta()}/{round(t * FPS):04d}.png"
    if t < APERTURA and os.path.exists(p): return np.asarray(Image.open(p))
    assert t >= APERTURA or os.environ.get("BASE"), "falta la apertura: tools/apertura.sh"; return mapa(E, t)
def carpeta(): return os.environ.get("AP", "out/apertura_%g_%d" % (ESC, FPS))
def mapa(E, t):
    T, M = E; a, b = MARTE; k = L(a, a + 1.1, t) * (1 - L(b - 1.1, b, t))      # fundido entre los dos mundos
    if k <= 0: return T.cuadro(t)
    if k >= 1: return M.cuadro(t)
    x, y = T.cuadro(t).astype(np.float32), M.cuadro(t).astype(np.float32); return np.clip(x * (1 - k) + y * k, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]; E = motor()
    if m == "hoja":
        ims = [Image.fromarray(cuadro(E, float(q))) for q in a[1:]]; n = min(6, len(ims)); w = int(os.environ.get("ANCHO", 324)); h = w * 16 // 9; o = Image.new("RGB", (n * (w + 6), -(-len(ims) // n) * (h + 6)))
        for i, q in enumerate(ims): o.paste(q.resize((w, h), Image.LANCZOS), (i % n * (w + 6), i // n * (h + 6)))
        o.save(a[0], quality=92)
    elif m == "base":      # el mapa de la apertura, sin título, y la cámara de cada cuadro
        os.environ["BASE"] = "1"; d = a[0]; os.makedirs(d, exist_ok=True); r, k = (int(q) for q in a[1:3])
        for n in range(r, math.ceil(APERTURA * FPS), k):
            if os.path.exists(f"{d}/{n:04d}.npz"): continue
            t = n / FPS; Image.fromarray(mapa(E, t)).save(f"{d}/{n:04d}.png"); v = CAM.at(t); q = v.esf([[(float(geo.mx(EV[0])) - v.x) / v.w, -(float(geo.my(EV[1])) - v.y) / v.w, (8849 - E[0].e.suelo(v)) * v.kz]])[0]; np.savez(f"{d}/{n:04d}.npz", ojo=v.eye, r=v.vp, p=v.p, b=v.b, cima=q)
    else:
        p, f0, f1 = a[0], int(a[1]), int(a[2]); w, h = E[0].e.sal; t0 = time.time()
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(E, n / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print(p, f1 - f0, f"{time.time() - t0:.0f}s", flush=True)
