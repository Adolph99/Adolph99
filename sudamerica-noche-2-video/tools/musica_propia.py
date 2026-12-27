"""musica_propia.py segundos salida.wav: compone y sintetiza desde cero una pieza ambiental tranquila (sin muestras ni grabaciones ajenas).
Colchón de acordes, notas de piano suave con eco y bajo; sin ruidos, olas ni golpes."""
import sys, numpy as np, wave
from scipy.signal import fftconvolve, butter, sosfilt
D, SAL = float(sys.argv[1]), sys.argv[2]; SR = 48000; N = int(D * SR); C = 7.2; rng = np.random.default_rng(2612)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# acordes propios en re menor / fa mayor: (bajo, notas del colchón)
AC = [(38, (57, 60, 64, 65)), (34, (57, 58, 62, 65)), (43, (55, 58, 62, 69)), (45, (57, 62, 64, 67)), (41, (57, 60, 64, 67)), (40, (55, 60, 62, 69)), (34, (58, 60, 65, 69)), (36, (55, 62, 64, 67)),
      (38, (53, 60, 64, 69)), (31, (55, 58, 65, 69)), (41, (53, 60, 67, 69)), (45, (55, 57, 62, 64))]
# frases de piano: (momento dentro del acorde en tiempos de C/8, nota del acorde, octava, fuerza)
FR = [[(0, 3, 1, .9), (3, 1, 1, .6), (5, 2, 1, .7)], [(1, 2, 1, .7), (4, 3, 1, .8)], [(0, 1, 1, .8), (2, 2, 1, .6), (6, 3, 1, .7)], [(2, 0, 1, .6)], [(0, 2, 1, .9), (3, 3, 1, .7), (4, 1, 2, .5)], [(1, 0, 1, .6), (5, 2, 1, .7)], [(0, 3, 1, .8), (6, 1, 1, .5)]]
pad = np.zeros((N + 12 * SR, 2)); pia = np.zeros_like(pad); baj = np.zeros_like(pad); n = int(np.ceil(D / C)) + 1
def pon(o, i, y, pan):
    e = min(len(o), i + len(y)); a = (pan + 1) * np.pi / 4; o[i:e, 0] += y[:e - i] * np.cos(a); o[i:e, 1] += y[:e - i] * np.sin(a)
for k in range(n):
    b, ns = AC[k % len(AC)]; i = int(k * C * SR); L = int((C + 4.5) * SR); t = np.arange(L) / SR
    env = np.sin(np.clip(t / 3.6, 0, 1) * np.pi / 2) ** 2 * np.cos(np.clip((t - C + .3) / 4.2, 0, 1) * np.pi / 2) ** 2; fu = .55 + .45 * np.sin(np.pi * min(1, (k + 1) / (n * .75)) / 2)
    for j, m in enumerate(ns):
        for d, pan in ((-.045, -.7), (.0, .1), (.05, .75)):
            f = hz(m + d); y = np.zeros(L); br = .5 + .5 * np.sin(2 * np.pi * t / (11 + j) + rng.uniform(0, 6.28))
            for h in range(1, 8): y += np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28)) / h ** 1.9 * (1 if h < 3 else .35 + .65 * br)
            pon(pad, i, y * env * .045 * fu, pan)
    for h, q in ((1, 1.), (2, .28), (3, .06)): pon(baj, i, np.sin(2 * np.pi * hz(b) * h * t) * env * .13 * q, 0)
    if k and k < n - 2:
        for u, c, o, v in FR[(k * 3 + k // 7) % len(FR)]:
            f = hz(ns[c] + 12 * (o - 0) - (12 if ns[c] + 12 * o > 84 else 0)); T = np.arange(int(5 * SR)) / SR; y = np.zeros(len(T))
            for h in range(1, 9): fh = f * h * np.sqrt(1 + .0004 * h * h); y += np.sin(2 * np.pi * fh * T) * np.exp(-T * (.75 + .55 * h)) / h ** 1.7
            y *= np.clip(T / .012, 0, 1) * np.clip((5 - T) / .5, 0, 1); pon(pia, i + int((u * C / 8 + rng.uniform(0, .025)) * SR), y * v * .11, rng.uniform(-.35, .35))
# sala grande: eco denso que se apaga en 4 s
r = int(4.5 * SR); q = rng.normal(0, 1, (r, 2)) * np.exp(-np.arange(r) / SR * 1.6)[:, None]; q[:int(.02 * SR)] = 0; q = sosfilt(butter(2, [180, 3200], 'band', fs=SR, output='sos'), q, axis=0); q /= np.sqrt((q ** 2).sum(0))
eco = lambda x: fftconvolve(x, q, axes=0)[:len(x)]
Y = pad * .7 + eco(pad) * .5 + pia + eco(pia) * .9 + baj; Y = sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), Y, axis=0); Y = sosfilt(butter(1, 5200, 'low', fs=SR, output='sos'), Y, axis=0)[:N]
Y /= np.abs(Y).max() / .8; w = wave.open(SAL, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).round().astype('<i2').tobytes()); w.close()
