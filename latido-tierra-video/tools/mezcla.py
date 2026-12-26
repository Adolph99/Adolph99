"""Música (CC0) + un latido grave en cada pico: el CO₂ de cada noche al principio, cada julio después + la voz si existe (public/voz.wav) → public/mezcla.wav, −14 LUFS"""
import os, sys, subprocess, numpy as np; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ""); sys.path.insert(0, R + "src")
from video import SEM, FIN, NT, HZ, hora, KG
SR = 48000; N = int(FIN * SR); L = lambda f, ss=0: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", R + "public/" + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
voz = os.path.exists(R + "public/voz.wav"); m = L("musica.mp3")[:N]; m = np.vstack([m, np.zeros((N - len(m), 2))]) if len(m) < N else m.copy(); m *= (.10 if voz else .34) / max(1e-6, np.sqrt((m ** 2).mean())) * .3
f = int(2 * SR); m[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]
def golpe(f0, d, g): t = np.arange(int(d * SR)) / SR; return g * np.sin(2 * np.pi * (f0 * t + 14 * (1 - np.exp(-t * 26)) / 26)) * np.exp(-t * 13) * np.minimum(1, t / .006)
s = np.array([SEM(i / HZ)[0] for i in range(NT)]); T = [i / HZ for i in range(1, NT) if (s[i] - 22) // 46 > (s[i - 1] - 22) // 46]
h = np.array([hora(i / HZ) if KG(i / HZ)[0] > .3 and i / HZ < FIN - 2.2 else np.nan for i in range(NT)]); D = [i / HZ for i in range(1, NT) if (h[i] - 13) // 24 > (h[i - 1] - 13) // 24]; T = sorted(T + D); print("latidos:", np.round(T, 2).tolist())
for x in T:
    for d, g, h in ((0, .50, 52), (.24, .34, 60)):
        i = int((x - .1 + d) * SR); w = golpe(h, .6, g * (.62 if voz else 1))[:max(0, N - i)]; m[i:i + len(w)] += w[:, None]
if voz: v = L("voz.wav")[:N]; m[:len(v)] += v * .12 / np.sqrt((v[abs(v).max(1) > .02] ** 2).mean())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), R + "public/mezcla.wav"], input=m.tobytes(), check=True)
