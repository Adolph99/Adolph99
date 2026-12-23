"""Voz + música + efectos → public/mezcla.wav (-14 LUFS). Los tiempos salen de src/palabras.json. Uso: python3 tools/mezcla.py"""
import subprocess, json, re, unicodedata, os, numpy as np
D = json.load(open("src/palabras.json")); W = D["palabras"]; SR, FIN = 48000, D["dur"] + 3.1; N = int(SR * FIN); P = "public/"
nm = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower())); G = [nm(w["w"]) for w in W]
def A(f, k=0):
    q = [nm(x) for x in f.split()]
    for i in range(len(G)):
        if G[i:i + len(q)] == q: return W[i + k]["t"]
    raise SystemExit("No está en el guion: " + f)
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda x: 10 ** (x / 20)
def smooth(x, ms): k = int(SR * ms / 1000); c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
def loud(x): w = SR // 10; e = np.convolve((x ** 2).mean(1), np.ones(w) / w, "same" if len(x) > w else "full"); return np.sqrt(e.max()) + 1e-9
voz = load("voz.wav", "highpass=f=70,acompressor=threshold=-24dB:ratio=2.4:attack=10:release=160:makeup=2.5"); voz = np.vstack([voz, np.zeros((max(0, N - len(voz)), 2))])[:N]
musica = np.zeros((N, 2))
def mu(f, off, a, b, g, fi, fo):
    x = load("musica/" + f); x = x / np.sqrt((x ** 2).mean()) * db(-20 + g); x = x[int(off * SR):int((off + b - a) * SR)].copy(); n = len(x); t = np.arange(n) / SR
    x *= np.sqrt(np.clip(t / fi, 0, 1) * np.clip((n / SR - t) / fo, 0, 1))[:, None]; i = int(a * SR); musica[i:i + n] += x[:N - i]
# tema de la serie (el mismo de las partes 1 y 2), entero desde su comienzo: su final cae con el de la voz
mu("tema.mp3", 0, 0, FIN, 0, .3, 1.1)
baja = np.interp(np.arange(N) / SR, *zip((0, 5), (8, 3), (14, 0), (A("Pero de noche solo"), 0), (A("Fui sola hasta"), -3.5), (A("Era Bruno"), -3.5), (A("Al día siguiente"), 0), (A("Puse las manos"), 0), (FIN, 1.5)))[:, None]; musica *= 10 ** (baja / 20)
E = []
def fx(t, f, g, **o): E.append((t, f, g, o))
def fondo(a, b, f, g, ini=.4, fin=.6, **o): fx(a, f, g, dur=b - a, ini=ini, fin=fin, **o)
arroyo = lambda a, b, g: fondo(a, b, "arroyo", g)
exec(open("tools/efectos.py").read())
sfx = np.zeros((N + SR * 12, 2)); cache = {}
rng = np.random.default_rng(5)
def sint(f):
    n = SR * 12; t = np.arange(n) / SR
    if f == "arroyo":   # agua corriente: ruido filtrado con burbujeo
        r = rng.standard_normal(n); x = smooth(r, .25) - smooth(r, 1.4); y = np.zeros(n)
        for _ in range(520):
            i = int(rng.uniform(0, n - 6000)); f0 = rng.uniform(420, 1500); m = np.arange(5000) / SR; y[i:i + 5000] += np.sin(2 * np.pi * (f0 * m + f0 * 2.2 * m * m)) * np.exp(-m * rng.uniform(40, 90)) * rng.uniform(.02, .12)
        return x * (.8 + .2 * np.sin(t * 1.3)) + y
    if f == "silbido":  # silbato de latón con vibrato
        n = int(.62 * SR); t = np.arange(n) / SR; fr = 2150 + 130 * np.clip(t / .08, 0, 1) + 26 * np.sin(2 * np.pi * 27 * t); ph = 2 * np.pi * np.cumsum(fr) / SR; a = np.clip(t / .03, 0, 1) * np.clip((.62 - t) / .16, 0, 1) * (.78 + .22 * np.sin(2 * np.pi * 27 * t)); r = rng.standard_normal(n); return a * (np.sin(ph) + .18 * np.sin(2 * ph) + .1 * (r - smooth(r, .3)))
    if f == "lima":     # pasadas de lima sobre metal
        n = int(.3 * SR); t = np.arange(n) / SR; r = rng.standard_normal(n); r = r - smooth(r, .12); return r * np.sin(np.pi * t / .3) ** 1.4 * (.7 + .3 * np.sign(np.sin(2 * np.pi * 210 * t)))
    if f == "fuego":
        n = SR * 8; r = rng.standard_normal(n); x = smooth(r, 1.2) * 1.4; 
        for _ in range(130): i = int(rng.uniform(0, n - 900)); m = np.arange(800); x[i:i + 800] += rng.standard_normal(800) * np.exp(-m / rng.uniform(40, 160)) * rng.uniform(.05, .5)
        return x
    if f == "hondo":    # la masa del muro que se mueve
        n = int(3.2 * SR); t = np.arange(n) / SR; r = smooth(rng.standard_normal(n), 6); r /= abs(r).max(); return (r * .8 + .5 * np.sin(2 * np.pi * 43 * t + 2 * r)) * np.sin(np.pi * np.clip(t / 3.2, 0, 1)) ** .7
    return load(f"sfx/{f}.ogg").mean(1)
for t, f, g, o in E:
    if f not in cache: cache[f] = sint(f)
    x = cache[f][int(o.get("off", 0) * SR):]
    if v := o.get("v"): x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
    if d := o.get("dur"): x = np.resize(x, int(d * SR)) if len(x) < d * SR else x[:int(d * SR)]
    if c := o.get("lp"): x = smooth(smooth(x, c), c)
    x = x.copy(); n = min(len(x), int(o.get("fin", .02) * SR)); x[-n:] *= np.linspace(1, 0, n); n = min(len(x), int(o.get("ini", .003) * SR)); x[:n] *= np.linspace(0, 1, n)
    x *= db(g) / loud(x[:, None]); a = (o.get("pan", 0) + 1) * np.pi / 4; i = int(t * SR); x = x[:max(0, len(sfx) - i)]; sfx[i:i + len(x)] += x[:, None] * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2)
sfx = sfx[:N]; L = int(1.8 * SR); ir = rng.standard_normal((L, 2)) * np.exp(-np.arange(L) / SR * 3.4)[:, None]; ir = np.stack([smooth(ir[:, c], .15) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); M = 1 << int(np.ceil(np.log2(N + L)))
sfx += .34 * np.fft.irfft(np.fft.rfft(sfx, M, 0) * np.fft.rfft(ir, M, 0), M, 0)[:N]
env = smooth(np.abs(voz).max(1), 250); env = np.clip(env / db(-26), 0, 1); env = np.roll(smooth(env, 300), -int(.12 * SR))[:, None]
sfx *= db(-3) * (1 - .55 * env); musica *= db(-3.5) * (1 - .52 * env)
fin = np.clip((FIN - .1 - np.arange(N) / SR) / 1.0, 0, 1)[:, None]; sfx *= fin; musica *= fin
rms = lambda x, m: 20 * np.log10(np.sqrt((x[m] ** 2).mean()) + 1e-9); v = env[:, 0] > .8
for a in range(0, int(FIN), 10): m = np.zeros(N, bool); m[a * SR:(a + 10) * SR] = True; w = m & v; print("%3d s  voz %.0f  música %.0f  efectos %.0f" % (a, rms(voz, w), rms(musica, w), rms(sfx, w)) if w.any() else a)
ff = lambda af, *o, inp: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, *o], input=inp, capture_output=True, check=True).stderr.decode()
raw = (voz + musica + sfx).astype(np.float32).tobytes(); s = ff("loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-", inp=raw); j = json.loads(s[s.rindex("{"):s.rindex("}") + 1])
ff(f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.77:attack=4:release=80:level=false", "-c:a", "pcm_s16le", P + "mezcla.wav", inp=raw)
