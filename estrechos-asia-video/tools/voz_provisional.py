"""Voz provisional (Piper es_MX), solo para la versión de revisión: python3 tools/voz_provisional.py CARPETA_MODELO [velocidad] -> public/voz_gancho.wav"""
import sys, re, glob, numpy as np, soundfile as sf, sherpa_onnx as so
D = sys.argv[1].rstrip("/") + "/"; V = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
m = so.OfflineTtsVitsModelConfig(model=glob.glob(D + "*.onnx")[0], lexicon="", tokens=D + "tokens.txt", data_dir=D + "espeak-ng-data", noise_scale=.5, noise_scale_w=.6)
t = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=m, num_threads=4))); sr = t.sample_rate; o = []
for par in open("guion_gancho.txt").read().split("\n"):
    if not par.strip(): o.append(np.zeros(int(.22 * sr), np.float32)); continue
    for fr in re.findall(r"[^.!?…]+[.!?…]+", par):
        x = np.array(t.generate(fr.strip().replace("…", "."), sid=0, speed=V).samples, np.float32); i = np.where(np.abs(x) > .012)[0]; o += [x[max(0, i[0] - 300):i[-1] + 1100], np.zeros(int((.26 if fr.endswith("…") else .09) * sr), np.float32)]
x = np.concatenate(o); sf.write("public/voz_gancho.wav", x / np.abs(x).max() * .85, sr); print(round(len(x) / sr, 1), "s")
