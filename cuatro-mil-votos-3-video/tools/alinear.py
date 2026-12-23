"""Casa las palabras reconocidas en la voz con las del guion → src/palabras.json [{w,t,e,fin}].
Uso: python3 tools/reconocer.py MODELO public/voz.wav r.json && python3 tools/alinear.py r.json public/voz.wav"""
import json, re, sys, subprocess, unicodedata, difflib, numpy as np
R = json.load(open(sys.argv[1])); n = lambda s: re.sub(r"[^a-z0-9ñ]", "", unicodedata.normalize("NFD", s.lower().replace("ñ", "~")).encode("ascii", "ignore").decode().replace("~", "ñ"))
G = []
for tok in re.sub("—", " ", re.sub(r"(\w) —(?=\w)", r"\1, ", re.sub(r"—([.,:])", r"\1", open("plan/guion_parte3.txt").read()))).split():
    w = re.sub(r"[«»]", "", tok)
    if re.search(r"\w", w): G.append(dict(w=re.sub(r"[.,:]+$|\.\.\.$", "", w), fin=bool(re.search(r"[.,:?!]$", w)), punto=bool(re.search(r"[.?!:]$", w))))
g, r = [n(x["w"]) for x in G], [n(x[0]) for x in R]; A, B = len(g), len(r)
sim = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio()
D = np.zeros((A+1, B+1)); D[1:, 0] = -.4*np.arange(1, A+1); D[0, 1:] = -.4*np.arange(1, B+1); P = np.zeros((A+1, B+1), int)
for i in range(1, A+1):
    for j in range(1, B+1):
        c = [D[i-1, j-1] + 2*sim(g[i-1], r[j-1]) - .7, D[i-1, j]-.4, D[i, j-1]-.4]; P[i, j] = int(np.argmax(c)); D[i, j] = c[P[i, j]]
i, j, M = A, B, {}
while i and j:
    if P[i, j] == 0: M[i-1] = j-1; i -= 1; j -= 1
    elif P[i, j] == 1: i -= 1
    else: j -= 1
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
dur = len(x)/16000; e = np.array([np.sqrt(np.mean(x[k:k+320]**2)) for k in range(0, len(x)-320, 160)]); voz = e > max(.006, np.percentile(e, 95)*.06)
ks = sorted(M); T = np.interp(range(A), ks, [R[M[k]][1] for k in ks])
def arranque(t):   # si la palabra abre frase, la lleva al comienzo real del sonido
    k = int(t*100); lo, hi = max(0, k-45), min(len(voz)-1, k+30)
    c = [q for q in range(lo+1, hi) if voz[q] and not voz[max(0, q-8):q].any()]; return min(c, key=lambda q: abs(q-k))/100 if c else t
for k in range(A):
    if k == 0 or G[k-1]["fin"]: T[k] = arranque(T[k])
for k in range(1, A): T[k] = max(T[k], T[k-1] + .06)
for k, w in enumerate(G):
    f = T[k+1] if k+1 < A else dur
    if w["fin"]:
        q = int(T[k]*100)+8
        while q < len(voz)-1 and q/100 < f and voz[q:q+14].any(): q += 1
        f = min(f, q/100+.05)
    w["t"], w["e"] = round(float(T[k]), 3), round(float(f), 3)
json.dump(dict(dur=round(dur, 3), palabras=G), open("src/palabras.json", "w"), ensure_ascii=False)
print(A, "palabras;", sum(1 for k in M if sim(g[k], r[M[k]]) > .6), "bien casadas; dura", round(dur, 1), "s"); print("dudosas:", [(G[k]["w"], R[M[k]][0] if k in M else "—") for k in range(A) if k not in M or sim(g[k], r[M[k]]) <= .6])
