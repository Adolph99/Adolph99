"""publicar/palabras.json (palabra, segundo) → publicar/subtitulos.ass (incrustados, palabra a palabra) y subtitulos.srt. Uso: python3 tools/subtitulos.py"""
import json, re, os
SUF = ""
from PIL import ImageFont
EM = 78; FU = ImageFont.truetype("public/fonts/barlow-condensed-latin-600-normal.ttf", EM); ancho = lambda s: FU.getlength(s) / 32.5      # la línea nunca pasa de 800 px: cabe en la zona segura
W = json.load(open(f"publicar/palabras{SUF}.json")); FIN = json.load(open('publicar/dur.json')) - .5; MAX = 23; X, Y = 502, 1246      # posición fija, algo por debajo del centro
FLOJAS = set("este a al con contra de del desde el en ese esa es está la las lo los más muy ni no o para pero por que qué se si sin su sus tan te tu un una unos unas y casi cada cuánto le hay hasta otra otro, uno unos veinte cien doce ocho doscientos dos cinco 2018, menos ¿de ¿esto ¿tú cómo ¿mar mar solo aquella ya cruza llega pueden también tanto como".split())
# ---------- trozos de una línea ----------
F = []; f = []
for i, (w, t) in enumerate(W):
    f.append(i); corte = w[-1] in ".?:…"
    if corte or i == len(W) - 1: F.append(f); f = []
def parte(f):
    """divide una frase en líneas equilibradas sin dejar un artículo o una preposición colgando"""
    L = lambda a, b: ancho(" ".join(W[j][0] for j in f[a:b])); n = len(f); best = {0: (0, None)}
    for b in range(1, n + 1):
        c = []
        for a in range(max(0, b - 5), b):
            if a in best and (L(a, b) <= MAX or b - a == 1):
                fin = W[f[b - 1]][0]; seg = (W[f[b - 1] + 1][1] if f[b - 1] + 1 < len(W) else FIN) - W[f[a]][1]
                x = (MAX - L(a, b)) ** 2 / 60 + 2.2 + (9 if b < n and fin.lower() in FLOJAS else 0) - (5 if fin[-1] == "," else 0) + (3 if b - a == 1 and n > 1 else 0) + 45 * max(0, .8 - seg) + 4.5 * sum(W[j][0][-1] == "," for j in f[a:b - 1]); c.append((best[a][0] + x, a))
        best[b] = min(c)
    r = []; b = n
    while b: a = best[b][1]; r.append(f[a:b]); b = a
    return r[::-1]
MANO = ["A este tramo | lo llaman la Costa | de los Esqueletos, | por los huesos | de ballena…", "La República Democrática | del Congo es más grande | que México.", "Finlandia tiene | más de mil kilómetros | de costa.", "Y más del noventa | por ciento de su comercio | viaja por mar.", "Namibia tiene | más de mil quinientos | kilómetros | frente al Atlántico.", "El problema | es lo que hay detrás:", "Treinta y siete kilómetros, | con Angola | a los dos lados.", "Todo barco que quiera | llegar a mar abierto | tiene que pasar | por debajo.", "o tenerlo | y no poder usarlo?"]      # frases partidas a mano
def parte_(f):
    st = " ".join(W[j][0] for j in f)
    for m in MANO:
        if m.replace(" | ", " ") == st: i = iter(f); return [[next(i) for _ in q.split()] for q in m.split(" | ")]
    return parte(f)
T = [p for f in F for p in parte_(f)]
# ---------- salida ----------
h = lambda t: "%d:%02d:%05.2f" % (t // 3600, t // 60 % 60, t % 60); s = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
A = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: S,Barlow Condensed SemiBold,%d,&H00FFFFFF,&H00FFFFFF,&H00140E0A,&H70000000,0,0,0,0,100,100,0.8,0,1,2.4,2,5,20,20,40,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
R = []
def tono(w, viva):
    n = re.sub(r"\W", "", w).lower(); c = {"finlandia": "66CCFF", "namibia": "66CCFF", "congo": "66CCFF", "bosnia": "66CCFF", "bolivia": "66CCFF", "moynaq": "66CCFF"}.get(n); return w if c is None else "{\\1c&H" + c + "&}" + w + "{\\1c&HFFFFFF&}"
for k, p in enumerate(T):
    a = W[p[0]][1]; sig = W[T[k + 1][0]][1] if k + 1 < len(T) else FIN; dur = .28 + .055 * {"2018,": 16}.get(W[p[-1]][0], len(W[p[-1]][0]))      # un número en cifras se dice más largo de lo que se escribe
    b = sig if sig - W[p[-1]][1] < dur + .45 else W[p[-1]][1] + dur + .15
    R.append((a, b, " ".join(W[j][0] for j in p))); y = Y
    for n, j in enumerate(p):
        u = W[j][1]; v = W[p[n + 1]][1] if n + 1 < len(p) else b
        x = " ".join(tono(W[q][0], q == j) for q in p); e = ("\\fad(70,0)" if n == 0 else "") + ("\\fad(0,90)" if n == len(p) - 1 and b < sig and n else "")
        A.append(f"Dialogue: 0,{h(u)},{h(v)},S,,0,0,0,,{{\\pos({X},{y}){e}}}{x}")
open(f"publicar/subtitulos{SUF}.ass", "w").write("\n".join(A).replace("SemiBold,%d", f"SemiBold,{round(EM * 1.2)}") + "\n"); open(f"publicar/subtitulos{SUF}.srt", "w").write("\n".join(f"{i}\n{s(a)} --> {s(b)}\n{x}\n" for i, (a, b, x) in enumerate(R, 1)))
print(len(R), "líneas; la más larga:", max((len(x), x) for *_, x in R)); print(" | ".join(x for *_, x in R)); print("más breves:", sorted((round(b - a, 2), x) for a, b, x in R)[:6])
