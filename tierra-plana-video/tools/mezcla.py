"""Voz (si existe) + música + efectos → public/mezcla.wav (−14 LUFS). Los efectos se colocan por PALABRA, igual que las imágenes.
Uso: python3 tools/mezcla.py [--sin-musica|--musica-b]"""
import subprocess, json, os, re, sys, unicodedata, numpy as np
SR, P = 48000, "public/"
T = json.load(open("src/tiempos.json")); E = T["escenas"]; ids = list(E); fin = E[ids[-1]][-1][2]
DUR = np.ceil((fin + 1.3) * 30) / 30; N = int(SR * DUR); HAY = T["voz"] and os.path.exists(P + "voz.wav")
norm = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()))
def cue(s, w, n=0, f=False): m = [x for x in E[s] if norm(x[0]) == norm(w)][n]; return m[2 if f else 1]
ini = lambda s: 0 if s == ids[0] else max(E[ids[ids.index(s) - 1]][-1][2] + .04, E[s][0][1] - .16)
def tras(s, w, n=0): f = cue(s, w, n, True); return next((x[1] for i in ids for x in E[i] if x[1] >= f - .03), DUR)  # fin de la pausa
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
db = lambda x: 10 ** (x / 20)
def smooth(x, ms): k = int(SR * ms / 1000); c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
def pico(x): w = SR // 10; e = np.convolve((x ** 2).mean(1), np.ones(w) / w, "same" if len(x) > w else "full"); return np.sqrt(e.max()) + 1e-9
fit = lambda x: np.vstack([x, np.zeros((max(0, N - len(x)), 2))])[:N]
voz = fit(load("voz.wav", "highpass=f=70,acompressor=threshold=-24dB:ratio=2.4:attack=10:release=160:makeup=2.5")) if HAY else np.zeros((N, 2))
# Música: la entrada del bajo (GOLPE, segundos dentro del tema) cae justo cuando el disco se hunde.
# El tema es más corto que el vídeo: al acabarse vuelve atrás con un fundido de 2 s, buscando el punto que mejor encaja en ritmo y armonía.
MUS, GOLPE = ("musica_b.ogg", 27.47) if "--musica-b" in sys.argv else ("musica.ogg", 34.42)
def alargar(m, falta, xf=2.0):
    if falta <= 0: return m
    X = int(xf * SR); h = 1200; fin_ = len(m) - int(1.5 * SR); a = fin_ - X; mono = m.mean(1); W = np.hanning(4096)
    esp = lambda i: np.log1p(40 * np.abs(np.fft.rfft(mono[i:i + 4096] * W))[4:500])
    ref = np.array([esp(a + k * h) for k in range(0, X // h)]); S = np.array([esp(i) for i in range(0, a, h)]); n = len(ref); lim = (a - int((falta + 3) * SR)) // h
    d = [((S[i:i + n] - ref) ** 2).mean() for i in range(int(12 * SR) // h, lim)]; i = (int(np.argmin(d)) + int(12 * SR) // h) * h; k = np.linspace(0, np.pi / 2, X)[:, None]
    print(f"música: a los {a / SR:.1f} s del tema vuelve a {i / SR:.1f} s (parecido: mejor que el {100 * np.mean(np.array(d) >= min(d)):.0f} % · {min(d) / np.median(d):.2f} de la mediana)")
    return np.vstack([m[:a], m[a:a + X] * np.cos(k) + m[i:i + X] * np.sin(k), m[i + X:]])
m = load(MUS, "equalizer=f=2200:t=q:w=0.9:g=-3.5"); q = int((GOLPE - (cue("S09", "mismo") + .3)) * SR); m = alargar(m, DUR - (len(m) - q) / SR + 2); m = fit(m[q:] if q >= 0 else np.vstack([np.zeros((-q, 2)), m])); m = m / np.sqrt((m ** 2).mean()) * db(-20); t = np.arange(N) / SR
if "--sin-musica" in sys.argv: m *= 0
m *= (np.clip(t / .25, 0, 1) * np.clip((DUR - t) / .8, 0, 1))[:, None]
F = []
def fx(t, f, g, **o): F.append((t, f, g, o))
# Sin olas ni soplidos de aire: lo pidió el usuario en otros vídeos.
B = cue("S09", "mismo") + .3  # el hundimiento
fx(cue("S00", "plana") + .6, "golpe", -17, v=.5); fx(cue("S00", "muerto"), "golpe", -20, v=.4)
fx(cue("S01", "peor"), "golpe", -20, v=.4)
fx(cue("S02", "aplastar") + 2.2, "golpe", -20, v=.5); fx(cue("S02", "Polo"), "campanita", -30); fx(cue("S02", "Antártida"), "campanita", -31, v=.9)
fx(cue("S03", "abajo"), "golpe", -23, v=.6); fx(cue("S03", "masa"), "campanita", -30)
for w, v in (("Bogotá", 1.), ("Buenos", 1.12), ("Ushuaia", 1.25)): fx(cue("S04", w), "campanita", -29, v=v)
fx(cue("S06", "oceanos"), "rumor", -26, dur=4.2, ini=1, fin=1.6); fx(cue("S06", "cien"), "golpe", -20, v=.45); fx(cue("S06", "once"), "campanita", -29, v=1.2)
fx(cue("S07", "respirar"), "golpe", -23, v=.4)
fx(cue("S08", "grande"), "rumor", -25, dur=4.2, ini=1.5, fin=.8)
fx(cue("S09", "bordes"), "rumor", -21, dur=B - cue("S09", "bordes"), ini=3.4, fin=.1); fx(B - .05, "explosion_lejos", -9, v=.6, fin=1.5); fx(B, "golpe", -13, v=.35)
fx(cue("S10", "bola"), "campanita", -29, v=.8); fx(cue("S11", "Perú") + .1, "campanita", -30)
fx(cue("S12", "aplastaras") + .3, "golpe", -18, v=.5); fx(cue("S12", "volvería") + .15, "golpe", -19, v=.8)
sfx = np.zeros((N + SR * 6, 2)); cache = {}
for t0, f, g, o in F:
    if f not in cache: cache[f] = load(f"sfx/{f}.ogg").mean(1)
    x = cache[f]
    if v := o.get("v"): x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
    if o.get("rev"): x = x[::-1]
    if d := o.get("dur"): x = np.resize(x, int(d * SR)) if f == "rumor" and len(x) < d * SR else x[:int(d * SR)]
    x = x.copy(); k = min(len(x), int(o.get("fin", .05) * SR)); x[-k:] *= np.linspace(1, 0, k); k = min(len(x), int(o.get("ini", .004) * SR)); x[:k] *= np.linspace(0, 1, k)
    x *= db(g) / pico(x[:, None]); a = (o.get("pan", 0) + 1) * np.pi / 4; i = int(max(0, t0) * SR); x = x[:len(sfx) - i]; sfx[i:i + len(x)] += x[:, None] * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2)
sfx = sfx[:N]; sfx *= np.clip((DUR - t) / .25, 0, 1)[:, None]
if HAY: env = smooth(np.abs(voz).max(1), 250); env = np.clip(env / db(-26), 0, 1); env = np.roll(smooth(env, 300), -int(.12 * SR))[:, None]; m *= db(-11) * (1 - .62 * env); sfx *= 1 - .45 * env
ff = lambda af, *o, inp: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, *o], input=inp, capture_output=True, check=True).stderr.decode()
raw = (voz + m + sfx).astype(np.float32).tobytes(); s = ff("loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-", inp=raw); j = json.loads(s[s.rindex("{"):s.rindex("}") + 1])
obj = -14 if HAY else -20
ff(f"volume={obj - float(j['input_i']):.2f}dB,alimiter=limit=0.82:attack=4:release=80:level=false", "-c:a", "pcm_s16le", P + "mezcla.wav", inp=raw)
print(f"{'con voz' if HAY else 'SIN voz (borrador)'} · {DUR:.2f} s · {len(F)} efectos")
if HAY: q = env[:, 0] > .9; r = lambda x, k: 10 * np.log10((x[k] ** 2).mean() + 1e-12); print(f"voz sobre música: {r(voz, q) - r(m, q):.1f} dB · música en pausas frente a la voz: {r(m, env[:, 0] < .3) - r(voz, q):.1f} dB")
