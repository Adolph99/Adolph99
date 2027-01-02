"""Cámara sobre el globo: viajes que se alejan y se acercan (van Wijk) y altura del punto de mira."""
import math, numpy as np
from geo import mx, my, inv
FOV = math.radians(34); ASP = 1920 / 1080; DIST = ASP / 2 / math.tan(FOV / 2)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ss(t, a, b): x = clamp((t - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def sale(t, a, d=.5): return 1 - (1 - clamp((t - a) / d)) ** 3
def vuelo(a, b, u, rho=1.9):
    d = math.hypot(b[0] - a[0], b[1] - a[1]); w0, w1 = a[2], b[2]
    if d < 1e-4 * min(w0, w1): return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, w0 * (w1 / w0) ** u
    r2 = rho * rho; b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d * d) / (2 * w0 * r2 * d); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d * d) / (2 * w1 * r2 * d); r0, r1 = -math.asinh(b0), -math.asinh(b1); q = r0 + (r1 - r0) * u
    f = w0 / r2 * (math.cosh(r0) * math.tanh(q) - math.sinh(r0)) / d; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, w0 * math.cosh(r0) / math.cosh(q)
class Vista:
    """x, y: mercator (0…1); w: ancho del cuadro en vueltas al mundo; p: inclinación; b: giro; h: altura del punto de mira (en anchos de cuadro)"""
    def __init__(s, x, y, w, p, b, h=0.):
        s.x, s.y, s.w, s.p, s.b, s.h = x, y, w, p, b, h; f = np.array([math.sin(b), math.cos(b), 0]); eye = DIST * (-math.sin(p) * f + np.array([0, 0, math.cos(p)])); z = eye / DIST; up = math.cos(p) * f + np.array([0, 0, math.sin(p)]); r = np.cross(up, z); s.eye = eye + [0, 0, h]
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, up, z; V[:3, 3] = -V[:3, :3] @ s.eye; n, q = .04, 60; c = 1 / math.tan(FOV / 2); s.P = np.array([[c * ASP, 0, 0, 0], [0, c, 0, 0], [0, 0, -(q + n) / (q - n), -2 * q * n / (q - n)], [0, 0, -1, 0]]); s.vp = s.P @ V
        lat = math.radians(float(inv(0, y)[1])); s.lat = lat; s.R = 1 / (2 * math.pi * w * math.cos(lat)); s.glo = (math.sin(lat), math.cos(lat), 2 * math.pi * w, s.R); s.ray = np.stack([r / (c * ASP), up / c, -z], 1); s.dcha, s.arr = r, up
        lo = 2 * math.pi * (x - .5); a, o = lat, lo; s.M = np.array([[-math.sin(o), math.cos(o), 0], [-math.sin(a) * math.cos(o), -math.sin(a) * math.sin(o), math.cos(a)], [math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)]])
    def esf(s, P):
        P = np.asarray(P, float); s0, c0, g, R = s.glo; dl, ps = P[..., 0] * g, np.arctanh(s0) + P[..., 1] * g; cf, sf = 1 / np.cosh(ps), np.tanh(ps); N = np.stack([cf * np.sin(dl), sf * c0 - cf * s0 * np.cos(dl), sf * s0 + cf * c0 * np.cos(dl)], -1); return N * (R + P[..., 2:3]) - [0, 0, R]
    def punto(s, lon, lat, z=0.):
        """lugar del globo + altura (vueltas al mundo) → píxeles de 1080×1920 y si se ve"""
        a, o = math.radians(lat), math.radians(lon); d = s.M @ [math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)]; q = d * (s.R + z / s.w) - [0, 0, s.R]; k = s.vp @ np.r_[q, 1]; return (k[0] / k[3] * .5 + .5) * 1080, (.5 - k[1] / k[3] * .5) * 1920, d @ (s.eye - q) > 0 and k[3] > 0
    def rayos(s, G):
        d = np.c_[G, np.ones(len(G))] @ s.ray.T; d /= np.linalg.norm(d, axis=1)[:, None]; b = d @ s.eye + s.R * d[:, 2]; c = 2 * s.R * s.eye[2] + s.eye @ s.eye; D = b * b - c; ok = (b < 0) & (D > 0); t = np.where(ok, c / (-b + np.sqrt(np.maximum(D, 0))), 0); return s.eye + d * t[:, None], ok
    def hacia(s, o):
        """homografía pantalla → pantalla de la vista siguiente (rastro de movimiento)"""
        G = np.stack(np.meshgrid(np.linspace(-.9, .9, 7), np.linspace(-.9, .9, 9)), -1).reshape(-1, 2); l, ok = s.rayos(G)
        if ok.sum() < 12: return np.eye(3)
        G, l = G[ok], l[ok]; q = ((l + [0, 0, s.R]) @ s.M @ o.M.T) * (o.R / s.R) - [0, 0, o.R]; Q = np.c_[q, np.ones(len(q))] @ o.vp.T; m = Q[:, 3] > .05; G, Q = G[m], Q[m]
        if len(G) < 12: return np.eye(3)
        Q = Q[:, :2] / Q[:, 3:]; Z = np.zeros((len(G), 3)); g = np.c_[G, np.ones(len(G))]; A = np.r_[np.c_[g, Z, -Q[:, :1] * g], np.c_[Z, g, -Q[:, 1:] * g]]; return np.linalg.svd(A)[2][-1].reshape(3, 3)
class Camara:
    """claves: (t, lon, lat, w, inclinación°, giro°, altura en vueltas al mundo, 'v'iaje o 'l'ento)"""
    def __init__(s, k): s.k = [(q[0], np.array([float(mx(q[1])), float(my(q[2])), q[3], math.radians(q[4]), math.radians(q[5]), q[6] / q[3]]), q[7]) for q in k]
    def crudo(s, t):
        k = s.k; i = max(0, min(len(k) - 2, sum(t >= q[0] for q in k) - 1)); (t0, a, _), (t1, b, e) = k[i], k[i + 1]; u = clamp((t - t0) / (t1 - t0)); v = u if e == "l" else u * u * (3 - 2 * u)
        x, y, w = vuelo(a, b, v); alto = clamp(math.log(max(1., w / max(a[2], b[2]))) / 1.4); g = a[3:] + (b[3:] - a[3:]) * v; return np.array([x, y, math.log(w), g[0] * (1 - .72 * alto), g[1], g[2]])
    def at(s, t, v=.16):
        """media suave en el tiempo: sin tirones al salir ni al llegar"""
        n = 6; q = [(math.cos(math.pi * j / (2 * n + 2)) ** 2, s.crudo(t + v * j / n)) for j in range(-n, n + 1)]; G = sum(a for a, _ in q); W = np.array([a for a, _ in q]); C = np.array([c for _, c in q]); I = W * np.exp(-C[:, 2]); m = (W[:, None] * C).sum(0) / G; m[:2] = (I[:, None] * C[:, :2]).sum(0) / I.sum(); w = math.exp(m[2]); return Vista(m[0], m[1], w, m[3], m[4], m[5])
