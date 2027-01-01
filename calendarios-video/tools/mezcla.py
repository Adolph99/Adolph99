"""Mezcla voz + música + golpes suaves -> public/mezcla.wav (-14 LUFS aprox.). La música va unos 18 dB por debajo de la voz, con volumen fijo y limitador: no sube en los silencios. Sin olas ni soplidos de cámara."""
import numpy as np, subprocess, os, sys, wave
sys.path.insert(0, "src"); from caida import CAIDAS; from tiempos import A, DUR
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); SR = 48000; D = DUR; N = int(SR * D); db = lambda d: 10 ** (d / 20)
def L(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean())
def fade(x, a, b): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pon(M, x, t): i = int(t * SR); n = min(len(x), N - i); M[i:i + n] += x[:n]
def suave(x, k): return np.convolve(np.pad(x, k, "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")
voz = np.zeros((N, 2)); v = L("voz.wav"); pon(voz, v / rms(v[np.abs(v).max(1) > .01]) * db(-17), 0)
INI = 29.; mus = fade(L("musica.mp3")[int(INI * SR):int((INI + D) * SR) + 9][:N], .5, 2.2)
k = SR // 4; e = np.sqrt((mus[:N // k * k] ** 2).reshape(-1, k * 2).mean(1)) + 1e-5; niv = suave(e, 16); g = np.clip((np.median(niv) / niv) ** .65, .5, 2.2); mus = mus / rms(mus) * db(-33) * np.interp(np.arange(N) / k, np.arange(len(g)), g)[:, None]
k = SR // 20; e = np.abs(voz)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-3), db(0.)); s = [q[0]]     # se agacha con la voz
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .06))
mus *= np.interp(np.arange(N) / k, np.arange(len(s)), s)[:, None]
fx = np.zeros((N, 2)); G = L("sfx/golpe.ogg"); G = G / np.abs(G).max()
for t, d in ((A("2570."), -25), (A("Tailandia. Cuenta") + .4, -25), (A("la cuenta vuelve") + .3, -26), (A("se equivocó"), -23), (A("según Tailandia"), -25), *((c[0], -21) for c in CAIDAS)): pon(fx, G * db(d), t)     # golpes suaves solo en los giros del relato y al caer un país
Y = voz + mus + fx
for n, x in (("voz", voz), ("música", mus), ("golpes", fx)): print(n, round(20 * np.log10(rms(x) + 1e-9), 1))
Y = np.clip(Y / 4, -1, 1); w = wave.open(R + "_t.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype(np.int16).tobytes()); w.close()
def lufs(f): import re; e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
g = -14.3 - lufs(R + "_t.wav")      # una sola ganancia para todo el vídeo
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", R + "_t.wav", "-af", f"volume={g}dB,aresample=192000,alimiter=limit=.80:level=false:attack=3:release=60", "-ar", "48000", R + "mezcla.wav"], check=True); os.remove(R + "_t.wav"); print("LUFS", lufs(R + "mezcla.wav"))
