"""Pieza de piano original para el vídeo → public/piano_original.ogg. Uso: python3 tools/compone.py carpeta-de-muestras
Muestras: npm pack @audio-samples/piano-velocity4, 5 y 6 (Salamander Grand Piano), descomprimidas en v4/, v5/ y v6/."""
import sys, glob, re, os, subprocess, numpy as np
SR = 48000; DUR = 61.5; B = sys.argv[1]; rng = np.random.default_rng(12); N = int(DUR * SR); S = {}
PC = dict(zip('C C# D D# E F F# G G# A A# B'.split(), range(12)))
def midi(s): m = re.match(r'([A-G])([#b]?)(\d)', s); return PC[m[1]] + (m[2] == '#') - (m[2] == 'b') + 12 * (int(m[3]) + 1)
for f in glob.glob(B + '/v*/**/*.ogg', recursive=True):
    m = re.match(r'([A-G])(s|#|%23)?(\d)v?(\d+)?\.ogg$', os.path.basename(f)); v = int(re.search(r'/v(\d)/', f)[1])
    if m: S.setdefault(v, {})[PC[m[1]] + (1 if m[2] else 0) + 12 * (int(m[3]) + 1)] = f
assert set(S) == {4, 5, 6} and all(len(q) > 25 for q in S.values()), {k: len(q) for k, q in S.items()}
memo = {}
def muestra(v, k):
    if (v, k) not in memo: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', S[v][k], '-ac', '2', '-ar', str(SR), '-t', '14', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64); a = np.abs(x).max(1); memo[v, k] = x[max(0, int(np.argmax(a > a.max() * .04)) - 60):]
    return memo[v, k]
sal = np.zeros((N, 2)); notas = 0
def nota(t, n, vel, fin): # vel 0–1; suena hasta que se levanta el pedal en fin
    global notas; notas += 1; n = midi(n); t = max(0, t + rng.normal(0, .009)); v = 4 if vel < .42 else 5 if vel < .66 else 6; k = min(S[v], key=lambda q: abs(q - n)); x = muestra(v, k); r = 2 ** ((n - k) / 12); m = min(int((fin - t + .55) * SR), int((len(x) - 2) / r)); p = np.arange(m) * r; i = p.astype(int); w = (p - i)[:, None]; y = x[i] * (1 - w) + x[i + 1] * w
    e = np.ones(m); d = int(.5 * SR); c = int((fin - t) * SR)
    if c < m: q = np.arange(m - c) / SR; e[c:] *= np.exp(-q * 9)
    e[-400:] *= np.linspace(1, 0, 400); ref = {4: .36, 5: .54, 6: .72}[v]; y = y * e[:, None] * (vel / ref) ** 1.1; a = int(t * SR); m = min(m, N - a); sal[a:a + m] += y[:m]
# compases de 3,7 s ajustados a los planos; el final se retrasa para caer tras «respuesta»
T = [.12 + 3.7 * i for i in range(15)] + [56.62]; C = .4625 # corchea
def bar(i, bajo, arp, mel=(), f=1.0, hasta=None): # arp: (corchea, nota); mel: (corchea, nota, vel)
    t = T[i]; z = (T[i + 1] if i + 1 < len(T) else DUR) + .12 if hasta is None else hasta; k = (T[i + 1] - t) / 8 if i + 1 < len(T) else C
    for j, n in enumerate(bajo.split()): nota(t + .018 * j, n, .46 * f, z)
    for q, n in arp: nota(t + q * k, n, (.34 + .05 * (q % 4 == 0) + rng.uniform(-.03, .03)) * f, z)
    for q, n, v in mel: nota(t + q * k + .012, n, v, z)
A = lambda s, ini=1, paso=1: [(ini + paso * i, n) for i, n in enumerate(s.split())]
# tema: una llamada (Do–Fa–Mi) que nadie contesta; al final se contesta al revés
bar(0, 'F2 C3', A('A3 E4 G4 E4', 1, 1), [(4, 'C5', .52), (5, 'F5', .58), (6, 'E5', .60)])
bar(1, 'A2 E3', A('G3 C4 E4 C4', 1, 1), [(6, 'D5', .48), (7, 'C5', .44)])
bar(2, 'D2 A2', A('F3 C4 E4 A4 E4 C4', 1, 1), [(7, 'C5', .46)])
bar(3, 'Bb1 F2', A('D3 A3 D4 F4', 1, 1), [(5, 'F5', .52), (6, 'E5', .56)])
bar(4, 'G2 D3', A('Bb3 F4', 1, 1), [(5, 'A4', .44)], .95)          # «Nunca lo llamé»: se queda casi sola
bar(5, 'D3', [(2, 'A3')], [(1, 'A4', .46), (4, 'F4', .42), (6, 'E4', .40)], .85) # el teléfono deja de sonar
bar(6, 'Bb1 F2', A('D3 A3 C4', 2, 1), [(6, 'D5', .42)], .85)        # la silla vacía
bar(7, 'A1 F2', A('C3 A3 C4 F4 C4 A3', 1, 1), [(7, 'G4', .46)], .95) # la libreta
bar(8, 'G2 D3', A('Bb3 D4 F4 A4 F4 D4', 1, 1), [(4, 'D5', .48), (7, 'C5', .46)])
bar(9, 'C2 G2', A('F3 Bb3 D4 G4 D4 Bb3 E4', 1, 1), [(3, 'C5', .50), (6, 'D5', .52)], 1.05)
bar(10, 'C#2 A2', A('E3 G3 Bb3 E4 G4 E4', 1, 1), [(4, 'C#5', .52), (7, 'E5', .54)], 1.05) # «y en la última, una carta»
bar(11, 'D2 A2', A('F3 C4 E4 A4 E4 C4 A3', 1, 1), [(0, 'F5', .62), (3, 'E5', .54), (6, 'C5', .52)], 1.12)
bar(12, 'Bb1 F2', A('D3 A3 C4 F4 C4 A3 D4', 1, 1), [(0, 'D5', .58), (2, 'F5', .62), (5, 'A5', .64)], 1.15)
bar(13, 'A1 E2', A('G3 C4 E4 G4 E4 C4 G3', 1, 1), [(0, 'G5', .62), (3, 'E5', .54), (6, 'C5', .50)], 1.1)
bar(14, 'Bb1 F2', [(1, 'D3'), (2, 'A3'), (3, 'D4'), (4, 'F4'), (5, 'Db4'), (6, 'G3')], [(3, 'D5', .46), (5, 'Db5', .48)], .95) # mayor → menor: «hoy tengo todo el tiempo»
bar(15, 'F2 C3', [(.5, 'A3'), (1, 'E4')], [(1.6, 'E5', .50), (2.5, 'F5', .48), (3.6, 'C5', .44)], .95, DUR)
# fieltro: algo menos de agudo; sala
f = np.fft.rfftfreq(N, 1 / SR); g = (1 / np.sqrt(1 + (f / 3400) ** 2)) * (1 / np.sqrt(1 + (38 / np.maximum(f, 1e-3)) ** 4)); sal = np.fft.irfft(np.fft.rfft(sal, axis=0) * g[:, None], N, axis=0)
n = int(2.6 * SR); ir = rng.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir[:int(.02 * SR)] = 0; L = N + n; q = np.fft.rfftfreq(L, 1 / SR); R = np.fft.rfft(ir, L, axis=0) / np.sqrt(1 + (q / 2600) ** 2)[:, None] * (q > 160)[:, None]; w = np.fft.irfft(np.fft.rfft(sal, L, axis=0) * R, L, axis=0)[:N]; sal += w * np.sqrt((sal ** 2).mean() / (w ** 2).mean()) * 10 ** (-11 / 20)
sal *= .7 / np.abs(sal).max(); print('notas', notas, 'rms por 4 s:', ' '.join('%.0f' % (20 * np.log10(np.sqrt((sal[i:i + 4 * SR] ** 2).mean()) + 1e-9)) for i in range(0, N - 4 * SR, 4 * SR)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libvorbis', '-q:a', '7', 'public/piano_original.ogg'], input=sal.astype(np.float32).tobytes(), check=True)
