"""Mezcla voz + música + golpes suaves -> public/mezcla.wav (178,8 s, -14 LUFS). Sin olas ni soplidos de cámara."""
import numpy as np, subprocess, os, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")); from tiempos import A; S_ = A("Fue aquí:") - 11.84      # lo que el gancho nuevo desplaza el resto
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); SR = 48000; D = 178.8 + S_; N = int(SR * D); db = lambda d: 10 ** (d / 20)
def L(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean())
def fade(x, a, b): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pon(M, x, t): i = int(t * SR); n = min(len(x), N - i); M[i:i + n] += x[:n]
def suave(x, k): return np.convolve(np.pad(x, k, "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")
voz = np.zeros((N, 2)); v = L("voz.wav"); pon(voz, v / rms(v[np.abs(v).max(1) > .01]) * db(-17), 0)
INI = 29.; mus = fade(L("musica.mp3")[int(INI * SR):int((INI + D) * SR) + 9][:N], .5, 2.2)
k = SR // 4; e = np.sqrt((mus[:N // k * k] ** 2).reshape(-1, k * 2).mean(1)) + 1e-5; niv = suave(e, 16); g = np.clip((np.median(niv) / niv) ** .65, .5, 2.2); mus = mus / rms(mus) * db(-27) * np.interp(np.arange(N) / k, np.arange(len(g)), g)[:, None]
k = SR // 20; e = np.abs(voz)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-3), db(2.)); s = [q[0]]     # se agacha con la voz
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .06))
mus *= np.interp(np.arange(N) / k, np.arange(len(s)), s)[:, None]
fx = np.zeros((N, 2)); G = L("sfx/golpe.ogg"); G = G / np.abs(G).max()
for t, d in ((17.7, -25), (34.2, -21), (54.1, -24), (73.7, -24), (93.2, -22), (118.1, -23), (131.8, -21), (140.5, -24), (152.0, -22), (152.4, -22), (152.8, -21), (172.5, -24)): pon(fx, G * db(d), t + S_)     # golpes suaves solo cuando la línea o los países encajan
def bajo(d=1.1):
    t = np.arange(int(d * SR)) / SR; f = 34 + 52 * np.exp(-t * 14); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2); x = np.tanh(2.2 * x) * .8; x[-2000:] *= np.linspace(1, 0, 2000); return np.c_[x, x]
for t, d in ((A("atrapados.") + .08, -15), (A("emergencia.") + .22, -13), (A("historia.") + .1, -14), (A("esta línea") + .12, -11), (A("y sigue") + .3, -14)): pon(fx, bajo() * db(d), t); pon(fx, G * db(d - 7), t)      # golpes graves del gancho
Y = voz + mus + fx; Y = Y / np.abs(Y).max() * .9
for n, x in (("voz", voz), ("música", mus), ("golpes", fx)): print(n, round(20 * np.log10(rms(x) + 1e-9), 1))
w = wave.open(R + "_t.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", R + "_t.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", R + "mezcla.wav"], check=True); os.remove(R + "_t.wav")
