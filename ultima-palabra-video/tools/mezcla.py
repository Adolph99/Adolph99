"""Voz (con las pausas de src/tiempos.js) + música en dos tramos + ambiente → public/mezcla.wav (-14 LUFS). Uso: python3 tools/mezcla.py"""
import subprocess, json, re, numpy as np
SR = 48000; src = open("src/tiempos.js", encoding="utf8").read(); DUR = float(re.search(r"DUR = ([\d.]+)", src)[1]); N = int(SR * DUR); P = "public/"
VOZ = [tuple(map(float, m)) for m in re.findall(r"\[(\d+\.\d+), (\d+\.\d+), (\d+\.\d+), '", src)]
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda x: 10 ** (x / 20); T = np.arange(N) / SR
curva = lambda p: np.interp(T, [a for a, _ in p], [b for _, b in p])[:, None]
def filtro(x, lo=0, hi=1e9, orden=2):
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); g = 1 / np.sqrt(1 + (f / hi) ** (2 * orden)); g = g * (1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * orden)) if lo else 1); return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], n, axis=0)
def reverb(x, t60, hi, sem=1):
    r = np.random.default_rng(sem); n = int(SR * t60); ir = r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir = filtro(ir, 180, hi, 1); ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); L = len(x) + n; return np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)
def suma(dst, x, t, g=1.0):
    i = int(t * SR); x = x[: max(0, len(dst) - i)]; dst[i:i + len(x)] += x * g
# --- voz: cada frase se coloca en su nuevo instante
v0 = load("voz_original.wav", "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.8,acompressor=threshold=-24dB:ratio=3:attack=5:release=150:makeup=3"); voz = np.zeros((N, 2))
for a, b, c in VOZ:
    x = v0[int(a * SR):int(b * SR)].copy(); k = int(.02 * SR); r = np.linspace(0, 1, k)[:, None]; x[:k] *= r; x[-k:] *= r[::-1]; suma(voz, x, c)
rv = reverb(voz, 1.3, 5200)[:N]; voz = voz + rv * db(-19)
# --- música: compases de 4 s. Tramo 1 (desde el principio) hasta «diez pasos»; silencio; tramo 2 entra cuando la ve; empalme al final natural de la pieza
m = load("i_want_to_go_home_cc0.ogg"); mus = np.zeros((N, 2))
def tramo(ini, dur, t, ent, sal):
    x = m[int(ini * SR):int((ini + dur) * SR)].copy(); e, s = int(ent * SR), int(sal * SR); x[:e] *= np.sin(np.linspace(0, np.pi / 2, e))[:, None]; x[-s:] *= np.cos(np.linspace(0, np.pi / 2, s))[:, None]; suma(mus, x, t)
tramo(1.00, 40.5, 0.0, .05, 2.1)
tramo(121.27, 12.10, 42.67, .02, .10); tramo(181.32 - .05, DUR - 54.67, 54.67, .10, 2.2)
nivel = curva([(0, -17), (3.6, -17), (4.2, -19.5), (29.3, -18.5), (30, -17.5), (33, -17), (36, -18.5), (39.4, -18), (42.6, -15.5), (43.6, -16.5), (47, -17.5), (49.4, -16.5), (51.6, -15), (52.8, -14.5), (53.4, -16.5), (56, -15), (57.6, -13), (DUR, -12.5)])
mus /= np.sqrt((mus[mus[:, 0] != 0] ** 2).mean()) / .16; mus *= db(nivel)*1.9
env = np.abs(voz).max(1); k = int(.25 * SR); c = np.cumsum(np.r_[np.zeros(k), env]); env = (c[k:] - c[:-k]) / k; mus *= (1 - .40 * np.clip(env / .05, 0, 1))[:, None]
mus += reverb(mus, 2.6, 4200, 3)[:N] * db(-15)
# --- ambiente y efectos
amb = np.zeros((N, 2)); ll = load("sfx/lluvia.ogg"); ll = np.resize(ll, (N, 2)) if len(ll) < N else ll[:N]; ll = ll / np.sqrt((ll ** 2).mean())
fuera = curva([(0, 0), (1, 1), (23.4, 1), (23.6, 0), (29.45, 0), (29.7, 1), (39.6, 1), (40.6, 1.5), (42.6, 1.4), (43.2, .9), (54.5, .9), (54.7, 0), (DUR, 0)]); dentro = curva([(0, 0), (23.45, 0), (23.65, 1), (29.4, 1), (29.6, 0), (54.55, 0), (54.8, 1), (60.6, 1), (62.6, 0), (DUR, 0)])
amb += filtro(ll, 250, 6500) * fuera * db(-43) + filtro(ll, 60, 700) * dentro * db(-39)
r = np.random.default_rng(5); mo = filtro(r.standard_normal((N, 2)), 38, 110); mo /= np.sqrt((mo ** 2).mean()); amb += mo * (1 + .25 * np.sin(2 * np.pi * .7 * T))[:, None] * curva([(0, 0), (54.5, 0), (55, 1), (60.6, 1), (62.4, 0), (DUR, 0)]) * db(-37)
fx = np.zeros((N + 4 * SR, 2))
def ef(f, t, g, vel=1, pan=0, lo=0, hi=1e9):
    x = load(f"sfx/{f}.ogg").mean(1); x = x / (np.abs(x).max() + 1e-9)
    if vel != 1: x = np.interp(np.arange(0, len(x) - 1, vel), np.arange(len(x)), x)
    y = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1); suma(fx, filtro(y, lo, hi) if lo or hi < 1e9 else y, t, db(g))
PASOS = json.load(open("tools/pasos.json"))
for i, t in enumerate(PASOS): ef("paso1" if i % 2 else "paso2", t, -17 if 36.3 < t < 37.8 else -23 if t > 37.8 else -28 + 4 * (t - 33.2) / 3.2, .92, .1 if i % 2 else -.1, 60, 5000)
for t, g in ((40.45, -13), (41.45, -11)): ef("latido", t, g, 1.0)
ef("papel", 16.5, -37, .8, 0, 0, 3000); ef("papel", 30.0, -34, .7, 0, 0, 2500)
def vib(t, g):  # vibración del teléfono
    n = int(.42 * SR); u = np.arange(n) / SR; x = (np.sin(2 * np.pi * 172 * u) + .4 * np.sin(2 * np.pi * 344 * u)) * np.minimum(1, np.minimum(u / .03, (.42 - u) / .05)); suma(fx, np.stack([x, x], 1), t, db(g))
vib(55.45, -27); vib(58.68, -26); ef("campanita", 58.70, -30)
fx = fx[:N]; fx += reverb(fx, 1.4, 4000, 7)[:N] * db(-14)
y = voz + mus + amb + fx; y *= curva([(0, 0), (.4, 1), (DUR - 1.2, 1), (DUR, 0)])
def guarda(x, f): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", f], input=x.astype(np.float32).tobytes(), check=True)
def lufs(f): e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+)", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])
guarda(y * .5, "out/pre.wav"); g = db(-14 - lufs("out/pre.wav")[0]) * .5; y = y * g; a = np.abs(y).max(1); lim = db(-1.5); w = int(.004 * SR); pk = np.max(np.lib.stride_tricks.sliding_window_view(np.pad(a, (w, w)), 2 * w + 1)[:: 1], 1) if a.max() > lim else a; gr = np.minimum(1, lim / np.maximum(pk, 1e-9)); h = np.hanning(2 * w + 1); gr = np.convolve(np.pad(gr, (w, w), "edge"), h / h.sum(), "valid"); y *= gr[:, None]
guarda(y, P + "mezcla.wav"); print("LUFS, pico:", lufs(P + "mezcla.wav"), "limitación máx (dB): %.1f" % (20 * np.log10(gr.min())))
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for a, b in ((0, 3.8), (4, 6), (11.6, 13), (24, 26), (30, 31.6), (36.6, 39), (40.2, 41.5), (43.8, 46.5), (51, 52), (53, 56), (58.7, 61)): print(a, b, "voz %.0f música %.0f amb %.0f fx %.0f" % tuple(rms(q * g, a, b) for q in (voz, mus, amb, fx)))
