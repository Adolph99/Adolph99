"""Corta las dos voces, acorta pausas y las coloca en la línea de tiempo → public/voz.wav y src/palabras.js. Uso: python3 voz/corta.py
Los inicios de cada frase y el texto de los subtítulos salen de src/tiempos.js; aquí se escriben allí las duraciones reales."""
import json, re, subprocess, numpy as np
SR = 48000; n, a = 'narrador', 'abuelo'; PAL = json.load(open('voz/palabras.json'))
# frase: voz y trozos [desde, hasta] (segundos de la toma), con la pausa que se deja entre trozos
F = [(n, [(0, 3.42)]), (n, [(4.33, 5.25)]), (n, [(6.62, 9.92)]), (n, [(10.6, 12.35)]), (n, [(13.12, 14.8), (15.28, 16.15)], .48), (n, [(17.25, 18.05)]), (n, [(19.13, 21.6)]), (n, [(22.66, 23.42), (23.94, 25.3)], .32), (n, [(26.46, 28.65)]), (n, [(29.6, 31.63)]), (n, [(32.46, 33.2)]), (n, [(34.23, 35.05), (35.45, 36.52)], .22), (n, [(37.45, 39.08)]), (n, [(40.07, 40.8), (41.37, 42.05)], .38), (n, [(43.07, 44.85)]), (a, [(0, .85), (1.62, 4.6)], .42), (a, [(5.55, 7.6)]), (a, [(8.70, 12.74)]), (n, [(55.5, 57.6)]), (n, [(58.72, 60.54)])]
def carga(f): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'voz/{f}.flac', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64); h = SR // 50; r = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); return x / np.sqrt((r[r > r.max() * .06] ** 2).mean()) * 10 ** (-20 / 20)
X = {f: carga(f) for f in (n, a)}; s = open('src/tiempos.js', encoding='utf8').read(); DUR = float(re.search(r'DUR = ([\d.]+)', s)[1]); V = re.findall(r"\[0, ([\d.]+), ([\d.]+), '([^']*)'\]", s); assert len(V) == len(F), len(V)
y = np.zeros(int(DUR * SR)); P = []; ant = 0
for (f, S, *p), (_, ini, sub) in zip(F, V):
    z = np.concatenate([X[f][int(q * SR):int(r * SR)] for q, r in S]); h = SR // 50; e = np.sqrt((z[:len(z) // h * h].reshape(-1, h) ** 2).mean(1)); niv = 20 * np.log10(np.sqrt((e[e > e.max() * .1] ** 2).mean())); gan = 10 ** (.7 * (-20 - niv) / 20) # frases más parejas
    t = float(ini); assert t > ant, ini; ts = []; w0 = [(c + .17, w) for c, w in PAL[f]]
    for k, (q, r) in enumerate(S):
        x = X[f][int(q * SR):int(r * SR)].copy(); e, g = int((.004 if q == 0 else .02) * SR), int(.05 * SR); x[:e] *= np.linspace(0, 1, e); x[-g:] *= np.linspace(1, 0, g); i = int(t * SR); y[i:i + len(x)] += x * gan
        d = [(min(max(q, c), r - .35), w) for c, w in w0 if q - .25 <= c < r + .1]
        for j, (c, w) in enumerate(d):
            m = 3 if w == '78' else 1; sg = d[j + 1][0] if j + 1 < len(d) else r; ts += [t + c - q + (sg - c) * u / m for u in range(m)]
        t += r - q + (p[0] if k < len(S) - 1 else 0)
    pal = sub.replace('|', ' ').split(); assert not sub or len(pal) == len(ts), (sub, len(pal), len(ts)); P.append([round(v, 2) for v in ts]); print(f'{ini} → {t:.2f}  (pausa previa {float(ini) - ant:.2f})  {sub}'); ant = t
    s = s.replace(f"[0, {_}, {ini}, '{sub}']", f"[0, {t - float(ini):.2f}, {ini}, '{sub}']")
open('src/tiempos.js', 'w', encoding='utf8').write(s); open('src/palabras.js', 'w').write('// generado por voz/corta.py: segundo del vídeo en que empieza cada palabra\nexport const PAL = ' + json.dumps(P) + ';\n')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', 'public/voz.wav'], input=y.astype(np.float32).tobytes(), check=True)
