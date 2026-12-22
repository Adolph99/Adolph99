"""Las ESCENAS marcan el ritmo: adapta la voz a ellas. Lee audio/pausas.json (ritmo general y segundos de más tras cada palabra),
abre la voz original en sus silencios naturales y escribe public/voz.wav y src/tiempos.json. Después: python3 tools/mezcla.py"""
import json, os, re, subprocess, unicodedata, numpy as np
SR = 48000; C = json.load(open("audio/pausas.json")); T = json.load(open("audio/tiempos_original.json")); v = C["ritmo"]
norm = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()))
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "audio/voz_original.wav", "-af", f"rubberband=tempo={v}:formant=preserved:pitchq=quality", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
W = [[s, w, a / v, b / v] for s, e in T["escenas"].items() for w, a, b in e]; h = SR // 100
e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-7); e = np.convolve(e, np.ones(3) / 3, "same"); cortes = []
for s, w, n, d in C["pausas"]:
    k = [i for i, q in enumerate(W) if q[0] == s and norm(q[1]) == norm(w)][n]; d *= C["escala"]
    a = int((W[k][2] + .1) * 100); b = int((W[k + 1][2] + .16) * 100); c = a + int(np.argmin(e[a:b]))
    # un hueco de menos de 0,1 s puede ser la oclusión de una consonante DENTRO de la palabra («Te·tis»): entonces, el silencio más largo
    q = [t for t in range(a, b) if e[t] < -45]; r = np.split(q, np.where(np.diff(q) > 1)[0] + 1) if q else []
    mio = next((g for g in r if c in g), []); largo = max(r, key=len, default=[])
    if len(mio) < 10 and len(largo) > len(mio) + 3: c = int(largo[len(largo) // 2]); print(f"corte movido tras «{w}»: {c / 100:.2f}")
    if e[c] > -50: raise SystemExit(f"sin silencio tras «{w}» ({s}): {e[c]:.0f} dB")
    cortes.append((k, c / 100 + .005, d))
cortes.sort(); out, p, mas = [], 0, np.zeros((len(W), 2)); f = int(.008 * SR)
for k, c, d in cortes:
    i = int(c * SR); t = x[p:i].copy(); t[-f:] *= np.linspace(1, 0, f)
    if p: t[:f] *= np.linspace(0, 1, f)
    out += [t, np.zeros(int(d * SR))]; p = i; W[k][3] = min(W[k][3], c); W[k + 1][2] = max(W[k + 1][2], c + .03); mas[k + 1:] += d
t = x[p:].copy(); t[:f] *= np.linspace(0, 1, f); out.append(t)
# S00, el gancho: se graba aparte (audio/gancho.wav + audio/gancho.json con sus palabras). Sin grabación, deja el hueco en silencio con tiempos estimados.
G = json.load(open("audio/gancho.json")) if os.path.exists("audio/gancho.json") else None
if G:
    g = np.zeros(int(G["dur"] * SR))
    if os.path.exists("audio/gancho.wav"): r = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "audio/gancho.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)[:len(g)]; g[:len(r)] = r
    else: print("OJO: falta audio/gancho.wav; el gancho va en silencio")
    out.insert(0, g); mas += G["dur"]
y = np.concatenate(out).astype(np.float32)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", "public/voz.wav"], input=y.tobytes(), check=True)
E = ({"S00": G["palabras"]} if G else {}) | {s: [] for s in T["escenas"]}
for (s, w, a, b), (q, r) in zip(W, mas): E[s].append([w, round(a + q, 3), round(max(b, a + .06) + r, 3)])
json.dump({"voz": True, "fin": round(len(y) / SR, 3), "escenas": E}, open("src/tiempos.json", "w"), ensure_ascii=False, indent=0)
for s, q in E.items(): print(s, "%6.2f → %6.2f" % (q[0][1], q[-1][2]))
