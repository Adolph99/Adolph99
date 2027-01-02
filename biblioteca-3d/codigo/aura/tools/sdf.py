"""Piezas de campos de distancia y paso a malla con huesos."""
import numpy as np, json
from skimage import measure
def elip(p, c, r, R=None):
    q = p - np.array(c, 'f4')
    if R is not None: q = q @ np.array(R, 'f4')
    r = np.array(r, 'f4'); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1) + 1e-6
    return k0 * (k0 - 1) / k1
def caps(p, a, b, ra, rb):
    a, b = np.array(a, 'f4'), np.array(b, 'f4'); d = b - a; h = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def caja(p, c, s, r, R=None):
    q = p - np.array(c, 'f4')
    if R is not None: q = q @ np.array(R, 'f4')
    q = np.abs(q) - (np.array(s, 'f4') - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def rotx(g): g = np.radians(g); c, s = np.cos(g), np.sin(g); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], 'f4')
def rotz(g): g = np.radians(g); c, s = np.cos(g), np.sin(g); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], 'f4')
def malla(f, lo, hi, paso):
    lo, hi = np.array(lo, 'f4'), np.array(hi, 'f4'); n = np.ceil((hi - lo) / paso).astype(int) + 1
    ax = [lo[i] + np.arange(n[i], dtype='f4') * paso for i in range(3)]; V = np.empty(n, 'f4')
    yz = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1).reshape(-1, 2)
    for i, x in enumerate(ax[0]): V[i] = f(np.c_[np.full(len(yz), x, 'f4'), yz]).reshape(n[1], n[2])
    v, t, _, _ = measure.marching_cubes(V, 0., spacing=(paso,) * 3); v = (v + lo).astype('f4'); e = paso * .6
    N = np.stack([f(v + d) - f(v - d) for d in np.eye(3, dtype='f4') * e], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    if (np.einsum('ij,ij->i', np.cross(b - a, c - a), N[t[:, 0]]) < 0).mean() > .5: t = t[:, ::-1]
    return v, N.astype('f4'), t.astype('u4')
def pesos(P, piezas, nb, k):
    """cada pieza tira de su hueso; cuatro huesos por vértice"""
    W = np.zeros((len(P), nb), 'f4')
    for h, f in piezas: W[:, h] = np.maximum(W[:, h], np.exp(-np.clip(f(P), 0, 9) / k))
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1) ** 1.5; return i.astype('u1'), (w / w.sum(1, keepdims=True)).astype('f4')
def guarda(nombre, meta, **ar):
    b, o, m = b'', 0, {}
    for k, a in ar.items(): a = np.ascontiguousarray(a); d = a.tobytes(); d += b'\0' * (-len(d) % 4); m[k] = dict(o=o, n=a.size, t=a.dtype.str[1:], s=a.shape[1] if a.ndim > 1 else 1); b += d; o += len(d)
    open(nombre + '.bin', 'wb').write(b); json.dump(dict(partes=m, **meta), open(nombre + '.json', 'w')); print(nombre, {k: a.shape for k, a in ar.items()}, len(b) // 1024, 'KB')
