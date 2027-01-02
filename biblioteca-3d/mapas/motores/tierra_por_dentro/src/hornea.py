"""Texturas -> cache/*.npy: color de la Tierra (NASA GIBS), alturas reales en km con fondo del mar (Terrarium), oclusión, nubes y Vía Láctea."""
import numpy as np, cv2
from motor import C
G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r, borderType=cv2.BORDER_REPLICATE)
def pega(p, W=8192, H=4096):
    o = np.zeros((H, W, 3), np.uint8)
    for i in range(4):
        for j in range(2): o[j*2048:j*2048+2048, i*2048:i*2048+2048] = cv2.imread(C + f'{p}_{i}_{j}.jpg')[..., ::-1]
    return o
def oclusion(h, px, esc): return np.clip(sum(w * np.clip((G(h, r) - h) / (r * px) * esc, -.35, 1.3) for r, w in ((2, .3), (6, .35), (16, .35))), 0, 1.3)
def alturas(W=8192, H=4096):
    n = 32; M = np.zeros((256*n, 256*n), np.float32)
    for x in range(n):
        for y in range(n): f = cv2.imread(C + f'te_{x}_{y}.png').astype(np.float32); M[y*256:y*256+256, x*256:x*256+256] = f[..., 2]*256 + f[..., 1] + f[..., 0]/256 - 32768
    la = np.radians(90 - (np.arange(H) + .5) * 180 / H); y = (.5 - np.log(np.tan(np.pi/4 + np.clip(la, -1.484, 1.484)/2)) / (2*np.pi)) * 256*n - .5
    return cv2.remap(M, np.tile(((np.arange(W) + .5)/W*256*n - .5).astype(np.float32), (H, 1)), np.tile(y.astype(np.float32)[:, None], (1, W)), cv2.INTER_LINEAR)
if __name__ == '__main__':
    f = pega('ng').astype(np.float32); h = alturas(); az = np.clip((40 - np.abs(f - np.array([2, 5, 20], np.float32)).sum(2)) / 16, 0, 1); mar = G(az, .8)
    P = np.array([-8000, -5500, -4200, -3000, -1500, -400, -120, 0], np.float32); K = np.array([[2, 8, 22], [3, 12, 31], [4, 17, 40], [7, 27, 56], [10, 36, 68], [16, 52, 82], [24, 72, 96], [30, 84, 104]], np.float32)
    c = np.dstack([np.interp(np.minimum(h, 0), P, K[:, i]) for i in range(3)]).astype(np.float32); m = mar[..., None]
    np.save(C + 'tierra.npy', np.clip(np.dstack([f * (1 - m) + c * m, mar * 255]), 0, 255).astype(np.uint8))
    q = np.where(mar > .5, np.minimum(h, -20), np.maximum(h, 0)); q = G(q, 1.1); ao = np.exp(-1.0 * oclusion(np.maximum(h, 0) * (1 - mar), 4900, 26))
    np.save(C + 'altura.npy', np.dstack([q / 1000, ao]).astype(np.float32))
    q = cv2.imread(C + 'clouds.png', cv2.IMREAD_UNCHANGED); q = (q[..., 3] if q.shape[2] == 4 and q[..., 3].std() > 5 else q[..., 0]).astype(np.float32); q = cv2.resize(q, (4096, 2048), interpolation=cv2.INTER_CUBIC); np.save(C + 'nubes.npy', np.clip(np.dstack([q, G(q, 5)]), 0, 255).astype(np.uint8))
    a = cv2.resize(cv2.imread(C + 'nasa_tycho.jpg'), (4096, 2048), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32); a = np.minimum(a, G(a, 6) * 1.5 + 6); np.save(C + 'via.npy', np.clip(a, 0, 255).astype(np.uint8))
