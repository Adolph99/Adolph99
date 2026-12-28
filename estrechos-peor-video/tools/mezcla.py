"""Voz + música + golpes graves -> public/mezcla.wav (-14 LUFS). Sin olas ni soplidos de cámara. Los golpes caen en los mismos instantes que la imagen."""
import numpy as np, subprocess, os, sys, wave
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); sys.path.insert(0, R + "../src"); from tiempos import A, DUR
SR = 48000; D = DUR; N = int(SR * D); db = lambda d: 10 ** (d / 20); rms = lambda x: np.sqrt((x ** 2).mean())
def L(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def pon(M, x, t): i = int(t * SR); n = min(len(x), N - i); M[i:i + n] += x[:n]
voz = np.zeros((N, 2)); v = L("voz.wav"); pon(voz, v / rms(v[np.abs(v).max(1) > .01]) * db(-17), 0)
m = L("musica.ogg"); m = m[int(5 * SR):]; mus = np.zeros((N, 2)); pon(mus, m, 0); k = int(2.2 * SR); mus[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; mus *= db(-25) / rms(mus)
k = SR // 20; e = np.abs(voz)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-2.5), db(2.5)); s = [q[0]]     # se agacha con la voz
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .08))
g = np.interp(np.arange(N) / k, np.arange(len(s)), s); T = np.arange(N) / SR
for a, b in ((A("Malaca.") - .55, A("Malaca.") - .02), (A("Por ahora.") - .30, A("Por ahora.") - .02)): g *= 1 - .92 * np.clip(np.minimum((T - a) / .08, (b - T) / .02), 0, 1)     # la música se corta un instante antes de las dos revelaciones
mus *= g[:, None]
def bajo(d=1.1):
    t = np.arange(int(d * SR)) / SR; f = 34 + 52 * np.exp(-t * 14); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2); x = np.tanh(2.2 * x) * .8; x[-2000:] *= np.linspace(1, 0, 2000); return np.c_[x, x]
G = L("sfx/golpe.ogg"); G = G / np.abs(G).max(); fx = np.zeros((N, 2)); u = A("tres cerrados")
for t, d in ((A("provocó") + .18, -12), (A("cerrar la puerta") + .12, -15), (A("emergencia:") + .25, -15), (A("Malaca.") + .02, -13), (A("le cierre") + .05, -16), (u, -15), (u + .45, -14), (u + .90, -12), (A("Por ahora.") + .02, -13)): pon(fx, bajo() * db(d), t); pon(fx, G * db(d - 7), t)
Y = voz + mus + fx; Y = Y / np.abs(Y).max() * .9
for n, x in (("voz", voz), ("música", mus), ("golpes", fx)): print(n, round(20 * np.log10(rms(x) + 1e-9), 1))
w = wave.open(R + "_t.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", R + "_t.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", R + "mezcla.wav"], check=True); os.remove(R + "_t.wav")
