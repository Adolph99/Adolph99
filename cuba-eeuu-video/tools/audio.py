"""Música propia (sintetizada, sin derechos de terceros), efectos discretos y mezcla con la voz -> build/mezcla.wav"""
import os, sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SR = 48000; D = 292.2; N = int(D * SR); rng = np.random.RandomState(7)
lp = lambda x, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); M = np.zeros((N, 2)); E = np.zeros((N, 2))


def suma(B, x, t, g=1., pan=0.):
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0: B[i:i + n, 0] += x[:n] * g * np.sqrt((1 - pan) / 2) * 1.414; B[i:i + n, 1] += x[:n] * g * np.sqrt((1 + pan) / 2) * 1.414


def colchon(m, d, br):
    t = np.arange(int((d + 3) * SR)) / SR; o = 0
    for c in (-5, 0, 6): f = hz(m + c / 100); ph = rng.uniform(0, 6.28); o = o + sum(np.sin(2 * np.pi * f * k * t + ph * k) / k ** 1.5 for k in range(1, 8))
    return lp(o, br) * np.clip(t / 2.5, 0, 1) * np.clip((d + 3 - t) / 3, 0, 1) / 3


def tecla(m, d=4.):
    t = np.arange(int(d * SR)) / SR; f = hz(m); return sum(a * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.0 + .8 * k)) for k, a in ((1, 1), (2, .45), (3, .18), (4, .08))) * np.clip(t / .008, 0, 1)


def pulso(m):
    t = np.arange(int(.34 * SR)) / SR; f = hz(m); return lp(sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 6)), 420) * np.exp(-t * 11) * np.clip(t / .006, 0, 1)


AC = [(38, 57, 62, 65), (34, 58, 62, 65), (31, 55, 58, 62), (33, 57, 61, 64)]  # Dm Bb Gm A
SEC = [(0, 22.6, 'tenso'), (22.6, 43.4, 'tenso'), (43.4, 72.1, 'medio'), (72.1, 109, 'medio'), (109, 129, 'tenso'), (129, 156.6, 'hondo'), (156.6, 170.6, 'medio'), (170.6, 206.3, 'duelo'), (206.3, 228.1, 'hondo'), (228.1, 248.9, 'medio'), (248.9, 272.3, 'hondo'), (272.3, D, 'duelo')]
modo = lambda t: next(m for a, b, m in SEC if a <= t < b)
B8 = 8.0; k = 0
while k * B8 < D - 2:
    a = AC[k % 4]; t0 = k * B8; m = modo(t0); br = dict(tenso=700, medio=900, hondo=620, duelo=1100)[m]
    for i, n in enumerate(a): suma(M, colchon(n, B8, br), t0, .5 if i == 0 else .22, (0, -.4, .4, .1)[i])
    if m in ('tenso', 'medio'):
        for j in range(16): suma(M, pulso(a[0] + 12), t0 + j * .5, (.55 if m == 'tenso' else .3) * (1 if j % 4 == 0 else .6), .15 * (-1) ** j)
    if m in ('duelo', 'hondo', 'medio'):
        for j, n in zip((0, 2.5, 4.5, 6.0) if m == 'duelo' else (0, 4), (a[2] + 12, a[3] + 12, a[1] + 12, a[2] + 12)): suma(M, tecla(n), t0 + j, .3 if m == 'duelo' else .16, rng.uniform(-.4, .4))
    k += 1
ir = rng.randn(int(2.4 * SR), 2) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6)[:, None]; ir = np.stack([lp(ir[:, c], 3500) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
M = M * .75 + np.stack([fftconvolve(M[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .5


def golpe(g=1.):
    t = np.arange(int(1.6 * SR)) / SR; return g * (np.sin(2 * np.pi * (44 * t + 26 * (1 - np.exp(-t * 14)) / 14 * 3)) * np.exp(-t * 3.6) + .12 * lp(rng.randn(len(t)), 900) * np.exp(-t * 18)) * np.clip(t / .003, 0, 1)


def soplo(d=.7):
    t = np.arange(int(d * SR)) / SR; x = rng.randn(len(t)); return (lp(hp(x, 300), 1800) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2.2)


def papel():
    t = np.arange(int(.16 * SR)) / SR; return hp(rng.randn(len(t)), 1800) * np.exp(-t * 34) * np.clip(t / .004, 0, 1)


def explosion():
    t = np.arange(int(2.6 * SR)) / SR; return lp(rng.randn(len(t)), 260) * np.exp(-t * 2.2) * 5 * np.clip(t / .004, 0, 1) + golpe(.8)[:0].sum()


for t in (2.2, 5.5, 14.3, 19.3, 23.1, 45.5, 95.4, 171.55, 206.4, 210, 214.05, 228.7, 249, 253.35, 256.2, 287, 287.65): suma(E, golpe(), t, .5)
for t in (.0, 22.4, 29.0, 43.3, 97.2, 161.5, 184.5, 272.2): suma(E, soplo(), t, .45)
for t in (29.75, 29.85, 29.95, 30.05): suma(E, soplo(1.3), t, .22, rng.uniform(-.6, .6))
for t in (37.05, 121.55, 123.4, 265.45): suma(E, tecla(86, .5), t + .05, .1)
for t in (68.2, 69.7, 87.15, 125.55, 196.4, 237.95, 240.2, 244.35, 267.2, 269.2): suma(E, papel(), t, .5); suma(E, soplo(.4), t - .1, .22)
suma(E, explosion(), 55.0, .5, .4)

v, _ = sf.read(os.popen(f'mkdir -p {R}/build; ffmpeg -y -v error -i {R}/material/voz.wav -af "highpass=f=75,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140,aresample={SR}" -ac 1 {R}/build/voz48.wav; echo {R}/build/voz48.wav').read().strip())
db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12); act = np.abs(v) > .02; vr = db(v[act]); v = v * 10 ** ((-17 - vr) / 20)
S = np.zeros((N, 2)); S[:min(N, len(v))] += v[:N, None]
BAJO = 19  # dB por debajo de la voz
M *= 10 ** ((-17 - BAJO - db(M)) / 20); E *= .09 / np.abs(E).max() * 1.6
f = np.ones(N); n = int(1.2 * SR); f[-n:] = np.linspace(1, 0, n); f[:int(.05 * SR)] = np.linspace(0, 1, int(.05 * SR))
fin = np.ones(N); i = int(290.4 * SR); fin[i:] = np.linspace(1, 2.2, N - i)
X = S + M * (f * fin)[:, None] + E * f[:, None]; sf.write(R + '/build/pre.wav', X.astype(np.float32), SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', R + '/build/pre.wav', '-af', 'volume=' + sys.argv[1] + 'dB,alimiter=limit=0.84:attack=4:release=60:level=disabled', '-ar', str(SR), R + '/build/mezcla.wav'], check=True)
print('voz activa', -17, 'música', round(db(M), 1), 'efectos pico', round(20 * np.log10(np.abs(E).max()), 1))
