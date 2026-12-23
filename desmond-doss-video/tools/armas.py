"""Sonidos de guerra a partir de GRABACIONES REALES → public/sfx/*.ogg. Uso: python3 tools/armas.py <carpeta de fuentes>
Fuentes (CC0): the-free-firearm-sound-library (armas reales en campo), tiny-naval-battle-sounds-set (vídeos militares), 25-cc0-bang-firework-sfx (petardos)."""
import subprocess, sys, numpy as np
SR, F, O = 48000, sys.argv[1].rstrip("/") + "/", "public/sfx/"
L, B = F + "ffsl/lib/Prepared SFX Library/", F + "bangs/"
NV = F + "naval/qubodup-NavalBattleSoundSet-cc0/"
import glob
def src(f): r = glob.glob(B + "**/" + f, recursive=True) if f.endswith(".ogg") and "/" not in f else [f]; return r[0]
def load(f, a=0, d=None, v=1.0, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", src(f)] + ["-af", (af + "," if af else "") + f"aresample={SR}", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64); return np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x) if v != 1 else x
def filt(x, lo=None, hi=None, n=2):
    X = np.fft.rfft(x, 2 * len(x)); f = np.fft.rfftfreq(2 * len(x), 1 / SR) + 1e-6
    if hi: X /= np.sqrt(1 + (f / hi) ** (2 * n))
    if lo: X /= np.sqrt(1 + (lo / f) ** (2 * n))
    return np.fft.irfft(X)[:len(x)]
pk = lambda x: x / (np.abs(x).max() + 1e-9)
def mix(d, *c):
    y = np.zeros(int(d * SR))
    for t, x, g in c: i = int(t * SR); n = min(len(x), len(y) - i); y[i:i + n] += pk(x)[:n] * g
    return y
def eco(x, d=3.0, g=.35, hi=1400, k=2.2, seed=3):  # eco del risco: reflexiones sueltas + cola
    r = np.random.default_rng(seed); n = int(d * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * k) * .02
    for t, a in ((.21, .5), (.38, .34), (.61, .27), (.93, .17), (1.4, .1)): ir[int(t * SR)] += a
    m = len(x) + n; w = np.fft.irfft(np.fft.rfft(x, 2 * m) * np.fft.rfft(filt(ir, None, hi), 2 * m))[:m]; y = np.zeros(m); y[:len(x)] = x; return y + g * w
def save(n, x, fin=.3, sat=1.3):
    x = np.tanh(pk(x) * sat); k = int(fin * SR); x = x.copy(); x[-k:] *= np.linspace(1, 0, k) ** 1.5; x[:96] *= np.linspace(0, 1, 96)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "6", O + n + ".ogg"], input=(pk(x) * .89).astype(np.float32).tobytes(), check=True); print(f"{n:16} {len(x) / SR:.2f}s")
# ametralladora: ráfagas automáticas tal cual se grabaron, algo más graves y lentas (≈500 disp./min, como las de 1945)
R = [(L + "AK-47/C_27P.wav", 5.68, 2.6), (L + "AK-47/C_27P.wav", .2, 2.4), (L + "AK-47/C_36P.wav", 8.48, 2.2), (L + "PPSh/P_34P.wav", .66, 2.6), (L + "Carl Gustav M45/G_35P.wav", 4.87, 3.0), (L + "AK-47/C_34P.wav", 5.1, 1.7)]
raf = [load(f, a, d, .86) for f, a, d in R]
for i, x in enumerate(raf[:5]): save(f"metralla{i + 1}", eco(x, 2, .3), .5)
save("metralla_lejos1", eco(filt(np.concatenate([raf[0], raf[5]]), 90, 900), 3, .9), 1)
save("metralla_lejos2", eco(filt(np.concatenate([raf[4], raf[2]]), 90, 750), 3, .9, seed=5), 1)
# fusiles: Arisaka japonés y M1917 estadounidense, con su cola natural
ar = load(L + "Arisaka/E_18P.wav", .34, 3.6); us = load(L + "1917/B_16P.wav", .56, 3.6)
save("arisaka", eco(ar, 2, .25), 1); save("m1917", eco(us, 2, .25), 1); save("fusil_lejos", eco(filt(ar, 80, 1000), 3, 1.0), 1)
save("bala", filt(load(L + "Arisaka/E_25P.wav", 3.99, .3, 1.25), 1800), .2)  # chasquido supersónico al pasar
# explosiones: capas de detonaciones grabadas al aire libre
w1, w2 = load(NV + "WaterSurfaceExplosion02.wav"), load(NV + "WaterSurfaceExplosion01.wav")
qb = load("bang_03.ogg"); sl = lambda x, v: np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
k2, b6, f4 = load("cannon_02.ogg"), load("bang_06.ogg"), load("fw_04.ogg")
sub = lambda d, f: np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * .5, int(d * SR))) / SR) * np.exp(-np.arange(int(d * SR)) / SR * 3.2)
save("bomba", eco(mix(5, (0, sl(w1, .62)[int(.36 * SR):], 1), (0, sl(qb, .5)[int(.1 * SR):], .9), (0, b6, .95), (.02, k2, .6), (.05, sl(f4, .6), .65), (0, sub(1.6, 58), .35)), 3, .4), 1.6, 1.9)
save("bomba2", eco(mix(4.5, (0, sl(w2, .7)[int(.15 * SR):], 1), (0, sl(k2, .55), .8), (0, load("bang_01.ogg"), .95), (.03, load("fw_05.ogg", v=.7), .6), (0, sub(1.4, 64), .3)), 3, .4, seed=8), 1.4, 1.9)
save("granada", eco(mix(3.2, (0, b6, 1), (0, sl(k2, .85), .9), (0, sl(qb, .8)[int(.08 * SR):], .8), (.01, sl(w2, .95)[int(.13 * SR):], .5), (0, sub(.8, 74), .4)), 2.4, .4, seed=4), 1.2, 2.2)
save("bomba_lejos", eco(filt(mix(3.5, (0, sl(w1, .55)[int(.4 * SR):], 1), (0, sl(qb, .5)[int(.1 * SR):], 1)), 28, 260), 3.5, .9), 1.6)
save("bomba_lejos2", eco(filt(mix(3, (0, sl(k2, .5), 1), (0, sl(w2, .6)[int(.2 * SR):], .7)), 30, 340), 3.5, .9, seed=9), 1.6)
# frente lejano: 26 s de combate hecho SOLO con esas grabaciones
r = np.random.default_rng(12); D = 26; y = np.zeros((D + 8) * SR); dist = [filt(x, 90, h) for x, h in ((raf[0], 700), (raf[2], 900), (raf[4], 600), (raf[3], 800), (ar, 900), (us, 700), (ar, 500))]
bl = filt(mix(3.5, (0, sl(qb, .5)[int(.1 * SR):], 1), (0, sl(w1, .6)[int(.38 * SR):], .8)), 28, 240)
for _ in range(58): x = pk(dist[r.integers(len(dist))]) * r.uniform(.15, .6); i = int(r.uniform(0, D) * SR); y[i:i + len(x)] += x
for t in np.arange(.4, D, 2.3): x = pk(bl) * r.uniform(.5, 1); i = int((t + r.uniform(0, 1)) * SR); n = min(len(x), len(y) - i); y[i:i + n] += x[:n]
y = eco(y, 3, .8)[: (D + 4) * SR]; y[:4 * SR] += y[D * SR:(D + 4) * SR] * np.linspace(1, 0, 4 * SR) * 0; save("frente", y[: D * SR], .8, 1.1)
# objetos: cargador, cerrojo
for n, f in (("cargador", "clipload1.wav"), ("cerrojo", "clipload2.wav"), ("cartucho", "singlebullet1.wav")):
    try: save(n, load(F + f), .05, 1)
    except Exception as e: print("falta", f)
