"""Música + ambiente + efectos (y la voz, si existe public/voz.wav ya montada) → public/mezcla.wav. Uso: python3 tools/mezcla.py"""
import subprocess, re, os, numpy as np
SR = 48000; src = open("src/tiempos.js", encoding="utf8").read(); K = float(re.search(r"K = ([\d.]+)", src)[1]); FIN = float(re.search(r"FIN = ([\d.]+)", src)[1]); DUR = round(FIN * K * 30) / 30; N = int(SR * DUR); P = "public/"
PL = {i: float(a) * K for i, a in re.findall(r"\['(\w+)', ([\d.]+)\]", src)}; orden = list(PL); fin = {i: (PL[orden[j + 1]] if j + 1 < len(orden) else DUR) for j, i in enumerate(orden)}
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", P + f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda x: 10 ** (x / 20); T = np.arange(N) / SR; rng = np.random.default_rng(4)
curva = lambda p: np.interp(T, [a for a, _ in p], [b for _, b in p])[:, None]
def filtro(x, lo=0, hi=1e9, o=2):
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); g = 1 / np.sqrt(1 + (f / hi) ** (2 * o)); g = g / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * o)); return np.fft.irfft(np.fft.rfft(x, axis=0) * (g[:, None] if x.ndim > 1 else g), n, axis=0)
def reverb(x, t60, hi, sem=1):
    r = np.random.default_rng(sem); n = int(SR * t60); ir = filtro(r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None], 180, hi, 1); ir[: int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); L = len(x) + n; return np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)
def suma(d, x, t, g=1.0):
    i = int(t * SR); x = x[: max(0, len(d) - i)]; d[i:i + len(x)] += x * g
def dentro(*ids, ent=.25, sal=.25):
    """Envolvente 0–1 que vale 1 mientras duran esos planos."""
    e = np.zeros(N)
    for i in ids: e = np.maximum(e, np.clip(np.minimum((T - PL[i]) / ent + 1, (fin[i] - T) / sal + 1), 0, 1))
    return e[:, None]
def bucle(f, lo, hi):
    x = load(f); k = int(.5 * SR); y = x[:-k].copy(); r = np.linspace(0, 1, k)[:, None]; y[:k] = y[:k] * np.sqrt(r) + x[-k:] * np.sqrt(1 - r); y = filtro(np.tile(y, (N // len(y) + 1, 1))[:N], lo, hi); return y / np.sqrt((y ** 2).mean())
# --- música: nivel fijo, con dos respiraciones (lo que calla y «Escribiendo…»)
# La pieza calla sola en 43,4 s y cierra frase en 97 s: el primer hueco se alarga 1,5 s (él no dice nada) y el segundo remata la última línea.
m = load("solo_piano_4_cc0.ogg"); m = m / np.sqrt((m ** 2).mean()) * db(-22); mus = np.zeros((N, 2)); HUECO, PAUSA, CIERRE = 43.45, 1.5, 97.9
x = m[:int(HUECO * SR)].copy(); k = int(.25 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]; suma(mus, x, 0)
x = m[int((HUECO + .1) * SR):int(CIERRE * SR)].copy(); x[:k // 3] *= np.linspace(0, 1, k // 3)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; suma(mus, x, HUECO + .1 + PAUSA)
mus *= curva([(0, .75), (3, 1), (PL["todo"] - .3, 1), (PL["todo"] + .8, .7), (PL["viaje"] + 1.8, .7), (PL["sonrie"] + 1, 1), (PL["nombre"] + 2.6, 1), (PL["nombre"] + 3.3, .45), (PL["entiende"] + .8, .45), (PL["ella"] + .8, 1.05), (PL["oculto"], 1.05), (PL["final1"], 1), (DUR, 1)])
# --- ambientes
ll = bucle("sfx/lluvia.ogg", 250, 7000); gr = bucle("sfx/grillos.ogg", 1500, 9000); vi = bucle("sfx/viento.ogg", 80, 1800); pa = bucle("sfx/pajaros.ogg", 900, 9000)
amb = ll * dentro("puerta", "carpeta", "rejilla", "nada") * db(-37); amb += vi * dentro("azotea", "carta", "final1", "final2", "manda", "final3", ent=.5) * db(-44) + gr * dentro("carta", ent=.4) * db(-50) + pa * dentro("azotea", "final1", "final2", "manda", "final3", ent=.8, sal=.4) * db(-48)
cuarto = dentro("cuarto", "teclea", "cara", "borra", "espera", "responde", "vuelve", "una", "capturas", "nombre", "entiende", "ella", "pared", "chat"); hum = filtro(rng.standard_normal((N, 2)), 60, 260, 1); amb += hum / np.sqrt((hum ** 2).mean()) * cuarto * db(-50)
est = dentro("anden", "tren", "pregunta", "todo", "viaje", "sonrie", "seva", "oculto"); mot = filtro(rng.standard_normal((N, 2)), 45, 320, 1); mot /= np.sqrt((mot ** 2).mean()); amb += mot * est * db(-42) * (1 + .3 * np.sin(2 * np.pi * 7.3 * T))[:, None]
amb *= np.clip(T / .3, 0, 1)[:, None] * np.clip((DUR - T) / 2.5, 0, 1)[:, None]
# --- efectos
fx = np.zeros((N + 4 * SR, 2))
def ef(f, t, g, vel=1, pan=0, lo=0, hi=1e9, ini=0, dur=None):
    x = load(f"sfx/{f}.ogg").mean(1); x = x[int(ini * SR): None if dur is None else int((ini + dur) * SR)].copy(); x /= np.abs(x).max() + 1e-9
    if dur: k = int(.06 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    if vel != 1: x = np.interp(np.arange(0, len(x) - 1, vel), np.arange(len(x)), x)
    suma(fx, filtro(np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1), lo, hi), t, db(g))
def tecla(t, g=-25, tono=1900):  # toque sordo en la pantalla
    n = int(.045 * SR); u = np.arange(n) / SR; x = (np.sin(2 * np.pi * tono * (1 + .04 * rng.standard_normal()) * u) * .35 + .5 * rng.standard_normal(n)) * np.exp(-u / .006); x = filtro(x, 500, 4200, 1); x /= np.abs(x).max(); suma(fx, np.stack([x, x], 1), t, db(g + rng.uniform(-2, 1)))
def nota(t, f0, f1, g, d=.16):  # sonidos del chat: enviar sube, recibir baja
    n = int(d * 3 * SR); u = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-u / .03); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, u / .006) * np.exp(-u / (d * .45)); suma(fx, np.stack([x, x], 1), t, db(g))
def vib(t, g, d=.42):
    n = int(d * SR); u = np.arange(n) / SR; x = (np.sin(2 * np.pi * 172 * u) + .4 * np.sin(2 * np.pi * 344 * u)) * np.minimum(1, np.minimum(u / .03, (d - u) / .05)); suma(fx, np.stack([x, x], 1), t, db(g))
ef("tela", .7, -25, 1, .1, 200, 5000, 1, 1.4); ef("tela", 1.9, -27, 1, -.1, 200, 5000, 4, 1.0); tecla(PL["carpeta"] + 1.55 * K, -20)
t0 = PL["teclea"] + 1.85 * K; [tecla(t0 + i * .13) for i in range(6)]
b = PL["borra"]; [tecla(b + .17 * K + .12 * i, -25, 1300) for i in range(1, 7)]; [tecla(b + 1.9 * K + .105 * i) for i in range(8)]; nota(b + 3.15 * K, 520, 880, -26); nota(PL["responde"] + .45, 900, 620, -25)
ef("papel", PL["carta"] + .15, -25, .9, .15, 200, 7000)
for i in range(5): ef("paso1" if i % 2 else "paso2", PL["anden"] + .12 + i * .47, -26, .95, .15 - .3 * (i % 2), 60, 4500)
rueda = filtro(rng.standard_normal(int(2.35 * SR)), 300, 1400, 1); rueda *= 1 + .5 * np.sign(np.sin(2 * np.pi * 5.2 * np.arange(len(rueda)) / SR)); rueda /= np.abs(rueda).max(); rueda *= np.minimum(1, np.minimum(np.arange(len(rueda)), np.arange(len(rueda))[::-1]) / (.1 * SR)); suma(fx, np.stack([rueda, rueda * .7], 1), PL["anden"], db(-38))
for q in (.35, 1.25): ef("latido", PL["todo"] + q, -20)
for q in (0, .28): nota(PL["sonrie"] + 4.9 * K + q, 740, 740, -32, .22)
t1 = PL["seva"]; n = int(4.0 * SR); u = np.arange(n) / SR; tr = filtro(rng.standard_normal((n, 2)), 50, 900, 1); tr /= np.abs(tr).max(); tr *= (np.clip(u / 1.2, 0, 1) ** 1.3 * np.clip((3.6 - u) / 2.2, 0, 1))[:, None]; suma(fx, tr, t1 - .1, db(-17)); ef("viento", t1 + .3, -27, 1.3, .3, 150, 3000, 4, 2.6)
for i in range(5): tecla(PL["una"] + .1 + .62 * (i + .55), -28, 900)
u0 = PL["final1"]; t2 = PL["manda"]; [tecla(t2 + .12 + .13 * i, -24) for i in range(6)]; nota(t2 + 1.62 * K, 520, 880, -24); vib(PL["final3"] + .55, -22); ef("campanita", PL["final3"] + .6, -23)
fx = fx[:N]; fx += reverb(fx, 1.5, 4000, 7)[:N] * db(-15)
y = mus + amb + fx
if os.path.exists(P + "voz.wav"): y = y + np.pad(load("voz.wav")[:N], ((0, max(0, N - len(load("voz.wav")))), (0, 0)))
def guarda(x, f): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", f], input=x.astype(np.float32).tobytes(), check=True)
def lufs(f): e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+)", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])
guarda(y * .5, "out/pre.wav"); y *= db(-18 - lufs("out/pre.wav")[0]) * .5; a = np.abs(y).max(1); lim = db(-1.5); gr = np.minimum(1, lim / np.maximum(a, 1e-9))
if gr.min() < 1:
    w = int(.004 * SR); gr = np.min(np.lib.stride_tricks.sliding_window_view(np.pad(gr, (w, w), "edge"), 2 * w + 1), 1); h = np.hanning(2 * w + 1); gr = np.convolve(np.pad(gr, (w, w), "edge"), h / h.sum(), "valid"); y *= gr[:, None]
guarda(y, P + "mezcla.wav"); print("LUFS, pico:", lufs(P + "mezcla.wav"), "limitación máx %.1f dB" % (20 * np.log10(gr.min())), "duración", DUR)
r = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for i in PL: print("%-9s %5.1f  música %4.0f  amb %4.0f  fx %4.0f" % (i, PL[i], *(r(q, PL[i], fin[i]) for q in (mus, amb, fx))))
