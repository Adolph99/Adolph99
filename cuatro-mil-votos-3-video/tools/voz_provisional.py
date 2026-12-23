"""Voz provisional (Piper «daniela», femenina en español) para montar mientras llega la voz definitiva.
Uso (necesita sherpa-onnx 1.12.28; las versiones 2.x ya no traen los fonemas): python3 tools/voz_provisional.py CARPETA_MODELO salida.wav"""
import sys, re, numpy as np, soundfile as sf, sherpa_onnx as so
D, sal = sys.argv[1].rstrip("/") + "/", sys.argv[2]
import glob
c = so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=glob.glob(D+"*.onnx")[0], lexicon="", tokens=D+"tokens.txt", data_dir=D+"espeak-ng-data"), num_threads=4))
t = so.OfflineTts(c); sr = t.sample_rate; out = [np.zeros(int(.1*sr), np.float32)]
def recorta(x):
    i = np.where(np.abs(x) > .008)[0]
    return x[max(0, i[0]-400): i[-1]+1200]
for par in open("plan/guion_parte3.txt").read().split("\n\n"):
    for fr in re.findall(r"[^.?!:]+(?:\.\.\.|[.?!:]+)[»]?", par.strip()):
        limpio = re.sub(r"[«»—]", " ", fr).replace("...", ".").strip()
        if not re.search(r"\w", limpio): continue
        a = t.generate(limpio, sid=0, speed=1.0); out += [recorta(np.array(a.samples, np.float32)), np.zeros(int((.55 if "..." in fr else .28)*sr), np.float32)]
    out.append(np.zeros(int(.3*sr), np.float32))
x = np.concatenate(out); sf.write(sal, x / np.abs(x).max() * .8, sr); print(round(len(x)/sr, 1), "s")
