"""publicar/palabras.json (palabra, segundo) → publicar/subtitulos.ass (incrustados, palabra a palabra) y subtitulos.srt. Uso: python3 tools/subtitulos.py"""
import json, re
from PIL import ImageFont
EM = 92; FU = ImageFont.truetype("public/fonts/barlow-condensed-latin-700-normal.ttf", EM); ancho = lambda s: FU.getlength(s) / 32.5      # la línea nunca pasa de 800 px: cabe en la zona segura
W = json.load(open("publicar/palabras.json")); import sys; sys.path.insert(0, "src"); from tiempos import DUR; FIN = DUR - .1; MAX = 24.6; X, Y = 502, 1246      # posición fija, algo por debajo del centro
FLOJAS = set("a al con contra de del desde el en ese esa es está están la las lo los más muy ni no o para pero por que qué se si sin su tan te tu un una unos y ¿quién entonces, unas dos hay ¿y ¿has cada todos todo donde porque hasta hacia cerca otra san su sus treinta catorce más ese grandes agua así seis diez grandes son tiene va unos dos mil 7.000 e quien quién sur corea dentro junto cinco menos punto gran buenos era fue hoy".split())
# ---------- trozos de una línea ----------
OCULTA = ["el mayor corte de petróleo de la historia.", "Y no es el peor.", "y sigue abierto.", "uno de cada cinco barriles que consume el mundo.", "20.000 marineros quedaron atrapados.", "45 días de combustible.", "Diez meses después,", "la puerta de las lágrimas.", "Y ahora, el peor. Malaca.", "sigue abierta. Por ahora. ¿Cuál crees que será la siguiente?"]      # ya salen como título: no se repiten abajo
OC = set()
for q in OCULTA:
    q = q.split(); i = next(i for i in range(len(W)) if [w for w, _ in W[i:i + len(q)]] == q); OC |= set(range(i, i + len(q)))
F = []; f = []
for i, (w, t) in enumerate(W):
    f.append(i); corte = w[-1] in ".?:…" or (i in OC) != (i + 1 in OC)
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
T = [p for f in F for p in parte(f)]
TT = T; T = [p for p in TT if p[0] not in OC]
# ---------- salida ----------
h = lambda t: "%d:%02d:%05.2f" % (t // 3600, t // 60 % 60, t % 60); s = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
A = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: S,Barlow Condensed,%d,&H00FFFFFF,&H00FFFFFF,&H00140E0A,&H70000000,-1,0,0,0,100,100,0,0,1,5,3,5,20,20,40,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
R = []
def tono(w, viva):
    n = re.sub(r"\W", "", w).lower(); c = {"irán": "5A5AFF", "hutíes": "5A5AFF", "china": "3CB4FF", "indonesia": "6EDC78", "rusia": "FF9BC3", "ormuz": "9BE1FF", "malaca": "4CCBFF", "peor": "5A5AFF"}.get(n) or ("4CCBFF" if viva else None); return w if c is None else "{\\1c&H" + c + "&}" + w + "{\\1c&HFFFFFF&}"
for k, p in enumerate(T):
    a = W[p[0]][1]; sig = W[p[-1] + 1][1] if p[-1] + 1 < len(W) else FIN; dur = .28 + .055 * len(W[p[-1]][0]); b = sig if sig - W[p[-1]][1] < dur + .45 else W[p[-1]][1] + dur + .15
    R.append((a, b, " ".join(W[j][0] for j in p))); y = Y
    for n, j in enumerate(p):
        u = W[j][1]; v = W[p[n + 1]][1] if n + 1 < len(p) else b
        x = " ".join(tono(W[q][0], q == j) for q in p); e = ("\\fad(70,0)" if n == 0 else "") + ("\\fad(0,90)" if n == len(p) - 1 and b < sig and n else "")
        A.append(f"Dialogue: 0,{h(u)},{h(v)},S,,0,0,0,,{{\\pos({X},{y}){e}}}{x}")
open("publicar/subtitulos.ass", "w").write("\n".join(A).replace("Condensed,%d", f"Condensed,{round(EM * 1.2)}") + "\n"); open("publicar/subtitulos.srt", "w").write("\n".join(f"{i}\n{s(a)} --> {s(b)}\n{x}\n" for i, (a, b, x) in enumerate(R, 1)))
print(len(R), "líneas; la más larga:", max((len(x), x) for *_, x in R)); print(" | ".join(x for *_, x in R)); print("más breves:", sorted((round(b - a, 2), x) for a, b, x in R)[:6])
