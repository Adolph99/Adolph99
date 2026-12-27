"""datos/palabras.json -> datos/subtitulos.ass: una palabra (o el nombre completo del plato) cada vez, fija un poco por debajo del centro."""
import json
W = json.load(open("datos/palabras.json")); FIN = 65.95; X, Y = 502, 1262
JUNTAS = [s.split() for s in ("La papa|no es|¡Es peruana!|estas son|las comidas|de cada país|de Latinoamérica.|lomo saltado|ají de gallina.|pastel de choclo|sopa paraguaya.|pan de queso.|pabellón criollo|bandeja paisa|Costa Rica|El Salvador|tacos al pastor,|ropa vieja.|República Dominicana|Puerto Rico|Qué plato|¿Qué plato|de tu país|en los comentarios.").split("|")]
L = []; i = 0
while i < len(W):
    n = next((len(j) for j in JUNTAS if [w for w, _ in W[i:i + len(j)]] == j), 1); L.append((W[i][1], " ".join(w for w, _ in W[i:i + n]))); i += n
h = lambda t: "%d:%02d:%05.2f" % (t // 3600, t // 60 % 60, t % 60); pocas = {"y", "Y", "tiene", "también", "son", "falta?"}
A = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: S,Barlow Condensed SemiBold,98,&H00FFFFFF,&H00FFFFFF,&H00140E0A,&H70000000,0,0,0,0,100,100,0.8,0,1,3,2.4,5,20,20,40,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for k, (a, s) in enumerate(L):
    b = L[k + 1][0] if k + 1 < len(L) else FIN; b = min(b, a + 1.5); s = s.rstrip(",."); A.append(f"Dialogue: 0,{h(a)},{h(b)},S,,0,0,0,,{{\\pos({X},{Y})}}{s}")
open("datos/subtitulos.ass", "w").write("\n".join(A) + "\n"); print(len(L), "rótulos;", " | ".join(s for _, s in L))
