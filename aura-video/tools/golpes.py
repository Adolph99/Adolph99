"""Envolvente de la canción a 120 muestras/s para mover cámara y aura: python3 tools/golpes.py canción inicio dur"""
import sys, json, subprocess, numpy as np, os
a, i, d = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); sr = 24000
y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(i - .5), '-t', str(d + 1.5), '-i', a, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
h = 200; w = np.hanning(1024); n = (len(y) - 1024) // h; F = np.abs(np.fft.rfft(np.stack([y[k * h:k * h + 1024] * w for k in range(n)]), axis=1)); f = np.fft.rfftfreq(1024, 1 / sr); B = lambda a, b: np.sqrt((F[:, (f >= a) & (f < b)] ** 2).sum(1))
g, m, s = B(25, 130), B(300, 2500), B(4000, 11000); o = np.maximum(0, np.log1p(g) - np.log1p(np.r_[[0] * 5, g[:-5]])) ; c = np.maximum(0, np.log1p(s) - np.log1p(np.r_[[0] * 4, s[:-4]])) ; q = int(round((.5 - 512 / sr) * 120)); N = int(d * 120) + 60
R = lambda x: [round(float(v), 3) for v in np.clip(x / np.percentile(x, 98), 0, 1.3)[q:q + N]]
json.dump(dict(fps=120, grave=R(g), medio=R(m), golpe=R(o), caja=R(c)), open(os.path.join(os.path.dirname(__file__), '../public/golpes.json'), 'w'))
