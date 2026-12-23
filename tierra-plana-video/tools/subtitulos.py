"""src/tiempos.json → publicar/subtitulos.ass (incrustados, palabra a palabra; ámbar = terraplanista, celeste = quien lo desmiente) y .srt"""
import json, os, re
J = json.load(open("src/tiempos.json")); MAX = 24; Y = 1500; os.makedirs("publicar", exist_ok=True)
FLOJAS = set("a al con de del el en es la las lo los más muy no o para pero por que se si sin su te tu un una y dos hasta tan son da así uno ellos han".split()); COL = {"P": "&H3FB4FF&", "R": "&HFFD27A&"}
def parte(W):
    L = lambda a, b: len(" ".join(w[0] for w in W[a:b])); n = len(W); best = {0: (0, None)}
    for b in range(1, n + 1):
        c = []
        for a in range(max(0, b - 5), b):
            if a in best and (L(a, b) <= MAX or b - a == 1):
                if any(w[0][-1] in ".?…:" for w in W[a:b - 1]): continue
                f = W[b - 1][0]; dur = (W[b][1] if b < n else W[-1][2]) - W[a][1]
                c.append((best[a][0] + (MAX - L(a, b)) ** 2 / 60 + 2.2 + (18 if b < n and f.lower() in FLOJAS else 0) - (5 if f[-1] == "," else 0) + (3 if b - a == 1 and n > 1 else 0) + 45 * max(0, .7 - dur) + 4.5 * sum(w[0][-1] == "," for w in W[a:b - 1]), a))
        best[b] = min(c)
    r, b = [], n
    while b: a = best[b][1]; r.append(W[a:b]); b = a
    return r[::-1]
h = lambda t: "%d:%02d:%05.2f" % (t // 3600, t // 60 % 60, t % 60); s = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
A = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "ScaledBorderAndShadow: yes", "YCbCr Matrix: TV.709", "", "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: S,Barlow Condensed SemiBold,110,&H00F8FBFD,&H00F2F8FC,&H00140E0A,&H60000000,0,0,0,0,100,100,1.4,0,1,6,4,5,40,40,40,1", "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]; R = []
T = [(d["id"][0], p) for d in J["dialogos"] for p in parte(d["palabras"])]
for k, (q, p) in enumerate(T):
    a = p[0][1]; sig = T[k + 1][1][0][1] if k + 1 < len(T) else J["duracion"]; b = min(sig, p[-1][2] + .25); R.append((a, b, " ".join(w[0] for w in p)))
    for n, w in enumerate(p):
        v = p[n + 1][1] if n + 1 < len(p) else b; x = " ".join(("{\\1c" + COL[q] + "}" + z[0] + "{\\1c&HF8FBFD&}") if j == n else z[0] for j, z in enumerate(p)); A.append(f"Dialogue: 0,{h(w[1])},{h(v)},S,,0,0,0,,{{\\pos(540,{Y}){chr(92) + 'fad(60,0)' if n == 0 else ''}}}{x}")
open("publicar/subtitulos.ass", "w").write("\n".join(A) + "\n"); open("publicar/subtitulos.srt", "w").write("\n".join(f"{i}\n{s(a)} --> {s(b)}\n{x}\n" for i, (a, b, x) in enumerate(R, 1))); print(len(R), "líneas:", " | ".join(x for *_, x in R))
