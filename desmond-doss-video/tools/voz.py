"""Une la voz larga con la frase regrabada («Señor, ayúdame a salvar a uno más») → public/voz.wav. Uso: python3 tools/voz.py larga.wav corta.wav"""
import sys, wave, numpy as np
def rd(f): w = wave.open(f); assert w.getnchannels() == 1; return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float), w.getframerate()
a, sr = rd(sys.argv[1]); b, s2 = rd(sys.argv[2]); assert sr == s2
i0, i1 = int(57.30 * sr), int(60.55 * sr)            # silencios a ambos lados de la toma mala
ref = a[int(53.7 * sr):int(57.0 * sr)]; act = lambda x: np.sqrt((x[np.abs(x) > 300] ** 2).mean())
b = b * act(ref) / act(b) * 1.12                      # misma voz, un punto más presente
f = int(.012 * sr); b[:f] *= np.linspace(0, 1, f); b[-f:] *= np.linspace(1, 0, f)
g = np.zeros(i1 - i0); g[:f] = a[i0:i0 + f] * np.linspace(1, 0, f); g[-f:] += a[i1 - f:i1] * np.linspace(0, 1, f)
p = int((57.60 - 57.30) * sr); g[p:p + len(b)] += b[:len(g) - p]; a = a.copy(); a[i0:i1] = g
w = wave.open("public/voz.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(a, -32768, 32767).astype(np.int16).tobytes()); print(len(a) / sr, len(b) / sr)
