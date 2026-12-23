"""Voz + música + golpes suaves → public/mezcla.wav (−14 LUFS). La música suena «tapada» cuando habla el terraplanista y se abre cuando lo desmienten.
Sin olas ni soplidos de cámara (lo pidió Geomat). Uso: python3 tools/mezcla.py"""
import subprocess, json, sys, numpy as np; sys.path.insert(0, "src")
from toma import GOLPES, D, DUR, c
SR, P = 48000, "public/"; N = int(SR * DUR); db = lambda x: 10 ** (x / 20); t = np.arange(N) / SR
def load(f, af=None): r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
def smooth(x, ms): k = int(SR * ms / 1000); q = np.cumsum(np.concatenate([np.full(k, x[0]), x])); return (q[k:] - q[:-k]) / k
fit = lambda x: np.vstack([x, np.zeros((max(0, N - len(x)), 2))])[:N]
voz = fit(load("voz.wav", "highpass=f=70,acompressor=threshold=-22dB:ratio=2:attack=10:release=160:makeup=2"))
INI = 8.0; EQ = "equalizer=f=2200:t=q:w=0.9:g=-3.5"; ab, ta = load("musica.ogg", EQ), load("musica.ogg", EQ + ",lowpass=f=420,lowpass=f=420"); m_ = lambda x: fit(np.vstack([x[int(INI * SR):], x]))
rm = np.sqrt((m_(ab) ** 2).mean()); g = np.zeros(N)
for k, d in D.items():
    if k[0] == "R": g[int((d["inicio"] - .05) * SR):int((d["fin"] + .12) * SR)] = 1
g = smooth(smooth(g, 260), 260)[:, None]; mus = (m_(ab) * g + m_(ta) * (1 - g) * 1.35) / rm * db(-20)
e = np.clip(smooth(np.abs(voz).max(1), 250) / db(-26), 0, 1); e = np.roll(smooth(e, 300), -int(.12 * SR))[:, None]; mus *= db(-5.5) * (1 - .55 * e); mus *= np.clip(t / .15, 0, 1)[:, None] * np.clip((DUR - t) / .25, 0, 1)[:, None]
sfx = np.zeros((N + SR * 6, 2)); C = {}
def fx(t0, f, g, v=1., dur=None, fin=.3):
    x = C.setdefault(f, load(f"sfx/{f}.ogg").mean(1)); x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x); x = (x[:int(dur * SR)] if dur else x).copy(); k = min(len(x), int(fin * SR)); x[-k:] *= np.linspace(1, 0, k); w = SR // 10
    x *= db(g) / (np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same").max()) + 1e-9); i = int(max(0, t0) * SR); sfx[i:i + len(x)] += x[:, None]
for a, k in GOLPES: fx(a + (.55 if k == 0 else .35), "golpe", -21 if k == 0 else -25, .62 if k == 0 else 1.0, 1.6, .9)
fx(c("P4", "muro") + .1, "explosion_lejos", -24, .6, 2.2, 1.4)
for w in (c("R1", "horizonte") + .3, c("R1", "mide") + 1.1, c("R3", "grado"), c("R4", "Santiago"), c("R4", "Sídney"), c("R4", "11.000"), c("R5", "tercera") + .3, c("R5", "cuarta") + .3, c("R6", "ocultarse")): fx(w, "campanita", -31)
y = voz + mus + sfx[:N] * (1 - .35 * e); ff = lambda af, *o: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, *o], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stderr.decode()
s = ff("loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"); j = json.loads(s[s.rindex("{"):s.rindex("}") + 1]); ff(f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.82:attack=4:release=80:level=false", "-c:a", "pcm_s16le", P + "mezcla.wav")
act = e[:, 0] > .6; r = lambda x: round(20 * np.log10(np.sqrt((x[act] ** 2).mean())), 1); print("con voz: voz", r(voz), "· música", r(mus), "· efectos", r(sfx[:N]))
