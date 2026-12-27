"""guion_tts.txt + salida de tools/reconocer.py -> datos/palabras.json [[palabra, segundo], …]. Une letra a letra, así aguanta nombres de marca mal reconocidos.
Uso: python3 tools/alinear.py reconocido.json"""
import sys, re, json, unicodedata, difflib, subprocess, numpy as np
n = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode()); W = open("guion_tts.txt").read().split(); R = [r for r in json.load(open(sys.argv[1])) if n(r[0])]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "public/voz.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); DUR = len(x) / 16000
a = "".join(n(w) for w in W); b = "".join(n(r[0]) for r in R); tb = []
for i, r in enumerate(R): k = len(n(r[0])); f = min(R[i + 1][1] if i + 1 < len(R) else DUR, r[1] + .11 * k); tb += [r[1] + (f - r[1]) * j / k for j in range(k)]
P = [(0, 0.)] + [(m.a + j, tb[m.b + j]) for m in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks() for j in range(m.size)] + [(len(a), DUR)]; ta = np.interp(np.arange(len(a)), *zip(*P)); o = []; k = 0
for w in W: o.append(float(ta[min(k, len(ta) - 1)]) + .06); k += len(n(w))
e = 20 * np.log10(np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-6); on = e > -38; A = np.array([j / 100 for j in range(9, len(on) - 4) if on[j:j + 4].all() and not on[j - 9:j].any()])      # arranques tras una pausa
for i in range(1, len(W)):
    if W[i - 1][-1] in ".,!?" and len(A):
        q = A[np.argmin(abs(A - o[i]))]
        if abs(q - o[i]) < .25: o[i] = float(q)
for i in range(1, len(o)): o[i] = max(o[i], o[i - 1] + .05)
o[0] = 0.; json.dump([[w, round(t, 2)] for w, t in zip(W, o)], open("datos/palabras.json", "w"), ensure_ascii=False); print(round(DUR, 2), "s"); print(" ".join(f"{w}@{t:.2f}" for w, t in zip(W, o)))
