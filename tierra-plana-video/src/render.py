"""python3 src/render.py hoja out/hoja.jpg t1 t2 …   |   python3 src/render.py tramo salida.mp4 f0 f1   (ESC, FPS, CRF)"""
import sys, os, subprocess, numpy as np; sys.path.insert(0, os.path.dirname(__file__))
from motor import *; from toma import Toma, DUR
ESC = float(os.environ.get("ESC", .5)); FPS = int(os.environ.get("FPS", 30)); m = Motor(ESC, f"{AQUI}/cache/tex"); T = Toma(m)
if sys.argv[1] == "hoja":
    F = [T.pinta(float(x)).copy() for x in sys.argv[3:]]; n = min(len(F), int(os.environ.get("COL", 6))); F += [F[0] * 0] * (-len(F) % n); Image.fromarray(np.concatenate([np.concatenate(F[i:i + n], 1) for i in range(0, len(F), n)])).save(sys.argv[2], quality=90)
else:
    a, b = int(sys.argv[3]), int(sys.argv[4]); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{m.tam[0]}x{m.tam[1]}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-crf", os.environ.get("CRF", "16"), "-preset", "fast", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(T.pinta(f / FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
