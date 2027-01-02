"""Segundo de cada palabra. Sin voz, se estima por sílabas; con voz, basta escribir datos/palabras.json ([escena, palabra, inicio, fin]) y todo se recoloca."""
import os, re, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); G = json.load(open(R + "/guion.json")); lim = lambda w: re.sub(r"[^\wáéíóúñü]", "", w.lower())
def estima():
    o = []; t = .25
    for s in G:
        for f in s["t"]:
            for w in f.split():
                n = max(1, len(re.findall(r"[aeiouáéíóúü]+", w.lower()))); d = .055 + .152 * n; o.append([s["id"], w, round(t, 3), round(t + d, 3)]); t += d + (.55 if "…" in w else .42 if w[-1] in ".:?" else .2 if w[-1] in "," else 0)
        t += .35
    return o
F = R + "/datos/palabras.json"; P = json.load(open(F)) if os.path.exists(F) else estima(); FIN = P[-1][3] + 2.6
def cue(s, w=None, n=0, fin=False):
    c = [p for p in P if p[0] == s]; c = c if w is None else [p for p in c if lim(p[1]) == w]; p = c[-1 if fin and w is None else n]; return p[3] if fin else p[2]
FLOJAS = set("a al con de del desde el en ese la las lo los no o para pero por que se si su sus te un una y ya más está tus es casi hace cada subir todavía seis ocho veinte treinta ciento cincuenta cuarenta menos tres poco cerca pico nevado cancha frente aire bajo dos mil aunque hasta cuando último llega".split())
def lineas(anchura, maxi):
    """trozos de una línea, sin dejar un artículo colgando: [(texto, t0, t1)]"""
    fr = []; f = []
    for p in P:
        f.append(p)
        if p[1][-1] in ".:…?": fr.append(f); f = []
    o = []
    for f in fr:
        n = len(f); best = {0: (0, 0)}
        for b in range(1, n + 1):
            c = [(best[a][0] + (maxi - w) ** 2 / maxi ** 2 * 6 + 2 + (7 if b < n and lim(f[b - 1][1]) in FLOJAS else 0) - (3 if f[b - 1][1][-1] == "," else 0) + 30 * max(0, .75 - f[b - 1][3] + f[a][2]), a) for a in range(b) if a in best and (w := anchura(" ".join(q[1] for q in f[a:b]))) <= maxi]
            best[b] = min(c)
        r = []; b = n
        while b: a = best[b][1]; r.append(f[a:b]); b = a
        o += [[" ".join(q[1] for q in x), x[0][2], x[-1][3]] for x in r[::-1]]
    for i, x in enumerate(o): x[2] = min(x[2] + .35, o[i + 1][1] if i + 1 < len(o) else 1e9) if i + 1 == len(o) or o[i + 1][1] - x[2] > .5 else o[i + 1][1]
    return o
if __name__ == "__main__": print(round(FIN, 2), {s["id"]: round(cue(s["id"]), 2) for s in G})
