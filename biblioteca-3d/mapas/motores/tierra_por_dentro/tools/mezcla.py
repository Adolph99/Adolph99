"""Música (CC0) + lava y golpes graves sintetizados + la voz si existe (public/voz.wav) -> out/mezcla.wav, -14 LUFS. Sin efectos en los acercamientos."""
import os, sys, subprocess, numpy as np; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', ''); sys.path.insert(0, R + 'src')
from scipy.signal import butter, sosfilt
from escenas import A, T1, T2, FIN, vacio
SR = 48000; N = int(FIN * SR); T = np.arange(N) / SR; g = np.random.default_rng(5)
L = lambda f, ss=0: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', R + 'public/' + f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
fil = lambda x, a, b: sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0); rms = lambda x: np.sqrt((x ** 2).mean()); env = lambda p: np.interp(T, *zip(*p))[:, None]
voz = os.path.exists(R + 'public/voz.wav'); m = L('musica.mp3', 20)[:N]; m = m / rms(m) * (.018 if voz else .10); m *= env([(0, .25), (T1, 1), (A['cuenta'], 1), (A['giro'] - .2, 1), (A['giro'] + .3, .55), (T2, .5), (FIN - 1.6, .5), (FIN, .15)])
lav = env([(0, 1), (T1 - .6, 1), (T1 + .5, 0), (T2 - .2, 0), (T2 + 1.2, 1), (FIN, 1)]); ru = fil(g.standard_normal((N, 2)), 28, 110); ru *= 1 + .5 * np.sin(T * 1.7)[:, None] * np.sin(T * .6 + 1)[:, None]; ru = ru * .3 + ru.mean(1, keepdims=True) * .7; m += ru / rms(ru) * .055 * lav
cr = np.zeros((N, 2)); k = g.random(int(FIN * 26)) * FIN
for x in k: i = int(x * SR); n = g.integers(60, 700); w = g.standard_normal(n) * np.exp(-np.linspace(0, 7, n)) * g.random() ** 3; p = g.random(); cr[i:i + n] += (w[:, None] * [p, 1 - p])[:N - i]
m += fil(cr, 500, 5200) * .10 * lav
def golpe(x, f0, d, v):
    i = int(x * SR); t = np.arange(int(d * SR)) / SR; w = v * np.sin(2 * np.pi * (f0 * t + 16 * (1 - np.exp(-t * 20)) / 20)) * np.exp(-t * 4.5 / d * 1.4) * np.minimum(1, t / .008); m[i:i + len(w)] += w[:max(0, N - i), None]
for x, f0, d, v in ((A['metal'] + .35, 40, 1.4, .24), (A['abre'] + .05, 36, 2.0, .34), (A['derr'], 44, 1.0, .20), (A['hunde'], 38, 1.3, .22), (A['treinta'], 36, 1.8, .30), (A['rastros'], 40, 1.6, .28)): golpe(x, f0, d, v * (.6 if voz else 1))
if voz: v = L('voz.wav')[:N]; ag = sosfilt(butter(2, (4800, 9500), 'band', fs=SR, output='sos'), v, axis=0); e = np.convolve(np.abs(ag).max(1), np.hanning(480) / 240, 'same'); u = np.percentile(e, 88); v = v - ag * (1 - np.minimum(1, (u / np.maximum(e, 1e-9)) ** .75))[:, None] * .8;  # suaviza las eses
if voz: m[:len(v)] += v * .12 / np.sqrt((v[abs(v).max(1) > .02] ** 2).mean())
# Con voz, volumen fijo y limitador: el nivelador automático subía la música en las pausas.
def saca(af): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-ar', str(SR), R + 'out/mezcla.wav'], input=m.tobytes(), check=True)
def lufs(): return float([l for l in subprocess.run(['ffmpeg', '-hide_banner', '-i', R + 'out/mezcla.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines() if ' I: ' in l][-1].split()[1])
if voz:
    G = 0.
    for _ in range(4): saca(f'volume={G}dB,aresample=192000,alimiter=limit=.84:attack=4:release=60:level=0:latency=1,aresample={SR}'); G += -14.4 - lufs()
else: saca('loudnorm=I=-14:TP=-1.2:LRA=11')
