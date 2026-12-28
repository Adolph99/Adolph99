"""Monta la música del reel de referencia (DhdhfAiPJ8b, «Montagem Uranium», 19,4 s) para esta historia de 38,45 s.
Uso: python3 tools/musica.py original.wav audio/musica.wav
Medido en el original: compases de 8 pulsos (4,6526 s; pulso .58158 s) que empiezan en .212, 4.864, 9.517 (golpe), 14.169 y 18.82.
Orden: A B D1 D2 | golpe+B D1 D2 | golpe+A y se apaga. Todos los empalmes caen en principio de compás."""
import sys, numpy as np, soundfile as sf
x, sr = sf.read(sys.argv[1]); C = 4.65264; s0 = .212; INI = .132; DUR = 38.45
i = lambda t: int(round(t * sr)); out = np.zeros((i(DUR), x.shape[1]))
def pon(a, b, en, fin=.012, fout=.012, g=1.):
    s = x[i(a):i(b)].copy() * g; u = np.arange(len(s)) / sr; e = np.minimum(1, u / fin) * np.minimum(1, (len(s) / sr - u) / fout); s *= np.clip(e, 0, 1)[:, None]
    k = i(en); s = s[:max(0, len(out) - k)]; out[k:k + len(s)] += s
b = lambda n: s0 - INI + n * C
pon(INI, s0 + 4 * C - .07, 0, .004)                          # primera vuelta entera
pon(s0 + 4 * C - .076, 19.38, b(4) - .076, .006, .45)        # el golpe con el que acaba el original…
pon(s0 + C - .076, s0 + 4 * C - .07, b(4) - .076, .05)       # …sobre la segunda voz; sigue hasta el final del segundo golpe
pon(s0 + 4 * C - .076, 19.38, b(7) - .076, .006, .5)
pon(s0 + .35, s0 + C + 2.0, b(7) + .35, .3, 3.2)             # la primera voz, y se apaga
out *= min(1, .97 / np.abs(out).max()); sf.write(sys.argv[2], out, sr); print('compases', [round(b(n), 3) for n in range(8)], 'dur', len(out) / sr)
