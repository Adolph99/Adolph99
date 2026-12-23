"""render.py hoja salida.jpg t … | tramo salida.mp4 f0 f1   (ESC=.5 para la versión ligera, FPS=30|60)"""
import os, subprocess, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from escenas import *; from PIL import Image
ESC, FPS = float(os.environ.get("ESC", .5)), int(os.environ.get("FPS", 30))
if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "hoja":
        T = [float(q) for q in a[1:]]; n = min(int(os.environ.get("COL", 6)), len(T)); w = int(os.environ.get("ANCHO", 324)); h = w * 16 // 9; o = Image.new("RGB", (n * (w + 6), -(-len(T) // n) * (h + 6)))
        for i, t in enumerate(T): t0 = time.time(); o.paste(Image.fromarray(cuadro(t, ESC)).resize((w, h), Image.LANCZOS), (i % n * (w + 6), i // n * (h + 6))); print(t, round(time.time() - t0, 2))
        o.save(a[0], quality=93)
    else:
        p, f0, f1 = a[0], int(a[1]), int(a[2]); w, h = int(W * ESC), int(H * ESC); t0 = time.time()
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(n / FPS, ESC).tobytes())
        ff.stdin.close(); assert ff.wait() == 0; print(p, f1 - f0, f"{time.time() - t0:.0f}s", flush=True)
