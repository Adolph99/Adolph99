"""mezcla.py → out/mezcla.wav   La música (77 pulsos/min) se corta para que cada país caiga en un pulso, el silencio quede justo antes del n.º 1 y el clímax coincida con la subida."""
import os, sys, subprocess, numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, A + "/src"); SR = 48000; B = .7792
def lee(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
m = lee(f"{A}/public/musica.mp3"); FIN = 86 * B; o = np.zeros((int((FIN + .02) * SR), 2)); i = lambda t: int(round(t * SR))
def pon(x, t, g=1.):
    a = max(0, i(t)); x = x[a - i(t):][:len(o) - a]; o[a:a + len(x)] += x * g
CORTE, CLIMAX = 177.70, 202.70      # segundos de la canción: donde se para en seco y donde entra el clímax
t0 = CORTE - 56 * B; x = m[i(t0):i(CORTE + 1.75)].copy(); n = i(.05); x[:n] *= np.linspace(0, 1, n)[:, None]; n = i(.5); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 2; pon(x, 0)
c = CLIMAX - .03; x = m[i(c):i(c) + i(FIN - 59 * B + .03)].copy(); n = i(.02); x[:n] *= np.linspace(0, 1, n)[:, None]; pon(x, 59 * B - .03, 1.)
g = lee(f"{A}/public/sfx/golpe.ogg"); g /= np.abs(g).max()
def grave(d=1.3, f=44):      # cuerpo grave del golpe
    t = np.arange(i(d)) / SR; y = np.sin(2 * np.pi * (f * t + 22 * (1 - np.exp(-t * 16)) / 16)) * np.exp(-t * 4.2) * np.minimum(t / .004, 1); return np.repeat(y[:, None], 2, 1)
for k, v in [(4, .5)] + [(8 + 5 * j, .38 + .02 * j) for j in range(8)] + [(48, .75), (59, 1.)]: pon(grave(1.3 + v), k * B - .02, .34 * v); pon(g, k * B - .02, .16 * v)
# tensión que crece durante el silencio
d = 2.3 * B; t = np.arange(i(d)) / SR; u = t / d; r = np.random.default_rng(1).normal(size=(len(t), 2)); k = np.exp(-np.arange(400) / 60.); r = np.stack([np.convolve(r[:, q], k / k.sum(), "same") for q in (0, 1)], 1); s = np.sin(2 * np.pi * np.cumsum(55 * 2 ** (u * 1.0)) / SR)[:, None]; pon((r * .5 + s * .10) * (u ** 2.6)[:, None] * np.minimum((d - t) / .03, 1)[:, None], 59 * B - d, .55)
n = i(1.6); o[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; o = np.tanh(o / np.abs(o).max() * 1.25); o *= .89 / np.abs(o).max(); os.makedirs(f"{A}/out", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000", f"{A}/out/mezcla.wav"], input=o.astype(np.float32).tobytes(), check=True); print("mezcla", round(len(o) / SR, 2), "s")
