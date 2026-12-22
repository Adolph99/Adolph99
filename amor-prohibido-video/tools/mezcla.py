"""Mezcla voz + música que sigue la narración + efectos → public/mezcla.wav (-14 LUFS).  Uso: python3 tools/mezcla.py  (numpy y ffmpeg)"""
import subprocess, json, sys, numpy as np
SR, DUR = 48000, 88.5; N = int(SR * DUR); P = "public/"
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda x: 10 ** (x / 20)
def loud(x):  # RMS de la ventana de 100 ms más fuerte
    w = SR // 10; e = np.convolve((x ** 2).mean(1), np.ones(w) / w, "same" if len(x) > w else "full"); return np.sqrt(e.max()) + 1e-9
curve = lambda pts: np.interp(np.arange(N) / SR, [p[0] for p in pts], [p[1] for p in pts])[:, None]
def smooth(x, ms):  # media móvil
    k = int(SR * ms / 1000); c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k

voz = load("voz_original.wav", "highpass=f=70,acompressor=threshold=-22dB:ratio=2.2:attack=12:release=160:makeup=2")
voz = np.vstack([voz, np.zeros((max(0, N - len(voz)), 2))])[:N]

# --- Música: la misma pieza en piano solo y con cuerdas, sincronizadas; el bucle reinicia en 76,8 s, justo en el desenlace ---
def bed(f):
    x = load(f); L = int(76.8 * SR); y = np.zeros((N, 2)); y[:min(len(x), L)] = x[:L]; r = N - L; y[L:] = x[:r]; return y
solo, cuerdas = bed("piano_cc0.ogg"), bed("piano_cuerdas_cc0.ogg")
mix = curve([(0, .1), (12.6, .1), (13.2, 1), (19.5, .75), (20.5, .1), (27.8, .15), (34.4, .35), (39.2, .7), (41.1, 1), (49, 1), (50, .1), (54.5, .35), (55.5, 1), (62, 1), (65, .2), (72.5, .15), (75, .7), (77, .6), (80.8, 1), (83, .9), (85, .1), (88.5, 0)])
niv = curve([(0, -1), (13, -1), (13.3, 2), (20, 0), (22.8, 0), (24.6, -4), (28, -1), (34.4, 0), (41.1, 3), (48.8, 3), (49.8, -3), (55.4, 2), (62, 2), (65, -1), (72, -2), (75, 2), (81, 3), (83.2, 0), (85, -2), (88.5, -2)])
musica = (solo * np.cos(mix * np.pi / 2) + cuerdas * np.sin(mix * np.pi / 2)) * 10 ** (niv / 20) * db(-3)
musica *= curve([(0, 0), (.8, 1), (86.2, 1), (88.4, 0)])

# --- Efectos: (segundo, archivo, nivel dB, opciones: v=velocidad, pan -1..1, rev=al revés, dur, fin=fundido) ---
E = []
def fx(t, f, g, **o): E.append((t, f, g, o))
# S01 hilo tenso, tirón, caja
fx(0, "viento", -36, dur=9.9, fin=1.5); fx(.55, "aire", -34, rev=1); fx(1.35, "golpe", -23, v=1.4, dur=2.2, fin=1); fx(1.4, "campanita", -33)
fx(2.0, "aire", -30, v=1.2); fx(3.1, "madera", -23); fx(3.3, "cerradura", -31)
# S02 reloj y pasos que se cruzan
fx(3.9, "tictac", -25, dur=4.55, fin=.15)
for i in range(10): fx(4.0 + i * .561, "paso1" if i % 2 else "paso2", -34, pan=-.4 + .08 * i)
fx(8.45, "campana", -25, v=.7); fx(8.5, "papel", -33, dur=.9, fin=.2)
# S03 latido en la mente y título
for t in (10.3, 12.1): fx(t, "latido", -27, v=1.5)
fx(12.15, "aire_largo", -30, rev=1, dur=1.05); fx(13.15, "golpe", -19, v=1.15); fx(13.6, "aire", -29, v=1.5)
# S04 balanza
fx(16.15, "metal", -29, v=.8, pan=.3); fx(16.7, "choque", -26, pan=.35)
for t in (17.95, 19.1): fx(t, "latido", -24, v=1.5, pan=.3)
# S05 fotos, barrido, recuerdos que se borran
for t, p in ((20.0, -.5), (20.75, 0), (21.5, .5)): fx(t, "foto", -25, pan=p, dur=.42, fin=.05)
fx(22.75, "aire", -27, v=.8, pan=-.3); fx(24.9, "viento", -33, dur=2.9, fin=1.2, off=6)
for t, p in ((25.2, -.5), (25.75, 0), (26.3, .5)): fx(t, "aire", -34, v=1.6, pan=p, rev=1)
# S06 se acercan; cristal
for k in range(1, 7): fx(28 + 2.7 * np.arcsin(k / 6) * 2 / np.pi, "paso1" if k % 2 else "paso2", -31, pan=-.35 if k % 2 else .35)
fx(30.35, "aire_largo", -33, rev=1, dur=1.05); fx(31.4, "vidrio", -25); fx(31.45, "magia", -36); fx(33.3, "vidrio", -31, v=.75)
# S07 anillo, fe, casa, tirón
fx(37.2, "campanita", -25, pan=-.4); fx(38.1, "gong", -27, v=.8); fx(39.25, "puerta", -26, pan=.4)
fx(41.05, "trueno", -20, dur=2.2, fin=.8); fx(41.15, "madera", -29, v=.7, pan=.4); fx(41.6, "loza", -33, pan=-.3)
# S08 se dan la vuelta
fx(43.35, "viento", -33, dur=6.2, fin=1.5, off=12); fx(45.05, "aire", -30, v=.9)
for k in range(1, 6): fx(45.15 + 2.1 * np.arccos(1 - 2 * k / 5) / np.pi, "paso1", -30, pan=-.2 - .1 * k); fx(45.3 + 2.0 * np.arccos(1 - 2 * k / 5) / np.pi, "paso2", -31, pan=.2 + .1 * k)
for t in (47.2, 48.3): fx(t, "latido", -23, v=1.6)
# S09 constelación
fx(50.0, "cristales", -37, dur=6.6, fin=1.5)
for i in range(9): fx(50.2 + i * .52, "campanita", -38 + i * .4, v=[1, 1.122, 1.26, 1.498, 1.682][i % 5], pan=[.1, .5, .3, .6][i % 4])
fx(54.4, "aire_largo", -30, rev=1, dur=1.05); fx(55.45, "magia", -27)
# S10 espejo
fx(58.6, "aire_largo", -31, rev=1, dur=1.05); fx(59.65, "magia", -28); fx(59.7, "cristales", -37, dur=5.2, fin=2)
fx(61.5, "aire", -31, v=.8)
for t in (63.1, 64.1): fx(t, "latido", -25, v=1.7)
# S11 lo que nunca pasó
fx(67.38, "choque", -23); fx(67.45, "trueno", -27, off=.8, dur=.7, fin=.2); fx(68.0, "aire", -26, v=1.7)
fx(69.4, "tictac", -28, dur=.65, fin=.05); fx(70.0, "aire", -26, v=1.7)
fx(70.85, "taza_rota", -22); fx(70.95, "loza", -29); fx(71.45, "aire", -26, v=1.7)
# S12 círculo incompleto
fx(72.55, "aire_largo", -33, dur=1.6, fin=.6); fx(74.1, "campana", -29); fx(75.0, "magia", -31)
# S13 luna, sombra, caja
fx(76.6, "grillos", -36, dur=11.5, fin=2.5); fx(80.8, "campanita", -29, v=.8); fx(81.0, "magia", -30)
fx(83.1, "trueno", -30, dur=2.6, fin=1); fx(85.0, "golpe", -23, v=1.1, dur=2.5, fin=1.5); fx(86.0, "aire", -31, v=1.1); fx(87.83, "madera", -23); fx(88.0, "cerradura", -31)

sfx = np.zeros((N + SR * 8, 2)); cache = {}
for t, f, g, o in E:
    if f not in cache: cache[f] = load(f"sfx/{f}.ogg").mean(1)
    x = cache[f][int(o.get("off", 0) * SR):]
    if v := o.get("v"): x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
    if o.get("rev"): x = x[::-1]
    if d := o.get("dur"): x = np.resize(x, int(d * SR)) if len(x) < d * SR and f in ("grillos", "cristales", "viento") else x[:int(d * SR)]
    x = x.copy(); n = min(len(x), int(o.get("fin", .02) * SR)); x[-n:] *= np.linspace(1, 0, n); n = min(len(x), 144); x[:n] *= np.linspace(0, 1, n)
    x *= db(g) / loud(x[:, None]); a = (o.get("pan", 0) + 1) * np.pi / 4; i = int(t * SR)
    sfx[i:i + len(x)] += x[:, None] * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2)
sfx = sfx[:N]
# sala común para que los efectos convivan con el piano
rng = np.random.default_rng(7); L = int(1.6 * SR); ir = rng.standard_normal((L, 2)) * np.exp(-np.arange(L) / SR * 4.2)[:, None]
ir = np.stack([smooth(ir[:, c], .12) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); M = 1 << int(np.ceil(np.log2(N + L)))
sfx += .3 * np.fft.irfft(np.fft.rfft(sfx, M, 0) * np.fft.rfft(ir, M, 0), M, 0)[:N]

env = smooth(np.abs(voz).max(1), 250); env = np.clip(env / db(-26), 0, 1); env = np.roll(smooth(env, 300), -int(.12 * SR))[:, None]
sfx *= 1 - .3 * env; musica *= 1 - .5 * env  # la voz siempre manda
total = voz + musica + sfx
rms = lambda x, m: 20 * np.log10(np.sqrt((x[m] ** 2).mean()) + 1e-9)
m = env[:, 0] > .8; print("dB con voz  → voz %.1f  música %.1f  efectos %.1f" % (rms(voz, m), rms(musica, m), rms(sfx, m)))
ff = lambda af, *o, inp: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, *o], input=inp, capture_output=True, check=True).stderr.decode()
raw = total.astype(np.float32).tobytes(); s = ff("loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-", inp=raw); j = json.loads(s[s.rindex("{"):s.rindex("}") + 1])
g = -14 - float(j["input_i"])
ff(f"volume={g:.2f}dB,alimiter=limit=0.82:attack=4:release=80:level=false", "-c:a", "pcm_s16le", P + "mezcla.wav", inp=raw)
if "--stems" in sys.argv: np.savez(sys.argv[-1], musica=musica[::8].astype(np.float32), sfx=sfx[::8].astype(np.float32), voz=voz[::8].astype(np.float32))
