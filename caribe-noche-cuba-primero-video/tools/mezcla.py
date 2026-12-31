"""Voz montada + música + apagón de Cuba -> public/mezcla.wav. Música 18 dB por debajo de la voz, volumen fijo y limitador (sin nivelador, que la subiría en las pausas).
En el pestañazo la música se corta con las luces, suena un zumbido con su misma curva y el interruptor; silencio hasta que la luz vuelve.  mezcla.py interruptor.wav"""
import os, sys, subprocess, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from escenas import DUR, OFF, T0, VUELVE; from apagon import brillo, FIN
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); SR = 48000; N = int(SR * DUR); T = np.arange(N) / SR; db = lambda d: 10 ** (d / 20); rms = lambda x: np.sqrt((x ** 2).mean())
def L(f, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
v = L(R + "voz_montada.wav", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140"); voz = np.zeros((N, 2)); i = int(OFF * SR); n = min(len(v), N - i); voz[i:i + n] = v[:n]; hay = np.abs(voz).max(1) > .02; voz *= db(-18) / rms(voz[hay])
m = L(R + "musica.mp3"); X = 5 * SR; mus = m[:N].copy()
while len(mus) < N: w = np.sin(np.linspace(0, np.pi / 2, X))[:, None]; q = m.copy(); a = mus.copy(); a[-X:] *= w[::-1]; q[:X] *= w; mus = np.vstack([a, np.zeros((len(q) - X, 2))]); mus[len(a) - X:] += q
mus = mus[:N]; mus *= db(-36) / rms(mus); t0, vu = T0 + OFF, VUELVE + OFF; mus *= np.interp(T, [0, 1, t0 + 1.0, t0 + FIN, vu, vu + 3, DUR - 2.4, DUR], [0, 1, 1, 0, 0, 1, 1, 0])[:, None]
u = T - t0; b = np.array([brillo(x) if 0 <= x < FIN else 0 for x in u[::48]]).repeat(48)[:N]; b = np.convolve(b, np.ones(96) / 96, "same"); d = np.abs(np.gradient(b)) * SR; on = (u > 0) & (u < FIN); r = np.convolve(np.random.default_rng(4).normal(0, 1, N), [1, -1], "same")
z = sum(a * np.sin(2 * np.pi * 120 * k * T + k) for k, a in ((1, 1), (2, .7), (3, .35), (4, .4), (6, .22), (10, .12))); fx = (z / 2.4 * b * on * .10 + r * np.clip(d / 22, 0, 1) * .10 * on)[:, None] * np.ones(2)
s = L(sys.argv[1]); s *= .42 / np.abs(s).max(); i = int((t0 + 1.16) * SR); n = min(len(s), N - i); fx[i:i + n] += s[:n]; x = np.clip(u - 1.16, 0, None); fx += (np.sin(2 * np.pi * (62 * x - 13 * x * x)) * np.exp(-x * 2.6) * (x > 0) * (x < 2.3) * np.clip(x / .01, 0, 1) * .24)[:, None]
Y = voz + mus + fx * .8; print("voz", round(20 * np.log10(rms(voz[hay])), 1), "música", round(20 * np.log10(rms(mus[SR * 5:SR * 60])), 1))
def saca(g): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"volume={g}dB,aresample=192000,alimiter=limit=.84:attack=4:release=60:level=0:latency=1,aresample={SR}", "-ar", str(SR), R + "mezcla.wav"], input=Y.tobytes(), check=True)
def lufs(): return float([l for l in subprocess.run(["ffmpeg", "-hide_banner", "-i", R + "mezcla.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines() if " I: " in l][-1].split()[1])
g = 0.
for _ in range(3): saca(g); g += -14.4 - lufs()
saca(g); print("LUFS", lufs())
