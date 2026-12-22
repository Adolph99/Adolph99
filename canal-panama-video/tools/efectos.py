"""Efectos propios, sintetizados con tonos puros: nada de viento, olas ni ruido (sonaban a «shhh»). → public/sfx/*.ogg. Uso: python3 tools/efectos.py"""
import numpy as np, subprocess, os
SR = 48000; R = np.random.default_rng(7); os.makedirs('public/sfx', exist_ok=True)
t = lambda d: np.arange(int(d * SR)) / SR
def guarda(n, x):
    k = int(.004 * SR); x = x.copy(); x[:k] *= np.linspace(0, 1, k); q = int(.03 * SR); x[-q:] *= np.linspace(1, 0, q); x *= .8 / np.abs(x).max()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '6', f'public/sfx/{n}.ogg'], input=x.astype(np.float32).tobytes(), check=True)
def pone(x, y, a, g=1): i = int(a * SR); y = y[:max(0, len(x) - i)]; x[i:i + len(y)] += y * g
def tono(d, f0, f1, tau, arm=((1, 1),)): u = t(d); f = f1 + (f0 - f1) * np.exp(-u / (d * .18)); ph = 2 * np.pi * np.cumsum(f) / SR; return sum(g * np.sin(n * ph) for n, g in arm) * np.exp(-u / tau)
guarda('grave', tono(1.1, 120, 46, .28, ((1, 1), (2, .22))))                       # golpe redondo: cortes fuertes
guarda('toque', tono(.22, 620, 440, .045, ((1, 1), (2, .25))))                     # aparece un rótulo
guarda('marimba', tono(.7, 588, 587.3, .16, ((1, 1), (4, .22), (9.2, .04))))       # nota de madera: escalones y cifras
guarda('no', np.concatenate([tono(.17, 200, 185, .12, ((1, 1), (3, .3), (5, .1))), tono(.34, 150, 138, .16, ((1, 1), (3, .3), (5, .1)))]))
def burbuja(f, d=.09): u = t(d); return np.sin(2 * np.pi * (f * u + f * 2.6 * u * u)) * np.sin(np.pi * np.clip(u / d, 0, 1)) ** 1.5 * np.exp(-u / (d * .5))
x = np.zeros(int(8 * SR)); a = .05                                                 # agua que entra: gluglú
while a < 7.7: pone(x, burbuja(R.uniform(210, 620), R.uniform(.06, .13)), a, R.uniform(.35, 1)); a += R.uniform(.05, .17)
guarda('burbujas', x)
guarda('gota', burbuja(520, .12))
u = t(1.5); s = sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u / q) for f, g, q in ((98, 1, .5), (147, .5, .35), (233, .3, .22), (392, .12, .12))); guarda('compuerta', s)  # hojas de acero que encajan
u = t(2.4); m = np.clip(u / .18, 0, 1) * np.clip((2.4 - u) / .7, 0, 1); guarda('bocina', sum(g * np.sin(2 * np.pi * f * n * u + .3 * n) for f in (110, 138.6, 164.8) for n, g in ((1, 1), (2, .5), (3, .22), (4, .08))) * m)  # bocina de barco
x = np.zeros(int(8 * SR)); [pone(x, tono(.05, 1500 if i % 2 else 1150, 1100 if i % 2 else 850, .012), i * .25, 1) for i in range(32)]; guarda('reloj', x)
x = np.zeros(int(1.8 * SR)); [pone(x, tono(1.3, f, f, .35, ((1, 1), (2, .15))), i * .09, .8) for i, f in enumerate((587.3, 740, 880, 1174.7))]; guarda('brillo', x)  # arpegio breve
