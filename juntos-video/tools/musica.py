"""Prepara la música del reel de referencia (DhavaYtgbIq) para esta historia.
Uso: python3 tools/musica.py original.wav audio/musica.wav
Medido en el original: explosión en 10,42 s, pulso .6545 s; el final (desde 24,17) repite la misma melodía del principio."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, correlate
x, sr = sf.read(sys.argv[1]); DUR = 47.6; n = int(DUR*sr); S = lambda t: int(round(t*sr))
# desfase exacto entre la melodía del principio y la del final
a = x[S(8.0):S(9.2)].mean(1); b = x[S(31.9):S(33.6)].mean(1); r = correlate(b, a, 'valid'); r /= np.sqrt(np.convolve(b**2, np.ones(len(a)), 'valid')*(a**2).sum()); k = int(r.argmax()); D = 23.9 + k/sr; print('desfase', round(D, 4), 'parecido', round(float(r.max()), 3))
y = np.zeros((n, 2)); m = min(n, len(x)); y[:m] = x[:m]
def funde(dst, src, L, g=1.0):                     # reemplaza un tramo con fundido cruzado en los bordes
    f = S(.05); w = np.ones(L); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f); w = w[:, None]; y[dst:dst+L] = y[dst:dst+L]*(1-w) + g*x[src:src+L]*w
funde(S(5.35), S(5.35+D), S(2.2))                  # quita los pasos del vídeo original, con la misma melodía limpia
# tras el abrazo la melodía llega sola al golpe fuerte: se sigue con el principio de la canción, ocho pulsos, y se salta
# (de inicio de frase a inicio de frase) a los cinco últimos pulsos y su cierre
lo = sosfilt(butter(4, 300, fs=sr, output='sos'), x.mean(1)); P1, P2 = 15.656, 20.892
def mejor(p, q, w=.6): a = lo[S(p-.1):S(p+w)]; g = [float((a*lo[S(q-.1)+d:S(q-.1)+d+len(a)]).sum()/np.sqrt((lo[S(q-.1)+d:S(q-.1)+d+len(a)]**2).sum()*(a**2).sum())) for d in range(-S(.04), S(.04), 4)]; i = int(np.argmax(g)); return (i*4-S(.04))/sr, g[i]
dq, par = mejor(P1, P2); print('empalme', round(dq, 4), round(par, 3)); P2 += dq
def pega(en, a, b, f): i, L, k = S(en), min(S(b)-S(a), n-S(en)), S(f); w = np.ones(L); w[:k] = np.linspace(0, 1, k); w = w[:, None]; seg = x[S(a):S(a)+L]; y[i:i+k] = y[i:i+k]*(1-w[:k]) + seg[:k]*w[:k]; y[i+k:i+L] = seg[k:]; y[i+L:] = 0
pega(31.6, 31.6-D, P1+.2, .05); pega(P1+D-.03, P2-.03, 29.0, .012)
t = np.arange(n)/sr; y *= np.interp(t, [0, 24.9, 26, 33.9, 34.5, 43.9, 45, DUR], [1, 1, 1.25, 1.25, 1, 1, 1.25, 1.25])[:, None]
rng = np.random.default_rng(4); L = S(3); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/sr*1.9)[:, None]; ir = sosfilt(butter(2, 3200, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
send = y*np.clip((t-44)/1.5, 0, 1)[:, None]; wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
y = (y+.4*wet)*np.interp(t, [0, 45.6, DUR-.1, DUR], [1, 1, 0, 0])[:, None]; y *= min(1.3, .96/np.abs(y).max()); sf.write(sys.argv[2], y, sr)
