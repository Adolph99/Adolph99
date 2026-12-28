"""Coloca la voz sobre los tiempos del vídeo ya hecho: cada frase empieza cuando empieza en el vídeo; solo se tocan los silencios, nunca la velocidad."""
import sys, json, wave, numpy as np
S = sys.argv[1]; E = json.load(open(S + "/est.json")); W = json.load(open(S + "/pal_raw.json")); P = E["PAL"]
f = wave.open(S + "/voz_nueva.wav"); sr = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype("f4")
n = int(.03 * sr); en = np.convolve(x ** 2, np.ones(n) / n, "same"); db = 10 * np.log10(en / 32768 ** 2 + 1e-10)
# trozos: se parte en la puntuación donde hay silencio de verdad
C = [[0, 0]]; co = [0]
for i in range(1, len(W)):
    if W[i - 1][0][-1] not in ".:,?": continue
    a, b = int((W[i - 1][1] + .1) * sr), int((W[i][1] + .03) * sr); q = db[a:b] < -45
    if not q.any(): print("sin silencio tras", W[i - 1][0]); continue
    # tramo de silencio más largo
    d = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); r = max(zip(d[::2], d[1::2]), key=lambda z: z[1] - z[0]); largo = (r[1] - r[0]) / sr
    if largo < .1: print("silencio corto", round(largo, 2), W[i - 1][0]); continue
    co.append(a + int(r[0] + (r[1] - r[0]) * .7)); C.append([i, largo])
co.append(len(x)); m = int(.01 * sr); y = np.zeros(int((E["FIN"] + .2) * sr), "f4"); o = [None] * len(W); fin = 0; peor = []
for k, (i, sil) in enumerate(C):
    j = C[k + 1][0] if k + 1 < len(C) else len(W); s = x[co[k]:co[k + 1]].copy(); s[:m] *= np.linspace(0, 1, m); s[-m:] *= np.linspace(1, 0, m)
    nueva = i == 0 or P[i][2] != P[i - 1][2]; ini = W[i][1] - co[k] / sr         # silencio que lleva delante
    pos = P[i][1] - ini                                                           # donde debería caer
    if k:
        minimo = fin                                                              # como poco, la pausa natural
        pos = max(pos, minimo)
        if not nueva: pos = min(pos, fin + .45)                                   # dentro de la frase no se abre más de .45 s
    a = int(max(0, pos) * sr); y[a:a + len(s)] += s[:max(0, len(y) - a)]; fin = a / sr + len(s) / sr
    for w in range(i, j): o[w] = round(W[w][1] - co[k] / sr + a / sr, 2)
    peor.append((round(o[i] - P[i][1], 2), P[i][2], P[i][0]))
print("fin de la voz", round(o[-1], 2), "fin previsto", round(P[-1][1], 2), "vídeo", round(E["FIN"], 2))
print("arranque de frase, voz − vídeo:", [(c, d) for (d, c, w), (i, _) in zip(peor, C) if i == 0 or P[i][2] != P[i - 1][2]])
d = np.array([o[i] - P[i][1] for i in range(len(W))]); print("todas las palabras: media", d.mean().round(2), "p5/p95", np.percentile(d, [5, 95]).round(2), "mín/máx", d.min().round(2), d.max().round(2))
print("mayores:", [(P[i][2], P[i][0], round(d[i], 2)) for i in np.argsort(-abs(d))[:14]])
g = [(round(o[i] - o[i - 1], 2), P[i - 1][0]) for i in range(1, len(W))]; print("huecos mayores:", sorted(g)[-12:])
z = wave.open(S + "/voz_col.wav", "wb"); z.setnchannels(1); z.setsampwidth(2); z.setframerate(sr); z.writeframes(np.round(np.clip(y, -32767, 32767)).astype("<i2").tobytes()); z.close()
json.dump([[w[0], t] for w, t in zip(W, o)], open(S + "/palabras_col.json", "w"), ensure_ascii=False)
