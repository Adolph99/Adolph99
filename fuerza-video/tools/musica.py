"""Banda sonora: la canción phonk que eligió el usuario, de principio a fin, con refuerzo grave en los golpes.
python3 tools/musica.py audio/cancion.wav audio/musica.wav
122,45 ppm. La canción se repite cada 8 compases, así que saltar del compás 6 al 14 (o al revés) no se nota. El beat rompe en D (15,3 s) y sigue
fuerte hasta que levanta la barra en Q (32,5 s); después cae, más suave, y el último golpe Z cierra el vídeo."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; B = 60/122.45; C = 4*B; T0 = 1.672; I0 = .55; bar = lambda k: T0+k*C; S = lambda k: bar(k)-I0
D = S(6)+5*B; P = D+11*B; Q = P+24*B; Z = Q+37*B; FIN = Z+1.45; N = int(FIN*SR); rng = np.random.default_rng(3); t_ = lambda s: np.arange(int(s*SR))/SR
def filt(x, f, k, o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
c, sr = sf.read(sys.argv[1]); assert sr == SR
y = np.zeros((N, 2)); X = .012; AD = .014  # fundido y adelanto: el corte cae justo antes del golpe
def pega(a, b, v, e=True, s=True):
    a -= AD*e; v -= AD*e; b += (X-AD)*s; n = int((b-a)*SR); i = int(v*SR); z = c[int(a*SR):int(a*SR)+n].copy(); k = int(X*SR)
    if e: z[:k] *= np.linspace(0, 1, k)[:, None]
    if s: z[-k:] *= np.linspace(1, 0, k)[:, None]
    L = min(len(z), N-i); y[i:i+L] += z[:L]
pega(I0, bar(6), 0, e=False); pega(bar(14), bar(14)+16*B, S(6)); pega(bar(6), bar(12), P)
G = bar(14)+5*B; pega(G, G+4*B, Q); pega(bar(13), bar(14), Q+4*B); pega(bar(6), bar(13)+B, Q+8*B); pega(G, G+1.5*B, Z)
y += .45*filt(y, 4500, 'highpass'); tv = np.arange(N)/SR; ip = lambda *p: np.interp(tv, [q[0] for q in p], [q[1] for q in p])[:, None]
# bajo la lluvia la música se hunde y se abre hacia el golpe fuerte
osc = filt(y, 480, 'lowpass', 3)*1.15; m = ip((S(5)+.7*B, 0), (S(5)+1.2*B, .85), (S(6)+2.5*B, .75), (D-.12, .25), (D-.01, 0)); y = y*(1-m)+osc*m
sua = filt(y, 1500, 'lowpass')*1.05; m = ip((Q+3*B, 0), (Q+6*B, .55), (Q+22*B, .55), (Q+24*B, .2), (Z-.02, .1), (Z, 0)); y = y*(1-m)+sua*m
y *= ip((0, 1.5), (S(0)-.05, 1.2), (S(0), 1), (S(5)+B, 1), (S(5)+2*B, .8), (D-.02, .85), (D, 1.12), (Q+3*B, 1.12), (Q+6*B, .74), (Q+22*B, .76), (Q+24*B, .86), (Z-.02, .92), (Z, 1.1))
# último golpe: suena entero y se apaga con su propia sala
w = np.zeros((N, 2)); i = int((Z-AD)*SR); w[i:] = y[i:]; ir = rng.normal(size=(int(1.8*SR), 2))*np.exp(-np.arange(int(1.8*SR))/SR*3.6)[:, None]; ir = filt(filt(ir, 5200, 'lowpass'), 90, 'highpass'); ir /= np.sqrt((ir**2).sum(0)); w *= ip((Z, 1), (Z+.40, 1), (Z+.48, 0)); y *= ip((Z-.001, 1), (Z+.40, 1), (Z+.48, 0)); y += .55*np.stack([fftconvolve(w[:, q], ir[:, q])[:N] for q in (0, 1)], 1)
# refuerzo: un golpe grave corto debajo de los momentos fuertes, y aire que sube hacia ellos
def pon(s, t, g):
    i = int(t*SR); L = min(len(s), N-i); y[i:i+L] += (s[:L]*g)[:, None]
def grave(d=1.1): t = t_(d); return np.sin(2*np.pi*np.cumsum(38+80*np.exp(-t*16))/SR)*np.exp(-t*4.2)*np.minimum(1, (d-t)*20)
def sube(d): t = t_(d); u = t/d; return filt(rng.normal(size=len(t)), 2200, 'highpass')*u**2.6
R = np.sqrt((y[int(D*SR):int(P*SR)]**2).mean())
for t, g in ((S(0), .5), (S(4), .5), (D, 1.5), (D+6*B, .8), (P, 1.2), (P+2*B, .9), (P+12*B, .7), (Q, 1.6), (Q+20*B, .7), (Z, 1.3)): pon(grave(), t, g*R)
def seco(): t = t_(.16); return (filt(rng.normal(size=len(t)), (500, 5000), 'bandpass')*np.exp(-t*55)*2.2+np.sin(2*np.pi*170*t)*np.exp(-t*30))  # hachazo / arranque de la barra
for t, g in ((P, .9), (P+2*B, 1.5), (P+20*B, 1.0)): pon(seco(), t, g*R)
pon(sube(1.9), D-1.92, 1.0*R); pon(sube(1.9), Q-1.92, .9*R); pon(sube(1.9), Z-1.92, .4*R)
y = filt(y, 28, 'highpass'); y *= .235/np.sqrt((y[int(D*SR):int(P*SR)]**2).mean()); y = np.tanh(y*1.15)/1.02; y *= ip((0, 0), (.02, 1), (FIN-.5, 1), (FIN-.02, 0)); y *= min(1, .93/np.abs(y).max()); sf.write(sys.argv[2], y, SR)
print('hitos', dict(D=round(D, 2), P=round(P, 2), Q=round(Q, 2), Z=round(Z, 2), FIN=round(FIN, 2))); print('dB por segundo', ' '.join(f'{i}:{20*np.log10(1e-6+np.sqrt((y[i*SR:(i+1)*SR]**2).mean())):.0f}' for i in range(int(FIN))))
