"""Trayectorias: viento solar alrededor de un obstáculo (flujo potencial en torno a un paraboloide), líneas de campo y rayos cósmicos."""
import numpy as np
from functools import lru_cache
def obst(d): return 1.5 * np.sqrt(d / 2)
class Viento:
    def __init__(s, n, rmax, x0, x1, sem=1, rmin=0.):
        r = np.random.default_rng(sem); s.u = r.random(n); s.r0 = np.sqrt(r.random(n) * (rmax**2 - rmin**2) + rmin**2); s.ph = r.random(n) * 2 * np.pi; s.b = r.random(n) ** 2.2; s.v = .8 + .4 * r.random(n); s.x0, s.x1 = x0, x1; s.k = r.random(n)
    def tiras(s, t, vel, largo, d, m=9, e0=None):
        e0 = e0 or obst(d); L = s.x1 - s.x0; f = (s.u + t * vel * s.v / L) % 1; X = (s.x0 + f * L)[:, None] - (largo * (.6 + .8 * s.k))[:, None] * np.linspace(0, 1, m)[None]
        K = 2 * (X + d - e0 * e0 / 2) + e0 * e0; r0 = s.r0[:, None]; q = np.maximum((K + np.sqrt(K * K + 4 * r0 * r0)) / 2, 1e-6); r = np.sqrt(e0 * e0 * q + r0 * r0); eta = np.sqrt(e0 * e0 + r0 * r0 / q)
        return np.stack([X, r * np.sin(s.ph)[:, None], r * np.cos(s.ph)[:, None]], -1), eta / e0, f, X
def cola(m): return (1 - np.linspace(0, 1, m)) ** 1.6
@lru_cache(8)
def lineas(d=3., nl=16, lats=(60, 65, 69, 72.5, 76, 80), xm=26., M=150):
    """Dipolo + dipolo imagen (lado del Sol) + láminas de la cola. Eje +y, Sol en -x. Devuelve (n,M,3) desde el polo norte."""
    P = []; e0 = obst(d)
    for la in lats:
        for i in range(nl): lo = 2*np.pi*(i + .5*(int(la) % 2))/nl; P.append([np.cos(np.radians(la))*np.cos(lo), np.sin(np.radians(la)), np.cos(np.radians(la))*np.sin(lo)])
    P = np.array(P) * 1.002; P = np.vstack([P, P * [1, -1, 1]]); sg = np.r_[-np.ones(len(P)//2), np.ones(len(P)//2)]
    def B(p):
        def dip(q, k): r = np.linalg.norm(q, axis=1, keepdims=True); mu = np.array([0, -k, 0]); return (3 * (q @ mu)[:, None] * q / r**5 - mu / r**3)
        b = dip(p, 1.) + dip(p + [2*d*1.02, 0, 0], 3.); x, y = p[:, 0], p[:, 1]; b[:, 0] += -.030 * np.tanh(y / .5) * np.clip((x - 1.2) / 3, 0, 1); b[:, 1] += -.0 * x; return b
    path = [P.copy()]; vivo = np.ones(len(P), bool); p = P.copy()
    for k in range(900):
        h = np.clip(.02 * np.linalg.norm(p, axis=1), .02, .16)[:, None]
        def f(q): b = B(q); return b / np.linalg.norm(b, axis=1, keepdims=True) * sg[:, None]
        a = f(p); q = p + h * f(p + h * a / 2); r = np.linalg.norm(q, axis=1); X = q[:, 0] + d - e0*e0/2; eta = np.sqrt(np.maximum(np.hypot(X, np.hypot(q[:, 1], q[:, 2])) - X, 0)); vivo &= (r > 1) & (q[:, 0] < xm) & (eta < e0 * .985); p = np.where(vivo[:, None], q, p); path.append(p.copy())
    T = np.stack(path, 1); O = []
    for i, l in enumerate(T):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; j = np.searchsorted(s, s[-1] - 1e-9) + 1
        if s[-1] < .3: continue
        cerr = np.linalg.norm(l[-1]) < 1.06
        if i >= len(T)//2 and cerr: continue
        w = np.linspace(0, 1, M) ** (1. if cerr else 1.5) * s[-1]; O.append(np.stack([np.interp(w, s[:j], l[:j, c]) for c in range(3)], 1))
    return np.array(O)
class Rayos:
    """Rayos cósmicos que llegan de todas partes a la burbuja (radio ~1). Tres de cada cuatro no llegan adentro."""
    def __init__(s, n=300, sem=4, dura=2.2):
        r = np.random.default_rng(sem); s.P = []; s.h = []; s.pasa = np.arange(n) % 4 == 0; s.t0 = r.random(n) * dura; s.dura = dura; s.br = .25 + r.random(n) ** 3 * 1.6
        for i in range(n):
            a = r.normal(size=3); a /= np.linalg.norm(a); a[1] *= .9; o = a * 4.2; fin = r.normal(size=3); fin *= (.30 if s.pasa[i] else .85) * r.random() ** .4 / np.linalg.norm(fin); fin[0] -= .15; v = fin - o; v /= np.linalg.norm(v); w = np.linspace(0, 8.4, 420); L = o + v * w[:, None]
            de = np.array([borde(q) for q in L]) < 1; j = int(np.argmax(de)) if de.any() else 419; H = L[j]
            if not s.pasa[i]:
                nn = H / np.linalg.norm(H); vr = v - 1.75 * (v @ nn) * nn + r.normal(size=3) * .28; vr /= np.linalg.norm(vr); L2 = L.copy(); vv = v.copy(); p = L[max(j-6, 0)].copy()
                for k in range(max(j-6, 0), 420): c = min((k - j + 6) / 12, 1); u = v * (1 - c) + vr * c; u /= np.linalg.norm(u) + 1e-6; p = p + u * .02; L2[k] = p
                L = L2
            s.P.append(L); s.h.append((j, H))
        s.P = np.array(s.P); s.hj = np.array([h[0] for h in s.h]); s.H = np.array([h[1] for h in s.h])
    def edad(s, t): return (t - s.t0) % s.dura                       # segundos desde que salió
    def tiras(s, t, vel=6.5, largo=.55, m=12):
        a = s.edad(t) * vel / .02; i = np.clip(a[:, None] - largo / .02 * np.linspace(0, 1, m)[None], 0, 419); i0 = i.astype(int); i1 = np.minimum(i0 + 1, 419); f = (i - i0)[..., None]; n = np.arange(len(a))[:, None]; return s.P[n, i0] * (1 - f) + s.P[n, i1] * f, (a < 419 + largo / .02), s.edad(t) - s.hj * .02 / vel
def borde(q): r = np.linalg.norm(q) + 1e-9; return r / (1 + 1.25 * (.5 - .5 * q[0] / r) ** 2.2)
