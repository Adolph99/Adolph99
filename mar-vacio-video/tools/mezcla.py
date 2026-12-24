"""Música (desde 28,3 s: sus golpes caen a los 4,7, 21,7 y 38,2 s) + un golpe grave muy suave en cada unión → public/mezcla.wav, −14 LUFS"""
import numpy as np, subprocess, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); SR = 48000; N = 40 * SR
def L(f, ss=0): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", R + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
m = L("musica.mp3", 28.3)[:N].copy(); t = np.arange(N) / SR; m *= 1.5
a, b = int(.25 * SR), int(1.1 * SR); m[:a] *= np.linspace(0, 1, a)[:, None]; m[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]
m *= np.interp(t, [0, 4.4, 5.5], [1.9, 1.9, 1.])[:, None]        # el arranque es muy bajo: se sube un poco
g = L("sfx/golpe.ogg"); g /= abs(g).max()
for x, d in ((6.3, -21), (11.9, -21), (18.1, -21), (23.3, -21), (35.9, -20)): i = int(x * SR); n = min(len(g), N - i); m[i:i + n] += g[:n] * 10 ** (d / 20)
m = m / abs(m).max() * .9
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000", R + "mezcla.wav"], input=m.tobytes(), check=True)
