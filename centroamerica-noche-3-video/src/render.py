"""render.py hoja salida.jpg t1 t2 …  (t = segundo de la voz) | tramo salida.mp4 f0 f1   (ESC=.5 FPS=30 ligera; ESC=1 FPS=60 final)"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if os.environ.get("VISTA") == "cerca": from escenas_cerca import *      # versión con acercamientos
else: from escenas import *
cv2.setNumThreads(1)
if __name__ == "__main__":
    m, p, *a = sys.argv[1:]; t0 = time.time()
    if m == "hoja":
        I = [cuadro(int(round((float(q) + OFF) * 30)), 30) for q in a]; c = min(int(os.environ.get("COL", 6)), len(I)); o = np.zeros(((-(-len(I) // c)) * (H + 6), c * (W + 6), 3), np.uint8)
        for i, q in enumerate(I): o[i // c * (H + 6):, i % c * (W + 6):][:H, :W] = q
        Image.fromarray(o).save(p, quality=90); print(f"{(time.time() - t0) / len(I):.2f} s/cuadro")
    else:
        f0, f1 = map(int, a); ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", "-threads", "1", p], stdin=subprocess.PIPE)
        for n in range(f0, f1): ff.stdin.write(cuadro(n).tobytes())
        ff.stdin.close(); ff.wait(); print(p, f"{time.time() - t0:.0f}s", flush=True)
