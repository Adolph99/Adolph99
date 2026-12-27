"""Texturas -> cache/*.npy. Tierra (NASA GIBS), relieve (Terrarium), luces (VIIRS), nubes, Marte, Venus, Luna, Vía Láctea, montañas."""
import sys, numpy as np, cv2
from motor import C
G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r, borderType=cv2.BORDER_REPLICATE)
def pega(p, W=8192, H=4096):
    o = np.zeros((H, W, 3), np.uint8)
    for i in range(4):
        for j in range(2): o[j*2048:j*2048+2048, i*2048:i*2048+2048] = cv2.imread(C + f'{p}_{i}_{j}.jpg')[..., ::-1]
    return o
def oclusion(h, px, esc):
    """Cuánto cielo tapan las alturas vecinas, en varias distancias."""
    return np.clip(sum(w * np.clip((G(h, r) - h) / (r * px) * esc, -.35, 1.3) for r, w in ((2, .3), (6, .35), (16, .35))), 0, 1.3)
def alturas(W=8192, H=4096):
    n = 32; M = np.zeros((256*n, 256*n), np.float32)
    for x in range(n):
        for y in range(n): f = cv2.imread(C + f'te_{x}_{y}.png').astype(np.float32); M[y*256:y*256+256, x*256:x*256+256] = f[..., 2]*256 + f[..., 1] + f[..., 0]/256 - 32768
    la = np.radians(90 - (np.arange(H) + .5) * 180 / H); y = (.5 - np.log(np.tan(np.pi/4 + np.clip(la, -1.484, 1.484)/2)) / (2*np.pi)) * 256*n - .5
    return cv2.remap(M, np.tile(((np.arange(W) + .5)/W*256*n - .5).astype(np.float32), (H, 1)), np.tile(y.astype(np.float32)[:, None], (1, W)), cv2.INTER_LINEAR)
def tierra():
    f = pega('ng').astype(np.float32); h = alturas(); az = np.clip((40 - np.abs(f - np.array([2, 5, 20], np.float32)).sum(2)) / 16, 0, 1); mar = G(az, .8)
    P = np.array([-8000, -5500, -4200, -3000, -1500, -400, -120, 0], np.float32); K = np.array([[2, 9, 24], [3, 13, 33], [4, 18, 42], [6, 24, 52], [9, 33, 64], [16, 52, 82], [24, 72, 96], [30, 84, 104]], np.float32)
    c = np.dstack([np.interp(np.minimum(h, 0), P, K[:, i]) for i in range(3)]).astype(np.float32); m = mar[..., None]; o = f * (1 - m) + c * m
    np.save(C + 'tierra.npy', np.clip(np.dstack([o, mar * 255]), 0, 255).astype(np.uint8))
    hp = np.maximum(h, 0) * (1 - mar); ao = np.exp(-1.0 * oclusion(hp, 4900, 26)); np.save(C + 'relieve.npy', np.dstack([np.clip(np.sqrt(np.clip(hp, 0, 7000) / 7000) * 255, 0, 255), ao * 255]).astype(np.uint8))
    n = pega('nb').astype(np.float32); l = np.clip(n.max(2) - 62, 0, None) / 193; n = n / np.maximum(n.max(2, keepdims=True), 1) * (l ** 1.25)[..., None] * 255; np.save(C + 'noche.npy', np.clip(n, 0, 255).astype(np.uint8)[::1, ::1])
def otros():
    q = cv2.imread(C + 'clouds.png', cv2.IMREAD_UNCHANGED); print('nubes', q.shape); q = (q[..., 3] if q.shape[2] == 4 and q[..., 3].std() > 5 else q[..., 0]).astype(np.float32); q = cv2.resize(q, (4096, 2048), interpolation=cv2.INTER_CUBIC); np.save(C + 'nubes.npy', np.clip(np.dstack([q, G(q, 5)]), 0, 255).astype(np.uint8))
    for o, d, esc in (('mars-2k.jpg', 'marte', 5.), ('venus-2k-balanced.jpg', 'venus', 1.5), ('moon-lroc-2k.jpg', 'luna', 7.)):
        a = cv2.resize(cv2.imread(C + o), (4096, 2048), interpolation=cv2.INTER_LANCZOS4)[..., ::-1].astype(np.float32); l = a.mean(2) / 255; h = G(l, 1.2) - .55 * G(l, 40)
        ao = np.exp(-1.1 * oclusion(h, 1, esc)); np.save(C + d + '.npy', np.clip(np.dstack([a, ao * 255]), 0, 255).astype(np.uint8)); np.save(C + d + '_h.npy', np.clip((h + .35) * 255, 0, 255).astype(np.uint8))
    a = cv2.resize(cv2.imread(C + 'nasa_tycho.jpg'), (4096, 2048), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32); print('via', a.mean((0, 1))); a = np.minimum(a, G(a, 6) * 1.5 + 6); np.save(C + 'via.npy', np.clip(a, 0, 255).astype(np.uint8))
def montes(n=2048):
    """Sierra con crestas (ruido multifractal) y erosión sencilla; R altura, G oclusión, repetible."""
    r = np.random.default_rng(11); H = np.zeros((n, n), np.float32); w = 1.; pr = np.ones((n, n), np.float32)
    for o in range(9):
        k = 4 * 2 ** o
        if k > n // 2: break
        q = r.random((k, k)).astype(np.float32); q = cv2.resize(np.pad(q, 2, mode='wrap'), None, fx=n/k, fy=n/k, interpolation=cv2.INTER_CUBIC); m = int(2*n/k); q = q[m:m+n, m:m+n]
        c = 1 - np.abs(q * 2 - 1); c = c * c * pr; H += w * c; pr = np.clip(c * 1.9, 0, 1); w *= .5
    H = (H - H.min()) / (H.max() - H.min()); ao = np.exp(-1.2 * oclusion(H, 1 / 420, 1.)); np.save(C + 'montes.npy', np.dstack([G(H, 1.0), ao]).astype(np.float32))
if __name__ == '__main__':
    for f in sys.argv[1:]: globals()[f]()
