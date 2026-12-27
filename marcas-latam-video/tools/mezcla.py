"""Voz + música + un golpe suave al caer Colombia -> public/mezcla.wav (51,2 s, -14 LUFS). Sin soplidos de cámara."""
import numpy as np, subprocess, os, sys, json
sys.path.insert(0, "src"); SR = 48000; D = 51.2; N = int(SR * D); db = lambda d: 10 ** (d / 20); P = json.load(open("datos/palabras.json")); GOLPE = next(t for w, t in P if w.startswith("colombiana")) + .16
def lee(f, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "public/" + f, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean()); ent = lambda x: np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
v = ent(lee("voz.wav", "highpass=f=75,equalizer=f=3200:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=90")); v = v / rms(v[np.abs(v).max(1) > .01]) * db(-17)
m = ent(lee("musica.ogg", "highpass=f=110,bass=g=-9:f=160,treble=g=3:f=3000")); m = m / rms(m) * db(-28); k = SR // 20; e = np.abs(v)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-2.5), db(2.5)); s = [q[0]]
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .06))
m *= np.interp(np.arange(N) / k, np.arange(len(s)), s)[:, None]; a, b = int(.25 * SR), int(1.6 * SR); m[:a] *= np.linspace(0, 1, a)[:, None]; m[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]
g = lee("sfx/golpe.ogg"); g = g / np.abs(g).max() * db(-15); i = int(GOLPE * SR); f = np.zeros((N, 2)); n = min(len(g), N - i); f[i:i + n] = g[:n]
y = v + m + f; y = y / np.abs(y).max() * .9; r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", str(SR), "public/mezcla.wav"], input=y.tobytes(), check=True); print("voz", round(20 * np.log10(rms(v)), 1), "música", round(20 * np.log10(rms(m)), 1), "golpe en", GOLPE)
