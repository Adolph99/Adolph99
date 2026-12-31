"""Alarga la canción del reel DhXEpKpApO6: tras la 2.ª explosión (29,15) suena una frase entera con bombo y luego la parte tranquila, apagándose.
Uso: python3 tools/musica.py original.wav audio/musica.wav   (pulso 132 ppm, explosión en 14,60 s)"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
x, sr = sf.read(sys.argv[1]); B = 60/132; DUR = 46.0
n = int(DUR*sr); out = np.zeros((n, 2)); S = lambda t: int(round(t*sr))
def pon(a, b, en, fi, fo, g=1.0):
    s = x[S(a):S(b)].copy()*g; L = len(s); w = np.ones(L)
    k = S(fi); w[:k] = np.sin(np.linspace(0, np.pi/2, k)); k = S(fo); w[L-k:] *= np.cos(np.linspace(0, np.pi/2, k))
    i = S(en); s = s[:n-i]; out[i:i+len(s)] += s*w[:len(s), None]
OFF = 32*B
pon(0, 29.96, 0, .005, .10)
FR = 29.15 + 16*B              # 36,42: fin de la frase con bombo
pon(29.86-OFF, FR+.35-OFF, 29.86, .10, .55)
pon(.03, 7.9, FR-.03, .25, .5, 1.15)
pon(7.33, 9.4, FR+7.4, .5, 1.3, 1.05)
t = np.arange(n)/sr
lp = [sosfilt(butter(2, f, fs=sr, output='sos'), out, axis=0) for f in (6500, 3000, 1500)]
def mez(a, b, t0, t1): k = np.clip((t-t0)/(t1-t0), 0, 1)[:, None]; k = k*k*(3-2*k); return a*(1-k)+b*k
y = mez(out, lp[0], 37.5, 40); y = mez(y, lp[1], 40, 43); y = mez(y, lp[2], 43, 45.5)
rng = np.random.default_rng(4); L = S(3.2); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/sr*2.1)[:, None]
ir = sosfilt(butter(2, 3200, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
send = y*np.clip((t-38.5)/4, 0, 1)[:, None]; y = y + .22*np.stack([fftconvolve(send[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
k = np.clip((t-41.2)/(DUR-.3-41.2), 0, 1); y *= (np.cos(k*np.pi/2)**1.2)[:, None]; y *= min(1, .97/np.abs(y).max())
sf.write(sys.argv[2], y, sr)
