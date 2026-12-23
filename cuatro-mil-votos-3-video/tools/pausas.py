"""Acorta los silencios largos de la voz sin tocar su velocidad ni su tono.
Uso: python3 tools/pausas.py voz_original.wav public/voz.wav  (después: reconocer + alinear)"""
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1)
h = sr // 100; e = np.array([np.sqrt(np.mean(x[i:i + h * 2] ** 2)) for i in range(0, len(x) - 2 * h, h)]); on = e > max(60, np.percentile(e, 95) * .018)
o, i, n = [], 0, len(on); quitado = 0; F = int(.012 * sr)
while i < n:
    j = i
    while j < n and on[j] == on[i]: j += 1
    a, b = i * h, j * h if j < n else len(x); d = (b - a) / sr; s = x[a:b].copy()
    if not on[i] and d > .34:
        q = .34 + (d - .34) * .30 if i else .06
        if j >= n: q = .3
        k = int(q * sr / 2); A, B = s[:k].copy(), s[len(s) - k:].copy(); m = min(F, k); A[-m:] *= np.linspace(1, 0, m); B[:m] *= np.linspace(0, 1, m); s = np.concatenate([A, B]); quitado += d - q
    o.append(s); i = j
y = np.concatenate(o); v = wave.open(sys.argv[2], "wb"); v.setnchannels(1); v.setsampwidth(2); v.setframerate(sr); v.writeframes(y.clip(-32768, 32767).astype(np.int16).tobytes()); print("antes %.1f s, ahora %.1f s" % (len(x) / sr, len(y) / sr))
