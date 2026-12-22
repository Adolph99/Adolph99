"""Voz (si existe) + música + efectos → public/mezcla.wav (−14 LUFS). Los efectos se colocan por PALABRA, igual que las imágenes.
Uso: python3 tools/mezcla.py [--sin-musica]"""
import subprocess, json, os, re, sys, unicodedata, numpy as np
SR, P = 48000, "public/"
T = json.load(open("src/tiempos.json")); E = T["escenas"]; ids = list(E); fin = E[ids[-1]][-1][2]
DUR = np.ceil((fin + (.45 if "S13" in E else 2.2)) * 30) / 30; N = int(SR * DUR); HAY = T["voz"] and os.path.exists(P + "voz.wav")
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
m = load("musica.ogg"); m = fit(m / np.sqrt((m ** 2).mean()) * db(-20)); t = np.arange(N) / SR
if "--sin-musica" in sys.argv: m *= 0
m *= (np.clip(t / .25, 0, 1) * np.clip((DUR - t) / .8, 0, 1))[:, None]
F = []
def fx(t, f, g, **o): F.append((t, f, g, o))
def mar(a, b, g):
    t, i = a, 0
    while t < b - .5: fx(max(0, t), "ola1" if i % 2 else "ola2", g + (i % 3), v=.62 + .05 * (i % 4), pan=(-.4, .3, 0)[i % 3], ini=.7, fin=1.1, dur=min(4, b - t + .5)); t += 1.9; i += 1
# S01–S02: el barco, y la bajada
mar(0, ini("S03"), -25); a, b = cue("S01", "bajando"), tras("S01", "metros") - .25
fx(a - .3, "aire_largo", -25, v=.6, dur=b - a + .7, fin=.5, ini=.3); fx(b - .05, "golpe", -20, v=.55); fx(cue("S02", "mira"), "aire", -27, v=.7)
# S03: el hueco sobre el mapa
fx(ini("S03") - .1, "aire_largo", -23, v=.8, dur=1.6, fin=.6); fx(cue("S03", "gigante"), "explosion_lejos", -21, v=.6, dur=2.2, fin=1.2); fx(cue("S03", "india"), "campanita", -30); fx(cue("S03", "hueco", 1), "golpe", -20, v=.5); fx(cue("S03", "porque"), "aire_largo", -25, v=.6, dur=1.8, fin=.6)
# S04: tiza
for k, w in enumerate(("también", "enseñaron", "nivel", "mar", "igual", "todas")): fx(cue("S04", w), "paper_03" if k % 2 else "paper_01", -30, v=1.5 + .1 * k, dur=.4, fin=.15)
fx(cue("S04", "no") - .08, "paper_01", -23, v=1.3, dur=.3, fin=.1); fx(cue("S04", "no") + .1, "paper_01", -22, v=1.1, dur=.3, fin=.1); fx(cue("S04", "no"), "golpe", -21, v=.8)
fx(cue("S04", "no") + 2.5, "rumor", -22, dur=4.5, ini=.8, fin=1.6); fx(cue("S04", "no") + 2.6, "aire_largo", -23, v=.55, dur=2.4, fin=.9); fx(cue("S04", "no") + 4.1, "explosion_lejos", -20, v=.5, dur=2.4, fin=1.4)
# S05–S06: Panamá y las columnas de agua
fx(ini("S05"), "aire", -26, v=.8); fx(cue("S05", "panamá"), "golpe", -25, v=.8); fx(cue("S05", "pacífico"), "aire_largo", -26, v=.7, dur=1.4, fin=.6); fx(cue("S05", "veinte"), "campanita", -26); fx(cue("S05", "veinte") - .1, "splash_01", -29, v=.7)
for i in range(9): fx(cue("S06", "menos") - .2 + i * .07, "campanita", -38, v=1.5 + (i * 37 % 7) * .12, dur=.3, fin=.2, pan=(i % 5 - 2) / 3)
fx(cue("S06", "pesa"), "golpe", -23, v=.6); fx(cue("S06", "ocupa") + .1, "splash_01", -28, v=.6, fin=.6); fx(cue("S06", "espacio"), "magia", -30, dur=1.5, fin=.8)
# S07–S08: escala, gravedad y masa
fx(cue("S07", "hueco") - .4, "aire_largo", -24, v=.55, dur=1.6, fin=.6); fx(cue("S07", "cien") + .2, "golpe", -17, v=.45); fx(cue("S07", "gravedad") - .1, "explosion_lejos", -18, v=.5, dur=2.4, fin=1.4)
fx(cue("S08", "más") - .1, "rumor", -24, dur=2.6, ini=.3, fin=1); fx(cue("S08", "atrae"), "splash_01", -27, v=.55, fin=.6); fx(cue("S08", "donde", 1), "aire", -27, v=.7); fx(cue("S08", "hunde") - .2, "aire_largo", -25, v=.5, dur=1.4, fin=.6); fx(cue("S08", "falta"), "golpe", -18, v=.45)
# S09–S10: el Tetis
fx(ini("S09"), "aire_largo", -25, v=.7, dur=1.4, fin=.6); fx(cue("S09", "2023"), "golpe", -24, v=.7); fx(cue("S09", "conocer"), "rumor", -29, dur=3.2, ini=.3, fin=.6); fx(cue("S09", "existe", f=True) + .95, "golpe", -20, v=.5); fx(cue("S09", "tetis") - .45, "aire", -23, v=.9, rev=1); fx(cue("S09", "tetis"), "magia", -27, dur=1.6, fin=.9)
fx(ini("S10"), "rumor", -23, dur=ini("S11") - ini("S10"), ini=.5, fin=.6); fx(cue("S10", "hundió"), "explosion_lejos", -21, v=.5, dur=2, fin=1.2); fx(cue("S10", "subir"), "aire_largo", -23, v=.5, dur=2, fin=.6)
# S11–S13
mar(ini("S11"), ini("S12"), -27); fx(cue("S11", "rellena") + .1, "campanita", -27, v=1.3)
mar(ini("S12"), ini("S13") if "S13" in E else cue("S12", "eso"), -29); fx(cue("S12", "bajada"), "campanita", -29); fx(cue("S12", "gravedad"), "explosion_lejos", -23, v=.55, dur=2, fin=1.2)
if "S13" in E: mar(ini("S13"), DUR, -23); fx(cue("S13", "acuérdate") - .2, "aire", -26, v=.8)
else: mar(cue("S12", "eso"), DUR, -23); fx(cue("S12", "eso") - .1, "aire_largo", -25, v=.7, dur=1.5, fin=.6)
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
if HAY: env = smooth(np.abs(voz).max(1), 250); env = np.clip(env / db(-26), 0, 1); env = np.roll(smooth(env, 300), -int(.12 * SR))[:, None]; m *= db(-5) * (1 - .5 * env); sfx *= 1 - .45 * env
ff = lambda af, *o, inp: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, *o], input=inp, capture_output=True, check=True).stderr.decode()
raw = (voz + m + sfx).astype(np.float32).tobytes(); s = ff("loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-", inp=raw); j = json.loads(s[s.rindex("{"):s.rindex("}") + 1])
obj = -14 if HAY else -20
ff(f"volume={obj - float(j['input_i']):.2f}dB,alimiter=limit=0.82:attack=4:release=80:level=false", "-c:a", "pcm_s16le", P + "mezcla.wav", inp=raw)
print(f"{'con voz' if HAY else 'SIN voz (borrador)'} · {DUR:.2f} s · {len(F)} efectos")
