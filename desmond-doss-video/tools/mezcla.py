"""Voz + música por actos + efectos → public/mezcla.wav (-14 LUFS). Uso: python3 tools/mezcla.py"""
import subprocess, json, numpy as np
SR, DUR = 48000, 118.6; N = int(SR * DUR); P = "public/"
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda x: 10 ** (x / 20)
def loud(x): w = SR // 10; e = np.convolve((x ** 2).mean(1), np.ones(w) / w, "same" if len(x) > w else "full"); return np.sqrt(e.max()) + 1e-9
curve = lambda pts: np.interp(np.arange(N) / SR, [p[0] for p in pts], [p[1] for p in pts])[:, None]
def smooth(x, ms): k = int(SR * ms / 1000); c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
voz = load("voz.wav", "highpass=f=70,acompressor=threshold=-24dB:ratio=2.4:attack=10:release=160:makeup=2.5"); voz = np.vstack([voz, np.zeros((max(0, N - len(voz)), 2))])[:N]
# ---------- música: (archivo, desde s del archivo, entra, sale, dB, fundido entrada, fundido salida) ----------
musica = np.zeros((N, 2)); mus = {}
def mu(f, off, a, b, g, fi=.6, fo=1.2):
    if f not in mus: x = load(f + ".ogg"); mus[f] = x / np.sqrt((x ** 2).mean()) * db(-20)
    x = mus[f][int(off * SR):int((off + b - a) * SR)].copy(); n = len(x); t = np.arange(n) / SR; x *= (np.clip(t / max(fi, .01), 0, 1) * np.clip((n / SR - t) / max(fo, .01), 0, 1))[:, None] * db(g); i = int(a * SR); musica[i:i + n] += x[:N - i]
mu("leyenda", 46.0, 0, 8.3, 0, .02, 1.0)               # gancho: épica a corte
mu("memorias", .3, 8.0, 26.6, 0, .6, 1.2)             # el juramento y las burlas
mu("batalla", 51.94, 26.3, 43.95, 1, .8, .35)         # Okinawa: el clímax (59,8) cae en «la cima estalla» (34,06)
mu("resistir", 8, 46.35, 53.8, -3, .05, 1.2)          # corre al humo
mu("heroe", 133.4, 53.4, 76.2, .5, 1.2, 1.6)          # la oración… y en 61,06 («Y vuelve») estalla el tema (141,06)
mu("memorias", 26, 75.4, 81.4, -2, 1.2, 1.2)          # el capitán
mu("batalla", 14, 80.2, 85.05, 2, .8, .05)            # la granada, corte seco
mu("lamento", 0.4, 86.3, 100.6, -2, .8, 1.6)          # la camilla, la culata
mu("batalla", 56.0, 99.4, 104.2, -2, 1.2, .9)         # los trescientos metros
mu("leyenda", 0, 103.7, 112.75, -1.5, .4, .45)        # Casa Blanca
mu("heroe", 143.95, 113.92, 118.6, 2, .01, 1.7)       # el nombre
# ---------- efectos ----------
E = []
def fx(t, f, g, **o): E.append((t, f, g, o))
def rafaga(a, b, g, pan=0, cad=0, k=[0]):  # ráfagas reales encadenadas, con su cola
    t = a
    while t < b - .15: i = k[0] = k[0] % 5 + 1; fx(t, f"metralla{i}", g + 3, v=.94 + (k[0] * 7 % 5) * .03, pan=pan, dur=min(2.6, b - t + .9), fin=.8); t += (1.35, 1.25, .8, 1.3, 1.8)[i - 1] + .15
def tiros(a, b, g, n, pan=.5):  # fusiles sueltos: Arisaka y M1917
    for i in range(n): fx(a + (b - a) * (i + .3 * (i * 37 % 3)) / n, "arisaka" if i % 3 else "m1917", g - i % 3 * 2, v=.95 + (i * 29 % 5) * .025, pan=pan * (-1) ** i, dur=2.4, fin=1.2)
def frente(a, b, g, off=0): fx(a, "frente", g, off=off, dur=b - a, fin=min(.9, (b - a) / 3), ini=.25)
def mar(a, b, g):
    t, i = a, 0
    while t < b: fx(t, "ola1" if i % 2 else "ola2", g + (i % 3) * 1.5, v=.8 + .06 * (i % 4), pan=(-.4, .3, 0)[i % 3], fin=1, ini=.6); t += 2.1; i += 1
def lejos(a, b, g, paso=1.1):
    t, i = a, 0
    while t < b: fx(t, "bomba_lejos2" if i % 2 else "bomba_lejos", g + (i * 7 % 5), v=.7 + (i * 31 % 7) * .07, pan=((i * 53) % 13 - 6) / 7); t += paso * (.6 + (i * 29 % 10) / 11); i += 1
def pasos(a, b, n, g, pan=0):
    for i in range(n): fx(a + (b - a) * i / n, "paso1" if i % 2 else "paso2", g, pan=pan)
exec(open("tools/efectos.py").read())
sfx = np.zeros((N + SR * 10, 2)); cache = {}
for t, f, g, o in E:
    if f not in cache: cache[f] = load(f"sfx/{f}.ogg").mean(1)
    x = cache[f][int(o.get("off", 0) * SR):]
    if v := o.get("v"): x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
    if o.get("rev"): x = x[::-1]
    if d := o.get("dur"): x = np.resize(x, int(d * SR)) if len(x) < d * SR and f in ("grillos", "cristales", "viento", "pajaros", "rumor", "lluvia", "tela") else x[:int(d * SR)]
    x = x.copy(); n = min(len(x), int(o.get("fin", .02) * SR)); x[-n:] *= np.linspace(1, 0, n); n = min(len(x), int(o.get("ini", .003) * SR)); x[:n] *= np.linspace(0, 1, n)
    x *= db(g) / loud(x[:, None]); a = (o.get("pan", 0) + 1) * np.pi / 4; i = int(t * SR); x = x[:max(0, len(sfx) - i)]
    sfx[i:i + len(x)] += x[:, None] * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2)
sfx = sfx[:N]; rng = np.random.default_rng(7); L = int(1.8 * SR); ir = rng.standard_normal((L, 2)) * np.exp(-np.arange(L) / SR * 3.6)[:, None]
ir = np.stack([smooth(ir[:, c], .15) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); M = 1 << int(np.ceil(np.log2(N + L)))
sfx += .3 * np.fft.irfft(np.fft.rfft(sfx, M, 0) * np.fft.rfft(ir, M, 0), M, 0)[:N]
env = smooth(np.abs(voz).max(1), 250); env = np.clip(env / db(-26), 0, 1); env = np.roll(smooth(env, 300), -int(.12 * SR))[:, None]
aire = curve([(0, 0), (43.8, 0), (44.1, -7), (45.2, -7), (45.35, 0), (56.4, 0), (57.0, -3), (60.2, -3), (60.9, 0), (112.4, 0), (112.7, -6), (113.85, -6), (113.92, 0), (119, 0)]); sfx *= 10 ** (aire / 20); musica *= 10 ** (aire / 20)
hueco = np.zeros(N)
for a, b in ((34.06, 34.96), (62.21, 62.8), (63.56, 64.32), (65.06, 65.67), (67.92, 68.5), (61.06, 61.42)): hueco[int((a - .02) * SR):int((b + .03) * SR)] = 1  # frases cortas en plena batalla: se aparta todo
hueco = smooth(hueco, 60)[:, None]; sfx *= 1 - .55 * hueco; musica *= 1 - .3 * hueco; voz = voz * (1 + .25 * hueco)
sfx *= db(-3.5) * (1 - .78 * env); musica *= db(-4.5) * (1 - .6 * env)
rms = lambda x, m: 20 * np.log10(np.sqrt((x[m] ** 2).mean()) + 1e-9); v = env[:, 0] > .8
print("con voz: voz %.1f música %.1f efectos %.1f" % (rms(voz, v), rms(musica, v), rms(sfx, v)))
for a in range(0, 118, 10): m = np.zeros(N, bool); m[a * SR:(a + 10) * SR] = True; w = m & v; print("%3d-%3d  voz %.0f  música %.0f  efectos %.0f" % (a, a + 10, rms(voz, w), rms(musica, w), rms(sfx, w)))
ff = lambda af, *o, inp: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, *o], input=inp, capture_output=True, check=True).stderr.decode()
raw = (voz + musica + sfx).astype(np.float32).tobytes(); s = ff("loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-", inp=raw); j = json.loads(s[s.rindex("{"):s.rindex("}") + 1])
ff(f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.82:attack=4:release=80:level=false", "-c:a", "pcm_s16le", P + "mezcla.wav", inp=raw)
