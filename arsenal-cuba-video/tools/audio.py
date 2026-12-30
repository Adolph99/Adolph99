"""Música propia (sintetizada), efectos y mezcla con la voz -> build/mezcla.wav. Los tiempos salen de datos/frases.json."""
import os, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SR = 48000; F = json.load(open(R + '/datos/frases.json')); D = F[-1][1] + 1.3; N = int(D * SR); rng = np.random.RandomState(11); i_ = lambda k: F[k][0]
lp = lambda x, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); M = np.zeros((N, 2)); E = np.zeros((N, 2)); T = lambda d: np.arange(int(d * SR)) / SR


def suma(B, x, t, g=1., pan=0.):
    i = int(max(0, t) * SR); n = min(len(x), N - i)
    if n > 0: B[i:i + n, 0] += x[:n] * g * np.sqrt(1 - pan); B[i:i + n, 1] += x[:n] * g * np.sqrt(1 + pan)


def colchon(m, d, br): t = T(d + 2); return lp(sum(sum(np.sin(2 * np.pi * hz(m + c / 100) * k * t + c * k) / k ** 1.5 for k in range(1, 8)) for c in (-6, 0, 5)), br) * np.clip(t / 1.2, 0, 1) * np.clip((d + 2 - t) / 2, 0, 1) / 3
def pulso(m, d=.30): t = T(d); return lp(sum(np.sin(2 * np.pi * hz(m) * k * t) / k for k in range(1, 7)), 520) * np.exp(-t * 12) * np.clip(t / .005, 0, 1)
def bombo(): t = T(.5); return np.sin(2 * np.pi * (46 * t + 60 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 8)
def caja(): t = T(.22); return hp(rng.randn(len(t)), 1500) * np.exp(-t * 26) + .4 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 22)
def golpe(): t = T(1.6); return (np.sin(2 * np.pi * (42 * t + 80 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 3.4) + .15 * lp(rng.randn(len(t)), 900) * np.exp(-t * 16)) * np.clip(t / .003, 0, 1)
def soplo(d=.55): t = T(d); return lp(hp(rng.randn(len(t)), 300), 2200) * np.sin(np.pi * t / d) ** 2.4
def metal(): t = T(.7); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * q) for f, a, q in ((212, 1, 7), (547, .6, 10), (1130, .4, 14), (2010, .25, 20))) + .5 * lp(rng.randn(len(t)), 2500) * np.exp(-t * 40)
def motor(d): t = T(d); return lp(np.sign(np.sin(2 * np.pi * (31 * t + .25 * np.sin(2.1 * t)))) * .5 + rng.randn(len(t)) * .5, 170) * np.clip(t / .6, 0, 1) * np.clip((d - t) / .5, 0, 1)
def tic(): t = T(.03); return hp(rng.randn(len(t)), 2500) * np.exp(-t * 220)
def sonar(): t = T(1.8); return np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 3.2) * np.clip(t / .004, 0, 1)


# música: 96 pulsos por minuto, tensión en re menor
b = 60 / 96; AC = [(38, 53, 57, 62), (38, 53, 58, 62), (34, 53, 58, 65), (33, 52, 57, 61)]; k = 0; t0 = 0.
while t0 < D:
    a = AC[k % 4]; hondo = i_(11) - 1 < t0 < i_(16) or t0 > i_(22) - 1; ritmo = 6 < t0 < i_(12) - .5 or i_(17) < t0 < i_(22) - .5
    for j, n in enumerate(a): suma(M, colchon(n, 4 * b, 620 if hondo else 950), t0, .5 if j == 0 else .2, (0, -.4, .4, .1)[j])
    for j in range(16): suma(M, pulso(a[0] + (12 if j % 4 else 0)), t0 + j * b / 4, .5 * (1 if j % 4 == 0 else .55), .2 * (-1) ** j)
    if ritmo:
        for j in (0, 1.75, 2.5): suma(M, bombo(), t0 + j * b, 1.0)
        for j in (1, 3, 3.75): suma(M, caja(), t0 + j * b, .16 if j < 3.7 else .08, .1)
    k += 1; t0 += 4 * b
ir = rng.randn(int(1.8 * SR), 2) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3.4)[:, None]; ir = np.stack([lp(ir[:, c], 3800) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); M = M * .8 + np.stack([fftconvolve(M[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .4

suma(E, golpe(), 0, .8); suma(E, motor(4.3), 0, .55)
for q in np.arange(.35, 3.6, .11): suma(E, tic(), q, .10)
suma(E, metal(), 3.5, .22)
for t in (i_(2) + .07, i_(2) + 2.75, i_(3), i_(4) - .1, i_(7) + 2.1, i_(12) + 2.75, i_(13), i_(19) + .45, i_(20) + 1.5, i_(23) + .25): suma(E, golpe(), t, .6)
for t in (i_(1) - .3, i_(2) - .3, i_(4) - .4, i_(6) - .4, i_(8) - .45, i_(10) - .4, i_(12) - .4, i_(17) - .4, i_(20) - .3, i_(22) - .4): suma(E, soplo(), t, .40)
for q in np.linspace(0, 1, 34) ** 1.8 * 1.5: suma(E, tic(), i_(4) - .05 + q, .16); suma(E, tic(), i_(6) - .05 + q * .85, .16)
suma(E, soplo(1.3), i_(6) + 2.7, .35)
s = i_(8) - .2; suma(E, soplo(.8), s + 2.5, .3)
for q in (3.4, 4.37, 5.37): suma(E, metal(), s + q, .45); suma(E, golpe(), s + q, .35)
for q in (.3, 3.2): suma(E, sonar(), i_(10) - .15 + q, .16)

v, sr = sf.read(R + '/build/voz.wav'); g = np.gcd(SR, sr); v = hp(resample_poly(v, SR // g, sr // g), 75); sf.write(R + '/build/v0.wav', v, SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', R + '/build/v0.wav', '-af', 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140', R + '/build/v1.wav'], check=True); v, _ = sf.read(R + '/build/v1.wav')
db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12); v = v * 10 ** ((-17 - db(v[np.abs(v) > .02])) / 20); S = np.zeros((N, 2)); n = min(N, len(v)); S[:n] += v[:n, None]
BAJO = 18; M *= 10 ** ((-17 - BAJO - db(M)) / 20); E *= .16 / np.abs(E).max()
f = np.ones(N); n = int(1.0 * SR); f[-n:] = np.linspace(1, 0, n); X = S + (M + E) * f[:, None]; sf.write(R + '/build/pre.wav', X.astype(np.float32), SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', R + '/build/pre.wav', '-af', 'volume=2.5dB,alimiter=limit=0.84:attack=4:release=60:level=disabled', '-ar', str(SR), R + '/build/mezcla.wav'], check=True); print('música', round(db(M), 1), 'voz -17', 'duración', round(D, 2))
