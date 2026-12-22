"""render.py hoja salida.jpg t … | tramo salida.mp4 f0 f1   (ANCHO=540 versión ligera, 1080 final; FPS=30|60; SS = sobremuestreo)"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2; from globo import Globo; import escenas
A, FPS, SS = int(os.environ.get("ANCHO", 540)), int(os.environ.get("FPS", 30)), float(os.environ.get("SS", 1)); w, h = A, A * 16 // 9
class Sal(Globo):
    def cuadro(s, *a, **k): i = super().cuadro(*a, **k); return i if i.shape[1] == w else cv2.resize(i, (w, h), interpolation=cv2.INTER_AREA)
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]; g = Sal(w, h, SS); t0 = time.time()
    if m == "hoja":
        n = min(int(os.environ.get("COL", 6)), len(a) - 1); W = int(os.environ.get("CEL", 324)); H = W * 16 // 9; o = np.zeros((-(-(len(a) - 1) // n) * (H + 6), n * (W + 6), 3), "u1")
        for i, t in enumerate(a[1:]): y, x = i // n * (H + 6), i % n * (W + 6); o[y:y + H, x:x + W] = cv2.resize(escenas.cuadro(g, float(t)), (W, H), interpolation=cv2.INTER_AREA)
        cv2.imwrite(a[0], o[..., ::-1], [1, 92]); print(f"{(time.time() - t0) / (len(a) - 1):.2f} s/cuadro")
    else:
        p, f0, f1 = a[0], int(a[1]), int(a[2]); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(escenas.cuadro(g, n / FPS).tobytes())
        ff.stdin.close(); ff.wait(); print(p, f1 - f0, f"{time.time() - t0:.0f}s", flush=True)
