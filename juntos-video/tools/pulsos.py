"""Mide cuánto golpea cada pulso de audio/musica.wav y lo escribe en src/pulsos.json: [[segundo, fuerza 0..1], …]."""
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
x, sr = sf.read('audio/musica.wav'); x = x.mean(1); B = .6545; D = 10.42; T0 = 34.591
lo = sosfilt(butter(4, 160, fs=sr, output='sos'), x); hi = sosfilt(butter(4, [1500, 9000], btype='band', fs=sr, output='sos'), x)
h = 256
def env(s): n = len(s)//h; return np.sqrt((s[:n*h].reshape(n, h)**2).mean(1))
eL, eH = env(lo), env(hi); f = sr/h
def sube(e, t): i = int(t*f); a = e[max(0, i-14):max(1, i-3)]; b = e[max(0, i-4):i+10]; return max(0, b.max()-(a.mean() if len(a) else 0)) if len(b) else 0
G = [D+k*B for k in range(-15, 37) if 0 < D+k*B < T0-.2]+[T0+k*B for k in range(0, 20) if T0+k*B < 47]
L = np.array([sube(eL, t) for t in G]); A = np.array([sube(eH, t) for t in G]); L /= np.percentile(L, 90); A /= np.percentile(A, 90)
F = np.clip(.65*L+.35*A, 0, 1); json.dump([[round(t, 3), round(float(v), 2)] for t, v in zip(G, F)], open('src/pulsos.json', 'w'))
for t, l, a, v in zip(G, L, A, F): print(f'{t:.2f} {l:.2f} {a:.2f} {v:.2f}', end=' | ')
# entre pulsos: ¿hay golpes fuera de la rejilla?
m = [(sube(eL, t+B/2)/np.percentile([sube(eL, u) for u in G], 90)) for t in G]; print('\nmedios', np.round(m, 2))
