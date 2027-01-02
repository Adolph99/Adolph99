"""Banda sonora: piano con cuerdas CC0 + efectos CC0 (amor-prohibido-video/public) + lluvia, fuegos y tren sintetizados. → audio/musica.wav"""
import subprocess, numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt, fftconvolve
P = os.path.join(os.path.dirname(__file__), '../../amor-prohibido-video/public/'); SR = 48000; DUR = 58.0; N = int(DUR*SR); S = lambda t: int(round(t*SR)); rng = np.random.default_rng(7)
def lee(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P+f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def filt(x, f, tipo): return sosfilt(butter(2, f, tipo, fs=SR, output='sos'), x, axis=0)
p = lee('piano_cuerdas_cc0.ogg'); y = np.zeros((N, 2)); A, B = 48.17, 67.37  # de 48,17 se salta a la última frase, que empieza en el mismo acorde
k = S(.03); a0, b0 = S(A-.05), S(B-.05); y[:a0+k] = p[:a0+k]; w = np.linspace(0, 1, k)[:, None]; y[a0:a0+k] = y[a0:a0+k]*(1-w)+p[b0:b0+k]*w; m = min(N-a0-k, len(p)-b0-k); y[a0+k:a0+k+m] = p[b0+k:b0+k+m]
L = S(3.2); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/SR*1.7)[:, None]; ir = filt(ir, 3000, 'low'); ir /= np.sqrt((ir**2).sum(0)); wet = np.stack([fftconvolve(y[:, c], ir[:, c])[:N] for c in (0, 1)], 1); t = np.arange(N)/SR
y += wet*np.interp(t, [0, 36, 37.4, 39, 54, 57], [.1, .1, .3, .12, .12, .35])[:, None]; y *= .72/np.abs(y).max()
fx = np.zeros((N, 2))
def pon(x, en, db, pan=0, f=None):
    x = x if x.ndim == 2 else np.stack([x, x], 1); x = x/np.abs(x).max()*10**(db/20)*np.array([min(1, 1-pan), min(1, 1+pan)]); i = S(en); n = min(len(x), N-i); fx[i:i+n] += x[:n]
def tramo(x, a, b, e=.25, s=.25): n = S(b-a); x = np.resize(x, (n, 2)) if len(x) < n else x[:n].copy(); T = np.arange(n)/SR; return x*np.interp(T, [0, e, b-a-s, b-a], [0, 1, 1, 0])[:, None]
foto = lee('sfx/foto.ogg'); [pon(foto, c, -9) for c in (8.24, 13.03, 17.83, 22.63, 28.93)]
v = filt(lee('sfx/viento.ogg'), 1400, 'low'); pon(tramo(v, 0, 5), 0, -25); pon(tramo(v[S(8):], 19.37, 22.9), 19.37, -24); pon(tramo(v[S(3):], 28.97, 43.4), 28.97, -26); pon(tramo(v[S(12):], 48.17, 57.4, .5, 1.5), 48.17, -24)
pon(lee('sfx/caja.ogg'), 4.04, -12); pon(lee('sfx/caja.ogg'), 26.55, -16); pon(lee('sfx/puerta.ogg'), 26.25, -15, .4); pon(lee('sfx/madera.ogg'), 27.1, -20, .4); pon(lee('sfx/madera.ogg'), 53.75, -18)
g = lee('sfx/grillos.ogg'); pon(tramo(g, 24.17, 28.9), 24.17, -36); pon(tramo(g[S(2):], 41.6, 43.4, .8, .2), 41.6, -30)
r = rng.normal(size=(S(4.8), 2)); r = filt(filt(r, 500, 'high'), 7000, 'low'); pon(tramo(r, 14.57, 19.3, .15, .5)*np.interp(np.arange(S(4.73))/SR, [0, 3.3, 3.6, 4.73], [1, 1, .35, .3])[:, None], 14.57, -21)
for i, c in enumerate((.1, .62, 1.25, 1.9, 2.45, 2.75)):  # fuegos, lejos
    T = np.arange(S(1.3))/SR; b = filt(rng.normal(size=(len(T), 2)), 260, 'low')*np.exp(-T*7)[:, None]; b /= np.abs(b).max(); cr = filt(rng.normal(size=(len(T), 2)), 3000, 'high')*(rng.random((len(T), 1)) > .992)*np.exp(-np.abs(T-.45)*6)[:, None]; cr /= np.abs(cr).max(); pon(b+.14*cr, 9.77+c, -19, [-.4, .5, 0, -.6, .4, -.1][i])
# avión, puertas y tren que se va
T = np.arange(S(2.6))/SR; pon(filt(rng.normal(size=(len(T), 2)), 420, 'low')*np.sin(np.pi*T/2.6)[:, None]**2, 20.4, -27); pon(lee('sfx/aire.ogg'), 38.62, -22, .3); pon(lee('sfx/puerta.ogg'), 39.45, -14, .3)
T = np.arange(S(3.4))/SR; avance = np.where(T < .0, 0, 640*np.maximum(T, 1e-9)**2.55); env = np.interp(T, [0, .5, 1.5, 1.95, 2.7, 3.4], [0, .35, 1, .8, .25, 0]); rum = filt(rng.normal(size=(len(T), 2)), 170, 'low'); rum /= np.abs(rum).max(); ch = filt(rng.normal(size=(len(T), 2)), [300, 1800], 'band'); ch /= np.abs(ch).max(); ck = np.exp(-np.mod(avance, 713)/np.maximum(60, 1+np.gradient(avance, 1/SR)*.05)); pon((rum+.35*ch*(.25+ck[:, None]))*env[:, None], 40.57, -15, .25)
pon(lee('sfx/papel.ogg')[:S(.7)], 44.35, -19); pon(lee('sfx/papel.ogg'), 46.25, -14); pon(np.concatenate([filt(rng.normal(size=(S(4.6), 2)), 130, 'low')])*np.interp(np.arange(S(4.6))/SR, [0, .4, 4.1, 4.6], [0, 1, 1, 0])[:, None], 43.4, -27)
z = (y+fx)*np.interp(t, [0, .05, 56.6, 57.95, 58], [0, 1, 1, 0, 0])[:, None]; z *= .9/np.abs(z).max(); os.makedirs('audio', exist_ok=True); sf.write('audio/_m.wav', z, SR)
subprocess.run('ffmpeg -v error -y -i audio/_m.wav -af loudnorm=I=-15:TP=-1.2:LRA=14 -ar 48000 audio/musica.wav && rm audio/_m.wav', shell=True, check=True)
