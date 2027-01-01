"""Cómo se escribe en pantalla lo que la voz dice con palabras (de lo más largo a lo más corto)."""
import re
CIFRAS = [("dos mil quinientos setenta", "2570"), ("quinientos cuarenta y tres", "543"), ("dos mil ochenta y tres", "2083"), ("mil cuatrocientos cinco", "1405"), ("dos mil veintisiete", "2027"), ("dos mil veinticuatro", "2024"), ("dos mil diecinueve", "2019"), ("dos mil treinta", "2030"), ("mil quinientos años", "1500 años"), ("trece meses", "13 meses"), ("once días", "11 días"), ("de cuarenta años", "de 40 años"), ("año nueve", "año 9")]
def _n(y): return re.sub(r"[^\w]", "", y.lower())
def escribe(w):
    """lista de palabras dichas -> [(palabra escrita, letras dichas)]"""
    r = []; i = 0
    while i < len(w):
        for a, b in CIFRAS:
            q, b = a.split(), b.split()
            if [_n(y) for y in w[i:i + len(q)]] == q:
                cab = b.index(next(x for x in b if x.isdigit())); m = len(q) - len(b) + 1; fin = re.sub(r"\w", "", w[i + len(q) - 1])
                r += [(x, len(x)) for x in b[:cab]] + [(b[cab], sum(map(len, q[cab:cab + m])) + m - 1)] + [(x, len(x)) for x in b[cab + 1:]]; r[-1] = (r[-1][0] + fin, r[-1][1]); i += len(q); break
        else: r.append((w[i], len(w[i]))); i += 1
    return r
