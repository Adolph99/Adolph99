"""Alarga la música del reel de referencia para que termine disolviéndose y no de golpe.
Uso: python3 tools/musica.py original.wav audio/musica.wav   (pulso medido: 132 ppm, explosión en 14,60 s)"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
x, sr = sf.read(sys.argv[1]); B = 60/132; DUR = 39.0
n = int(DUR*sr); out = np.zeros((n, 2))
S = lambda t: int(round(t*sr))
def pon(src, a, b, en, fi, fo, g=1.0):
    """Copia src[a:b] en el instante `en`, con fundidos de potencia constante."""
    s = src[S(a):S(b)].copy()*g; L = len(s); w = np.ones(L)
    k = S(fi); w[:k] = np.sin(np.linspace(0, np.pi/2, k)); k = S(fo); w[L-k:] *= np.cos(np.linspace(0, np.pi/2, k))
    i = S(en); out[i:i+L] += s*w[:, None]
OFF = 32*B                     # la 2.ª explosión (29,15) repite el dibujo de la 1.ª (14,60)
pon(x, 0, 29.96, 0, .005, .10)
FR = 29.15 + 8*B               # fin de la frase con bombo
pon(x, 29.86-OFF, FR+.35-OFF, 29.86, .10, .55)
pon(x, .03, 3.98, FR-.03, .25, .30, 1.15)          # la frase tranquila del principio, sin bombo
pon(x, 7.33, 9.2, FR+8*B, .28, 1.5, 1.05)          # último acorde
# desde 30,6 s se va apagando el brillo (paso bajo que se cierra) y entra una cola de sala
t = np.arange(n)/sr
lp = [sosfilt(butter(2, f, fs=sr, output='sos'), out, axis=0) for f in (6500, 3000, 1500)]
def mez(a, b, t0, t1): k = np.clip((t-t0)/(t1-t0), 0, 1)[:, None]; k = k*k*(3-2*k); return a*(1-k)+b*k
y = mez(out, lp[0], 30.6, 32.4); y = mez(y, lp[1], 32.4, 34.6); y = mez(y, lp[2], 34.6, 37.5)
rng = np.random.default_rng(4); L = S(3.2); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/sr*2.1)[:, None]
ir = sosfilt(butter(2, 3200, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
send = y*np.clip((t-31.5)/3, 0, 1)[:, None]
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
y = y + .22*wet
g = np.ones(n); k = np.clip((t-31.8)/(DUR-.35-31.8), 0, 1); g = np.cos(k*np.pi/2)**1.15
y *= g[:, None]; y *= min(1, .97/np.abs(y).max())
sf.write(sys.argv[2], y, sr)
