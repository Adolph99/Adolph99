"""Voz PROVISIONAL (Piper es_MX) + segundo de cada palabra: python3 tools/voz_prov.py MODELO.onnx -> public/voz.wav y rec.json (luego tools/sincronizar.py rec.json)"""
import sys, re, json, numpy as np, soundfile as sf
from piper import PiperVoice, SynthesisConfig
V = PiperVoice.load(sys.argv[1]); o = []
for par in open("guion_tts.txt").read().split("\n"):
    if not par.strip(): o.append(np.zeros(int(.30 * sr), np.float32)); continue
    for fr in re.findall(r"[^.!?…]+[.!?…]+", par):
        a = list(V.synthesize(fr.strip().replace("…", "."), SynthesisConfig(length_scale=.93))); sr = a[0].sample_rate
        x = np.concatenate([q.audio_float_array for q in a]); i = np.where(np.abs(x) > .012)[0]; o += [x[max(0, i[0] - 300):i[-1] + 1100], np.zeros(int((.28 if fr.endswith("…") else .14) * sr), np.float32)]
x = np.concatenate(o); sf.write("public/voz.wav", x / np.abs(x).max() * .85, sr); print(round(len(x) / sr, 1), "s")
