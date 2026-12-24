"""El guion: cámara, nivel del mar y textos. Todo es una sola toma en bucle de D segundos."""
import os, sys, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from scipy.ndimage import gaussian_filter1d
from datos import RAIZ
D = 40.; FT = 240
U = json.load(open(f"{RAIZ}/datos/umbrales.json"))
# t, lon, lat, ancho km, inclinación, rumbo, hop (cuánto se aleja en el viaje que llega aquí: factor)
CAM = [(0, -26, 20, 10300, 0, 0, 1), (1.7, -25, 23, 10100, 0, 0, 1), (4.7, .7, 50.9, 1080, 20, 0, 1), (8.3, 1.0, 51.2, 960, 22, 0, 1), (11.0, -168.6, 65.0, 1650, 18, 0, 5.2), (13.4, -168.3, 65.2, 1520, 20, 0, 1),
       (17.2, -64.0, -49.6, 1560, 18, 0, 5.5), (19.9, -63.6, -49.9, 1450, 20, 0, 1), (22.4, -5.62, 35.95, 400, 20, 0, 13), (25.2, -5.62, 35.95, 340, 22, 0, 1), (28.0, -28, 6, 10300, 0, 0, 1), (31.0, -24, -4, 9900, 0, 0, 1),
       (34.9, 142.3, 11.5, 420, 14, 0, 3.6), (37.45, 142.43, 11.35, 140, 20, 0, 1), (39.85, 333.9, 20, 10320, 0, 0, 1), (D, 334, 20, 10300, 0, 0, 1.0)]
NIV = [(0, 0), (1.5, 0), (3.6, -8), (4.7, -20), (6.3, -43), (8.3, -47), (11.0, -49), (11.9, -53), (13.4, -58), (14.7, -118), (15.9, -125), (17.2, -150), (18.1, -174), (19.9, -190), (22.2, -262), (23.3, -345), (25.2, -470), (26.6, -1200), (28.6, -2700), (30.6, -3500), (32.6, -5400), (34.5, -9300), (35.7, -10600), (37.2, -10800), (37.6, -10800), (38.2, -7000), (38.75, -3600), (39.3, -900), (39.75, 0), (D, 0)]
def _s(u): return u * u * u * (u * (u * 6 - 15) + 10)
def _pistas():
    T = np.arange(int(D * FT)) / FT; o = np.zeros((len(T), 5))
    for a, b in zip(CAM, CAM[1:]):
        r = b[0] == 39.85; k = (T >= a[0]) & (T < b[0]); u = (T[k] - a[0]) / (b[0] - a[0]); quieta = b[0] == D or b[3] < 4000 and a[3] < 4000 and b[6] == 1 or b[0] <= 1.7 or (a[0] == 28)
        s = u if quieta else _s(u); w = math.log(a[3]) * (1 - s) + math.log(b[3]) * s
        if b[6] > 1:           # viaje: primero se aleja, luego gira y al final se acerca
            if b[0] == 34.9: w = math.log(a[3]) + math.log(b[3] / a[3]) * _s(np.clip((u - .30) / .70, 0, 1))
            w = w + (math.log(b[6]) if b[0] != 34.9 else .12) * np.sin(np.pi * u) ** 1.5; p = _s(np.clip((u - .06) / .88, 0, 1)) if b[0] != 34.9 else _s(np.clip(u / .74, 0, 1))
        elif b[3] < a[3] / 3: p = _s(np.clip(u / .80, 0, 1))         # acercamiento: el giro acaba antes
        elif b[3] > a[3] * 3:
            if r: w = math.log(a[3]) + math.log(b[3] / a[3]) * _s(np.clip(u / .52, 0, 1))
            p = _s(np.clip((u - (.27 if r else .16)) / (.73 if r else .84), 0, 1))
        else: p = s
        o[k, 0], o[k, 1] = a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p; o[k, 2] = w; o[k, 3] = a[4] + (b[4] - a[4]) * s
    n = np.array(NIV, float); c = lambda v: np.arcsinh(v / 40)     # se interpola en escala comprimida: suave abajo y arriba
    o[:, 4] = np.interp(T, n[:, 0], c(n[:, 1]))
    q = o.copy(); L = len(T); ext = np.vstack([o - [360, 0, 0, 0, 0], o, o + [360, 0, 0, 0, 0]]); q = gaussian_filter1d(ext, .26 * FT, axis=0)[L:2 * L]; v = gaussian_filter1d(ext[:, 4], .16 * FT)[L:2 * L]
    q[:, 4] = np.sinh(v) * 40; return q
P = _pistas()
def en(t): x = (t % D) * FT; i = int(x) % len(P); j = (i + 1) % len(P); b = P[j].copy(); b[0] += 360 if j == 0 else 0; return P[i] + (b - P[i]) * (x - int(x))
def nivel(t): return min(0., float(en(t)[4])) if 1.3 < t % D < 39.7 else 0.
def camara(t): lon, lat, w, inc, _ = en(t); return lon, lat, math.exp(w), inc
_a = np.array(U["agua"])[::-1]
def queda(n): return float(np.interp(n, _a[:, 0], _a[:, 1]))
# (entra, sale, línea grande, línea pequeña)
TEXTOS = [(-1.2, 2.5, "¿Y si el mar|se vaciara?", None), (5.7, 8.5, "De Londres a París, a pie", None), (11.0, 13.6, "De Asia a América, a pie", None), (14.1, 16.7, "Así estaba el mar en la última glaciación", "hace unos 20.000 años"),
          (17.7, 20.2, "De la Patagonia a las Malvinas, a pie", None), (22.9, 25.4, "De África a Europa, a pie", "El Mediterráneo queda encerrado"), (27.6, 31.4, "Aparece la cordillera más larga del planeta", "Unos 65.000 km escondidos bajo el agua"), (35.2, 37.65, "Los últimos charcos del océano", "Fosa de las Marianas"), (D - 1.2, D + 2.5, "¿Y si el mar|se vaciara?", None)]
# lugares: nombre, lon, lat, entra, sale, tipo, alineación
SITIOS = [("Londres", -.12, 51.5, 4.5, 8.5, "c", "i"), ("París", 2.35, 48.86, 4.6, 8.5, "c", "d"), ("ASIA", 182.0, 66.6, 10.7, 13.6, "g", "c"), ("AMÉRICA", 202.2, 65.0, 10.9, 13.6, "g", "c"),
          ("PATAGONIA", -69.9, -47.2, 17.1, 20.2, "g", "c"), ("Islas Malvinas", -59.2, -51.75, 17.4, 20.2, "c", "b"), ("ÁFRICA", -5.35, 35.12, 22.3, 25.3, "g", "c"), ("EUROPA", -5.35, 36.75, 22.3, 25.3, "g", "c")]
RUTAS = [("londres-paris", 6.0, 7.7, 8.5), ("bering", 11.6, 13.0, 13.6), ("malvinas", 18.2, 19.5, 20.2), ("gibraltar", 23.4, 24.6, 25.3)]
