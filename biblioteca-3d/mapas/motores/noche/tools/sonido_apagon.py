"""Sonido de la prueba: música, zumbido eléctrico que sigue la misma curva que las luces, golpe de interruptor y silencio. sonido_apagon.py interruptor.wav salida.wav"""
import os, sys, subprocess, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np; from prueba_cuba import DUR, T0, VUELVE; from apagon import brillo, FIN
SR = 48000; N = int(SR * DUR); t = np.arange(N) / SR; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "")
def L(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
db = lambda d: 10 ** (d / 20); rms = lambda x: np.sqrt((x ** 2).mean()); m = L(R + "musica.mp3")[20 * SR:][:N].copy(); m *= db(-24) / rms(m)
g = np.interp(t, [0, .8, T0 + 1.05, T0 + FIN, VUELVE, VUELVE + 2.5, DUR - 1.2, DUR], [0, 1, 1, 0, 0, 1, 1, 0]); Y = m * g[:, None]      # la música se va con la luz y vuelve con ella
u = t - T0; b = np.array([brillo(x) if 0 <= x < FIN else 0 for x in u[::48]]).repeat(48)[:N]; b = np.convolve(b, np.ones(96) / 96, "same"); d = np.abs(np.gradient(b)) * SR; rng = np.random.default_rng(4)
z = sum(a * np.sin(2 * np.pi * 120 * k * t + k) for k, a in ((1, 1), (2, .7), (3, .35), (4, .4), (6, .22), (10, .12))); r = np.convolve(rng.normal(0, 1, N), [1, -1], "same"); on = (u > 0) & (u < FIN); e = z / 2.4 * b * on * .10 + r * np.clip(d / 22, 0, 1) * .10 * on
Y += e[:, None]; s = L(sys.argv[1]); s *= .55 / np.abs(s).max(); i = int((T0 + 1.16) * SR); n = min(len(s), N - i); Y[i:i + n] += s[:n]      # el golpe cae cuando se va la luz
x = np.clip(u - 1.16, 0, None); Y += (np.sin(2 * np.pi * (62 * x - 13 * x * x)) * np.exp(-x * 2.6) * (x > 0) * (x < 2.3) * np.clip(x / .01, 0, 1) * .28)[:, None]
Y *= .8 / np.abs(Y).max(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", sys.argv[2]], input=Y.astype(np.float32).tobytes())
