"""Música en bucle de 24 s: los 8 últimos compases de «Our Expanse» (CC0), con la entrada fuerte en el segundo 15 («Hoy»).
Uso: musica.py our-expanse.wav our-expanse-con-cola.wav salida.wav"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
r, x = wavfile.read(sys.argv[1]); _, y = wavfile.read(sys.argv[2]); x, y = x.astype(np.float64) / 32768, y.astype(np.float64) / 32768
# las dos versiones pueden empezar desfasadas unas milésimas (relleno del mp3)
a = x[60 * r:64 * r, 0]; b = y[59 * r:65 * r, 0]; d = int(np.argmax(fftconvolve(b, a[::-1], "valid"))) - r; y = y[d:] if d >= 0 else np.r_[np.zeros((-d, 2)), y]
C = 101.112 / 32; i0, i1 = round(24 * C * r), min(round(32 * C * r), len(x)); n = i1 - i0; s = x[i0:i1].copy(); cola = y[i1:i1 + 4 * r]; f = round(.012 * r); u = np.linspace(0, 1, f)[:, None]
print("desfase", d, "cola", round(len(cola) / r, 2), "s")
s[:len(cola)] += cola * np.r_[u, np.ones((len(cola) - f, 1))] * .9; s[:f] *= u ** .5      # la resonancia del final sigue sonando sobre el principio
t = np.arange(n) / n * 8; g = 10 ** (np.interp(t, [0, .35, 5.6, 5.98, 7.9, 8], [0, 4.5, 4.5, 0, 0, 0]) / 20); s *= g[:, None]                          # la parte tranquila, algo más presente
L = np.concatenate([np.roll(s, -round(C * r), 0)] * 3); L *= .7 / np.abs(L).max(); wavfile.write("/tmp/_l.wav", r, L.astype(np.float32))
T = 24.; N = round(T * r)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/_l.wav", "-af", f"rubberband=tempo={n / N:.8f}:pitchq=quality", "-c:a", "pcm_f32le", "/tmp/_s.wav"], check=True)
_, z = wavfile.read("/tmp/_s.wav"); z = z.astype(np.float64); q = 2400; p = z[N:2 * N + q].copy(); w = np.linspace(0, 1, q)[:, None]; o = p[:N].copy(); o[:q] = p[:q] * w ** .5 * w ** .5 + p[N:N + q] * (1 - w)
wavfile.write("/tmp/_o.wav", r, o.astype(np.float32))
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", "/tmp/_o.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; I = float(m.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); o *= 10 ** ((-14 - I) / 20); k = .84
o = np.where(np.abs(o) > .6, np.sign(o) * (.6 + (k - .6) * np.tanh((np.abs(o) - .6) / (k - .6))), o); wavfile.write(sys.argv[3], r, np.round(o * 32767).astype(np.int16)); print("LUFS antes", I, "pico", np.abs(o).max())
