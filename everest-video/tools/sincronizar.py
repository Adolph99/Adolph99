"""guion.txt + salida de tools/reconocer.py -> publicar/palabras.json [[palabra, segundo], ...]. Uso: python3 tools/sincronizar.py reconocido.json"""
import sys, json, re, difflib, subprocess, unicodedata, numpy as np
G = open("guion_tts.txt").read()
# en los subtítulos los números van en cifras (el orden importa: de lo largo a lo corto)
CIFRAS = [("ocho mil ochocientos cuarenta y ocho metros, con ochenta y seis centímetros", "8.848 metros, con 86 centímetros"), ("dos mil veinticuatro", "2024"), ("dos mil veinte", "2020"), ("dos mil quince", "2015"), ("ochenta y nueve mil", "89.000"), ("seis mil cuatrocientos", "6.400"),
 ("cuatrocientos cincuenta millones", "450 millones"), ("ochenta millones", "80 millones"), ("cincuenta millones", "50 millones"), ("nueve metros", "9 metros"), ("unos dos milímetros", "unos 2 milímetros"), ("unos cuatro centímetros", "unos 4 centímetros"), ("entre quince y cincuenta", "entre 15 y 50"), ("un milímetro por", "1 milímetro por"),
 ("diez centímetros", "10 centímetros"), ("diez mil metros", "10.000 metros"), ("siete coma ocho", "7,8"), ("sesenta centímetros", "60 centímetros"), ("cuatro mil metros", "4.000 metros"), ("unos dos centímetros", "unos 2 centímetros"), ("veintiún kilómetros", "21 kilómetros"), ("el treinta y ocho por ciento", "el 38 %"), ("cero coma treinta y ocho", "0,38"), ("veintitrés kilómetros", "23 kilómetros")]
O = G.split(); K = [None] * len(O); limpia = lambda w: w.strip(".,:;¿?")
for a, b in CIFRAS:                         # K: palabra escrita que sustituye a un grupo de palabras dichas
    A = a.replace(",", "").split(); hay = 0
    for i in range(len(O) - len(A) + 1):
        if [limpia(w) for w in O[i:i + len(A)]] == A and not any(K[i:i + len(A)]):
            fin = O[i + len(A) - 1]; cola = fin[len(limpia(fin)):]; B = b.split(); n1 = 0
            while n1 < min(len(A), len(B)) and A[-1 - n1] == B[-1 - n1]: n1 += 1
            for q in range(len(A)): K[i + q] = ""
            if len(A) == len(B): K[i:i + len(A)] = [b_ + o_[len(limpia(o_)):] for b_, o_ in zip(B, O[i:i + len(A)])]
            elif len(B) >= 5: K[i], K[i + 6], K[i + 7], K[i + 8], K[i + 11] = "8.848", O[i + 6], O[i + 7], "86", O[i + 11]
            else:
                for q in range(n1): K[i + len(A) - 1 - q] = O[i + len(A) - 1 - q]
                izq = 0
                while izq < len(A) - n1 and izq < len(B) - n1 and A[izq] == B[izq]: K[i + izq] = O[i + izq]; izq += 1
                K[i + izq] = " ".join(B[izq:len(B) - n1]) + (cola if not n1 else "")
            hay += 1
    assert hay, a
W = O; R = json.load(open(sys.argv[1])); n = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
a, b = [n(w) for w in W], [n(r[0]) for r in R]; T = [None] * len(W)
for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
    if op == "equal" or i1 - i0 == j1 - j0: T[i0:i1] = [r[1] for r in R[j0:j1]]
    if op != "equal": print("distinto:", W[i0:i1], [r[0] for r in R[j0:j1]])
q = [i for i, t in enumerate(T) if t is not None]; print("sin oír:", len(T) - len(q)); T = [float(np.interp(i, q, [T[k] for k in q])) for i in range(len(T))]     # las pocas que el reconocedor no entendió
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "public/voz.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
e = 20 * np.log10(np.sqrt((x[:len(x) // 160 * 160].reshape(-1, 160) ** 2).mean(1)) + 1e-6); on = e > -40; arr = np.array([j / 100 for j in range(18, len(on) - 4) if on[j:j + 4].all() and not on[j - 18:j].any()])
o = [0.] + [t + .08 for t in T[1:]]     # el reconocedor se adelanta unos 0,08 s; tras una pausa manda el arranque real de la voz
for i in range(1, len(W)):
    if W[i - 1][-1] in ".,:?" and len(arr):
        k = arr[np.argmin(abs(arr - T[i] - .08))]
        if abs(k - T[i] - .08) < .22: o[i] = float(k)
for i in range(1, len(o)): o[i] = max(o[i], o[i - 1] + .06)
P = [[w if K[i] is None else K[i], round(t, 2)] for i, (w, t) in enumerate(zip(W, o)) if K[i] != ""]
json.dump(P, open("publicar/palabras.json", "w"), ensure_ascii=False); print(len(P), "palabras; última", P[-1]); print(" ".join(w for w, _ in P))
