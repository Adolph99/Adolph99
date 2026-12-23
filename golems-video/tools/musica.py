"""Música original estilo phonk/funk a 99,384 pulsos por minuto, con el golpe en el pulso 12. Todo sintetizado aquí."""
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; P = 60 / 99.384; FIN = 24.6; N = int((FIN * P + 1.2) * SR); rng = np.random.default_rng(7)
def f_(x, c, k, o=2): return sosfilt(butter(o, c, k, fs=SR, output="sos"), x)
def pista(): return np.zeros((N, 2))
def pon(d, x, b, g=1., pan=0.):
    i = int(b * P * SR); x = x[:max(0, N - i)]
    if x.ndim == 1: x = np.c_[x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)] * 1.414
    d[i:i + len(x)] += x * g
def T(s): return np.arange(int(s * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bombo(s=.42, f0=190, f1=46, dr=2.6): t = T(s); y = np.sin(2 * np.pi * (f1 * t + (f0 - f1) / 34 * (1 - np.exp(-34 * t)))) * np.exp(-t * 7.5); y += .35 * f_(rng.normal(size=len(t)), 2500, "high") * np.exp(-t * 260); return np.tanh(y * dr) / np.tanh(dr)
def bajo(m, s, dr=5.):
    t = T(s); f = hz(m) * (1 + .9 * np.exp(-t * 38)); ph = 2 * np.pi * np.cumsum(f) / SR; y = np.sin(ph) * np.minimum(1, t * 400) * np.exp(-t * 1.6) * np.clip((s - t) * 50, 0, 1); d = np.tanh(y * dr + .25 * np.sin(2 * ph)); return .50 * y + .30 * f_(d, 3200, "low") + .42 * f_(f_(d, 260, "high"), 3600, "low")
def campana(m, s=.34, dr=1.8):
    """cencerro de caja de ritmos: dos ondas cuadradas desafinadas"""
    t = T(s); f = hz(m); y = sum(np.sign(np.sin(2 * np.pi * f * r * t)) * g for r, g in ((1, .6), (1.4826, .45))); y = f_(y, [f * .9, min(f * 7, 15000)], "band"); e = .7 * np.exp(-t * 26) + .3 * np.exp(-t * 8); return np.tanh(y * e * dr) * np.clip((s - t) * 80, 0, 1)
def palma(): t = T(.24); n = f_(rng.normal(size=len(t)), [900, 5200], "band"); e = sum(np.where(t >= a, np.exp(-(t - a) * k), 0) for a, k in ((0, 180), (.011, 180), (.022, 22))); return np.tanh(n * e * 1.7)
def caja(): t = T(.2); return np.tanh((f_(rng.normal(size=len(t)), 1800, "high") * np.exp(-t * 26) + .8 * np.sin(2 * np.pi * (210 * t + 6 * (1 - np.exp(-60 * t)))) * np.exp(-t * 24)) * 1.5)
def plato(s=.05, k=70): t = T(s); return f_(rng.normal(size=len(t)), 7500, "high") * np.exp(-t * k)
def tambor(f=130): t = T(.2); return np.tanh(2 * np.sin(2 * np.pi * (f * t + 5 * (1 - np.exp(-40 * t)))) * np.exp(-t * 17))
def coro(ms, s, corte=900, vib=.004):
    """acorde de voces sintéticas (formantes de «o»)"""
    t = T(s); y = np.zeros((len(t), 2))
    for m in ms:
        for k in range(6): f = hz(m) * 2 ** (rng.uniform(-.11, .11) / 12); ph = 2 * np.pi * f * np.cumsum(1 + vib * np.sin(2 * np.pi * rng.uniform(4.4, 5.8) * t + k)) / SR + rng.uniform(0, 6); x = 2 * ((ph / 2 / np.pi) % 1) - 1; y[:, k % 2] += x
    o = sum(g * np.c_[f_(y[:, 0], b, "band"), f_(y[:, 1], b, "band")] for b, g in (([280, 620], 1.), ([700, corte + 300], .7), ([2300, 3100], .16))); return o / len(ms) / 3 * (np.minimum(1, t / .25) * np.clip((s - t) / .25, 0, 1))[:, None]
ir = rng.normal(size=(int(2.2 * SR), 2)) * np.exp(-np.arange(int(2.2 * SR)) / SR * 3.1)[:, None]; ir = np.c_[f_(ir[:, 0], [300, 6500], "band"), f_(ir[:, 1], [300, 6500], "band")]; ir /= np.sqrt((ir ** 2).sum(0))
rev = lambda x: np.c_[fftconvolve(x[:, 0], ir[:, 0])[:N], fftconvolve(x[:, 1], ir[:, 1])[:N]]
dr, bs, ml, pad, fx, en = (pista() for _ in range(6)); R = 28       # mi grave
# melodía (mi frigio): 16 semicorcheas por compás
MEL = [[76, 0, 0, 76, 0, 0, 79, 0, 76, 0, 77, 0, 76, 0, 74, 0], [71, 0, 0, 71, 0, 0, 74, 0, 76, 0, 77, 0, 76, 0, 0, 0], [76, 0, 0, 76, 0, 0, 79, 0, 83, 0, 81, 0, 79, 0, 77, 0], [76, 0, 77, 0, 76, 0, 74, 0, 71, 0, 72, 0, 71, 0, 0, 0]]
AC = [(52, 59, 64), (53, 60, 65), (52, 59, 67), (50, 57, 65)]
# ---- entrada (pulsos 0-12) ----
for c in range(3): pon(pad, coro(AC[c % 4], 4 * P + .3, 800 + 400 * c), c * 4, .34 + .16 * c)
for c in range(0, 3):
    for i, m in enumerate(MEL[c % 4]):
        if m and not (c == 2 and i >= 13): pon(ml, campana(m - 12, .3), c * 4 + i / 4, (.13 + .07 * c) * (0 if c == 0 and i < 4 else 1), .25 * (-1) ** i)
for b in (1, 2.5, 3.5, 4.5, 5.5): pon(dr, bombo(.6, 150, 40), b, .85); pon(fx, coro((40, 47, 52), .55, 1400), b, .75); pon(dr, tambor(82), b, .5); pon(en, palma(), b, .22)
pon(dr, bombo(.9, 150, 36), 7, 1.); pon(fx, coro((52, 59, 64, 67), 2.2, 1700), 7, .7)
for b in np.arange(8, 11, .5): pon(dr, tambor(96), b, .18 + .05 * (b - 8) * 2); pon(dr, plato(), b + .25, .10)
for b in np.arange(10, 11.3, .25): pon(dr, caja(), b, .10 + .18 * (b - 10))
s = 3.0 * P; t = T(s); u = t / s; sub = f_(rng.normal(size=len(t)), 1500, "high") * u ** 2.6 * .26; ton = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (3.2 * u ** 1.6)) / SR) * u ** 2 * .13; pon(fx, sub + ton, 8.6, 1.)
t = T(1.25 * P); y = f_(rng.normal(size=len(t)), 500, "high") * (t / t[-1]) ** 5 * .5; pon(fx, y, 10.72, 1.)       # platillo al revés sobre el silencio
# ---- golpe (pulsos 12-24) ----
t = T(1.8); pon(fx, f_(rng.normal(size=len(t)), 3500, "high") * np.exp(-t * 2.4), 12, .38); t = T(1.5); pon(bs, np.tanh(2.2 * np.sin(2 * np.pi * (34 * t + 70 / 9 * (1 - np.exp(-9 * t)))) * np.exp(-t * 2.4)), 12, .55)
PAT = [0, .75, 1.5, 2, 2.75, 3.5]; NOT = [[0, 0, 0, 1, 1, 0], [0, 0, 3, 1, 0, -2], [0, 0, 0, 1, 1, 3], [0, 0, 0, 0, 0, 0]]
for c in range(3):
    b0 = 12 + 4 * c
    for b, n in zip(PAT, NOT[c]): pon(dr, bombo(), b0 + b, .95); pon(bs, bajo(R + n + (12 if b in (2.75,) else 0), (.72 if b != 3.5 else .48) * P), b0 + b, .72)
    for b in (1, 2.5, 3): pon(dr, palma(), b0 + b, .50); pon(dr, caja(), b0 + b, .30); pon(en, palma(), b0 + b, .12)
    for i in range(16): pon(dr, plato(.05 if i % 4 != 2 else .16, 70 if i % 4 != 2 else 20), b0 + i / 4, .20 if i % 2 else .13, .3 * (-1) ** i)
    for b, f in ((.5, 150), (.75, 190), (1.75, 150), (2.25, 190), (3.25, 150), (3.75, 225)): pon(dr, tambor(f), b0 + b, .30, .2)
    for i, m in enumerate(MEL[c]):
        if m: pon(ml, campana(m, .34, 2.6), b0 + i / 4, .40, .12 * (-1) ** i); pon(ml, campana(m - 12, .3, 2.6), b0 + i / 4, .22)
    pon(pad, coro([n + 12 for n in AC[c]], 4 * P, 1500), b0, .42)
    if c: t = T(1.2); pon(fx, f_(rng.normal(size=len(t)), 4500, "high") * np.exp(-t * 3.5), b0, .25)
pon(dr, bombo(1., 170, 34), 24, 1.); pon(bs, bajo(R, 1.3), 24, .8); pon(ml, campana(76, .6), 24, .45); pon(fx, coro((52, 59, 64), 1.4, 1600), 24, .6)
# bombeo: el resto se aparta de cada bombo
g = np.ones(N)
for b in [12 + 4 * c + x for c in range(3) for x in PAT] + [24]: i = int(b * P * SR); k = np.arange(int(.22 * SR)) / SR; q = 1 - .62 * np.exp(-k * 15); m = min(len(k), N - i); g[i:i + m] = np.minimum(g[i:i + m], q[:m])
g = g[:, None]; mus = dr * .72 + bs * .50 * (.35 + .65 * g) + (ml * 1.9 + pad * 1.5) * (.35 + .65 * g) + fx + rev(ml * .30 + pad * .35 + en * 1.6 + fx * .22) * g * .8
i0 = int(11.36 * P * SR); i1 = int(12 * P * SR); v = np.ones(N); r = int(.05 * SR); v[i0:i0 + r] = np.linspace(1, .22, r); v[i0 + r:i1 - 200] = .22; v[i1 - 200:i1] = 0; y = np.zeros(N); rv = v[:, None]; mus = mus * rv + fx * (1 - rv) * .8
a = int(12 * P * SR); mus[:a] *= 1.05; mus = f_(mus.T, 26, "high").T; mus = np.tanh(mus * 1.15) * .93; fin = int((FIN * P) * SR); mus = mus[:fin]; k = int(.35 * SR); mus[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mus, -1, 1) * 32000).astype("<i2").tobytes()); w.close()
