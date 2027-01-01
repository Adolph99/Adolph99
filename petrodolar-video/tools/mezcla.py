"""Voz + música + golpes graves -> public/mezcla.wav (-14 LUFS, volumen fijo). Sin olas ni soplidos de cámara. Los golpes caen en los mismos instantes que la imagen."""
import numpy as np, subprocess, os, sys, wave
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); sys.path.insert(0, R + "../src"); from tiempos import A, DUR
SR = 48000; D = DUR; N = int(SR * D); db = lambda d: 10 ** (d / 20); rms = lambda x: np.sqrt((x ** 2).mean())
def L(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def pon(M, x, t): i = int(t * SR); n = min(len(x), N - i); M[i:i + n] += x[:n]
voz = np.zeros((N, 2)); v = L("voz.wav"); pon(voz, v / rms(v[np.abs(v).max(1) > .01]) * db(-17), 0)
# música en tres partes: misterio hasta «Petróleo», cuerdas con pulso hasta que Francia tiene el oro en casa, y misterio otra vez para la pregunta
def tema(f, a, b, ent, sal, desde=0.):
    """tema entre a y b (se repite si falta), nivelado despacio para que ninguna parte sobresalga"""
    x = L(f)[int(desde * SR):]; X = np.fft.rfft(x, axis=0); h = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / np.sqrt(1 + (55 / np.maximum(h, 1e-3)) ** 6))[:, None]; x = np.fft.irfft(X, len(x), axis=0); n = int((b - a) * SR); q = int(.35 * SR); y = x
    while len(y) < n: r = np.linspace(0, 1, q)[:, None]; y = np.vstack([y[:-q], y[-q:] * np.sqrt(1 - r) + x[:q] * np.sqrt(r), x[q:]])
    y = y[:n].copy(); k = 4 * SR; c = np.cumsum(np.r_[0, (y ** 2).mean(1)]); i_ = np.arange(n); u, v_ = np.maximum(0, i_ - k // 2), np.minimum(n, i_ + k // 2); e_ = np.sqrt((c[v_] - c[u]) / (v_ - u)) + 1e-4; y *= ((np.median(e_) / e_) ** .65)[:, None]; y /= rms(y)
    for d, lado in ((ent, 1), (sal, -1)):
        m_ = int(d * SR); y[::lado][:m_] *= np.sin(np.linspace(0, np.pi / 2, m_))[:, None]
    return y
PE, FI = A("Petróleo."), A("Por ahora,") - .2; mus = np.zeros((N, 2)); pon(mus, tema("musica_misterio.ogg", 0, PE, .4, .1), 0); pon(mus, tema("musica_cuerdas.ogg", PE, FI + .8, .02, 1.6), PE); pon(mus, tema("musica_misterio.ogg", FI - .8, D, 1.6, 2.2), FI - .8); mus *= db(-36) / rms(mus)      # unos 18 dB por debajo de la voz
k = SR // 20; e = np.abs(voz)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-2.5), db(2.5)); s = [q[0]]     # se agacha con la voz
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .08))
g = np.interp(np.arange(N) / k, np.arange(len(s)), s); T = np.arange(N) / SR
for a, b in ((A("Petróleo.") - .55, A("Petróleo.") - .02), (A("petrodólar.") - .30, A("petrodólar.") - .02)): g *= 1 - .92 * np.clip(np.minimum((T - a) / .08, (b - T) / .02), 0, 1)     # la música se corta un instante antes de las dos revelaciones
mus *= g[:, None]
def bajo(d=1.1):
    t = np.arange(int(d * SR)) / SR; f = 34 + 52 * np.exp(-t * 14); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2); x = np.tanh(2.2 * x) * .8; x[-2000:] *= np.linspace(1, 0, 2000); return np.c_[x, x]
G = L("sfx/golpe.ogg"); G = G / np.abs(G).max(); fx = np.zeros((N, 2))
for t, d in ((A("rompió") + .15, -9), (A("aquí.") - .05, -15), (A("Ni una onza") + .12, -12), (A("Petróleo.") + .22, -12), (A("petrodólar.") + .02, -14), (A("invadió") + .28, -17), (A("peaje") + .05, -17), (A("último oro"), -18), (A("o en el oro?"), -15)): pon(fx, bajo() * db(d), t); pon(fx, G * db(d - 7), t)
Y = voz + mus + fx; Y = Y / np.abs(Y).max() * .9
for n, x in (("voz", voz), ("música", mus), ("golpes", fx)): print(n, round(20 * np.log10(rms(x) + 1e-9), 1))
# volumen fijo y limitador: el nivelador automático subía la música en las pausas de la voz
def saca(G): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"volume={G}dB,aresample=192000,alimiter=limit=.84:attack=4:release=60:level=0:latency=1,aresample={SR}", "-ar", str(SR), R + "mezcla.wav"], input=Y.tobytes(), check=True)
def lufs(): return float([l for l in subprocess.run(["ffmpeg", "-hide_banner", "-i", R + "mezcla.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines() if " I: " in l][-1].split()[1])
G_ = 0.
for _ in range(4): saca(G_); G_ += -14.3 - lufs()
print("LUFS", lufs())
