import os, sys; sys.path.insert(0, "src"); import numpy as np, video as V
C = V.Camara(); T = np.arange(0, 90.9, .25); r = []
for t in T: a, b = C.en(t), C.en(t + 1 / 60); n = a.ojo - 0; ca = lambda v: (lambda o, d: o + d * (-(o @ d) - np.sqrt(max(0, (o @ d) ** 2 - o @ o + 1))))(v.ojo, -v.cam[:, 2]); r.append((np.linalg.norm(ca(a) - ca(b)) * 6371 / a.ancho * 60, abs(np.log(b.ancho / a.ancho)) * 60, a.ancho))
r = np.array(r)
for a, b in ((0, 13), (13, 19.5), (19.5, 28), (28, 35), (35, 44), (44, 50.5), (50.5, 71.6), (71.6, 77.5), (77.5, 84.6), (84.6, 90)): m = (T >= a) & (T < b); i = r[m, 0].argmax(); print(a, b, "anchos/s máx %.2f en %.1f | zoom máx %.2f/s | ancho máx %d km" % (r[m, 0].max(), T[m][i], r[m, 1].max(), r[m, 2].max()))
