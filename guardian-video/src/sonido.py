"""Mezcla: música CC0, viento y efectos; aullido, gruñidos, pasos y jadeo hechos por síntesis."""
import sys, os, subprocess, numpy as np; from scipy.signal import butter, sosfilt, fftconvolve
A = os.path.dirname(os.path.abspath(__file__)) + '/../sonido/'; SR = 48000; rg = np.random.default_rng(3)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from planos_lista import PLANOS_D; D = [d for _, d in PLANOS_D]; T = np.r_[0, np.cumsum([round(d * 24) / 24 for d in D])]; FIN = T[-1]; P = lambda q, t=0: T[q - 1] + t
mix = np.zeros((int(FIN * SR) + SR, 2))
def lee(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A + n + '.ogg', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').reshape(-1, 2).astype('f8')
def pon(x, t, db=0., pan=0.):
    x = x if x.ndim == 2 else np.c_[x, x]; i = int(t * SR); g = 10 ** (db / 20) * np.array([1 - max(pan, 0), 1 + min(pan, 0)]); n = min(len(x), len(mix) - i)
    if n > 0: mix[i:i + n] += x[:n] * g
def env(x, pts): t = np.arange(len(x)) / SR; e = np.interp(t, *zip(*pts)); return x * (e[:, None] if x.ndim == 2 else e)
def ban(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def baj(x, a, o=2): return sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x, axis=0)
def norma(x): return x / (np.abs(x).max() + 1e-9)
def eco(x, s=2.6, m=.5): n = int(s * SR); ir = rg.normal(size=n) * np.exp(-np.arange(n) / SR * 6.9 / s); ir = baj(ir, 2600); ir /= np.sqrt((ir ** 2).sum()); y = fftconvolve(np.r_[x, np.zeros(n)], ir); return np.r_[x, np.zeros(n)] * (1 - m) + y[:len(x) + n] * m
def aullido(f0=390, d=2.6, s=0):
    t = np.arange(int(d * SR)) / SR; u = t / d; f = f0 * np.interp(u, [0, .16, .30, .72, 1], [.62, 1.0, 1.10, 1.03, .70]) * (1 + .009 * np.sin(2 * np.pi * 5.1 * t + s) * u); f = f * (1 + .004 * baj(rg.normal(size=len(t)), 9) * 40); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, .42), (3, .20), (4, .07), (5, .03))) + ban(rg.normal(size=len(t)), 500, 1600) * .05; return norma(eco(env(x, [(0, 0), (.25, .7), (d * .4, 1), (d * .8, .6), (d, 0)]), 3.4, .62))
def grunido(d, f0=62, s=0, fu=1.):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + .16 * np.sin(2 * np.pi * .9 * t + s) + baj(rg.normal(size=n), 14) * 5); ph = np.cumsum(f) / SR; k = (ph % 1); pul = np.exp(-k * 7) * (1 + .5 * baj(rg.normal(size=n), 60) * 8); r = rg.normal(size=n) * np.exp(-k * 5); x = pul - pul.mean() + .55 * r; x = ban(x, 90, 420) * 1.3 + ban(x, 480, 1050) * .8 + ban(x, 1500, 2700) * .22; x *= 1 + .5 * np.sin(2 * np.pi * 24 * t + 2 * np.sin(5 * t)); return norma(np.tanh(norma(env(x, [(0, 0), (.12, 1), (d * .7, .85), (d, 0)])) * 2.2 * fu))
def ladrido(f0=300, s=0):
    d = .26; n = int(d * SR); t = np.arange(n) / SR; f = f0 * np.interp(t, [0, .04, .12, d], [.8, 1.35, 1.0, .55]) ; ph = 2 * np.pi * np.cumsum(f) / SR; x = np.tanh(2.6 * (np.sin(ph) + .6 * np.sin(2 * ph + .5) + .4 * np.sin(3 * ph) + .5 * np.sin(ph / 2))) + rg.normal(size=n) * .55; x = ban(x, 170, 700) + .75 * ban(x, 750, 1500) + .25 * ban(x, 2200, 3800); return norma(eco(env(x, [(0, 0), (.012, 1), (.09, .8), (d, 0)]), .9, .28))
def crujido(f=1.): d = .20; n = int(d * SR); x = rg.normal(size=n) * (rg.random(n) < .25); return norma(ban(x, 500, 5200) * np.exp(-np.arange(n) / SR * 22) + .8 * baj(rg.normal(size=n), 260) * np.exp(-np.arange(n) / SR * 30) * 2) * f
def boom(f=46, d=1.6): t = np.arange(int(d * SR)) / SR; return norma(np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 3.2))
def jadeo(d=.2): n = int(d * SR); return norma(ban(rg.normal(size=n), 700, 3200) * np.sin(np.pi * np.arange(n) / n) ** 1.4)
def tono(x, st):
    if not st: return x
    k = 2 ** (st / 12); t = np.arange(0, len(x) - 1, k); return np.c_[np.interp(t, np.arange(len(x)), x[:, 0]), np.interp(t, np.arange(len(x)), x[:, 1])]      # más grave y más lento
def golpe(b):
    """segundo en que rompe la canción: mayor salto de graves sostenidos"""
    e = baj(b.mean(1), 150) ** 2; h = SR // 20; e = e[:len(e) // h * h].reshape(-1, h).mean(1); c = np.r_[0, np.cumsum(e)]; n = 80; k = np.arange(n, len(e) - n); s = np.log10((c[k + n] - c[k]) / n + 1e-6) - np.log10((c[k] - c[k - n]) / n + 1e-6)
    t = k[np.argmax(s)]; r = np.arange(max(t - 10, 1), min(t + 11, len(e))); return float(r[np.argmax(e[r] - e[r - 1])] * h / SR)
def main(sal):
    # música: la batalla sube justo en el choque; piano desde la calma
    mus = 0. if 'SIN_MUSICA' in os.environ else 1.      # SIN_MUSICA=1: solo efectos, para poner la canción desde la app
    hit = P(9, .80); can = os.environ.get('CANCION')      # CANCION=archivo [CAE=segundo del golpe]: la canción entra a tope justo en el choque
    if can and mus:
        b = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', can, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').reshape(-1, 2).astype('f8'); b = b / (np.percentile(np.abs(b), 99.5) + 1e-9) * .55
        cae = float(os.environ['CAE']) if 'CAE' in os.environ else golpe(b); print('golpe de la canción en', round(cae, 2)); sil = max(0, int((hit - cae) * SR)); x = np.concatenate([np.zeros((sil, 2)), b[max(0, int((cae - hit) * SR)):]]); fin = int(P(14, 2.6) * SR); x = np.concatenate([x, np.zeros((max(0, fin - len(x)), 2))])[:fin]
        T = np.arange(len(x)) / SR; k = np.interp(T, [P(14, -.3), P(14, .7)], [0, 1])[:, None]; x = x * (1 - k) + baj(x, 420) * k      # al volver el perro la canción se ahoga
        pon(env(x, [(0, .0), (.8, .5), (P(6), .6), (hit - 1.0, .85), (hit - .5, .12), (hit - .02, .06), (hit, 1.55), (P(13, 1.2), 1.5), (P(14, .5), .8), (P(14, 1.4), .3), (P(14, 2.5), 0)]), 0)
    else:
        b = lee('batalla') * mus; x = b[int((SUBE - hit) * SR):]; x = env(x[:int(P(14, .9) * SR)], [(0, 0), (1.2, .9), (hit - .5, 1.), (hit - .12, .15), (hit, 1.15), (P(13, 1.2), 1.1), (P(14, .85), 0)]); pon(x, 0, -1.)
    p = lee('piano_cuerdas_cc0') * mus; p = tono(p, float(os.environ.get('TONO', 0))); L = FIN - P(14, .7); pon(env(p[:int((L + .9) * SR)], [(0, 0), (.4, 1), (L - 1.6, 1.), (L + .5, 0)]), P(14, .7), 6.5)
    sola = mix.copy()
    v = lee('viento'); vv = np.concatenate([v, v]); vv = vv[:int(FIN * SR)]; pon(env(vv, [(0, 1), (P(2), 1), (P(2, .1), .5), (P(3), .55), (P(3, .1), 1.2), (P(5), 1), (P(8), .8), (P(14), .9), (P(15), .6), (P(16), .22), (FIN - .8, .18), (FIN, 0)]), 0, -7)
    pon(aullido(385), .15, -11, -.4); pon(aullido(450, 2.1, 1), P(5, 1.35), -14, .5); pon(aullido(350, 2.4, 2), P(6, .1), -13, .2)
    bo = lee('bombo')
    for t in (.04, 1.36, 2.02): pon(boom(42), t, -8)
    for i in range(8): pon(crujido(), .12 + i * .475, -17)
    pon(lee('tela')[:int(1.3 * SR)], P(2, 1.5), -14); pon(ladrido(330), P(2, 2.35), -10); pon(ladrido(300), P(2, 2.68), -9)
    for q, T_ in ((3, .54), (4, .52 / .62)):
        d = D[q - 1]; t = 0
        while t < d - .1:
            for k, o in enumerate((0, .09, .47, .60)): pon(crujido(), P(q, t + o * T_), -11 - 2 * (k % 2)); pon(boom(70, .25), P(q, t + o * T_), -19)
            pon(jadeo(.17), P(q, t + .2 * T_), -19); t += T_
    la = lee('latido'); lt = norma(np.r_[boom(52, .16), np.zeros(int(.07 * SR)), boom(46, .22) * .75])
    for i in range(9): pon(lt, P(5, .2 + i * .66), -8)
    for i in range(4): pon(jadeo(.32), P(5, .1 + i * .8), -25)
    for i in range(3):      # paso de cuatro tiempos: trasera, delantera, trasera, delantera
        for k, o in enumerate((0, .21, .50, .71)): t = (i + o) * 1.05; t < 3.35 and pon(crujido(), P(6, t + .02), -13 - 2.5 * (k % 2 == 0))
    pon(grunido(2.6, 58), P(6, .7), -13); pon(grunido(2.3, 64, 1), P(7, .05), -12, -.3); pon(grunido(2.2, 74, 2), P(7, .2), -13, .5)
    pon(grunido(1.3, 88, 1, 1.6), P(8, .05), -9); pon(lee('aire_largo'), P(8, .25), -5)
    pon(lee('aire'), P(9, .15), -5); go = lee('golpe'); pon(go, hit - .01, -1); pon(boom(40, 2.2), hit, -1); pon(ladrido(230), hit + .02, -9); pon(crujido(1.), hit + .5, -8)
    pon(ladrido(270), P(10, .10), -8); pon(grunido(2.5, 60, 2, 1.6), P(10, .25), -10)
    for q, a in ((11, (.05, .5, .85)), (12, (.0, .4)), (13, (.1, .6, 1.05))):
        for i, t in enumerate(a): pon(grunido(.42, 80 + 18 * i, i, 1.8), P(q, t), -11, (-.4, .3, 0)[i]); pon(boom(55, .7), P(q, t + .05), -6); pon(crujido(), P(q, t + .1), -8)
    pon(ladrido(260), P(12, .1), -9); pon(ladrido(285), P(13, .35), -10); pon(boom(38, 3.), P(13, 1.5), -4)
    for i in range(2):
        for o, g in ((0, -15), (.21, -12), (.50, -15), (.71, -18)): t = (i + o) * 1.35; t < 2.35 and pon(crujido(), P(14, t + .02), g)     # la pata mala pisa más flojo
    for i in range(3): pon(jadeo(.45), P(14, .5 + i * 1.0), -24)
    pon(lee('tela')[int(2 * SR):int(3.4 * SR)], P(14, 2.3), -17)
    for t, g in ((.25, -7), (1.05, -8), (1.95, -9.5), (3.05, -12)): pon(lt, P(15, t), g)      # el corazón se apaga
    pj = lee('pajaros'); pon(env(pj[:int((FIN - P(16)) * SR)], [(0, 0), (1.5, 1), (FIN - P(16) - 1.5, 1), (FIN - P(16), 0)]), P(16), -19)
    for i in range(4): pon(crujido(), P(16, .15 + i * .5), -11)
    pon(jadeo(.5), P(17, 1.0), -24); pon(jadeo(.4), P(17, 2.4), -23); pon(lee('tela')[int(4 * SR):int(5.2 * SR)], P(17, 2.4), -17)
    if can and mus: ef = mix - sola; mix[:] = sola + env(ef, [(0, .85), (P(9, 1.5), .85), (P(10, .2), .5), (P(13, 1.3), .5), (P(14), .9), (FIN, 1)])      # en la pelea manda la canción
    y = mix[:int(FIN * SR)]; y = np.tanh(y * 1.1) ; import wave
    w = wave.open(sal, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y / max(1, np.abs(y).max()), -1, 1) * 32000).astype('<i2').tobytes()); w.close(); print('duración', FIN)
SUBE = 62.5
if __name__ == '__main__':
    if sys.argv[1] == 'mira': b = lee('batalla').mean(1); [print(round(t, 2), int(20 * np.log10(np.sqrt((b[int(t * SR):int((t + .25) * SR)] ** 2).mean()))), end=' | ') for t in np.arange(57, 72, .25)]
    else: main(sys.argv[1])
