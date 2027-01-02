"""Coloca las dos voces (public/voces/el.wav y ella.wav) → public/voz.wav + src/voz.js (segundo de cada palabra y apertura de boca).
public/voces/palabras.json trae [inicio, fin, palabra] de cada audio (faster-whisper). Uso: python3 tools/voz.py"""
import subprocess, json, re, numpy as np
SR = 48000; P = "public/voces/"; AF = {"el": "highpass=f=70,equalizer=f=230:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=1.2:g=1.5", "ella": "highpass=f=110,equalizer=f=260:t=q:w=1:g=-1,equalizer=f=3800:t=q:w=1.2:g=1"}
def load(q, af): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", P + q + ".wav", "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
A = {q: load(q, AF[q] + ",acompressor=threshold=-22dB:ratio=2.2:attack=8:release=160:makeup=1") for q in AF}; PAL = json.load(open(P + "palabras.json", encoding="utf8"))
def silencios(x, um=-40, mn=.13):
    k = int(.01 * SR); e = np.sqrt((x[: len(x) // k * k].reshape(-1, k) ** 2).mean(1)); q = 20 * np.log10(e / np.percentile(e, 95) + 1e-9) < um + 8; L, a = [], None
    for i, s in enumerate(np.r_[q, False]):
        if s and a is None: a = i
        if not s and a is not None:
            if (i - a) * .01 >= mn: L.append((a * .01, i * .01))
            a = None
    return L
SIL = {q: silencios(A[q]) for q in A}
# nivel: las dos voces igual de fuertes
for q in A: a = np.ones(len(A[q]), bool); [a.__setitem__(slice(int(s * SR), int(e * SR)), False) for s, e in SIL[q]]; A[q] *= .12 / np.sqrt((A[q][a] ** 2).mean())
T = [l for l in open("tools/guion.txt", encoding="utf8").read().split("\n") if l.strip() and l[0] != "#"]
cola = {q: list(PAL[q]) for q in PAL}; F, trozos, t, ant = [], [], .35, None; JUNTAS = {"112": 2}
def dentro(q, x):  # si el inicio cae en un silencio, pasa a su final
    for s, e in SIL[q]:
        if s - .14 <= x < e: return e
    return x
for l in T:
    q, pausa, lim, tx = [c.strip() for c in l.split(";", 3)]; a0, b0 = map(float, lim.split("-")); pal = [w for w in re.split(r"[ |]+", tx.replace("*", "")) if w]; w, falta = [], 0
    for p in pal:
        if falta: falta -= 1; a, b = w[-1][0], w[-1][1]; m = (a + b) / 2; w[-1] = (a, m); w.append((m, b)); continue
        a, b, c = cola[q].pop(0); a = a0 if not w else min(max(dentro(q, a), w[-1][0] + .06), b0 - .08); w.append((a, min(max(b, a + .05), b0))); falta = JUNTAS.get(c.strip(" ,."), 1) - 1; n = lambda s: re.sub(r"[^a-záéíóúñ]", "", s.lower())
        if not c.strip()[0].isdigit() and n(c)[:3] != n(p)[:3]: print("  ojo:", p, "←", c)
    a, b = a0, b0; F.append([q, tx, a, b, w, pausa])
for i, f in enumerate(F):
    q, tx, a, b, w, pausa = f
    if i: g = F[i - 1]; t += (a - g[3]) if pausa == "=" else float(pausa)
    f.append(t); t += b - a
fin = F[-1][6] + F[-1][3] - F[-1][2]; DUR = round((fin + 7.4) * 30) / 30; N = int(DUR * SR); y = np.zeros(N)
for i, (q, tx, a, b, w, pausa, t0) in enumerate(F):
    pega0 = pausa == "=" ; pega1 = i + 1 < len(F) and F[i + 1][5] == "="; i0, i1 = int((a - (0 if pega0 else .05)) * SR), int((F[i + 1][2] if pega1 else b + .09) * SR); i0 = max(0, i0); x = A[q][i0:i1].copy(); k0, k1 = int(.02 * SR), int(.07 * SR)
    if not pega0: x[:k0] *= np.linspace(0, 1, k0)
    if not pega1: x[-k1:] *= np.linspace(1, 0, k1)
    j = int(t0 * SR) - (int(a * SR) - i0); y[j:j + len(x)] += x
r = np.random.default_rng(2); n = int(.9 * SR); ir = r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir[: int(.01 * SR)] = 0; f = np.fft.rfftfreq(N + n, 1 / SR); X = np.fft.rfft(y, N + n); rv = np.stack([np.fft.irfft(X * np.fft.rfft(ir[:, c] / np.sqrt((ir[:, c] ** 2).sum()), N + n) * (f / 200) / np.sqrt(1 + (f / 200) ** 2) / np.sqrt(1 + (f / 4500) ** 4), N + n)[:N] for c in (0, 1)], 1)
z = y[:, None] + rv * 10 ** (-23 / 20); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", "public/voz.wav"], input=z.astype(np.float32).tobytes(), check=True)
e = np.sqrt(np.convolve(y ** 2, np.ones(1600) / 1600, "same")[:: SR // 30][: int(DUR * 30)]); boca = np.clip(e / np.percentile(e[e > .01], 85), 0, 1.2)
with open("src/voz.js", "w", encoding="utf8") as o:
    o.write("// Lo escribe tools/voz.py: [inicio, fin, texto, inicio de cada palabra, quién] y apertura de boca por fotograma.\n"); o.write(f"export const DUR = {DUR:.4f};\nexport const F = [\n"); [o.write("  " + json.dumps([round(t0, 3), round(t0 + b - a, 3), tx, [round(t0 + s - a, 2) for s, _ in w], q], ensure_ascii=False) + ",\n") for q, tx, a, b, w, pausa, t0 in F]; o.write("];\nexport const BOCA = " + json.dumps([round(float(v), 2) for v in boca]) + ";\n")
for f in F: print("%6.2f–%6.2f  %-4s %s" % (f[6], f[6] + f[3] - f[2], f[0], f[1]))
print("duración", DUR)
