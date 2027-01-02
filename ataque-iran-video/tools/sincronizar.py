"""guion_tts.txt + salida de tools/reconocer.py -> publicar/palabras.json [[palabra, segundo], ...]. Uso: python3 tools/sincronizar.py reconocido.json"""
import sys, json, re, difflib, subprocess, unicodedata, numpy as np
G = open("guion_tts.txt").read()
for a, b in (("B uno", "B-1"), ("F treinta y cinco", "F-35"), ("cincuenta cincuenta", "50-50"), ("setenta treinta", "70-30")): assert a in G, a; G = G.replace(a, b)      # así sale en los subtítulos
W = G.split(); R = json.load(open(sys.argv[1])); n = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
a, b = [n(w) for w in W], [n(r[0]) for r in R]; T = [None] * len(W)
for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
    if op == "equal": T[i0:i1] = [r[1] for r in R[j0:j1]]
    else:
        print("distinto:", W[i0:i1], [r[0] for r in R[j0:j1]]); assert any(ch.isdigit() for q in b[j0:j1] for ch in q) or difflib.SequenceMatcher(None, "".join(a[i0:i1]), "".join(b[j0:j1])).ratio() > (.45 if i1 - i0 > 1 else -1), "la voz no dice lo mismo que el guion"
        T[i0:i1] = [R[j0 + (j1 - j0) * k // (i1 - i0)][1] for k in range(i1 - i0)]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "public/voz.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
e = 20 * np.log10(np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-6); on = e > -40; arr = np.array([j / 100 for j in range(18, len(on) - 4) if on[j:j + 4].all() and not on[j - 18:j].any()])
o = [0.] + [t + .08 for t in T[1:]]     # el reconocedor se adelanta unos 0,08 s; tras una pausa manda el arranque real de la voz
for i in range(1, len(W)):
    if W[i - 1][-1] in ".,:?…" and len(arr):
        k = arr[np.argmin(abs(arr - T[i] - .08))]
        if abs(k - T[i] - .08) < .22: o[i] = float(k)
h = np.abs(x)[:len(x) // 160 * 160].reshape(-1, 160).max(1) < .015; P = []; i = 0      # pausas reales: tras punto, la palabra empieza donde acaba la pausa
while i < len(h):
    j = i
    while j < len(h) and h[j]: j += 1
    if j - i >= 11: P.append(j / 100)
    i = max(j, i + 1)
for i in range(1, len(W)):
    if W[i - 1][-1] in ".:?…" and P:
        k = min(P, key=lambda q: abs(q - o[i]))
        if abs(k - o[i]) < .5: o[i] = k
for i in range(1, len(o)): o[i] = max(o[i], o[i - 1] + .06)
json.dump([[w, round(t, 2)] for w, t in zip(W, o)], open("publicar/palabras.json", "w"), ensure_ascii=False); print(len(W), "palabras; última", W[-1], round(o[-1], 2))
