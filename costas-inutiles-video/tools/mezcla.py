"""Mezcla voz + música + golpes suaves -> public/mezcla.wav (-14 LUFS). Sin olas ni soplidos de cámara."""
import numpy as np, subprocess, os, sys
sys.path.insert(0, "src"); import json; from caida import CAIDAS, GOLPES
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); SR = 48000; D = json.load(open('publicar/dur.json')); N = int(SR * D); db = lambda d: 10 ** (d / 20)
def L(f, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(R, f), "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean())
def fade(x, a, b): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pon(M, x, t): i = int(t * SR); n = min(len(x), N - i); M[i:i + n] += x[:n]
def suave(x, k): return np.convolve(np.pad(x, k, "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")
voz = np.zeros((N, 2)); v = L("voz.wav")
pon(voz, v / rms(v[np.abs(v).max(1) > .01]) * db(-17), 0)
MUS = float(os.environ.get("MUS", -15.))      # música respecto a la voz antes de agacharse
INI = float(os.environ.get("INI", 33.65)); MUSICA = os.environ.get("MUSICA", "musica.ogg"); mus = fade(L(MUSICA, "bass=g=-5:f=130")[int(INI * SR):int((INI + D) * SR) + 9][:N], .5, 2.2)
def son(x):     # sonoridad percibida (LUFS): con músicas muy graves la media de energía engaña
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float([l for l in r.splitlines() if " I: " in l][-1].split()[1])
k = SR // 4; e = np.sqrt((mus[:N // k * k] ** 2).reshape(-1, k * 2).mean(1)) + 1e-5; niv = suave(e, 16); g = np.clip((np.median(niv) / niv) ** .65, .5, 2.2); mus = mus * np.interp(np.arange(N) / k, np.arange(len(g)), g)[:, None]; mus *= db(son(voz) + MUS - son(mus))
k = SR // 20; e = np.abs(voz)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-3), db(2.)); s = [q[0]]     # se agacha con la voz
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .06))
mus *= np.interp(np.arange(N) / k, np.arange(len(s)), s)[:, None]
fx = np.zeros((N, 2)); G = L("sfx/golpe.ogg"); G = G / np.abs(G).max()
for t, d in (*((c, -23) for c in GOLPES), *((c[0], -22) for c in CAIDAS)): pon(fx, G * db(d), t)     # golpes suaves solo en los giros del relato y al caer un país
Y = voz + mus + fx
for n, x in (("voz", voz), ("música", mus), ("golpes", fx)): print(n, round(20 * np.log10(rms(x) + 1e-9), 1))
# volumen fijo y limitador: un nivelador automático subiría la música en las pausas
def saca(G): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"volume={G}dB,aresample=192000,alimiter=limit=.84:attack=4:release=60:level=0:latency=1,aresample={SR}", "-ar", str(SR), R + "mezcla.wav"], input=Y.tobytes(), check=True)
def lufs(): return float([l for l in subprocess.run(["ffmpeg", "-hide_banner", "-i", R + "mezcla.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines() if " I: " in l][-1].split()[1])
G = 0.
for _ in range(4): saca(G); G += -14.2 - lufs()
u = np.abs(voz).max(1); h = np.array([u[a:a + 2400].max() > .02 for a in range(0, N - 2400, 2400)]); m_ = np.array([rms(mus[a:a + 2400]) for a in range(0, N - 2400, 2400)]); v_ = np.array([rms(voz[a:a + 2400]) for a in range(0, N - 2400, 2400)])
print("sonoridad: voz", son(voz), "música", son(mus)); print("LUFS", lufs(), "· música bajo la voz:", round(20 * np.log10(np.sqrt((v_[h] ** 2).mean()) / np.sqrt((m_[h] ** 2).mean())), 1), "dB")
