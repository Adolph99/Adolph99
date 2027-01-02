"""Banda sonora: «La muerte de Åse» de Grieg (orquesta, dominio público) + efectos CC0 (amor-prohibido-video/public/sfx) + mar, lluvia, fuegos y sirena sintetizados. → public/mezcla.wav"""
import subprocess, numpy as np, soundfile as sf, os
from scipy.signal import butter, sosfilt, fftconvolve
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../amor-prohibido-video/public/'); SR = 48000; DUR = 2198/30; N = int(DUR*SR); S = lambda t: int(round(t*SR)); rng = np.random.default_rng(7)
def lee(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P+f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def filt(x, f, tipo): return sosfilt(butter(2, f, tipo, fs=SR, output='sos'), x, axis=0)
def ruido(d): return rng.normal(size=(S(d), 2))
# música en dos partes: igual que siempre hasta la despedida, acompaña la partida, se apaga con el último sol (él piensa en silencio, de noche) y estalla cuando el estuche se abre.
# Con public/cancion_privada.wav (canción comercial que puso el usuario; no está en el repositorio) se usa esa; si no, «La muerte de Åse» de Grieg, de dominio público.
def abre(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
y = np.zeros((N, 2)); CANCION = os.path.exists('public/cancion_privada.wav') and not os.environ.get('GRIEG'); t = np.arange(N)/SR
def trozo(a, b, en, e, s_, cero=0): x = p[S(a-cero):S(b-cero)].copy(); T = np.arange(len(x))/SR; x *= np.interp(T, [0, e, b-a-s_, b-a], [0, 1, 1, 0])[:, None]; i = S(en); n = min(len(x), N-i); y[i:i+n] += x[:n]
if CANCION:
    p = abre('public/cancion_privada.wav'); trozo(.30, 51.77, 0, .02, 3.6); trozo(160.97, 167.72, 56.77, .015, .06); trozo(200.20, 210.9, 63.48, .03, .1)
    nivel = [(0, 1), (14, 1), (20, -1), (26, -2), (36.8, -2), (39.47, 1), (44.07, 3), (51.67, 3), (56.67, 0), (60.27, -1), (63.4, -5), (63.6, 1), (66.27, 3), (68.27, 10), (71.27, 19), (73.27, 22)]
else:
    p = abre('public/grieg_muerte_de_ase_dp.ogg'); trozo(38.53, 90.05, 0, .3, 1.2, 30); trozo(129.43, 149, 56.77, .02, .1, 30)
    nivel = [(0, 4), (12, 4), (17, 1), (21, -1), (28, 0), (32.07, 4), (37.07, 4), (42.07, 3), (51.07, 3), (56.67, 2), (60.77, 2), (62.27, 8), (63.27, 12), (73.27, 12)]
L = S(3.2); ir = rng.normal(size=(L, 2))*np.exp(-np.arange(L)/SR*1.7)[:, None]; ir = filt(ir, 3000, 'low'); ir /= np.sqrt((ir**2).sum(0)); wet = np.stack([fftconvolve(y[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
g = np.interp(t, *zip(*nivel))+np.interp(t, [0, .05, 1.25, 1.8, 26.7, 27.1, 27.9, 28.4, 33.4, 34, 36.25, 37.25], [-9, -9, -9, 0, 0, -15, -15, 0, 0, -16, -16, 0]); y *= 10**(g/20)[:, None]; wet *= 10**(g/20)[:, None]
y += wet*np.interp(t, [0, 45.07, 49.07, 56.67, 56.87, 69.27, 72.27], [.06, .06, .45, .45, .08, .08, .3])[:, None]; y *= .72/np.abs(y).max()
fx = np.zeros((N, 2)); MUS, VOZ = 1.1, 1.55
def pon(x, en, db, pan=0):
    x = x if x.ndim == 2 else np.stack([x, x], 1); x = x/np.abs(x).max()*10**(db/20)*np.array([min(1, 1-pan), min(1, 1+pan)]); i = S(en); n = min(len(x), N-i); fx[i:i+n] += x[:n]
def tramo(x, a, b, e=.25, s=.25): n = S(b-a); x = np.resize(x, (n, 2)) if len(x) < n else x[:n].copy(); T = np.arange(n)/SR; return x*np.interp(T, [0, e, b-a-s, b-a], [0, 1, 1, 0])[:, None]
for c in (8.24, 13.03, 17.83, 22.63, 28.97): pon(lee('sfx/foto.ogg'), c-.02, -9)
# mar contra el muelle
def mar(d, f): T = np.arange(S(d))/SR; return filt(filt(ruido(d), 900, 'low'), 90, 'high')*(.35+.65*(.5+.5*np.sin(2*np.pi*.27*T+f))**2)[:, None]
for a, b, db, sem in ((0, 4.97, -24, 1), (28.97, 47.77, -25, 0), (47.77, 58.64, -21, 3)): pon(tramo(mar(b-a, sem), 0, b-a, .25, .3), a, db)
pon(tramo(filt(mar(4.8, 2), 350, 'low'), 0, 4.8, .2, .4), 58.64, -29)
v = filt(lee('sfx/viento.ogg'), 1400, 'low')
for d, a, b, e, q, db in ((8, 19.37, 22.7, .25, .25, -25), (5, 45.07, 56.77, 1.5, .4, -27), (12, 63.44, 68.24, .4, .2, -28), (3, 68.24, 72.87, .3, 1.5, -23)): pon(tramo(v[S(d):], 0, b-a, e, q), a, db)
# ella se va por la pasarela: pasos sobre la madera y las ruedas de la maleta, cada vez más lejos
PASOS = (37.09, 37.72, 38.37, 38.97)
for i, c in enumerate(PASOS): pon(filt(lee(f'sfx/paso{i%2+1}.ogg'), 2600, 'low'), c, -19-1.8*i, .15+.1*i)
T = np.arange(S(1.95))/SR; rue = filt(filt(ruido(1.95), 1300, 'low'), 180, 'high')*(.55+.45*(np.sin(2*np.pi*9.5*T) > .75))[:, None]; pon(tramo(rue, 0, 1.95, .06, .5)*np.interp(T, [0, 1.95], [1, .5])[:, None], 37.0, -27, .3)
# estuche: se cierra a su espalda , se cierra al entrar ella, se abre cuando ya es tarde
pon(lee('sfx/caja.ogg'), 4.02, -13); pon(lee('sfx/caja.ogg'), 26.95, -17); pon(lee('sfx/caja.ogg'), 57.1, -18); pon(lee('sfx/puerta.ogg'), 26.15, -14, .3)
r = filt(filt(ruido(4.8), 500, 'high'), 7000, 'low'); pon(tramo(r, 0, 4.73, .15, .5)*np.interp(np.arange(S(4.73))/SR, [0, 3.2, 3.5, 4.73], [1, 1, .35, .3])[:, None], 14.57, -21)
for i, c in enumerate((.1, .62, 1.25, 1.9, 2.45, 2.75)):
    T = np.arange(S(1.3))/SR; b = filt(ruido(1.3), 260, 'low')*np.exp(-T*7)[:, None]; b /= np.abs(b).max(); cr = filt(ruido(1.3), 3000, 'high')*(rng.random((len(T), 1)) > .992)*np.exp(-np.abs(T-.45)*6)[:, None]; cr /= np.abs(cr).max(); pon(b+.14*cr, 9.77+c, -19, [-.4, .5, 0, -.6, .4, -.1][i])
# sirena lejana del barco y motor que se aleja
T = np.arange(S(2.6))/SR; h = sum(a*np.sin(2*np.pi*f*T+.3*np.sin(2*np.pi*4.5*T)*.2) for f, a in ((98, 1), (147, .6), (196, .5), (294, .25), (392, .12)))*np.interp(T, [0, .25, 1.5, 2.6], [0, 1, .9, 0]); h = np.stack([h, h], 1); h = h/np.abs(h).max()+.6*(lambda q: q/np.abs(q).max())(np.stack([fftconvolve(h[:, c], ir[:, c])[:len(h)] for c in (0, 1)], 1)); pon(filt(h, 900, 'low'), 41.92, -18, .2); pon(filt(h, 420, 'low'), 48.97, -29, .3)
mo = filt(ruido(7.5), 160, 'low'); T = np.arange(len(mo))/SR; pon(mo*((.7+.3*np.sin(2*np.pi*7*T))*np.interp(T, [0, .9, 2.4, 7.5], [0, .6, 1, 0]))[:, None], 40.97, -20, .2)
pon(lee('sfx/papel.ogg')[:S(.7)], 59.42, -19); pon(lee('sfx/papel.ogg'), 61.22, -14)
# voces: la de ella, al aire libre; la de él es un pensamiento: más cerca, más cálida y con un eco ancho y largo
ve, vl = (np.stack([lee_voz]*2, 1)[:N] for lee_voz in (sf.read('public/voz_ella.wav')[0], sf.read('public/voz_el.wav')[0]))
def eco(v, dur, caida, corte, pre=.03): n = S(dur); r = np.random.default_rng(3).normal(size=(n, 2))*np.exp(-np.arange(n)/SR*caida)[:, None]; r = filt(filt(r, corte, 'low'), 250, 'high'); r /= np.sqrt((r**2).sum(0)); return np.pad(np.stack([fftconvolve(v[:, c], r[:, c])[:N] for c in (0, 1)], 1), ((S(pre), 0), (0, 0)))[:N]
voz = ve+.13*eco(ve, 1.0, 6, 4500)+1.05*(filt(vl, 6500, 'low')+.30*filt(vl, 260, 'low'))+.42*eco(vl, 2.6, 2.4, 3800, .05)
z = (y*MUS+fx*.8+voz*VOZ)*np.interp(t, [0, .05, 71.87, 73.22, DUR], [0, 1, 1, 0, 0])[:, None]; z *= .9/np.abs(z).max(); sf.write('public/_m.wav', z, SR)
# volumen fijo para −15 LUFS + limitador: no se aplasta el contraste entre el estallido y el silencio
e = subprocess.run('ffmpeg -hide_banner -i public/_m.wav -af ebur128 -f null -', shell=True, capture_output=True, text=True).stderr; I = float(e[e.rindex('I:')+2:].split()[0])
subprocess.run(f'ffmpeg -v error -y -i public/_m.wav -af volume={-15-I:.2f}dB,aresample=192000,alimiter=limit=.84:attack=4:release=120:level=0,aresample=48000 public/mezcla.wav && rm public/_m.wav', shell=True, check=True)
r = lambda q, a, b: 20*np.log10(np.sqrt((q[S(a):S(b)]**2).mean())+1e-6)
for a, b in ((.2, 1.3), (5, 15), (15, 26), (27.2, 27.8), (34.1, 36.2), (37.3, 45), (48, 51), (52.3, 53.6), (54.4, 56.6), (56.9, 60), (60, 63), (64, 69), (69, 72)): print(a, b, 'voz %.0f  música %.0f  efectos %.0f' % (r(voz*VOZ, a, b), r(y*MUS, a, b), r(fx*.8, a, b)))
