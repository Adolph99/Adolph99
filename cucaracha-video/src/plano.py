"""Muestra del plano: python3 src/plano.py out/dibujo1.png out/muestra.mp4 [ancho]"""
import sys, subprocess, numpy as np, cv2
im = cv2.imread(sys.argv[1]); A = int(sys.argv[3]) if len(sys.argv) > 3 else 540; B = A * 16 // 9; FPS = 30; S = im.shape[1] / 1080
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{A}x{B}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[2]], stdin=subprocess.PIPE)
y, x = np.mgrid[0:B, 0:A]; R = np.hypot((x / A - .5) / .62, (y / B - .46) / .62); V = (.80 - .62 * np.clip(R - .25, 0, 1) ** 1.2)[..., None]
GOLPE = 2.0; FIN = 3.6; r = np.random.default_rng(1)
for f in range(int(FIN * FPS)):
    t = f / FPS; u = np.clip(t / 1.85, 0, 1); e = 1 - (1 - u) ** 2.6; z = 1.85 + (1.0 - 1.85) * e
    q = (1 - e) * 5 + 1.6 if t < GOLPE else 0; q = 9 * (1 - (t - GOLPE) / .16) if GOLPE <= t < GOLPE + .16 else q; dx, dy = r.uniform(-q, q, 2); z = max(z, 1 + q / 480)
    w, h = 1080 / z, 1920 / z; cx = np.clip(560 + (540 - 560) * e + dx, w / 2, 1080 - w / 2); cy = np.clip(770 + (960 - 770) * e + dy, h / 2, 1920 - h / 2)
    M = np.array([[S * w / A, 0, S * (cx - w / 2)], [0, S * h / B, S * (cy - h / 2)]]); k = S * w / A
    g = cv2.GaussianBlur(im, (0, 0), .42 * k) if k > 1.3 else im; o = cv2.warpAffine(g, M, (A, B), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    o *= np.clip(t / .22, 0, 1)
    if t >= GOLPE: o = o * V
    if GOLPE <= t < GOLPE + .067: o = o * .3 + 178
    ff.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
