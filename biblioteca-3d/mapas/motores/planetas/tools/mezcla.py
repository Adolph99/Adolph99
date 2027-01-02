"""Mezcla solo con el audio del reel -> out/mezcla.wav
0–24,9 tal cual · mientras gira la cámara, su ambiente inicial casi inaudible, que va creciendo · en 31,9 (la burbuja) vuelve el ritmo por su compás 5 (16,095 s) y acaba a compás."""
import subprocess, numpy as np, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.makedirs('out', exist_ok=True); r = 48000
FIN, G, ENTRA, C5 = 40.6, 31.9, 7.367, 16.095
x = np.frombuffer(subprocess.run('ffmpeg -v error -i public/reel.mp4 -vn -ac 2 -ar 48000 -f f32le -'.split(), capture_output=True, check=True).stdout, 'f4').reshape(-1, 2) * 10 ** (4.5 / 20)
n = int(FIN * r); t = np.arange(n) / r; y = np.zeros((n, 2), 'f4')
def pon(ini, fin, src, db):                                    # tiempos del vídeo, segundo del reel en que empieza, curva de volumen (t, dB)
    a, b = int(ini * r), min(int(fin * r), n); s = int(src * r); g = 10 ** (np.interp(t[a:b], *zip(*db)) / 20); y[a:b] += x[s:s + b - a] * g[:, None]
pon(0, 25.3, 0, [(0, 0), (24.88, 0), (25.05, -14), (25.3, -70)])
pon(24.9, G - .10, ENTRA - (G - 24.9), [(24.9, -60), (25.2, -23), (27.8, -22), (30.2, -11), (31.6, -2), (31.72, -2), (31.8, -60)])
pon(G - .012, FIN, C5 - .012, [(G - .012, -40), (G - .004, 0), (FIN - .02, 0), (FIN, -40)])
p = subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i - -af alimiter=limit=0.97:level=0 -c:a pcm_s16le out/mezcla.wav'.split(), input=y.tobytes(), check=True)
