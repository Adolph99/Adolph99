"""Uso: transcribe.py carpeta_parakeet. Voz definitiva (build/voz_usuario.wav) -> datos/whisper.json, datos/frases.json y build/voz.wav, casando el guion con los tiempos."""
import json, os, re, subprocess, difflib, unicodedata, numpy as np, soundfile as sf
import sys, sherpa_onnx
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); n = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x.lower()) if c.isalnum())
f = R + '/build/voz_usuario.wav'; a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
D = sys.argv[1]; rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D + '/encoder.int8.onnx', decoder=D + '/decoder.int8.onnx', joiner=D + '/joiner.int8.onnx', tokens=D + '/tokens.txt', num_threads=4, model_type='nemo_transducer')
e = rec.create_stream(); e.accept_waveform(16000, a); rec.decode_stream(e); r = e.result; PW = []; print(r.text); tk = list(zip(r.tokens, r.timestamps)) + [('', len(a) / 16000)]
for (c, t), (_, u) in zip(tk, tk[1:]):
    z = min(u, t + .32)
    if c.startswith((' ', '▁')) or not PW: PW.append([c.strip(' ▁'), round(t, 3), round(z, 3)])
    else: PW[-1][0] += c; PW[-1][2] = round(z, 3) if n(c) else PW[-1][2]
json.dump(PW, open(R + '/datos/whisper.json', 'w'), ensure_ascii=False); G = open(R + '/guion-tts.txt', encoding='utf8').read(); FR = [x.strip() for x in re.findall(r'[^.?!]+[.?!]', G.replace('\n', ' '))]
pal = [(w, i) for i, x in enumerate(FR) for w in x.split()]; A = [(c, k) for k, (w, i) in enumerate(pal) for c in n(w)]; B = [(c, w[1] + (w[2] - w[1]) * k / max(1, len(n(w[0]))), w[1] + (w[2] - w[1]) * (k + 1) / max(1, len(n(w[0])))) for w in PW for k, c in enumerate(n(w[0]))]; T = {}
for x, y, l in difflib.SequenceMatcher(None, ''.join(c[0] for c in A), ''.join(c[0] for c in B), autojunk=False).get_matching_blocks():
    for j in range(l): T.setdefault(A[x + j][1], []).append((B[y + j][1], B[y + j][2]))
W = [[w, i, min(t[0] for t in T[k]) if k in T else None, max(t[1] for t in T[k]) if k in T else None] for k, (w, i) in enumerate(pal)]
for k, w in enumerate(W):
    if w[2] is None: w[2] = W[k - 1][3]; w[3] = next((x[2] for x in W[k + 1:] if x[2]), w[2]); print('sin casar:', w)
O = [[round(min(w[2] for w in W if w[1] == i), 3), round(max(w[3] for w in W if w[1] == i), 3), x, [[w[0], round(w[2], 3), round(w[3], 3)] for w in W if w[1] == i]] for i, x in enumerate(FR)]
json.dump(O, open(R + '/datos/frases.json', 'w'), ensure_ascii=False, indent=0); x, sr = sf.read(f); sf.write(R + '/build/voz.wav', x / np.abs(x).max() * .9, sr); print(len(x) / sr)
for i, o in enumerate(O): print(i, *o[:3])
