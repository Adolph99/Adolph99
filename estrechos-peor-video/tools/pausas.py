"""voz_original.wav -> voz.wav (48 kHz): acorta las pausas largas y acelera un 3 % sin cambiar el tono. Las pausas del gancho (12 s) casi no se tocan."""
import numpy as np, subprocess, wave
SR = 48000; x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "public/voz_original.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
h = SR // 100; e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6); q = e < -42; sil = []; i = 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if j - i > 34: sil.append((i, j))
        i = j
    else: i += 1
out = []; p = 0; quita = 0
for a, b in sil:
    d = (b - a) / 100; n = d if a < 1200 else .34 + .30 * (d - .34); k = int((d - n) * SR)
    if k <= 0 or a == 0: continue
    m = (a + b) // 2 * h; c = m - k // 2; f = 480; r = np.linspace(0, 1, f); out.append(x[p:c].copy()); s = x[c + k:].copy()
    out[-1][-f:] *= 1 - r; x = x.copy(); x[c + k:c + k + f] *= r; p = c + k; quita += k / SR
out.append(x[p:]); y = np.concatenate(out); y = y[:np.flatnonzero(np.abs(y) > .01)[-1] + SR // 3]
w = wave.open("public/_v.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run("ffmpeg -v error -y -i public/_v.wav -af atempo=1.03 public/voz.wav && rm public/_v.wav", shell=True, check=True); print(len(sil), "pausas; quita", round(quita, 1), "s; queda", round(len(y) / SR / 1.03, 2))
