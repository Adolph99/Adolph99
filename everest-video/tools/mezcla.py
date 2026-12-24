"""Mezcla voz + música + golpes suaves -> public/mezcla.wav (208 s, -14 LUFS). Sin olas ni soplidos de cámara."""
import numpy as np, subprocess, os, wave
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", ""); SR = 48000; D = 208; N = SR * D; db = lambda d: 10 ** (d / 20)
def L(f, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + f, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean())
def fade(x, a, b): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pon(M, x, t): i = int(t * SR); n = min(len(x), N - i); M[i:i + n] += x[:n]
def suave(x, k): return np.convolve(np.pad(x, k, "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")
# la grabación venía tapada: sobran graves (120-450 Hz) y falta presencia (2-5 kHz). Se limpia, se abre y se iguala con suavidad
CLARA = ("aresample=48000,highpass=f=80:p=2,equalizer=f=210:t=q:w=0.8:g=-4,equalizer=f=400:t=q:w=1.0:g=-3.5,equalizer=f=1500:t=q:w=1.0:g=1.5,equalizer=f=2900:t=q:w=0.8:g=6.5,equalizer=f=4200:t=q:w=1.0:g=3.5,"
         "deesser=i=0.25:m=0.5:f=0.5,treble=g=3:f=9000:w=0.7:t=q,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=140:makeup=1")
voz = np.zeros((N, 2)); v = L("voz.wav", CLARA); pon(voz, v / rms(v[np.abs(v).max(1) > .01]) * db(-17), 0)
INI = 0.; HUECO = "equalizer=f=900:t=q:w=0.7:g=-5,equalizer=f=2600:t=q:w=0.7:g=-6,highshelf=f=7000:g=-3"      # hueco en la música donde vive la voz (y donde suenan los metales)
corte = lambda x: x[int(INI * SR):int((INI + D) * SR)]; mus = fade(corte(L("musica.mp3", HUECO)), 1.2, 3.5); med = corte(L("musica.mp3", HUECO + ",highpass=f=350,lowpass=f=5000")); k = SR // 4
def nivel(x, m): return suave(np.sqrt((x[:N // k * k] ** 2).reshape(-1, k * 2).mean(1)) + 1e-5, m)
fuerza = np.maximum(nivel(mus, 8), 2.6 * nivel(med, 8)); ref = np.percentile(fuerza, 35); g = np.clip(ref / fuerza, .05, 1.35)      # mide sobre todo los medios: cuando entran las trompetas, baja más
mus = mus / rms(mus) * np.interp(np.arange(N) / k, np.arange(len(g)), g)[:, None]; mus = mus / rms(mus) * db(-34.5)
k = SR // 20; e = np.abs(voz)[:N // k * k].reshape(-1, k * 2).max(1); q = np.where(e > .02, db(-2.5), db(2.)); s = [q[0]]     # se agacha con la voz
for x in q[1:]: s.append(s[-1] + (x - s[-1]) * (.35 if x < s[-1] else .05))
mus *= np.interp(np.arange(N) / k, np.arange(len(s)), s)[:, None]
fx = np.zeros((N, 2)); G = L("sfx/golpe.ogg"); G = G / np.abs(G).max()
for t, d in ((31.4, -22), (95.4, -20), (134.2, -24), (181.9, -24)): pon(fx, G * db(d), t)     # el choque, el terremoto, el límite y la cuenta
Y = voz + mus + fx; Y = Y / np.abs(Y).max() * .9
for n, x in (("voz", voz), ("música", mus), ("golpes", fx)): print(n, round(20 * np.log10(rms(x) + 1e-9), 1))
np.savez('/tmp/pistas.npz', v=voz[::4].mean(1).astype('f4'), m=mus[::4].mean(1).astype('f4')) if os.environ.get('MIDE') else None
w = wave.open(R + "_t.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", R + "_t.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", R + "mezcla.wav"], check=True); os.remove(R + "_t.wav")
