"""Alarga las pausas entre frases sin tocar la voz: public/voz_original.wav + publicar/palabras.json (de esa voz) → public/voz.wav y palabras.json nuevos.
Uso: python3 tools/pausas.py palabras_de_la_voz_original.json DURACION_DEL_VIDEO"""
import sys, json, wave, numpy as np
sys.path.insert(0, "src"); import guion
W = json.load(open(sys.argv[1])); meta = float(sys.argv[2]); f = wave.open("public/voz_original.wav"); sr = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype("f4")
peso = {c: p for c, _, p in guion.G}; dentro = {"esto:": .35, "México.": .4, "demás?": .4, "franja.": .35, "Lima.": .35, "Amazonia?": .4, "Chaco.": .4, "mucho?": .5, "tú?": .45}      # pausas dentro de una frase
cl = [w[2] for w in guion.PAL]; cortes = []
for i in range(len(W) - 1):
    p = peso[cl[i]] if cl[i] != cl[i + 1] else dentro.get(W[i][0], 0)
    if not p: continue
    a, b = int((W[i][1] + .12) * sr), int((W[i + 1][1] + .02) * sr); n = int(.03 * sr); e = np.convolve(x[a:b] ** 2, np.ones(n) / n, "same"); e[:n // 2] = e[-(n // 2):] = 1e18
    k = np.flatnonzero(e <= e.min() * 4 + 1); cortes.append((i, a + int(k[len(k) // 2]), p, float(np.sqrt(e.min()))))
fija = guion.FIN - len(x) / sr; extra = meta - W[-1][1] - (guion.FIN - guion.PAL[-1][1]); esc = extra / sum(c[2] for c in cortes); o = []; ini = 0; m = int(.012 * sr); d = np.zeros(len(W))
for i, k, p, r in cortes:
    s = x[ini:k].copy(); s[-m:] *= np.linspace(1, 0, m)
    if ini: s[:m] *= np.linspace(0, 1, m)
    o += [s, np.zeros(int(p * esc * sr), "f4")]; d[i + 1:] += int(p * esc * sr) / sr; ini = k; print(f"{W[i][0]:>14} +{p * esc:.2f} s   (nivel en el corte {20 * np.log10(r / 32768 + 1e-6):.0f} dB)")
s = x[ini:].copy(); s[:m] *= np.linspace(0, 1, m); y = np.concatenate([*o, s]); g = wave.open("public/voz.wav", "wb"); g.setnchannels(1); g.setsampwidth(2); g.setframerate(sr); g.writeframes(np.round(y).astype("<i2").tobytes()); g.close()
json.dump([[w, round(t + q, 2)] for (w, t), q in zip(W, d)], open("publicar/palabras.json", "w"), ensure_ascii=False); print("voz", len(y) / sr, "s; añadido", extra)
