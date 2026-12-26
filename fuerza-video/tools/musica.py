"""Banda sonora: piano propio → la canción phonk que eligió el usuario → piano. python3 tools/musica.py audio/cancion.wav audio/musica.wav
122,45 ppm; compás = 1,96 s. Piano 0-5, canción 5-22,25 (filtrada bajo la lluvia, 11-13; su golpe fuerte cae en 20,25), piano 22,25-31,75."""
import sys, os, subprocess, tempfile, numpy as np, mido, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; B = 60/122.45; C = 4*B; S16 = B/4; FIN = 31.75*C; N = int((FIN+.05)*SR); rng = np.random.default_rng(7); t_ = lambda s: np.arange(int(s*SR))/SR
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
def filt(x, f, k, o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
# ---------- instrumentos sampleados ----------
def midi(prog, notas, gan=1.0, exprs=(), tr_=-1):
    m = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(122.45))); ev = [(0, 0, mido.Message('program_change', program=prog))]
    for t, d, n, v in notas: ev += [(t, 2, mido.Message('note_on', note=n+tr_, velocity=int(v))), (t+d, 1, mido.Message('note_off', note=n+tr_, velocity=0))]
    for t, cc, v in exprs: ev.append((t, 0, mido.Message('control_change', control=cc, value=int(v))))
    ev.sort(key=lambda e: (e[0], e[1])); last = 0
    for t, _, msg in ev: k = int(round(t/B*960)); tr.append(msg.copy(time=k-last)); last = k
    with tempfile.TemporaryDirectory() as d: m.save(d+'/a.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '0.7', '-R', '0', '-C', '0', '-r', str(SR), '-F', d+'/a.wav', SF2, d+'/a.mid'], check=True, capture_output=True); x, _ = sf.read(d+'/a.wav')
    y = np.zeros((N, 2)); L = min(N, len(x)); y[:L] = x[:L]; return y*gan
# ---------- efectos ----------
def pon(y, s, t, g=1.0, pan=0.0):
    i = int(t*SR); L = min(len(s), N-i)
    if L > 0: y[i:i+L, 0] += s[:L]*g*np.sqrt((1-pan)/2)*1.414; y[i:i+L, 1] += s[:L]*g*np.sqrt((1+pan)/2)*1.414
def sube(d): t = t_(d); u = t/d; s = rng.normal(size=len(t)); a = filt(s, 900, 'highpass'); b = filt(s, 5000, 'highpass'); return (a*(1-u)*.5+b*u)*u**2.2+.25*np.sin(2*np.pi*np.cumsum(180*2**(u*3))/SR)*u**2
def golpe(): t = t_(2.2); return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(33+70*np.exp(-t*9))/SR)*np.exp(-t*2.1))+.25*filt(rng.normal(size=len(t)), 700, 'lowpass')*np.exp(-t*9)
def aire(d=.42): t = t_(d); u = t/d; s = rng.normal(size=len(t)); return filt(s, [500, 3800], 'bandpass')*np.sin(np.pi*u)**2*(.4+.6*u)
O0 = 22.25*C; ACO = [[57, 60, 64], [55, 59, 64], [57, 60, 65], [55, 59, 62]]
pn, cu, co = [], [], []
# intro: piano solo; entran las cuerdas; tres golpes antes de estallar
INT = [([45, 52, 57, 60, 64, 60, 57, 52], [(0, 4, 76), (5, 1, 74), (6, 2, 72)]), ([41, 48, 53, 57, 60, 57, 53, 48], [(0, 3, 69), (3, 1, 72), (4, 4, 77)]), ([48, 55, 60, 64, 67, 64, 60, 55], [(0, 4, 76), (5, 1, 74), (6, 2, 72)]), ([43, 50, 55, 59, 62, 59, 55, 50], [(0, 3, 74), (3, 1, 72), (4, 4, 71)]), ([45, 52, 57, 60], [])]
for i, (ar, ml) in enumerate(INT):
    for j, n in enumerate(ar): pn.append((i*C+j*B/2, 1.0, n, 46+4*i+(6 if j == 0 else 0)))
    for a, d, n in ml: pn.append((i*C+a*B/2, d*B/2*1.05, n, 74+4*i))
    if i > 1: cu += [(i*C, C*1.02, n, 52+8*i) for n in (ACO[[0, 0, 0, 3, 0][i]] if i != 2 else [55, 60, 64])]
# final
OUT = [([41, 48, 53, 57], [60, 65, 69], [(0, 4, 69), (4, 4, 72)]), ([48, 55, 60, 64], [60, 64, 67], [(0, 6, 76), (6, 2, 74)]), ([43, 50, 55, 59], [59, 62, 67], [(0, 4, 74), (4, 4, 71)]), ([45, 52, 57, 60], [57, 60, 64], [(0, 3, 69), (3, 3, 72), (6, 2, 71)]), ([41, 48, 53, 57], [57, 60, 65], [(0, 3, 69), (3, 3, 69), (6, 2, 72)]), ([43, 50, 55, 59], [59, 62, 67], [(0, 2, 71), (2, 2, 74), (4, 4, 79)]), ([48, 55, 60, 64], [60, 64, 67], [(0, 4, 76), (4, 2, 74), (6, 2, 72)]), ([41, 48, 53, 60], [57, 60, 65], [(0, 4, 72), (4, 2, 69), (6, 2, 71)]), ([36, 48, 55, 64], [55, 60, 64], [(0, 10, 72)])]
for i, (ar, ch, ml) in enumerate(OUT):
    seq = ar+ar[-2:0:-1]+[ar[1]] if i < 8 else ar
    for j, n in enumerate((seq*2)[:8] if i < 8 else ar): pn.append((O0+i*C+j*(B/2 if i < 8 else B*.3), 1.4 if i < 8 else 3, n, (48 if i < 4 else 58)+(6 if j == 0 else 0)))
    for a, d, n in ml: pn.append((O0+i*C+a*B/2, d*B/2*1.08, n, 72 if i < 4 else 88))
    if i > 1: cu += [(O0+i*C, C*(1.03 if i < 8 else 1.5), n, 44+4*i) for n in ch]
    if i > 4: co += [(O0+i*C, C*(1.03 if i < 8 else 1.5), n, 58) for n in ch]
piano = midi(0, pn, 1.5); cuerda = midi(48, cu, .85); coro = midi(52, co, 1.15); timb = midi(47, [(4*C+i*B, B, 33, 96+10*i) for i in range(3)], 1.5); tai = midi(116, [(4*C+i*B, B, 45, 110) for i in range(3)], 1.0, (), 0); amb = np.zeros((N, 2))
pon(amb, sube(C*.98), 4*C, .30); pon(amb, sube(C*1.1), 11.9*C, .30); pon(amb, golpe(), 5*C, .5); pon(amb, golpe(), 13*C, .5); pon(amb, golpe(), 20.25*C, .6); pon(amb, golpe(), O0, .7)
for a in (2*C, 3*C): pon(amb, aire(), a-.3, .10, rng.uniform(-.5, .5))
ll = filt(rng.normal(size=int(2.4*C*SR)), [900, 7000], 'bandpass'); u = np.linspace(0, 1, len(ll)); lluvia = np.zeros((N, 2)); pon(lluvia, ll*np.minimum(1, np.minimum(u*8, (1-u)*6)), 10.9*C, .05)
# ---------- la canción, colocada sobre los compases ----------
c, sr = sf.read(sys.argv[1]); assert sr == SR; c = c if c.ndim > 1 else np.stack([c, c], 1); T0 = 5*C-1.672; can = np.zeros((N, 2)); i0 = int(T0*SR); L = min(len(c), N-i0); can[i0:i0+L] = c[:L]; tt = np.arange(N)/SR/C
can += .45*filt(can, 4500, 'highpass')  # un poco de brillo: el audio del reel viene apagado
osc = filt(can, 420, 'lowpass', 3)*1.25; m = np.interp(tt, [0, 10.95, 11.15, 12.4, 13, 21.3, 22, 40], [0, 0, 1, .85, 0, 0, 1, 1])[:, None]; g = np.interp(tt, [0, 4.1, 5, 10.95, 11.2, 12.4, 13, 21.4, 22.2, 22.9, 40], [0, 0, 1, 1, .62, .72, 1, 1, .5, 0, 0])[:, None]; can = (can*(1-m)+osc*m)*g
# ---------- mezcla ----------
def sala(x, d, lp, seed): r = np.random.default_rng(seed); L = int(d*SR); ir = r.normal(size=(L, 2))*np.exp(-np.arange(L)/SR*6.9/d)[:, None]; ir = filt(filt(ir, lp, 'lowpass'), 180, 'highpass'); ir /= np.sqrt((ir**2).sum(0)); return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mel = filt(piano, 70, 'highpass'); mel = mel+.34*sala(mel, 2.6, 4500, 1); cz = cuerda+coro*.6; cz = cz+.5*sala(cz, 3, 5000, 2); per = timb+tai; per = per+.3*sala(per, 2, 3000, 8)
def rms(x, a, b): return np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9
niv = lambda x, a, b, db: x*(10**(db/20)/rms(x, a, b))
piv = niv(mel, O0, O0+8*C, -19.5); cd = niv(cz, O0+4*C, O0+8*C, -24); pr = niv(per, 4*C, 5*C, -19); am = niv(amb, 5*C, 5.5*C, -21); ph = niv(can, 13*C, 20*C, -13.2)
tt = np.arange(N)/SR; vv = np.interp(tt, [0, 4*C, 4.9*C, O0, O0+3*C, O0+8*C], [.5, .56, .8, .56, .62, .76])[:, None]
y = (piv+cd)*vv+ph+pr*.8+am+lluvia; y = filt(y, 28, 'highpass')
y *= np.interp(tt, [0, .03, FIN-2.6, FIN-.05, FIN], [0, 1, 1, 0, 0])[:, None]
y = np.tanh(y*1.75)/1.03; y *= .93/np.abs(y).max(); sf.write(sys.argv[2], y, SR)
for a, b, k in ((0, 4, 'piano'), (4, 5, 'golpes'), (5, 11, 'canción'), (11, 12.8, 'lluvia'), (13, 20, 'canción'), (20.25, 21.25, 'golpe fuerte'), (21.5, 22.2, 'baja'), (22.25, 26, 'final'), (26, 30, 'final')): print(f'{k:12s} {a*C:5.2f}-{b*C:5.2f} rms {20*np.log10(rms(y, a*C, b*C)):6.1f} dB')
