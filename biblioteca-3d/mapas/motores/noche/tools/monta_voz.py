"""Abre un silencio después de «sus luces…» para el pestañazo y el apagón de Cuba -> public/voz_montada.wav, datos/montaje.json y publicar/palabras.json corridas.
Con una voz nueva: borrar datos/montaje.json y pasar antes palabras.py. Si montaje.json ya existe, solo rehace el audio con el mismo corte. HUECO = segundos de silencio añadidos."""
import json, os, wave, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ""); HUECO = 2.85
w = wave.open(R + "public/voz.wav"); sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).copy(); P = json.load(open(R + "publicar/palabras.json"))
HECHO = os.path.exists(R + "datos/montaje.json")
i = next(i for i, q in enumerate(P) if q["p"] == "luces…"); a, b = P[i]["a"] + .25, P[i + 1]["a"] + .12; e = np.convolve(np.abs(v[int(a * sr):int(b * sr)].astype(float)), np.ones(sr // 40) / (sr // 40), "same"); c = a + int(e.argmin()) / sr; c = json.load(open(R + "datos/montaje.json"))["corte"] if HECHO else c; k = int(c * sr); f = int(.03 * sr)
print("corte", round(c, 3), "nivel", e.min(), P[i], P[i + 1]); x, y = v[:k].astype(float), v[k:].astype(float); x[-f:] *= np.linspace(1, 0, f); y[:f] *= np.linspace(0, 1, f); s = np.r_[x, np.zeros(int(HUECO * sr)), y].astype(np.int16)
o = wave.open(R + "public/voz_montada.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(s.tobytes()); o.close()
if HECHO: raise SystemExit
for j, q in enumerate(P):
    if j > i: q["a"] = round(max(q["a"], c) + HUECO, 2); q["b"] = round(q["b"] + HUECO, 2)
P[i]["b"] = min(P[i]["b"], round(c, 2)); json.dump(P, open(R + "publicar/palabras.json", "w"), ensure_ascii=False, indent=0); json.dump(dict(corte=round(c, 3), hueco=HUECO, fin=round(len(s) / sr, 3)), open(R + "datos/montaje.json", "w"))
