"""Voz + música -> public/mezcla.wav (sin efectos de cámara ni olas). El vídeo empieza OFF s antes que la voz."""
import numpy as np, subprocess, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', ''); SR = 48000; D, OFF = 170., .7; N = int(SR * D)
def L(f, af='anull'): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', R + f, '-af', af, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean()); db = lambda d: 10 ** (d / 20)
v = L('voz.wav', 'highpass=f=70,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140'); voz = np.zeros((N, 2)); i = int(OFF * SR); n = min(len(v), N - i); voz[i:i + n] = v[:n]; f = int(.02 * SR); voz[i:i + f] *= np.linspace(0, 1, f)[:, None]; voz *= db(-18) / rms(voz)
m = L(os.environ.get('MUSICA', 'musica.mp3')); X = 5 * SR; mus = m[:N].copy()
while len(mus) < N: w = np.sin(np.linspace(0, np.pi / 2, X))[:, None]; q = m.copy(); a = mus.copy(); a[-X:] *= w[::-1]; q[:X] *= w; mus = np.vstack([a, np.zeros((len(q) - X, 2))]); mus[len(a) - X:] += q
mus = mus[:N]; mus[:SR] *= np.linspace(0, 1, SR)[:, None]; k = int(2.6 * SR); mus[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; mus *= db(-29) / rms(mus)
B = int(.05 * SR); e = np.abs(voz).max(1)[:N // B * B].reshape(-1, B).max(1); g = np.where(e > .02, db(-2.5), db(2.)); s = [g[0]]
for q in g[1:]: s.append(s[-1] + (q - s[-1]) * (.3 if q < s[-1] else .06))
mus *= np.interp(np.arange(N) / B, np.arange(len(s)), s)[:, None]; Y = voz + mus; Y = Y / np.abs(Y).max() * .9
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', R + os.environ.get('SALIDA', 'mezcla.wav')], input=Y.astype(np.float32).tobytes()); print('voz', round(20 * np.log10(rms(voz)), 1), 'música', round(20 * np.log10(rms(mus)), 1), 'música original', len(m) / SR, 's')
