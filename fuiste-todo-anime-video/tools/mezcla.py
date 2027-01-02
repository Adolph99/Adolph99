"""Banda sonora: «La muerte de Åse» de Grieg (orquesta, dominio público) + efectos CC0 (amor-prohibido-video/public/sfx) + mar, lluvia, fuegos y sirena sintetizados. → public/mezcla.wav"""
import subprocess, numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt, fftconvolve
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../amor-prohibido-video/public/'); SR = 48000; DUR = 58.0; N = int(DUR*SR); S = lambda t: int(round(t*SR)); rng = np.random.default_rng(7)
def lee(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P+f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def filt(x, f, tipo): return sosfilt(butter(2, f, tipo, fs=SR, output='sos'), x, axis=0)
def ruido(d): return rng.normal(size=(S(d), 2))
# música (el archivo empieza en el segundo 50 de la pieza): el crescendo termina en una respiración justo antes de «Para ti, sí…»; el golpe de 129,48 s cae en «y tú fuiste todo»
# y el susurro de después, en el álbum y el banco. En medio, solo el eco de la sala y el mar.
p = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'public/grieg_muerte_de_ase_dp.ogg', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
y = np.zeros((N, 2))
def trozo(a, b, en, e, s_): x = p[S(a-50):S(b-50)].copy(); T = np.arange(len(x))/SR; x *= np.interp(T, [0, e, b-a-s_, b-a], [0, 1, 1, 0])[:, None]; i = S(en); n = min(len(x), N-i); y[i:i+n] += x[:n]
trozo(52.80, 90.05, 0, .03, .25); trozo(129.43, 149, 38.92, .02, .1)
L = S(3.2); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/SR*1.7)[:, None]; ir = filt(ir, 3000, 'low'); ir /= np.sqrt((ir**2).sum(0)); wet = np.stack([fftconvolve(y[:, c], ir[:, c])[:N] for c in (0, 1)], 1); t = np.arange(N)/SR
g = np.interp(t, [0, 4, 6, 13, 15, 24, 27, 33, 37, 38.8, 43, 44.4, 45.2, 58], [1, 1, -1, -1, 4, 4, 1, 2, 3, 2, 2, 8, 12, 12]); y *= 10**(g/20)[:, None]; wet *= 10**(g/20)[:, None]
y += wet*np.interp(t, [0, 35.5, 36.9, 38.9, 39.3, 54, 57], [.08, .08, .45, .45, .1, .1, .3])[:, None]; y *= .72/np.abs(y).max()
fx = np.zeros((N, 2))
def pon(x, en, db, pan=0):
    x = x if x.ndim == 2 else np.stack([x, x], 1); x = x/np.abs(x).max()*10**(db/20)*np.array([min(1, 1-pan), min(1, 1+pan)]); i = S(en); n = min(len(x), N-i); fx[i:i+n] += x[:n]
def tramo(x, a, b, e=.25, s=.25): n = S(b-a); x = np.resize(x, (n, 2)) if len(x) < n else x[:n].copy(); T = np.arange(n)/SR; return x*np.interp(T, [0, e, b-a-s, b-a], [0, 1, 1, 0])[:, None]
for c in (8.24, 13.03, 17.83, 22.63, 28.97): pon(lee('sfx/foto.ogg'), c-.02, -9)
# mar contra el muelle
def mar(d, f): T = np.arange(S(d))/SR; return filt(filt(ruido(d), 900, 'low'), 90, 'high')*(.35+.65*(.5+.5*np.sin(2*np.pi*.27*T+f))**2)[:, None]
pon(tramo(mar(4.97, 1), 0, 4.97, .2, .2), 0, -24); pon(tramo(mar(14.4, 0), 28.97, 43.37, .2, .4), 28.97, -25); pon(tramo(filt(mar(4.8, 2), 350, 'low'), 43.37, 48.17, .2, .4), 43.37, -29)
v = filt(lee('sfx/viento.ogg'), 1400, 'low'); pon(tramo(v[S(8):], 19.37, 22.7), 19.37, -25); pon(tramo(v[S(12):], 48.17, 52.97, .4, .2), 48.17, -28); pon(tramo(v[S(3):], 52.97, 57.6, .3, 1.5), 52.97, -23)
# ella se va por la pasarela: pasos sobre la madera y las ruedas de la maleta, cada vez más lejos
PASOS = (37.2, 37.75, 38.3, 38.8)
for i, c in enumerate(PASOS): pon(filt(lee(f'sfx/paso{i%2+1}.ogg'), 2600, 'low'), c, -19-1.8*i, .15+.1*i)
T = np.arange(S(1.95))/SR; rue = filt(filt(ruido(1.95), 1300, 'low'), 180, 'high')*(.55+.45*(np.sin(2*np.pi*9.5*T) > .75))[:, None]; pon(tramo(rue, 0, 1.95, .06, .5)*np.interp(T, [0, 1.95], [1, .5])[:, None], 37.0, -27, .3)
# estuche: se cierra a su espalda, se cierra al entrar ella, se abre cuando ya es tarde
pon(lee('sfx/caja.ogg'), 4.02, -13); pon(lee('sfx/caja.ogg'), 26.95, -17); pon(lee('sfx/caja.ogg'), 42.15, -18); pon(lee('sfx/puerta.ogg'), 26.15, -14, .3)
r = filt(filt(ruido(4.8), 500, 'high'), 7000, 'low'); pon(tramo(r, 14.57, 19.3, .15, .5)*np.interp(np.arange(S(4.73))/SR, [0, 3.2, 3.5, 4.73], [1, 1, .35, .3])[:, None], 14.57, -21)
for i, c in enumerate((.1, .62, 1.25, 1.9, 2.45, 2.75)):
    T = np.arange(S(1.3))/SR; b = filt(ruido(1.3), 260, 'low')*np.exp(-T*7)[:, None]; b /= np.abs(b).max(); cr = filt(ruido(1.3), 3000, 'high')*(rng.random((len(T), 1)) > .992)*np.exp(-np.abs(T-.45)*6)[:, None]; cr /= np.abs(cr).max(); pon(b+.14*cr, 9.77+c, -19, [-.4, .5, 0, -.6, .4, -.1][i])
# sirena lejana del barco y motor que se aleja
T = np.arange(S(2.6))/SR; h = sum(a*np.sin(2*np.pi*f*T+.3*np.sin(2*np.pi*4.5*T)*.2) for f, a in ((98, 1), (147, .6), (196, .5), (294, .25), (392, .12)))*np.interp(T, [0, .25, 1.5, 2.6], [0, 1, .9, 0]); h = np.stack([h, h], 1); h = h/np.abs(h).max()+.6*(lambda q: q/np.abs(q).max())(np.stack([fftconvolve(h[:, c], ir[:, c])[:len(h)] for c in (0, 1)], 1)); pon(filt(h, 900, 'low'), 40.9, -19, .2)
mo = filt(ruido(4.4), 160, 'low'); T = np.arange(len(mo))/SR; pon(mo*((.7+.3*np.sin(2*np.pi*7*T))*np.interp(T, [0, .8, 2.2, 4.4], [0, .6, 1, .1]))[:, None], 39.0, -20, .2)
pon(lee('sfx/papel.ogg')[:S(.7)], 44.15, -19); pon(lee('sfx/papel.ogg'), 45.95, -14)
z = (y+fx)*np.interp(t, [0, .05, 56.6, 57.95, 58], [0, 1, 1, 0, 0])[:, None]; z *= .9/np.abs(z).max(); sf.write('public/_m.wav', z, SR)
# volumen fijo para −15 LUFS + limitador: no se aplasta el contraste entre el estallido y el silencio
e = subprocess.run('ffmpeg -hide_banner -i public/_m.wav -af ebur128 -f null -', shell=True, capture_output=True, text=True).stderr; I = float(e[e.rindex('I:')+2:].split()[0])
subprocess.run(f'ffmpeg -v error -y -i public/_m.wav -af volume={-15-I:.2f}dB,aresample=192000,alimiter=limit=.84:attack=4:release=120:level=0,aresample=48000 public/mezcla.wav && rm public/_m.wav', shell=True, check=True)
