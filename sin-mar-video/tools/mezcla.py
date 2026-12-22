"""Voz + música + efectos → public/mezcla.wav (-14 LUFS). Uso: python3 tools/mezcla.py"""
import subprocess, sys, numpy as np; sys.path.insert(0, "src"); from tiempos import a_voz, DUR
SR = 48000; N = int(SR * DUR); P = "public/"; db = lambda x: 10 ** (x / 20)
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", P + f] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
def smooth(x, ms): k = int(SR * ms / 1000); c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
def loud(x): w = SR // 10; e = np.convolve((x ** 2).mean(1), np.ones(w) / w, "same" if len(x) > w else "full"); return np.sqrt(e.max()) + 1e-9
voz = load("voz.wav", "highpass=f=70,acompressor=threshold=-24dB:ratio=2.2:attack=10:release=160:makeup=2"); voz = np.vstack([voz, np.zeros((max(0, N - len(voz)), 2))])[:N]; voz *= db(-18) / np.sqrt((voz[np.abs(voz).max(1) > db(-35)] ** 2).mean())
m = load("musica.ogg")[:N]; lv = np.sqrt(smooth((m ** 2).mean(1), 4000)) + 1e-4; lv = np.roll(lv, -2 * SR); m = m * ((db(-20) / lv) ** .6)[:, None]; m *= db(-20) / np.sqrt((m ** 2).mean()); t = np.arange(N) / SR; m = np.vstack([m, np.zeros((N - len(m), 2))]) * (np.clip(t / .4, 0, 1) * np.clip((DUR - t) / 1.6, 0, 1))[:, None]
E = []
def fx(t, f, g, **o): E.append((t, f, g, o))
# mar del gancho: se corta al alejarse
fx(0, "ola1", -27, dur=2.6, fin=1.0); fx(.9, "ola2", -28, fin=.8, pan=.3); fx(.35, "gaviota1", -31, dur=1.7, fin=.6, pan=-.4)
# vuelos de cámara
for q, g in ((1.5, -25), (5.4, -28), (9.6, -30), (14.4, -27), (19.2, -25), (23.8, -26), (28.4, -31), (32.05, -27), (34.55, -28), (40.3, -27), (43.4, -30), (48.75, -30), (51.0, -30), (52.7, -31), (54.6, -29), (56.9, -28), (61.4, -31), (67.3, -28), (73.1, -30), (74.75, -26), (78.95, -29), (82.35, -29), (85.6, -28), (89.5, -29), (91.65, -30), (93.65, -29), (98.7, -28), (100.2, -28), (101.6, -25), (103.55, -26), (107.4, -28), (109.95, -26), (112.15, -26), (114.05, -29), (117.35, -26)): fx(q, "aire_largo", g, v=.62 + (q * 7 % 5) * .03, pan=((q * 3) % 5 - 2) / 5, ini=.18, fin=.8)
# países que se levantan
for q, g in ((2.95, -21), (4.25, -24), (6.0, -23), (24.85, -22), (34.95, -21), (41.0, -22), (49.15, -24), (49.95, -24), (50.7, -24), (51.64, -25), (52.47, -24), (53.2, -24), (53.93, -24), (57.3, -26), (58.5, -26), (59.3, -26), (60.0, -26), (61.15, -26), (62.0, -26), (75.55, -21), (79.1, -25), (79.75, -25), (80.4, -24), (81.45, -25), (82.45, -21), (100.95, -21), (102.05, -21), (114.3, -23), (114.64, -24), (114.98, -24)): fx(q, "golpe", g, v=.95 + (q * 11 % 7) * .04, dur=1.1, fin=.7); fx(q, "madera", g - 11, v=.7 + (q * 5 % 4) * .06)
for q in (71.1, 72.1): fx(q, "campanita", -30, v=1.0 if q < 72 else 1.12)
for q, g in ((9.95, -20), (12.0, -21), (105.75, -23), (106.5, -22)): fx(q, "slam_01", g - 6, v=.6); fx(q, "golpe", g, dur=1.6, fin=1)
for q in (20.75, 32.8): 
    for i in range(12): fx(q + .09 * i, "pot_01", -34 + i * .3, v=1.2 + .05 * i, dur=.12, fin=.08, pan=(i % 3 - 1) * .4)
fx(22.0, "golpe", -21, dur=1.6, fin=1); fx(33.95, "golpe", -23, dur=1.4, fin=1)
for i in range(4): fx(47.55 + .07 * i, "metal_01", -31, v=.8 + .06 * i)
for q in (95.6, 96.85, 97.7): fx(q, "metal_01", -26, v=.72); fx(q, "golpe", -22, dur=1.0, fin=.6)
fx(15.0, "ola2", -31, fin=.8); fx(14.8, "viento", -33, dur=4.4, ini=.8, fin=1.2); fx(27.0, "splash_02", -30); fx(30.6, "ola1", -32, fin=1); fx(63.7, "ola2", -31, fin=.8); fx(86.2, "ola1", -30, fin=1); fx(110.0, "viento", -32, dur=2.4, ini=.5, fin=.8); fx(94.5, "rumor", -28, dur=4.2, ini=.6, fin=.8); fx(10.9, "rumor", -29, dur=2.6, ini=.4, fin=.8)
sfx = np.zeros((N + SR * 6, 2)); cache = {}
for q, f, g, o in E:
    if f not in cache: cache[f] = load(f"sfx/{f}.ogg").mean(1)
    x = cache[f]; v = o.get("v", 1); x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x); x = x[:int(o.get("dur", 99) * SR)].copy()
    n = min(len(x), int(o.get("fin", .05) * SR)); x[-n:] *= np.linspace(1, 0, n); n = min(len(x), int(o.get("ini", .003) * SR)); x[:n] *= np.linspace(0, 1, n); x *= db(g) / loud(x[:, None]); a = (o.get("pan", 0) + 1) * np.pi / 4; i = int(a_voz(q) * SR); x = x[:len(sfx) - i]; sfx[i:i + len(x)] += x[:, None] * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2)
sfx = sfx[:N]; env = np.clip(smooth(np.abs(voz).max(1), 250) / db(-26), 0, 1); env = np.roll(smooth(env, 350), -int(.15 * SR))[:, None]; m *= 1 - .45 * env; sfx *= 1 - .25 * env
v = env[:, 0] > .8; rms = lambda x: 20 * np.log10(np.sqrt((x[v] ** 2).mean()) + 1e-9); m *= db(rms(voz) - 14 - rms(m)); print("con voz: voz %.1f · música %.1f · efectos %.1f dB" % (rms(voz), rms(m), rms(sfx)))
ff = lambda af, *o, inp: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af, *o], input=inp, capture_output=True, check=True).stderr.decode()
raw = (voz + m + sfx).astype(np.float32).tobytes(); g = 0.
def lufs(b): q = ff("ebur128=peak=true", "-f", "null", "-", inp=b).splitlines()[-14:]; return [float(l.split()[1]) for l in q if "I:" in l][0], [l.strip() for l in q if "Peak:" in l][0]
for _ in range(5):   # el limitador resta volumen: se compensa hasta -14 LUFS
    ff(f"volume={g:.2f}dB,alimiter=limit=0.82:attack=4:release=60:level=false", "-c:a", "pcm_s16le", P + "mezcla.wav", inp=raw)
    I, pk = lufs(subprocess.run(["ffmpeg", "-v", "error", "-i", P + "mezcla.wav", "-f", "f32le", "-"], capture_output=True).stdout)
    if abs(I + 14) < .3: break
    g += -14 - I
print(I, "LUFS", pk)
