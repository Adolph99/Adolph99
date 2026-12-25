"""Monta la música del reel de referencia para esta historia.
Uso: python3 tools/musica.py original.wav audio/musica.wav
Medido en el original: pulso .5908 s (101,6 ppm); respiro sin batería 21,27–25,99; estribillo desde 25,995."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
x, sr = sf.read(sys.argv[1]); B = .5908; DUR = 29.6; n = int(DUR*sr); out = np.zeros((n, 2)); S = lambda t: int(round(t*sr))
R0, E0, D = 36*B, 44*B, 12*B                      # respiro y estribillo en el original; estribillo en el montaje
def pon(a, b, en, fi, fo, g=1.0):
    s = x[S(a):S(b)].copy()*g; L = len(s); w = np.ones(L); k = S(fi); w[:k] = np.sin(np.linspace(0, np.pi/2, k)); k = S(fo); w[L-k:] *= np.cos(np.linspace(0, np.pi/2, k))
    i = S(en); L = min(L, n-i); out[i:i+L] += (s*w[:, None])[:L]
J = .09                                            # los empalmes caen justo después del golpe
pon(R0+J, R0+4*B+J+.06, J, .05, .06, 1.25)         # un compás de respiro…
pon(R0+J, E0-.30, 4*B+J, .06, .02, 1.25)           # …y los dos compases con la subida
pon(E0-.32, 43.66, D-.32, .02, 1.6)                # redoble y estribillo entero
pon(R0+J, R0+5.6*B, 40*B+J, .9, .5, 1.3)           # final: vuelve el respiro
pon(R0+J+1.6*B, R0+4*B, 45.6*B-.3+J, .3, .9, 1.2)
t = np.arange(n)/sr; lp = [sosfilt(butter(2, f, fs=sr, output='sos'), out, axis=0) for f in (3800, 1300)]
def mez(a, b, t0, t1): k = np.clip((t-t0)/(t1-t0), 0, 1)[:, None]; k = k*k*(3-2*k); return a*(1-k)+b*k
F = 24*B                                           # se acaba el recuerdo: la música se aleja
F += D
y = mez(out, lp[0], F-.05, F+.5); y = mez(y, lp[1], F+.4, F+2.4); y = mez(y, lp[0], F+3.2, F+5)
g = np.interp(t, [0, F-.03, F+.35, F+3, DUR-3.4, DUR-.25, DUR], [1, 1, .66, .5, .8, 0, 0])
rng = np.random.default_rng(4); L = S(2.8); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/sr*2.2)[:, None]; ir = sosfilt(butter(2, 3000, fs=sr, output='sos'), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
send = y*np.clip((t-F+.3)/.4, 0, 1)[:, None]; wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
y = (y+.25*wet)*g[:, None]; y *= min(1.45, .95/np.abs(y).max()); sf.write(sys.argv[2], y, sr)
