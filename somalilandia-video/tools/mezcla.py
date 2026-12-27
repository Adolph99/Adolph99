"""Mezcla voz + música + golpes suaves -> public/mezcla.wav (94,2 s, -14 LUFS; con GANCHO=1, mezcla_gancho.wav). Sin olas ni soplidos de cámara."""
import numpy as np, subprocess, os, sys, wave
sys.path.insert(0, "src"); from caida import CAIDAS, GANCHO, DG
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); SR = 48000; D = 94.2 + DG; N = int(SR * D); db = lambda d: 10 ** (d / 20)
def L(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean())
def fade(x, a, b): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pon(M, x, t): i = int(t * SR); n = min(len(x), N - i); M[i:i + n] += x[:n]
def suave(x, k): return np.convolve(np.pad(x, k, "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")
voz = np.zeros((N, 2)); v = L("voz.wav")
if GANCHO: g = L("voz_gancho.wav") * db(-1); i = int((5.8 - .12) * SR); o = v[int((5.8 - .12 - DG) * SR):].copy(); o[:480] *= np.linspace(0, 1, 480)[:, None]; g[-960:] *= np.linspace(1, 0, 960)[:, None]; v = np.zeros((i + len(o), 2)); v[:len(g)] += g; v[i:] += o      # frase nueva + la voz de siempre desde «Se llama»
pon(voz, v / rms(v[np.abs(v).max(1) > .01]) * db(-17), 0)
INI = 29.; mus = fade(L("musica.mp3")[int(INI * SR):int((INI + D) * SR) + 9][:N], .5, 2.2)
k = SR // 4; e = np.sqrt((mus[:N // k * k] ** 2).reshape(-1, k * 2).mean(1)) + 1e-5; niv = suave(e, 16); g = np.clip((np.median(niv) / niv) ** .65, .5, 2.2); mus = mus / rms(mus) * db(-27) * np.interp(np.arange(N) / k, np.arange(len(g)), g)[:, None]
k = SR // 20; e = np.abs(voz)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-3), db(2.)); s = [q[0]]     # se agacha con la voz
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .06))
mus *= np.interp(np.arange(N) / k, np.arange(len(s)), s)[:, None]
fx = np.zeros((N, 2)); G = L("sfx/golpe.ogg"); G = G / np.abs(G).max()
for t, d in (((2.95, -22), (3.0, -26))[GANCHO], *((a + DG, b) for a, b in ((12.9, -23), (23.5, -24), (30.3, -22), (44.1, -22), (76.7, -24))), *((c[0], -25) for c in CAIDAS)): pon(fx, G * db(d), t)     # golpes suaves solo en los giros del relato y al caer un país
Y = voz + mus + fx; Y = Y / np.abs(Y).max() * .9
for n, x in (("voz", voz), ("música", mus), ("golpes", fx)): print(n, round(20 * np.log10(rms(x) + 1e-9), 1))
w = wave.open(R + "_t.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", R + "_t.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", R + ("mezcla_gancho.wav" if GANCHO else "mezcla.wav")], check=True); os.remove(R + "_t.wav")
