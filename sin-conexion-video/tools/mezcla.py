"""Mezcla: tramo de la canción + avisos de mensaje + vibración del móvil. Uso: python3 tools/mezcla.py <canción>  → public/mezcla.wav"""
import sys, subprocess, wave
import numpy as np
SR, DUR, INICIO = 44100, 926 / 30, 140.11  # la canción entra en 2:20.11
VIB = [11.76, 13.77, 15.79, 17.80, 19.82, 21.76, 23.83, 25.85, 27.86, 29.88]
AVISOS = [6.52, 8.72]
N = int(DUR * SR)
rng = np.random.default_rng(4)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(INICIO), '-t', str(DUR + .5), '-i', sys.argv[1], '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
mus = np.frombuffer(raw, np.float32).reshape(-1, 2)[:N].astype(float) * .62
out = mus.copy()

def pon(x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:max(0, N - i)]
    out[i:i + len(x)] += np.stack([x * (1 - pan), x * (1 + pan)], 1) * g

def paso_bajo(x, fc, orden=2):
    X = np.fft.rfft(x, len(x) + 4096); f = np.fft.rfftfreq(len(x) + 4096, 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** (2 * orden)))[:len(x)]

def vibra(d=.98):
    t = np.arange(int(d * SR)) / SR
    f0 = 188 + 5 * (1 - np.exp(-t * 14)) + .6 * np.sin(2 * np.pi * 3 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(a * np.sin(k * ph + k) for k, a in [(1, 1), (2, .16), (3, .1), (5, .07), (6, .09), (8, .06), (10, .08), (11, .05), (13, .04)])
    x += .05 * paso_bajo(rng.standard_normal(len(t)), 2500) * (1 + np.sin(ph))
    return x * np.clip(t / .06, 0, 1) * np.clip((d - t) / .05, 0, 1)

def aviso():
    t = np.arange(int(1.2 * SR)) / SR
    return np.sin(2 * np.pi * 2113 * t) * np.exp(-t * 6) + .35 * np.sin(2 * np.pi * 1057 * t) * np.exp(-t * 9) + .25 * np.sin(2 * np.pi * 6430 * t) * np.exp(-t * 38)

for a in AVISOS: pon(aviso(), a, .10, .15)
for v in VIB:
    x = vibra()
    if v < 19: pon(paso_bajo(x, 900), v, .15)          # en el sueño llega apagada
    elif v < 21: pon(paso_bajo(x, 420), v, .05)        # en negro, casi imperceptible
    else: pon(x, v, .17, .25)                          # despierto: a su derecha
n = int(.25 * SR); out[-n:] *= np.linspace(1, 0, n)[:, None] ** .8
out[:int(.03 * SR)] *= np.linspace(0, 1, int(.03 * SR))[:, None]
out = np.tanh(out * 1.25) / np.tanh(1.25); out *= .7 / np.abs(out).max()
with wave.open('public/mezcla.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
