"""Figura humana (superficie suave a partir de distancias) → cache/gente.npz   x: derecha, y: hacia donde mira, z: arriba (metros)"""
import os, numpy as np, cv2; from skimage.measure import marching_cubes
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def cap(p, a, b, r0, r1): a, b = np.array(a, float), np.array(b, float); d = b - a; h = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (r0 + (r1 - r0) * h)
def eli(p, c, r): q = (p - np.array(c)) / np.array(r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def uni(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def partes(p):
    """distancia por parte: 0 piel, 1 camiseta, 2 pantalón, 3 medias, 4 botas, 5 pelo"""
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); o = {}
    o[0] = uni(uni(eli(q, (0, .015, 1.655), (.078, .098, .118)), cap(q, (0, -.005, 1.45), (0, .0, 1.58), .058, .052), .03), np.minimum(cap(q, (.265, .0, 1.14), (.300, .06, .90), .042, .030), eli(q, (.306, .075, .835), (.026, .040, .062))), .01); o[0] = np.minimum(o[0], cap(q, (.105, .01, .56), (.108, -.005, .46), .062, .058))
    t = uni(cap(q * [1, 1.45, 1], (0, -.01, 1.02), (0, -.02, 1.30), .150, .176), cap(q * [1, 1.35, 1], (.0, -.02, 1.385), (.135, -.02, 1.385), .088, .070), .09); o[1] = uni(t, cap(q, (.180, -.015, 1.375), (.258, .0, 1.16), .070, .058), .05)
    o[2] = uni(cap(q * [1, 1.25, 1], (0, -.01, .96), (.05, -.01, .90), .145, .145), cap(q, (.090, .0, .88), (.108, .01, .60), .100, .092), .05)
    o[3] = cap(q, (.108, -.005, .45), (.110, -.015, .11), .060, .043); o[4] = uni(cap(q, (.112, -.03, .055), (.118, .12, .040), .048, .038), cap(q, (.112, -.03, .05), (.112, -.02, .12), .046, .046), .03)
    o[5] = np.maximum(eli(q, (0, -.006, 1.672), (.089, .108, .124)), -(q[..., 1] * .75 + (q[..., 2] - 1.655) * 1.0 + .012 - .03) * -1 * 0 + np.maximum(1.62 - q[..., 2] + q[..., 1] * .9, q[..., 1] - .085 + (1.70 - q[..., 2]) * .9)); return np.stack([o[i] for i in range(6)], -1)
S = {}
for nom, v in (("fina", .013), ("media", .028)):
    ax = [np.arange(-a, a + v, v) for a in (.42, .24)] + [np.arange(-.03, 1.86, v)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1); d = partes(G); f = d.min(-1); V, F, _, _ = marching_cubes(f, 0, spacing=(v,) * 3); V += [ax[0][0], ax[1][0], ax[2][0]]
    e = 1e-3; N = np.stack([partes(V + np.eye(3)[i] * e).min(-1) - partes(V - np.eye(3)[i] * e).min(-1) for i in range(3)], -1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; pt = partes(V).argmin(-1)
    x, z = V[:, 0], V[:, 2]; pierna = np.clip((.93 - z) / .12, 0, 1) * np.sign(x) * (np.abs(x) < .20); brazo = np.clip((np.abs(x) - .175) / .05, 0, 1) * (z > .72) * (z < 1.46) * np.sign(x); S[nom] = np.c_[V, N, pt, pierna, brazo][F[:, ::-1].ravel()].astype(np.float32); print(nom, len(F), "triángulos")
# sombra: silueta de frente, más difusa hacia la cabeza
m = np.zeros((256, 128), np.float32); T = S["fina"][:, :3].reshape(-1, 3, 3)
for t in T: cv2.fillPoly(m, [np.round(np.c_[(t[:, 0] / 1.0 + .5) * 128, (1 - t[:, 2] / 1.9) * 250 + 3]).astype(np.int32)], 1.)
b = [cv2.GaussianBlur(m, (0, 0), s) for s in (1., 2.5, 5.5)]; h = np.linspace(1, 0, 256)[:, None]; S["sombra"] = (np.clip(np.where(h < .5, b[0] * (1 - 2 * h) + b[1] * 2 * h, b[1] * (2 - 2 * h) + b[2] * (2 * h - 1)), 0, 1) * 255).astype(np.uint8); np.savez(f"{A}/cache/gente.npz", **S)
