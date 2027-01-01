"""Todos los tiempos salen de publicar/palabras.json: con otra voz basta con volver a sincronizar."""
import json, os, re, unicodedata
_n = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "publicar", "palabras.json"))); _w = [_n(w) for w, _ in W]
def A(frase, n=1):
    """segundo en que empieza la n-ésima vez que se dice la frase"""
    q = [_n(x) for x in frase.split()]; r = [i for i in range(len(_w) - len(q) + 1) if _w[i:i + len(q)] == q]; assert len(r) >= n, f"no se dice «{frase}»"; return W[r[n - 1]][1]
DUR = round(W[-1][1] + 1.9, 1)
if __name__ == "__main__": json.dump(DUR, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "publicar", "dur.json"), "w")); print(DUR)
