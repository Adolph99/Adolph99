"""Sincroniza TODO el vídeo con la voz.
  python3 tools/sincronizar.py                    → tiempos provisionales (sin audio, por sílabas)
  python3 tools/sincronizar.py mi_audio.m4a       → limpia la voz (public/voz.wav) y coloca cada palabra del guion
Escribe src/tiempos.json: [palabra, inicio, fin] por escena. Las escenas, los subtítulos y los efectos leen de ahí.
Si faster-whisper está instalado (y tiene modelo) lo usa para afinar palabra a palabra; si no, alinea con las pausas."""
import sys, json, re, subprocess, os, difflib, unicodedata
import numpy as np
SR = 16000
G = json.load(open(os.environ.get("GUION", "guion.json")))["escenas"]
G = [e for e in G if not e.get("sin_grabar")]  # frases del guion que no están en la voz
SPS = 6.9  # sílabas por segundo (ritmo medio de los últimos audios)
NUM = {"2023": 7, "2005": 5, "1947": 9}
def silabas(w):
    w = w.lower(); d = re.sub(r"\D", "", w)
    if d: return NUM.get(d, 2 * len(d))
    w = re.sub(r"[^a-záéíóúüñ]", "", w); w = re.sub(r"qu([eéií])", r"k\1", w); w = re.sub(r"gu([eéií])", r"g\1", w)
    n, prev = 0, ""
    for ch in w:
        if ch in "aeiouáéíóúü" or (ch == "y" and w == "y"):
            fuerte = lambda c: c in "aeoáéíóú"
            if not prev or (fuerte(ch) and fuerte(prev)): n += 1
            prev = ch
        else: prev = ""
    return max(1, n)
pausa = lambda w: .44 if re.search(r"[.!?…]\*?$", w) else .28 if re.search(r"[:]\*?$", w) else .13 if re.search(r"[,;]\*?$", w) else 0
W = [(i, w) for i, e in enumerate(G) for w in e["texto"].split()]
# frases = trozos entre signos de puntuación
F, cur = [], []
for k, (i, w) in enumerate(W):
    cur.append(k)
    if pausa(w) or k == len(W) - 1: F.append(cur); cur = []
sil = np.array([silabas(w) for _, w in W], float)
def reparte(ks, a, b):
    s = sil[ks] + .35; s[-1] += .5; c = np.concatenate([[0], np.cumsum(s)]) / s.sum()
    return [(k, a + (b - a) * c[j], a + (b - a) * c[j + 1]) for j, k in enumerate(ks)]
def provisional():
    t, out = .1, []
    for f in F:
        d = (sil[f].sum() + .3) / SPS; out += reparte(f, t, t + d); t += d + pausa(W[f[-1]][1])
    return out, t
def leer(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float)
def pausas(x):
    """Tramos hablados [(a,b)] según la energía de 10 ms."""
    h = SR // 100; n = len(x) // h; e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6)
    e = np.convolve(e, np.ones(3) / 3, "same"); lo, hi = np.percentile(e, 8), np.percentile(e, 90); on = e > lo + (hi - lo) * .38
    seg, a = [], None
    for i, v in enumerate(np.append(on, False)):
        if v and a is None: a = i
        if not v and a is not None: seg.append([a / 100, i / 100]); a = None
    out = []
    for s in seg:
        if out and s[0] - out[-1][1] < .09: out[-1][1] = s[1]
        elif s[1] - s[0] > .04: out.append(s)
    return [s for s in out if s[1] - s[0] > .07]
def por_pausas(x):
    """Programación dinámica: reparte los tramos hablados entre las frases (una frase puede ocupar varios tramos y al revés)."""
    S = pausas(x); n, m = len(S), len(F); hab = sum(b - a for a, b in S); v = sil.sum() / hab; print(f"{n} tramos de voz, {m} frases, {v:.2f} síl/s")
    dur = np.array([b - a for a, b in S]); cs = np.concatenate([[0], np.cumsum(dur)]); fs = np.array([sil[f].sum() + .3 for f in F]) / v; cf = np.concatenate([[0], np.cumsum(fs)])
    INF = 1e18; D = np.full((n + 1, m + 1), INF); D[0, 0] = 0; B = {}
    gap = lambda i: S[i][0] - S[i - 1][1] if 0 < i < n else 1.
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            for di in range(1, min(7, i) + 1):
                for dj in ((1, 2, 3, 4) if di == 1 else (1,)):
                    if dj > j or D[i - di, j - dj] >= INF: continue
                    d, e = cs[i] - cs[i - di], cf[j] - cf[j - dj]
                    c = (np.log(d / e) ** 2) * 6 * min(1.5, .5 + e) + (dj - 1) * .55 + sum(max(0, gap(q) - .16) * 4 for q in range(i - di + 1, i))
                    p = pausa(W[F[j - 1][-1]][1]); g = gap(i); c += .25 * abs(np.log((g + .05) / (p + .05))) if i < n else 0
                    if D[i - di, j - dj] + c < D[i, j]: D[i, j] = D[i - di, j - dj] + c; B[i, j] = (di, dj)
    if D[n, m] >= INF: raise SystemExit("No cuadra la voz con el guion: ¿cambiaste el texto? Actualiza guion.json")
    out, i, j = [], n, m
    while i:
        di, dj = B[i, j]; ks = [k for f in F[j - dj:j] for k in f]; T = S[i - di:i]
        # reparte las palabras sobre el tiempo HABLADO (salta los silencios internos)
        tot = sum(b - a for a, b in T); cum = np.concatenate([[0], np.cumsum([b - a for a, b in T])])
        def real(u, fin=False):
            q = int(np.searchsorted(cum, u, "left" if fin else "right")) - 1; q = min(max(q, 0), len(T) - 1); return T[q][0] + u - cum[q]
        out = [(k, real(a), real(b, True)) for k, a, b in reparte(ks, 0, tot)] + out; i -= di; j -= dj
    return out, D[n, m] / m
def norm(w): return re.sub(r"[^a-z0-9ñ]", "", unicodedata.normalize("NFD", w.lower().replace("ñ", "~n")).encode("ascii", "ignore").decode().replace("~n", "ñ"))
def por_whisper(path, base):
    from faster_whisper import WhisperModel
    m = WhisperModel(os.environ.get("WHISPER", "small"), device="cpu", compute_type="int8")
    R = [w for s in m.transcribe(path, language="es", word_timestamps=True, initial_prompt=" ".join(w for _, w in W[:40]).replace("*", ""))[0] for w in s.words]
    a, b = [norm(w) for _, w in W], [norm(w.word) for w in R]; out = {k: (s, e) for k, s, e in base}; ok = 0; fijo = set()
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if op == "equal":
            for k in range(i1 - i0): out[i0 + k] = (R[j0 + k].start, R[j0 + k].end); fijo.add(i0 + k); ok += 1
        elif op == "replace":
            for q, s, e in reparte(list(range(i0, i1)), R[j0].start, R[j1 - 1].end): out[q] = (s, e); fijo.add(q)
        if op in ("replace", "delete", "insert"): print("  distinto → guion:", " ".join(w for _, w in W[i0:i1]), "| voz:", "".join(w.word for w in R[j0:j1]))
    print(f"whisper: {ok}/{len(W)} palabras coinciden"); return [(k, *out[k]) for k in range(len(W))]
def por_palabras(path, base):
    """Tiempos de tools/reconocer.py: [[palabra, inicio, inicio de su última sílaba], ...]."""
    R = [[w, x + .08, y + .08] for w, x, y in json.load(open(path))]; R[0][1] -= .08  # el reconocedor se adelanta ~0,1 s (medido contra la energía de la voz)
    fin = [min(r[2] + .16, R[j + 1][1]) if j + 1 < len(R) else r[2] + .16 for j, r in enumerate(R)]
    a, b = [norm(w) for _, w in W], [norm(r[0]) for r in R]; out, ok = {}, 0
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, False).get_opcodes():
        if op == "equal":
            for k in range(i1 - i0): out[i0 + k] = (R[j0 + k][1], fin[j0 + k]); ok += 1
        elif op == "replace":
            for q, s, e in reparte(list(range(i0, i1)), R[j0][1], fin[j1 - 1]): out[q] = (s, e)
        if op != "equal": print("  distinto → guion:", " ".join(w for _, w in W[i0:i1]), "| voz:", " ".join(r[0] for r in R[j0:j1]))
    for k in range(len(W)):  # palabra no oída: hueco entre sus vecinas
        if k not in out: s = out[k - 1][1] if k else 0; e = next((out[q][0] for q in range(k + 1, len(W)) if q in out), s + .1); out[k] = (max(0, min(s, e - .06)), e)
    print(f"reconocedor: {ok}/{len(W)} palabras iguales"); dif = [abs(out[k][0] - s) for k, s, _ in base]; print(f"diferencia con el alineado por pausas: media {np.mean(dif):.2f} s, máx {max(dif):.2f} s")
    return [(k, *out[k]) for k in range(len(W))]
def main():
    if len(sys.argv) < 2: T, fin = provisional(); voz = False
    else:
        src = sys.argv[1]; voz = True
        if "--solo-tiempos" not in sys.argv: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08", "-ac", "1", "-ar", "48000", "public/voz.wav"], check=True); src = "public/voz.wav"
        x = leer(src); T, c = por_pausas(x); print(f"coste medio por frase {c:.2f} (menos de 0.6 = bien)"); fin = len(x) / SR
        if os.environ.get("PALABRAS"): T = por_palabras(os.environ["PALABRAS"], T)
        else:
          try: T = por_whisper(src, T)
          except Exception as e: print("sin whisper:", type(e).__name__, "→ alineado por pausas")
    esc = [[] for _ in G]; prev = 0
    for k, a, b in T: a = max(a, prev - .02); b = max(b, a + .06); prev = b; esc[W[k][0]].append([W[k][1], round(a, 3), round(b, 3)])
    json.dump({"voz": voz, "fin": round(max(fin, prev), 3), "escenas": {G[i]["id"]: e for i, e in enumerate(esc)}}, open(os.environ.get("SALIDA", "src/tiempos.json"), "w"), ensure_ascii=False, indent=0)
    for i, e in enumerate(esc): print(G[i]["id"], "%6.2f → %6.2f" % (e[0][1], e[-1][2]))
if __name__ == "__main__": main()
