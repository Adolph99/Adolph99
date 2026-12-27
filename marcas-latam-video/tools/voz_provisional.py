"""Voz provisional (Piper es_MX) frase a frase: python3 tools/voz_provisional.py CARPETA_MODELO [velocidad] -> public/voz.wav y datos/frases.json (inicio y fin de cada frase)"""
import sys, re, glob, json, numpy as np, soundfile as sf, sherpa_onnx as so
D = sys.argv[1].rstrip("/") + "/"; V = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
COMO = {"Totto": "Toto", "Studio F": "Estudio Efe", "Charly": "Charli", "Panam": "Panám", "ADOC": "Adóc", "Marathon": "Maratón", "Etafashion": "Etafashon", "Topitop": "Topi top", "Lippi": "Lipi", "Tricot": "Tricót", "Prüne": "Prune", "Indian": "Índian", "Havaianas": "Javayanas", "Olympikus": "Olímpicus", "Hering": "Jéring", "Farm Rio": "Farm Río", "Topper": "Tóper", "Osklen": "Ósklen", "Melissa": "Melisa"}      # cómo se pronuncian
m = so.OfflineTtsVitsModelConfig(model=glob.glob(D + "*.onnx")[0], lexicon="", tokens=D + "tokens.txt", data_dir=D + "espeak-ng-data", noise_scale=.5, noise_scale_w=.6)
t = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=m, num_threads=4))); sr = t.sample_rate; o = []; F = []; n = 0
for fr in re.findall(r"[^.!?]+[.!?]", open("guion_tts.txt").read().replace("\n", " ")):
    fr = fr.strip(); d = fr
    for a, b in COMO.items(): d = re.sub(rf"\b{a}\b", b, d)
    x = np.array(t.generate(d, sid=0, speed=V).samples, np.float32); i = np.where(np.abs(x) > .012)[0]; x = x[max(0, i[0] - 300):i[-1] + 1100]; F.append([fr, round(n / sr, 3), round((n + len(x)) / sr, 3)]); s = np.zeros(int((.45 if "latinas" in fr or "Farm" in fr else .20) * sr), np.float32); o += [x, s]; n += len(x) + len(s)
x = np.concatenate(o); sf.write("public/voz.wav", x / np.abs(x).max() * .85, sr); json.dump(F, open("datos/frases.json", "w"), ensure_ascii=False, indent=0); print(round(len(x) / sr, 1), "s"); [print(*f) for f in F]
