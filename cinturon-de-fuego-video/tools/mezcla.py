"""Voz + música + golpes graves → public/mezcla.wav (−14 LUFS). Sin olas, sin soplidos en los movimientos de cámara y sin efectos al empezar escena."""
import os, sys, subprocess, wave, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, R + "/src"); import escenas as e
SR, D = 48000, e.DUR; N = int(SR * D); db = lambda d: 10 ** (d / 20); W = e.W; rng = np.random.default_rng(1)
def lee(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{R}/public/{f}", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2).astype(float)
def fade(x, a, b): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pon(M, x, t, g=0.): i = max(0, int(t * SR)); n = min(len(x), N - i); M[i:i + n] += x[:n] * db(g)
def sub(d=1.6, f0=95, f1=36, k=3.2): t = np.arange(int(d * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 14); s = np.sin(2 * np.pi * np.cumsum(f) / SR); s = np.tanh(s * 1.6) * np.exp(-t * k) * np.minimum(1, t / .004); return np.c_[s, s] * .8
def pasabajo(x, fc): X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4)[:, None], len(x), axis=0)
def rumor(d, fc=85, sube=False): x = pasabajo(rng.standard_normal((int(d * SR), 2)), fc); x -= pasabajo(x, 24); x /= np.abs(x).max(); return x * (np.linspace(.12, 1, len(x))[:, None] ** 1.6 if sube else 1)
norm = lambda x: x / np.abs(x).max()
v = lee("voz.wav"); voz = np.zeros((N, 2)); pon(voz, v, 0); voz *= db(-19) / np.sqrt((voz[np.abs(voz).max(1) > .01] ** 2).mean())
m = lee("musica.ogg"); mus = np.zeros((N, 2)); pon(mus, fade(m[:N], .05, 1.3), 0); mus *= db(-19) / np.sqrt((mus ** 2).mean()) * db(-11.5)
mus -= .55 * (pasabajo(mus, 4200) - pasabajo(mus, 700))     # hueco para la voz
k = int(.05 * SR); a = np.abs(voz).max(1)[:N // k * k].reshape(-1, k).max(1); g = np.where(a > .02, db(-5), db(3)); s = [g[0]]
for q in g[1:]: s.append(s[-1] + (q - s[-1]) * (.35 if q < s[-1] else .07))
aut = np.interp(np.arange(N) / SR, [0, 33.7, 35.2, 35.62, 35.8, 40.55, 40.7, 41.7, 43.3, 61.2, 61.5, 63.2, D], [1, 1, .8, .15, 1.35, 1.2, .35, .35, 1, 1, .5, .9, 1]); mus *= (np.interp(np.arange(N) / k, np.arange(len(s)), s) * aut)[:, None]
fx = np.zeros((N, 2)); go, ex, tr = norm(lee("sfx/golpe.ogg")), norm(lee("sfx/explosion_lejos.ogg")), norm(lee("sfx/trueno.ogg")); S = sub(); SL = sub(2.4, 80, 32, 2.0)
def grande(t, g=0.): pon(fx, SL, t, -9 + g); pon(fx, fade(ex, .002, .6), t, -13 + g); pon(fx, fade(go, .002, .8), t, -15 + g)
def medio(t, g=0.): pon(fx, S, t, -13 + g); pon(fx, fade(go, .002, .8), t, -20 + g)
grande(W("erupción") + .05, -3); medio(W("sol") - .05); medio(W("comida") + .1, -3)
grande(W("sueltan") + .02, 0); pon(fx, fade(rumor(5.2), .25, 2.4), W("sueltan") + .05, -17)
for q in ("chile", "alaska", "japón", "indonesia"): medio(W(q) - .03, -1)
pon(fx, fade(rumor(2.9, 110), .3, .8), W("sacudida"), -23); pon(fx, fade(rumor(W("revientan") - 33.75, 120, True), .1, .03), 33.75, -13)
grande(W("revientan") + .02, 3); pon(fx, fade(tr, .02, 1.5), W("revientan") + .3, -17); pon(fx, fade(rumor(4.2), .1, 2.2), W("revientan") + .1, -17)
medio(W("medianoche") - .02, 1); medio(W("azufre"), -2); medio(W("congela"), -3); grande(W("hizo") + .05, -2); medio(W("nueva"), -2)
grande(W("75 %"), -2); [medio(W(q), -1) for q in ("tres", "cada", "cuatro")]
Y = voz + mus + fx; T = f"{R}/public/_t.wav"; Y = np.tanh(Y / np.abs(Y).max() * 1.5) / np.tanh(1.5) * .9; w = wave.open(T, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype("<i2").tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", T, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000", f"{R}/public/mezcla.wav"], check=True); os.remove(T)
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print("voz %.1f · música %.1f · golpes %.1f dB" % (r(voz), r(mus), r(fx)))
if "--niveles" in sys.argv:
    for t in range(0, 69, 3): s_ = slice(t * SR, (t + 3) * SR); print(t, "voz %.0f música %.0f golpes %.0f" % (r(voz[s_]), r(mus[s_]), r(fx[s_])))
