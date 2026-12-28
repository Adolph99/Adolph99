"""src/guion.py + salida de tools/reconocer.py → publicar/palabras.json [[palabra, segundo], …]. Uso: python3 tools/sincronizar.py reconocido.json"""
import sys, json, re, difflib, subprocess, unicodedata, numpy as np
sys.path.insert(0, "src"); import guion
W = [w[0] for w in guion.PAL]; R = json.load(open(sys.argv[1])); n = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
a, b = [n(w) for w in W], [n(r[0]) for r in R]; T = [None] * len(W)
for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
    if op != "equal": print("distinto:", W[i0:i1], [r[0] for r in R[j0:j1]])
    if i1 - i0 == j1 - j0: T[i0:i1] = [r[1] for r in R[j0:j1]]
assert None not in T, "la voz no dice lo mismo que el guion"
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "public/voz.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
e = 20 * np.log10(np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-6); on = e > -40; arr = np.array([j / 100 for j in range(18, len(on) - 4) if on[j:j + 4].all() and not on[j - 18:j].any()])
o = [max(0., T[0])] + [t + .08 for t in T[1:]]; m = 0     # tras una pausa manda el arranque real de la voz
for i in range(1, len(W)):
    if W[i - 1][-1] in ".,:?" and len(arr):
        k = arr[np.argmin(abs(arr - T[i] - .08))]
        if abs(k - T[i] - .08) < .25: o[i] = float(k); m += 1
for i in range(1, len(o)): o[i] = max(o[i], o[i - 1] + .06)
json.dump([[w, round(t, 2)] for w, t in zip(W, o)], open("publicar/palabras.json", "w"), ensure_ascii=False); print(len(W), "palabras;", m, "ajustadas al arranque de la voz; última", W[-1], o[-1])
