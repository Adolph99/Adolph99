"""Corta los dos audios en diálogos, los intercala (P1 R1 P2 R2 … R7) e iguala el volumen.
Uso (desde tierra-plana-video/): python3 tools/repartir.py  → public/voz.wav y src/tiempos.json
Las pausas se cambian en PAUSA. Las palabras de audio/*.json salen de tools/reconocer.py."""
import json, os, subprocess, numpy as np
SR = 48000
# primera palabra de cada diálogo (índice en el json de palabras); palabra tal como la oyó el reconocedor
INI = {"P": ["La", "Bueno,", "Está", "Pues", "Ya,", "Entonces"], "R": ["No", "Vuelven", "Y la bajan.", "Perfecto,", "Es verdad.", "Entonces,", "Así"]}
ARCH = {"P": "terraplanista", "R": "desmiente"}
# silencio ANTES de cada diálogo: la réplica entra rápido; el terraplanista tarda algo más en volver a la carga
PAUSA = {"R1": .16, "P2": .34, "R2": .16, "P3": .34, "R3": .14, "P4": .34, "R4": .22, "P5": .36, "R5": .34, "P6": .36, "R6": .18, "R7": .55}
COLA = .10  # final corto: el vídeo vuelve a empezar en «La Tierra es plana»
def leer(f):
    # misma sonoridad para las dos voces, con ganancia fija (sin bombeo)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "highpass=f=60,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(r.split("Integrated loudness:")[1].split("I:")[1].split()[0])
    y = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", f"highpass=f=60,aresample={SR},volume={-16 - I}dB,alimiter=limit=.84:level=0:attack=3:release=60,aresample={SR}", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    print(f, "LUFS", I); return np.frombuffer(y, np.float32).astype(float)
def bordes(x, a, b):
    """Recorta el silencio de los extremos de [a,b] dejando un pequeño margen."""
    h = SR // 200; s = x[int(a * SR):int(b * SR)]; n = len(s) // h
    e = 20 * np.log10(np.sqrt((s[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7); on = np.where(e > -46)[0]
    return max(a, a + on[0] * h / SR - .03), min(b, a + (on[-1] + 1) * h / SR + .06)
D = {}
for q in "PR":
    x = leer(f"audio/{ARCH[q]}.wav"); W = json.load(open(f"audio/palabras_{ARCH[q]}.json")); T = [w[0] for w in W]; idx, k = [], 0
    for m in INI[q]:
        m = m.split()
        while T[k:k + len(m)] != m or (k and T[k - 1][-1] not in ".?"): k += 1
        idx.append(k); k += 1
    idx.append(len(W))
    for i in range(len(INI[q])):
        A, B = idx[i], idx[i + 1]
        lim = []
        for j, porfin in ((A, len(x) * 0), (B, len(x) / SR)):  # corte en el punto más callado alrededor del cambio de frase
            if j in (0, len(W)): lim.append(porfin); continue
            c = W[j][1]; h = SR // 100; z = x[int((c - .55) * SR):int((c + .25) * SR)]; n = len(z) // h
            e = np.convolve((z[:n * h].reshape(n, h) ** 2).mean(1), np.ones(20) / 20, "valid"); lim.append(c - .55 + (e.argmin() + 10) / 100)
        a, b = bordes(x, *lim); D[f"{q}{i + 1}"] = (x[int(a * SR):int(b * SR)].copy(), a, b, W[A:B])
GUION = json.load(open("guion.json"))
orden = [f"{q}{i}" for i in range(1, 7) for q in "PR"] + ["R7"]
out, t, J = [], 0., []
for k in orden:
    s, a, b, W = D[k]; g = np.zeros(int(PAUSA.get(k, 0) * SR)); out.append(g); t += len(g) / SR
    f = int(.008 * SR); s[:f] *= np.linspace(0, 1, f); s[-f * 2:] *= np.linspace(1, 0, f * 2); out.append(s); fin = t + len(s) / SR
    G = GUION[k].split(); assert len(G) == len(W), (k, G, [w[0] for w in W]); W = [[g, *w[1:]] for g, w in zip(G, W)]  # texto del guion, tiempos de la voz
    ws = [[w, round(max(t, t + u - a), 3)] for w, u, _ in W]
    J.append({"id": k, "voz": ARCH[k[0]], "inicio": round(t, 3), "fin": round(fin, 3), "palabras": [[w, u, ws[i + 1][1] if i + 1 < len(ws) else round(fin, 3)] for i, (w, u) in enumerate(ws)]})
    print(f"{k}  {t:7.2f} → {fin:7.2f}   origen {a:6.2f}–{b:6.2f}   «{W[0][0]} … {W[-1][0]}»"); t = fin
out.append(np.zeros(int(COLA * SR))); y = np.concatenate(out); os.makedirs("src", exist_ok=True); os.makedirs("public", exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", "public/voz.wav"], input=y.astype(np.float32).tobytes(), check=True)
json.dump({"duracion": round(len(y) / SR, 3), "dialogos": J}, open("src/tiempos.json", "w"), ensure_ascii=False, indent=1); print("Total", round(len(y) / SR, 2), "s · pico", round(20 * np.log10(abs(y).max()), 1), "dB")
