"""Voz provisional (Piper es_MX), solo para la versión de revisión: voz_provisional.py MODELO.onnx [duración relativa] -> public/voz.wav y publicar/palabras.json"""
import sys, re, json, wave, numpy as np; from piper import PiperVoice, SynthesisConfig; sys.path.insert(0, "tools"); from cifras import escribe
V = PiperVoice.load(sys.argv[1]); K = SynthesisConfig(length_scale=float(sys.argv[2]) if len(sys.argv) > 2 else 1.); sr = V.config.sample_rate; o = [np.zeros(int(.12 * sr), np.float32)]; n = len(o[0]); P = []
for par in open("guion_tts.txt").read().split("\n"):
    if not par.strip(): o.append(np.zeros(int(.30 * sr), np.float32)); n += len(o[-1]); continue
    for fr in re.findall(r"[^.!?…:,]+[.!?…:,]+", par):      # trozo a trozo: así el arranque de cada uno es exacto
        x = np.concatenate([c.audio_float_array for c in V.synthesize(fr.strip().replace("…", ".").replace(":", ","), K)]); i = np.where(np.abs(x) > .012)[0]; x = x[max(0, i[0] - 200):i[-1] + 900]; w = fr.split()
        w = escribe(w); L = sum(k + 1.2 for _, k in w); c = 0.
        for y, k in w: P.append([y, round((n + c / L * len(x)) / sr, 2)]); c += k + 1.2
        p = np.zeros(int({",": .07, ":": .12, "…": .32}.get(fr.strip()[-1], .17) * sr), np.float32); o += [x, p]; n += len(x) + len(p)
x = np.concatenate(o); x = x / np.abs(x).max() * .85; f = wave.open("public/voz.wav", "wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((x * 32767).astype(np.int16).tobytes()); f.close()
json.dump(P, open("publicar/palabras.json", "w"), ensure_ascii=False); print(round(len(x) / sr, 1), "s;", " ".join(a for a, _ in P))
