"""recorre la toma a baja resolución y avisa de cambios bruscos entre fotogramas (saltos de textura, cámara o luz)"""
import os, sys; os.environ["ESC"] = ".5"; os.environ["FPS"] = "60"; sys.path.insert(0, "src")
import numpy as np, cv2, video as V
a, b = float(sys.argv[1]), float(sys.argv[2]); G, C = V.Globo(), V.Camara(); p = None; d = []; T = np.arange(a, b, 1 / 12)
for t in T:
    r = []
    for q in (t, t + 1 / 60, t + 2 / 60): r.append(cv2.resize(V.cuadro(G, C, q), (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32))
    d.append((np.abs(r[1] - r[0]).mean(), np.abs(r[2] - r[1]).mean(), np.abs(r[2] - 2 * r[1] + r[0]).mean()))
d = np.array(d); m = np.array([np.median(d[max(0, i - 12):i + 13, 2]) for i in range(len(d))]); s = d[:, 2] / (m + .05)
for i in np.argsort(-s)[:8]: print("t=%.2f  segunda diferencia %.3f (mediana local %.3f)" % (T[i], d[i, 2], m[i]))
v = np.array([np.r_[C.en(t).ojo, C.en(t).cam[:, 2]] for t in np.arange(a, b, 1 / 60)]); j = np.abs(np.diff(v, 3, axis=0)).max(1); print("tirón máx. de cámara", j.max(), "en", a + j.argmax() / 60)
