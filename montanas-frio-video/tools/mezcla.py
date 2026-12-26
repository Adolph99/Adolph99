"""Música (CC0) y, si existe, la voz (public/voz.wav) → public/mezcla.wav, −14 LUFS. Sin efectos de olas ni de cámara."""
import os, sys, subprocess, numpy as np; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ""); sys.path.insert(0, R + "src")
from tiempos import FIN
SR = 48000; N = int(FIN * SR); A = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + "public/" + f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
voz = os.path.exists(R + "public/voz.wav"); m = A("musica.mp3")[:N]; assert len(m) == N, "la música es más corta que el vídeo"; m = m * ((.030 if voz else .10) / np.sqrt((m ** 2).mean())); a, f = int(.6 * SR), int(2.5 * SR); m[:a] *= np.linspace(0, 1, a)[:, None]; m[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]
if voz: v = A("voz.wav")[:N]; m[:len(v)] += v * .12 / np.sqrt((v[abs(v).max(1) > .02] ** 2).mean())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), R + "public/mezcla.wav"], input=m.tobytes(), check=True); print("mezcla", round(FIN, 1), "s", "con voz" if voz else "sin voz")
