"""python3 src/render.py TRABAJO hoja salida.jpg 1 5 20 …   |   python3 src/render.py TRABAJO video salida.mp4 ESC FPS CRF parte partes"""
import sys, subprocess, numpy as np
from PIL import Image
S, modo, sal = sys.argv[1:4]
from motor import Motor
import escenas as E
def prepara(esc, ss=2):
    M = Motor(S, round(1080 * esc) // 2 * 2, round(1920 * esc) // 2 * 2, ss); g = np.load(S + "/cache/grupos.npz", allow_pickle=True); M.grupos(list(g["m"])); E.lineas(M, g["rios"]); return M
def cuadro(M, t): c = E.camara(t); M.camara(*c[:5]); a = M.pinta(esc=c[5], **E.estado(t)); return E.rotula(Image.fromarray((a * 255 + .5).astype("u1")), t, M)
if modo == "hoja":
    M = prepara(.35); f = [cuadro(M, float(t)) for t in sys.argv[4:]]; n = min(8, len(f)); w, h = f[0].size; R = Image.new("RGB", (w * n, h * -(-len(f) // n)))
    for i, q in enumerate(f): R.paste(q, (i % n * w, i // n * h))
    R.save(sal, quality=92)
else:
    esc, fps, crf, a, n = float(sys.argv[4]), int(sys.argv[5]), sys.argv[6], int(sys.argv[7]), int(sys.argv[8]); M = prepara(esc); N = round(E.FIN * fps)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", sal], stdin=subprocess.PIPE)
    for i in range(N * a // n, N * (a + 1) // n): p.stdin.write(cuadro(M, i / fps).tobytes())
    p.stdin.close(); sys.exit(p.wait())
