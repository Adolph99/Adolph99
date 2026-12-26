"""render.py plan | hoja salida.jpg t … | tramo salida.mp4 f0 f1 | zona   (ESC=.5 FPS=30 ligera; ESC=1 FPS=60 final)"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2; from PIL import Image
import escenas, dibujo; from escenas import *
class Mundo:
    def __init__(s): s.e = Engine(ESC); s.i = None
    def cuadro(s, t):
        e = s.e; i = max(0, min(len(CORTES) - 2, sum(t >= c for c in CORTES) - 1))
        if s.i != i: e.load(CAM, CORTES[i], CORTES[i + 1]); s.i = i
        v = CAM.at(t); f = Frame(e, v); f.h0 = e.suelo(v); pinta(f, t); tx = [q for q in f.sprites if q["mode"] == 2]; f.sprites = [q for q in f.sprites if q["mode"] != 2]; fd = f.fade; f.fade = 1.
        im = dibujo.pinta(e.frame(v, f, t, CAM.at(t + .55 / 30)), f); im = s.letras(im, tx); return np.clip(im * fd, 0, 255).astype(np.uint8)
    def letras(s, im, tx):
        """los rótulos van encima de los dibujos"""
        k = ESC
        for q in tx:
            t, wh, ex = q["tex"]
            if t not in s.__dict__.setdefault("cop", {}): s.cop[t] = np.frombuffer(t.read(), np.uint8).reshape(t.size[1], t.size[0], 4).astype(np.float32) / 255
            h = q["size"] / ex * k; w = h * wh[0] / wh[1]; x, y = q["x"] * k - w * q["pivot"][0], q["y"] * k - h * q["pivot"][1]; W_, H__ = int(w) + 3, int(h) + 3; x0, y0 = math.floor(x), math.floor(y); src = s.cop[t]; sc = src.shape[1] / w; g = cv2.GaussianBlur(src, (0, 0), max(.01, .42 * sc)) if sc > 1.3 else src
            a = cv2.warpAffine(g, np.float32([[1 / sc, 0, x - x0], [0, 1 / sc, y - y0]]), (W_, H__), flags=cv2.INTER_LINEAR); u0, v0, u1, v1 = max(x0, 0), max(y0, 0), min(x0 + W_, im.shape[1]), min(y0 + H__, im.shape[0])
            if u1 <= u0 or v1 <= v0: continue
            a = a[v0 - y0:v1 - y0, u0 - x0:u1 - x0]; al = a[..., 3:] * q["a"]; im[v0:v1, u0:u1] = im[v0:v1, u0:u1] * (1 - al) + a[..., :3] * np.array(q["col"], np.float32) * 255 * al
        return im
def fuera(): return [m for m in escenas.MARCAS if m[1] < 86 or m[3] > 918 or m[2] < 346 or m[4] > 1344]
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "plan": print("dura", round(FIN, 2), {k: round(x, 2) for k, x in S.items()}, len(CORTES) - 1, "cargas"); sys.exit()
    E = Mundo()
    if m == "hoja":
        ims = []
        for q in a[1:]: ims.append(Image.fromarray(E.cuadro(float(q)))); [print(q, "FUERA", z) for z in fuera()]
        n = min(6, len(ims)); w = int(os.environ.get("ANCHO", 324)); h = w * 16 // 9; o = Image.new("RGB", (n * (w + 6), -(-len(ims) // n) * (h + 6)))
        for i, q in enumerate(ims): o.paste(q.resize((w, h), Image.LANCZOS), (i % n * (w + 6), i // n * (h + 6)))
        o.save(a[0], quality=92)
    else:
        p, f0, f1 = a[0], int(a[1]), int(a[2]); w, h = E.e.sal; t0 = time.time(); mal = set()
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(E.cuadro(n / FPS).tobytes()); mal |= {z[0] for z in fuera()}
        ff.stdin.close(); assert ff.wait() == 0; print(p, f1 - f0, f"{time.time() - t0:.0f}s", "FUERA: " + str(mal) if mal else "", flush=True)
