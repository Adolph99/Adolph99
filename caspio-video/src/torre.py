"""Burj Khalifa simplificado en metros: planta de tres alas que se escalonan en espiral, núcleo y aguja. Altura total 828 m, sin exagerar el ancho."""
import math, numpy as np
def _prisma(P, z0, z1):
    P = np.asarray(P, float); n = len(P); r = []; c = P.mean(0)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; d = b - a; m = np.array([d[1], -d[0], 0]) / (np.hypot(*d) + 1e-9); q = [(*a, z0), (*b, z0), (*b, z1), (*a, z0), (*b, z1), (*a, z1)]; r += [(*x, *m) for x in q]; r += [(*c, z1, 0, 0, 1), (*a, z1, 0, 0, 1), (*b, z1, 0, 0, 1)]
    return r
def malla():
    T = []; N = 26; H = 585.
    for w in range(3):
        a = math.radians(90 + 120 * w); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); z = 0.; L = 74.
        for k in range(9):      # cada ala se acorta por turnos, como en el edificio real
            z1 = H * (k + 1 + w / 3) / 9.7; an = 13.5 - .55 * k; L = 74. - 6.6 * k; T += _prisma([u * 0 - v * an, u * (L - 7) - v * an, u * L - v * an * .45, u * L + v * an * .45, u * (L - 7) + v * an, u * 0 + v * an], z, z1); z = z1
    circ = lambda r, n=12: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for r, a, b in ((17, 0, 640), (12, 640, 690), (8, 690, 735), (5, 735, 780), (2.6, 780, 828)): T += _prisma(circ(r), a, b)
    return np.array(T)
