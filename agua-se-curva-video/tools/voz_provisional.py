"""Voz para la versión de revisión (Piper es_MX): python3 tools/voz_provisional.py CARPETA_MODELO [velocidad] → audio/voz_tts.wav"""
import sys, re, glob, numpy as np, soundfile as sf, sherpa_onnx as so
D = sys.argv[1].rstrip("/") + "/"; V = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
m = so.OfflineTtsVitsModelConfig(model=glob.glob(D + "*.onnx")[0], lexicon="", tokens=D + "tokens.txt", data_dir=D + "espeak-ng-data", noise_scale=.5, noise_scale_w=.6)
t = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=m, num_threads=4))); sr = t.sample_rate; o = []; S = lambda s: np.zeros(int(s * sr), np.float32)
for par in open("guion/guion-tts.txt").read().split("\n"):
    if not par.strip(): o.append(S(.42)); continue
    for fr in re.findall(r"[^.!?…]+[.!?…]+", par):
        x = np.array(t.generate(fr.strip().replace("…", ".").replace("«", "").replace("»", ""), sid=0, speed=V).samples, np.float32); i = np.where(np.abs(x) > .012)[0]; o += [x[max(0, i[0] - 300):i[-1] + 1300], S(.30 if fr.endswith("…") else .20)]
x = np.concatenate(o); sf.write("audio/voz_tts.wav", x / np.abs(x).max() * .85, sr); print(round(len(x) / sr, 1), "s")
