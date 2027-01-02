"""Voz (colocada según src/tiempos.js) + música + ambiente y efectos → public/mezcla.wav (-14 LUFS). Uso: python3 tools/mezcla.py
La voz ya colocada (public/voz.wav) sale de voz/corta.py."""
import subprocess, json, re, numpy as np
SR = 48000; src = open("src/tiempos.js", encoding="utf8").read(); DUR = float(re.search(r"DUR = ([\d.]+)", src)[1]); N = int(SR * DUR); P = "public/"
PL = [float(t) for t in re.findall(r"\['[A-R]', ([\d.]+)\]", src)] + [DUR]; BASE = [0, 4.15, 5.85, 9.4, 11.95, 15.1, 17.2, 20.5, 23.3, 26.6, 32.75, 37.0, 39.5, 42.9, 45.35, 49.5, 53.1, 55.9, 59]; M = lambda t: float(np.interp(t, BASE, PL)) # los efectos están escritos sobre el primer montaje y siguen a los planos
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda x: 10 ** (x / 20); T = np.arange(N) / SR; rng = np.random.default_rng(4)
curva = lambda p, f=lambda t: t: np.interp(T, [f(a) for a, _ in p], [b for _, b in p])[:, None]
def filtro(x, lo=0, hi=1e9, o=2):
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); g = 1 / np.sqrt(1 + (f / hi) ** (2 * o)); g = g * (1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * o)) if lo else 1); return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], n, axis=0)
def reverb(x, t60, hi, sem=1):
    r = np.random.default_rng(sem); n = int(SR * t60); ir = r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir = filtro(ir, 180, hi, 1); ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); L = len(x) + n; return np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)
def suma(d, x, t, g=1.0): i = int(t * SR); x = x[: max(0, len(d) - i)]; d[i:i + len(x)] += x * g
norm = lambda x: x / np.sqrt((x ** 2).mean())
# voz
voz = load("voz.wav", "highpass=f=70,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-26dB:ratio=3.5:attack=3:release=120:makeup=3"); voz = np.pad(voz, ((0, max(0, N - len(voz))), (0, 0)))[:N]
voz += reverb(voz, 1.1, 5200)[:N] * db(-21)
# música: entera, con nivel fijo muy por debajo de la voz; sube solo en las pausas largas y al final
CFG = json.load(open("tools/musica.json")); m = load(CFG["archivo"]); mus = np.zeros((N, 2))
for ini, dur, t, ent, sal in CFG["tramos"]:
    x = m[int(ini * SR):int((ini + dur) * SR)].copy(); e, s = int(ent * SR), int(sal * SR); x[:e] *= np.sin(np.linspace(0, np.pi / 2, e))[:, None]; x[-s:] *= np.cos(np.linspace(0, np.pi / 2, s))[:, None]; suma(mus, x, t)
vr = np.sqrt((voz[np.abs(voz).max(1) > .01] ** 2).mean()); mus = mus / np.sqrt((mus[int(SR):int(50 * SR)] ** 2).mean()) * vr * db(-17) * curva([(t, db(g)) for t, g in CFG["nivel"]]); mus += reverb(mus, 2.2, 4200, 3)[:N] * db(-16)
# ambiente y efectos (sintetizados salvo el papel)
fx = np.zeros((N + 3 * SR, 2)); amb = np.zeros((N, 2)); ru = norm(rng.standard_normal((N, 2)))
def esc(t0, t1, g): # lápiz sobre papel: soplos cortos de ruido agudo
    t, t1 = M(t0), M(t1)
    while t < t1:
        d = rng.uniform(.06, .17); n = int(d * SR); x = norm(filtro(rng.standard_normal((n, 2)), 1900, 6200)) * (np.sin(np.pi * np.linspace(0, 1, n)) ** .7)[:, None]; suma(fx, x * rng.uniform(.5, 1), t, db(g)); t += d + rng.uniform(.02, .10)
esc(.1, 4.1, -50); esc(4.2, 5.65, -44); esc(39.6, 42.7, -44); esc(42.95, 44.6, -50); esc(53.1, 54.85, -44)
grillo = np.sin(2 * np.pi * 4300 * T) * (np.sin(2 * np.pi * 17 * T) > 0) * ((T * 1.25) % 1 < .42); noc = curva([(0, 1), (5.75, 1), (5.95, 0), (39.4, 0), (39.6, 1), (45.25, 1), (45.45, 0), (49.4, 0), (49.7, 1), (59, 1)], M); amb += filtro(grillo[:, None] * np.array([1, .6]), 2000, 6000) * noc * db(-56)
amb += filtro(ru, 90, 900) * db(-52) * curva([(0, 0), (9.3, 0), (9.5, 1), (15, 1), (15.2, 0), (17.1, 0), (17.3, 1), (20.4, 1), (20.6, 0), (59, 0)], M)
dia = curva([(0, 0), (5.75, 0), (6, 1), (9.3, 1), (9.5, 0), (15, 0), (15.3, .8), (17.1, .4), (17.3, 0), (20.4, 0), (20.7, .7), (39.4, .5), (39.6, 0), (45.3, 0), (45.5, .5), (49.4, .5), (49.6, 0), (59, 0)], M); amb += filtro(ru[::-1], 300, 2600) * db(-58) * dia
def pio(t, f, g, p): n = int(.11 * SR); u = np.arange(n) / SR; x = np.sin(2 * np.pi * (f * u + 2600 * u * u * (1 if p > 0 else -1))) * np.sin(np.pi * u / .11) ** 2; suma(fx, np.stack([x * (1 - p) / 2, x * (1 + p) / 2], 1), M(t), db(g))
for t, f, p in ((6.4, 3300, .5), (6.58, 3500, .5), (6.78, 3200, .5), (8.3, 2900, -.6), (8.46, 3000, -.6), (21.0, 3000, .4), (21.2, 2850, .4), (27.9, 3100, -.5), (47.9, 2900, .5), (48.1, 2800, .5)): pio(t, f, -41, p)
def cruj(t, g, f=170): # madera del balance
    n = int(.34 * SR); u = np.linspace(0, 1, n); k = np.cumsum(f * (1 + .5 * u + .06 * rng.standard_normal(n))) / SR; x = (np.sin(2 * np.pi * k) + .5 * np.sin(2 * np.pi * 2.7 * k)) * np.sin(np.pi * u) ** 2 * (np.sin(2 * np.pi * 31 * u) > -.2); x = filtro(np.stack([x, x], 1), 120, 1500); suma(fx, x / np.abs(x).max(), M(t), db(g))
for t in (6.9, 8.55): cruj(t, -37)
for t in (56.9, 58.0): cruj(t, -35, 150)
def toque(t, g): n = int(.05 * SR); u = np.arange(n) / SR; x = np.sin(2 * np.pi * 900 * u) * np.exp(-u * 110); suma(fx, np.stack([x, x], 1), M(t), db(g))
toque(14.72, -27); toque(17.3, -30); toque(19.85, -30)
def papel(t, g, vel=1.0): x = load("sfx/papel.ogg").mean(1); x = x / np.abs(x).max(); x = np.interp(np.arange(0, len(x) - 1, vel), np.arange(len(x)), x); suma(fx, filtro(np.stack([x, x], 1), 200, 7000), M(t), db(g))
papel(24.6, -29, .9); papel(26.62, -27, .85); papel(32.85, -23, .85); papel(35.05, -23, .8); papel(37.0, -30, .9)
fx = fx[:N]; fx += reverb(fx, 1.0, 4500, 7)[:N] * db(-15)
import sys; SINM = 'sin-musica' in sys.argv; SAL = 'out/sin-musica.wav' if SINM else P + 'mezcla.wav' # sin-musica: para poner la canción dentro de Instagram o TikTok
y = voz + (0 if SINM else mus) + amb + fx; y *= curva([(0, 0), (.15, 1), (DUR - 1.0, 1), (DUR - .05, 0), (DUR, 0)])
def guarda(x, f): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", f], input=x.astype(np.float32).tobytes(), check=True)
def lufs(f): e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+)", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])
guarda(y * .5, "out/pre.wav"); g = db(-14 - lufs("out/pre.wav")[0]) * .5; y = y * g; a = np.abs(y).max(1); lim = db(-2.3); w = int(.004 * SR)
from scipy.ndimage import maximum_filter1d
pk = maximum_filter1d(a, 2 * w + 1); gr = np.minimum(1, lim / np.maximum(pk, 1e-9)); h = np.hanning(2 * w + 1); gr = np.convolve(np.pad(gr, (w, w), "edge"), h / h.sum(), "valid"); y *= gr[:, None]
guarda(y, SAL); print("LUFS, pico:", lufs(SAL), "limitación máx (dB): %.1f" % (20 * np.log10(gr.min())))
rms = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for a, b in ((.5, 3.5), (4.4, 5.3), (6.2, 9), (12.2, 14.5), (16.7, 17.3), (24, 26), (39.7, 42.5), (50, 52.5), (56.5, 58)): print(a, b, "voz %.0f música %.0f amb %.0f fx %.0f" % tuple(rms(q * g, a, b) for q in (voz, mus, amb, fx)))
