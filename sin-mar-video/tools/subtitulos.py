"""publicar/palabras.json (palabra, segundo) → publicar/subtitulos.ass (incrustados, palabra a palabra) y subtitulos.srt. Uso: python3 tools/subtitulos.py"""
import json
W = json.load(open("publicar/palabras.json")); FIN = 112.95; MAX = 23; Y = 1500
# líneas que se apartan de un rótulo del mapa (desde, hasta, altura), siempre por encima de lo que tapa Instagram (y > 1600)
APARTA = [(20.9, 23.7, 1130), (48.4, 49.9, 1240), (98.1, 100.7, 1560)]
FLOJAS = set("a al con contra de del el en es la lo los más muy ni no o para pero por que qué se si sin su tan te tu un y dos hay está ¿de ¿tu son río barco llegar tienen parece dentro 400 44 120 3.800 1879 san lago sí navega".split())
# ---------- trozos de una línea ----------
F = []; f = []
for i, (w, t) in enumerate(W):
    f.append(i); corte = w[-1] in ".?:"
    if corte or i == len(W) - 1: F.append(f); f = []
def parte(f):
    """divide una frase en líneas equilibradas sin dejar un artículo o una preposición colgando"""
    L = lambda a, b: len(" ".join(W[j][0] for j in f[a:b])); n = len(f); best = {0: (0, None)}
    for b in range(1, n + 1):
        c = []
        for a in range(max(0, b - 5), b):
            if a in best and (L(a, b) <= MAX or b - a == 1):
                fin = W[f[b - 1]][0]; seg = (W[f[b - 1] + 1][1] if f[b - 1] + 1 < len(W) else FIN) - W[f[a]][1]
                x = (MAX - L(a, b)) ** 2 / 60 + 2.2 + (9 if b < n and fin.lower() in FLOJAS else 0) - (5 if fin[-1] == "," else 0) + (3 if b - a == 1 and n > 1 else 0) + 45 * max(0, .8 - seg) + 1.5 * sum(W[j][0][-1] == "," for j in f[a:b - 1]); c.append((best[a][0] + x, a))
        best[b] = min(c)
    r = []; b = n
    while b: a = best[b][1]; r.append(f[a:b]); b = a
    return r[::-1]
T = [p for f in F for p in parte(f)]
# ---------- salida ----------
h = lambda t: "%d:%02d:%05.2f" % (t // 3600, t // 60 % 60, t % 60); s = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
A = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: S,Barlow Condensed SemiBold,122,&H00F2F8FC,&H00F2F8FC,&H00140E0A,&H60000000,0,0,0,0,100,100,1.4,0,1,6,4,5,40,40,40,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
R = []
for k, p in enumerate(T):
    a = W[p[0]][1]; sig = W[T[k + 1][0]][1] if k + 1 < len(T) else FIN; dur = .28 + .055 * len(W[p[-1]][0]); b = sig if sig - W[p[-1]][1] < dur + .45 else W[p[-1]][1] + dur + .15
    R.append((a, b, " ".join(W[j][0] for j in p))); y = next((v for p0, p1, v in APARTA if p0 < a < p1), Y)
    for n, j in enumerate(p):
        u = W[j][1]; v = W[p[n + 1]][1] if n + 1 < len(p) else b
        x = " ".join(("{\\1c&H2BBCFF&}" + W[q][0] + "{\\1c&HF2F8FC&}") if q == j else W[q][0] for q in p); e = ("\\fad(70,0)" if n == 0 else "") + ("\\fad(0,90)" if n == len(p) - 1 and b < sig and n else "")
        A.append(f"Dialogue: 0,{h(u)},{h(v)},S,,0,0,0,,{{\\pos(540,{y}){e}}}{x}")
open("publicar/subtitulos.ass", "w").write("\n".join(A) + "\n"); open("publicar/subtitulos.srt", "w").write("\n".join(f"{i}\n{s(a)} --> {s(b)}\n{x}\n" for i, (a, b, x) in enumerate(R, 1)))
print(len(R), "líneas; la más larga:", max((len(x), x) for *_, x in R)); print(" | ".join(x for *_, x in R)); print("más breves:", sorted((round(b - a, 2), x) for a, b, x in R)[:6])
