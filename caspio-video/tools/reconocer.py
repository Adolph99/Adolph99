"""Voz → palabras con su segundo exacto (sherpa-onnx + Parakeet v3, en español).
Uso: python3 tools/reconocer.py CARPETA_MODELO audio.wav salida.json   (después: PALABRAS=salida.json python3 tools/sincronizar.py audio.wav)
Modelo: github.com/k2-fsa/sherpa-onnx/releases → asr-models → sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2"""
import sys, json, subprocess, glob, numpy as np, sherpa_onnx
import os
D, src, sal = [os.path.abspath(q) for q in sys.argv[1:4]]; D += "/"; os.chdir(D)      # los pesos externos se buscan desde la carpeta del modelo
g = lambda p: glob.glob(D + p)[0]
r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=g("encoder*.onnx"), decoder=g("decoder*.onnx"), joiner=g("joiner*.onnx"), tokens=D + "tokens.txt", num_threads=4, model_type="nemo_transducer")
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
s = r.create_stream(); s.accept_waveform(16000, x); r.decode_stream(s); W = []
for t, a in zip(s.result.tokens, s.result.timestamps):
    if t.startswith((" ", "▁")) or not W: W.append([t.strip(" ▁"), round(a, 2), round(a, 2)])
    else: W[-1][0] += t; W[-1][2] = round(a, 2)
json.dump(W, open(sal, "w"), ensure_ascii=False); print(s.result.text); print(len(W), "palabras")
