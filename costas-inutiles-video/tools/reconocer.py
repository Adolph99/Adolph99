"""Voz -> [[palabra, segundo], ...]: python3 tools/reconocer.py public/voz.wav rec.json (faster-whisper)"""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
r = [[w.word.strip(), round(w.start, 2)] for s in m.transcribe(x, language="es", word_timestamps=True)[0] for w in s.words]; json.dump(r, open(sys.argv[2], "w"), ensure_ascii=False); print(len(r), " ".join(w for w, _ in r))
