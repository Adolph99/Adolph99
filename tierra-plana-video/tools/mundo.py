"""Hornea el mapa del mundo (nivel 6, 16384 px de ancho). Uso: FINO=1 python3 tools/mundo.py losetas | juntar"""
import sys, os; sys.path.insert(0, "src")
import numpy as np, cv2, geo
from multiprocessing import Pool
Z = 6; N = 256 << Z
def una(a): cv2.setNumThreads(1); geo.loseta(Z, *a); return 1
def tinte(c, s):
    s = s[..., None] / 128.; u = np.clip((s - .30) / .85, 0, 1); u = u * u * (3 - 2 * u); return c * s * (np.array([.84, .97, 1.18], np.float32) * (1 - u) + np.array([1.06, 1.01, .92], np.float32) * u)
if __name__ == "__main__":
    if sys.argv[1] == "losetas":
        L = [(i, j) for j in range(N // 512) for i in range(N // 512)]
        with Pool(4) as p:
            for k, _ in enumerate(p.imap_unordered(una, L)):
                if k % 64 == 0: print(k, len(L), flush=True)
        print("FIN")
    else:
        C = np.zeros((N, N, 3), np.uint8); H = np.zeros((N // 4, N // 4), np.float32)
        for j in range(N // 512):
            for i in range(N // 512):
                c, h = geo.loseta(Z, i, j); f = c.astype(np.float32); C[j * 512:j * 512 + 512, i * 512:i * 512 + 512] = np.clip(tinte(f[..., :3], f[..., 3]), 0, 255); H[j * 128:j * 128 + 128, i * 128:i * 128 + 128] = cv2.resize(h.astype(np.float32), (128, 128), interpolation=cv2.INTER_AREA)
        os.makedirs("cache/tex", exist_ok=True)
        # casquetes: más allá de 85° no hay teselas; se continúa el último paralelo suavizado
        W_, H_ = 16384, 8192; lat = 90 - (np.arange(H_) + .5) / H_ * 180; my = geo.my(np.clip(lat, -84.6, 84.6)) * N - .5
        X, Y = np.meshgrid(np.arange(W_, dtype=np.float32), my.astype(np.float32)); eq = np.empty((H_, W_, 3), np.uint8)
        for b in range(0, H_, 1024): y0 = max(0, int(Y[b, 0]) - 3); y1 = min(N, int(Y[min(b + 1023, H_ - 1), 0]) + 4); eq[b:b + 1024] = cv2.remap(C[y0:y1], X[b:b + 1024], Y[b:b + 1024] - y0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        q = 4096; hh = 2048; la = 90 - (np.arange(hh) + .5) / hh * 180; ym = geo.my(np.clip(la, -84.6, 84.6)) * (N // 4) - .5; XX, YY = np.meshgrid(np.arange(q, dtype=np.float32), ym.astype(np.float32)); alt = cv2.remap(H, XX, YY, cv2.INTER_LINEAR)
        def polar(sig, R=34., S=4096, src=C):
            """proyección azimutal: radio = distancia al polo; el borde está a R grados"""
            v = (np.arange(S) + .5) / S * 2 - 1; x, y = np.meshgrid(v, v); r = np.hypot(x, y) * R; lo = np.degrees(np.arctan2(y, x)); la = sig * (90 - r); o = np.empty((S, S, 3), np.float32)
            mx = ((lo + 180) / 360 % 1 * N - .5).astype(np.float32); mx = np.maximum(mx, 0); m = (geo.my(np.clip(la, -84.4, 84.4)) * N - .5).astype(np.float32); m0 = int(max(0, m.min() - 3)); m1 = int(min(N, m.max() + 4)); T = src[m0:m1]
            T = np.concatenate([T, T[:, :8]], 1); T = np.stack([cv2.GaussianBlur(T[..., q], (0, 0), 1.2) for q in range(3)], -1); im = np.zeros((S, S, 3), np.uint8)
            A = [cv2.remap(T[:, a:a + 16384 // 2 + 8], np.where((mx >= a - .5) & (mx < a + 8192), mx - a, -9).astype(np.float32), m - m0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) for a in (0, 8192)]; o = np.where(((mx < 8191.5))[..., None], A[0], A[1])
            # dentro de 5,6°: media angular + grano fino, sin rayas radiales
            w = np.clip((6.4 - r) / 1.2, 0, 1)[..., None]; b_ = ((r > 5.8) & (r < 9) & ((sig < 0) | (o.max(2) < 95))).astype(np.float32); f_ = lambda x: cv2.resize(cv2.GaussianBlur(cv2.resize(x, (512, 512), interpolation=cv2.INTER_AREA), (0, 0), 30), (S, S), interpolation=cv2.INTER_CUBIC); g = f_(o * b_[..., None]) / np.maximum(f_(b_), 1e-6)[..., None]
            rs = np.random.default_rng(3).normal(size=(S, S)).astype(np.float32); n = sum(cv2.GaussianBlur(rs, (0, 0), s) * s * a for s, a in ((2, .8), (7, 1.), (22, 1.2)))
            return np.clip(o * (1 - w) + (g + n[..., None] * (3. if sig < 0 else 1.2)) * w, 0, 255).astype(np.uint8)
        if len(sys.argv) > 2: np.save("cache/tex/norte.npy", polar(1)); np.save("cache/tex/sur.npy", polar(-1)); sys.exit()
        np.save("cache/tex/norte.npy", polar(1)); np.save("cache/tex/sur.npy", polar(-1)); np.save("cache/tex/mundo.npy", eq); np.save("cache/tex/alto.npy", alt.astype(np.float32))
        cv2.imwrite("cache/tex/ver_norte.jpg", cv2.resize(polar(1)[..., ::-1], (900, 900), interpolation=cv2.INTER_AREA)); cv2.imwrite("cache/tex/ver_sur.jpg", cv2.resize(np.load("cache/tex/sur.npy")[..., ::-1], (900, 900), interpolation=cv2.INTER_AREA)); cv2.imwrite("cache/tex/ver.jpg", cv2.resize(eq[..., ::-1], (1800, 900), interpolation=cv2.INTER_AREA))
