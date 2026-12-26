"""Segundo de cada palabra: reconoce la voz (modelo CTC) y la casa con guion.json → datos/palabras.json. Uso: tools/palabras.py carpeta_del_modelo"""
import sherpa_onnx, numpy as np, json, sys, unicodedata, difflib, os, subprocess
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); M = sys.argv[1]; s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", R + "/public/voz.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
r = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=M + "/model.onnx", tokens=M + "/tokens.txt", num_threads=4); e = 20 * np.log10(np.sqrt((s[:len(s) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-6)
cor = [0.]
while len(s) / 16000 - cor[-1] > 18: a = int((cor[-1] + 8) * 100); w = np.convolve(e, np.ones(25) / 25, "same")[a:a + 900]; cor.append((a + int(w.argmin())) / 100)
cor.append(len(s) / 16000); L = []
for a, b in zip(cor, cor[1:]):
    st = r.create_stream(); st.accept_waveform(16000, s[int(a * 16000):int(b * 16000)]); r.decode_stream(st)
    for k, t in zip(st.result.tokens, st.result.timestamps): L += [(c, a + t) for c in k.replace("▁", " ")]
n = lambda x: "".join(c for c in unicodedata.normalize("NFD", x.lower()) if c.isalnum()); print("".join(c for c, _ in L)); rec = [(n(c), t) for c, t in L if n(c)]
W = [(q["id"], w) for q in json.load(open(R + "/guion.json")) for f in q["t"] for w in f.split()]; car = [(c, k) for k, (_, w) in enumerate(W) for c in n(w)]; T = {}
for a, b, l in difflib.SequenceMatcher(None, "".join(c for c, _ in car), "".join(c for c, _ in rec), autojunk=False).get_matching_blocks():
    for j in range(l): T.setdefault(car[a + j][1], []).append(rec[b + j][1])
k = sorted(T); ini = np.interp(range(len(W)), k, [min(T[q]) for q in k]); on = e > -35; arr = np.array([j / 100 for j in range(12, len(on) - 4) if on[j:j + 4].all() and not on[j - 12:j].any()])
for i in range(len(W)):      # tras una pausa manda el arranque real de la voz
    if (i == 0 or W[i - 1][1][-1] in ".,:…") and len(arr):
        q = arr[np.argmin(abs(arr - ini[i]))]
        if abs(q - ini[i]) < .5: ini[i] = q
for i in range(1, len(W)): ini[i] = max(ini[i], ini[i - 1] + .06)
fin = [min(ini[i + 1] if i + 1 < len(W) else len(s) / 16000, max(T.get(i, [ini[i]])) + .26) for i in range(len(W))]
json.dump([[a, w, round(float(x), 3), round(float(max(y, x + .05)), 3)] for (a, w), x, y in zip(W, ini, fin)], open(R + "/datos/palabras.json", "w"), ensure_ascii=False); print("sin casar:", [W[i][1] for i in range(len(W)) if i not in T]); print(" ".join(f"{w}@{x:.1f}" for (_, w), x in zip(W, ini)))
