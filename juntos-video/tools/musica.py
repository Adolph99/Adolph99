"""Prepara la música del reel de referencia (DhavaYtgbIq) para esta historia.
Uso: python3 tools/musica.py original.wav audio/musica.wav
Medido en el original: explosión en 10,42 s, pulso .6545 s; el final (desde 24,17) repite la misma melodía del principio."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, correlate
x, sr = sf.read(sys.argv[1]); DUR = 35.7; n = int(DUR*sr); S = lambda t: int(round(t*sr))
# desfase exacto entre la melodía del principio y la del final
a = x[S(8.0):S(9.2)].mean(1); b = x[S(31.9):S(33.6)].mean(1); r = correlate(b, a, 'valid'); r /= np.sqrt(np.convolve(b**2, np.ones(len(a)), 'valid')*(a**2).sum()); k = int(r.argmax()); D = 23.9 + k/sr; print('desfase', round(D, 4), 'parecido', round(float(r.max()), 3))
y = np.zeros((n, 2)); m = min(n, len(x)); y[:m] = x[:m]
def funde(dst, src, L, g=1.0):                     # reemplaza un tramo con fundido cruzado en los bordes
    f = S(.05); w = np.ones(L); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f); w = w[:, None]; y[dst:dst+L] = y[dst:dst+L]*(1-w) + g*x[src:src+L]*w
funde(S(5.35), S(5.35+D), S(2.2))                  # quita los pasos del vídeo original, con la misma melodía limpia
funde(S(31.6), S(31.6-D), S(33.95)-S(31.6))        # el final conserva el volumen: la bajada la hacemos nosotros, más larga
y[S(33.95):] = 0
t = np.arange(n)/sr; y *= np.interp(t, [0, 24.9, 26, 32.6, 34.1, DUR], [1, 1, 1.25, 1.25, .55, .55])[:, None]
rng = np.random.default_rng(4); L = S(3); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/sr*1.9)[:, None]; ir = sosfilt(butter(2, 3200, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
send = y*np.clip((t-30)/2.5, 0, 1)[:, None]; wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
y = (y+.4*wet)*np.interp(t, [0, 34.0, DUR-.1, DUR], [1, 1, 0, 0])[:, None]; y *= min(1.3, .96/np.abs(y).max()); sf.write(sys.argv[2], y, sr)
