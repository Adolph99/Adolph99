"""Pega el gancho nuevo a la voz de siempre: public/voz_gancho.wav + voz_cuerpo.wav desde «Fue aquí» -> public/voz.wav y publicar/palabras.json
Uso: python3 tools/reconocer.py CARPETA_PARAKEET public/voz_gancho.wav rec.json && python3 tools/une.py rec.json"""
import sys, json, re, difflib, subprocess, unicodedata, numpy as np, soundfile as sf
SR = 48000; CORTE = 11.80; PAUSA = .16      # «Fue aquí» empieza en 11,84 s de la voz original
def lee(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
rms = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean()); g, c = lee("public/voz_gancho.wav"), lee("public/voz_cuerpo.wav")[int(CORTE * SR):]; i = np.where(np.abs(g) > .015)[0]; a = max(0, i[0] - int(.03 * SR)); g = g[a:i[-1] + int(.06 * SR)]; g *= rms(c) / rms(g); H = CORTE + .05 * np.ceil((len(g) / SR + PAUSA - CORTE) / .05); x = np.r_[g, np.zeros(round(H * SR) - len(g)), c]      # múltiplo de .05 s: el cuerpo cae siempre en los mismos fotogramas y sus tramos valen aunque cambie el gancho
sf.write("public/voz.wav", x / max(1, np.abs(x).max() / .98), SR)
G = open("guion_gancho.txt").read().replace("Veinte mil", "20.000").split(); R = json.load(open(sys.argv[1])); n = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
A, B = [n(w) for w in G], [n(r[0]) for r in R]; T = [None] * len(G)
for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, A, B, False).get_opcodes():
    if op == "equal": T[i0:i1] = [r[1] for r in R[j0:j1]]
    elif i1 > i0: print("distinto:", G[i0:i1], [r[0] for r in R[j0:j1]]); assert j1 > j0, "la voz se salta palabras"; T[i0:i1] = [R[j0 + (j1 - j0) * k // (i1 - i0)][1] for k in range(i1 - i0)]
W = [[w, round(max(0., t + .08 - a / SR) if k else 0., 2)] for k, (w, t) in enumerate(zip(G, T))]; O = json.load(open("publicar/palabras_original.json")); k = next(i for i, q in enumerate(O) if q[0] == "Fue"); W += [[w, round(t - CORTE + H, 2)] for w, t in O[k:]]
json.dump(W, open("publicar/palabras.json", "w"), ensure_ascii=False); print("gancho", round(H, 2), "s; total", round(len(x) / SR, 1), "s")
