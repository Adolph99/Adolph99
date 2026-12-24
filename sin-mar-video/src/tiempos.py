"""Las tomas están escritas con los tiempos de la primera locución; esto los traslada a la voz actual (palabra a palabra)."""
import numpy as np
GUION = [-2.5, 1.35, 2.95, 6.0, 7.2, 8.8, 9.95, 11.0, 12.7, 14.9, 16.9, 18.3, 20.7, 22.0, 24.85, 27.0, 28.25, 30.7, 31.7, 32.75, 33.95, 34.95, 35.9, 37.4, 41.0, 42.7, 43.4, 44.6, 46.75, 47.55, 49.15, 49.95, 50.7, 51.64, 52.47, 53.2, 53.93, 54.7, 57.3, 58.5, 59.3, 60.0, 61.15, 62.0, 63.0, 63.7, 64.4, 65.4, 66.6, 71.1, 72.1, 73.1, 74.2, 75.55, 77.0, 78.55, 82.1, 82.75, 83.4, 84.45, 85.45, 86.3, 88.9, 90.5, 91.1, 92.5, 94.7, 97.5, 98.6, 99.85, 100.7, 102.3, 103.95, 105.05, 106.16, 108.1, 108.75, 109.5, 110.5, 113.2, 114.27, 115.24, 117.3, 118.5, 120.49, 121.7, 122.69]
VOZ = [0, 3.9, 5.22, 6.5, 7.44, 8.9, 10.33, 11.31, 12.83, 15.07, 16.86, 18.41, 20.8, 21.94, 25.32, 27.56, 28.69, 31.01, 31.92, 33.04, 33.79, 34.63, 35.41, 36.95, 40.35, 41.8, 42.76, 44.13, 46.02, 46.58, 48.27, 48.87, 49.41, 50.13, 50.89, 51.58, 52.08, 52.86, 55.16, 56.37, 56.84, 57.4, 58.52, 59.18, 60.25, 61.07, 61.46, 62.29, 63.57, 67.39, 67.98, 68.74, 69.79, 71.08, 72.35, 73.83, 77.81, 78.42, 78.97, 79.85, 80.93, 81.38, 84.11, 85.62, 86.09, 87.41, 88.99, 91.62, 92.66, 93.73, 94.49, 96.23, 97.6, 98.73, 99.83, 101.36, 102.08, 102.87, 103.95, 105.69, 106.5, 107.63, 109.34, 110.28, 112.02, 112.96, 114.16]
DUR = 115.0
ANDORRA = 3.0      # segundos de guion que ocupa la toma de Andorra, intercalada en el 75
def corre(q): return q + ANDORRA if q >= 75 else q      # tiempo del guion original → con Andorra
def _pchip(x, y, t):
    x, y, t = np.array(x, float), np.array(y, float), np.asarray(t, float); h = np.diff(x); d = np.diff(y) / h; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; m = np.r_[d[0], (w1 + w2) / (w1 / d[:-1] + w2 / d[1:]), 1.]
    i = np.clip(np.searchsorted(x, t, "right") - 1, 0, len(h) - 1); u = (t - x[i]) / h[i]; r = y[i] * (1 + 2 * u) * (1 - u) ** 2 + h[i] * m[i] * u * (1 - u) ** 2 + y[i + 1] * u * u * (3 - 2 * u) + h[i] * m[i + 1] * u * u * (u - 1); return np.where(t > x[-1], y[-1] + t - x[-1], r)
def a_guion(t): return float(_pchip(VOZ, GUION, t))
def a_voz(t): return float(_pchip(GUION, VOZ, t))
def cam_guion(t):
    """el mismo reloj, sin los cambios de ritmo de la voz: solo para la cámara"""
    d = np.linspace(-.9, .9, 37); w = np.cos(d / .9 * np.pi / 2) ** 2; return float((_pchip(VOZ, GUION, np.maximum(t + d, 0)) * w).sum() / w.sum()) if t > .9 else a_guion(t) * (1 - t / .9) + (t / .9) * float((_pchip(VOZ, GUION, np.maximum(t + d, 0)) * w).sum() / w.sum())
