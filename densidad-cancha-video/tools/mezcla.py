"""mezcla.py → out/mezcla.wav   «Games Music» (140 pulsos/min) cortada a compás: cada país cae en un pulso, la música se para al apagarse los focos y vuelve con el golpe grande en Mónaco."""
import os, subprocess, numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); SR = 48000; B = 60 / 140; F0 = .2079
lee = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
m = lee(f"{A}/public/musica.mp3"); FIN = 139 * B; o = np.zeros((int(FIN * SR), 2)); i = lambda t: int(round(t * SR))
def pon(x, t, g=1.): a = max(0, i(t)); x = x[a - i(t):][:len(o) - a]; o[a:a + len(x)] += x * g
def trozo(p0, p1, en, sube=.012, baja=.012, cola=0.):
    """pulsos p0…p1 de la canción, colocados en el pulso «en» del vídeo"""
    t0 = F0 + p0 * B - .012; ini = max(t0, 0); x = m[i(ini):i(F0 + p1 * B + cola)].copy(); n = i(sube); x[:n] *= np.linspace(0, 1, n)[:, None]; n = i(max(baja, cola)); x[-n:] *= np.linspace(1, 0, n)[:, None] ** (2 if cola else 1); pon(x, en * B - .012 + (ini - t0))
trozo(0, 64, 0); trozo(48, 64, 64); trozo(144, 156, 80, cola=.9); trozo(164, 196, 96, sube=.004); trozo(253, 264, 128)
g = lee(f"{A}/public/sfx/golpe.ogg"); g /= np.abs(g).max()
def grave(d=1.3, f=44): t = np.arange(i(d)) / SR; y = np.sin(2 * np.pi * (f * t + 22 * (1 - np.exp(-t * 16)) / 16)) * np.exp(-t * 4.2) * np.minimum(t / .004, 1); return np.repeat(y[:, None], 2, 1)
for k, v in [(8, .9)] + [(16 + 8 * j, .42) for j in range(8)] + [(80, .8), (96, 1.1)]: pon(grave(1.2 + v), k * B - .01, .30 * v); pon(g, k * B - .01, .14 * v)
# focos que se apagan (chasquido grave) y tensión hasta el golpe
pon(grave(.8, 60), 92 * B, .35); d = 3.4 * B; t = np.arange(i(d)) / SR; u = t / d; r = np.random.default_rng(1).normal(size=(len(t), 2)); k = np.exp(-np.arange(400) / 60.); r = np.stack([np.convolve(r[:, q], k / k.sum(), "same") for q in (0, 1)], 1); s = np.sin(2 * np.pi * np.cumsum(55 * 2 ** u) / SR)[:, None]; pon((r * .5 + s * .10) * (u ** 2.4)[:, None] * np.minimum((d - t) / .03, 1)[:, None], 96 * B - d, .6)
n = i(1.); o[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; o = np.tanh(o / np.abs(o).max() * 1.2); o *= .89 / np.abs(o).max(); os.makedirs(f"{A}/out", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000", f"{A}/out/mezcla.wav"], input=o.astype(np.float32).tobytes(), check=True); print("mezcla", round(len(o) / SR, 2), "s")
