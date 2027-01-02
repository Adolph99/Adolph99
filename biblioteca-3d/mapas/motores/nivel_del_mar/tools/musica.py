"""Banda sonora original, compuesta sobre los tiempos del vídeo (compás de 3 s, re menor). Muestras: FluidR3 GM (MIT)."""
import os, subprocess, tempfile, numpy as np, pretty_midi as pm
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; DUR = 91.; SF = "/usr/share/sounds/sf2/FluidR3_GM.sf2"; B = 3.; rng = np.random.default_rng(4); N = int(DUR * SR); T = np.arange(N) / SR
n = lambda s: pm.note_name_to_number(s)
# bajo, acorde (registro medio)
AC = {"Dm": ("D2", "A3 D4 F4 A4"), "Dm9": ("D2", "A3 D4 E4 A4"), "Bb": ("A#1", "A#3 D4 F4 A4"), "F": ("F2", "A3 C4 F4 A4"), "C": ("C2", "G3 C4 E4 G4"), "Gm": ("G1", "A#3 D4 G4 A4"), "Asus": ("A1", "A3 D4 E4 A4"), "A": ("A1", "A3 C#4 E4 A4"), "D5": ("D2", "A3 D4 A4"), "D": ("D2", "A3 D4 F#4 A4")}
COMP = "Dm9 Dm Bb F C Gm Dm Bb F C Gm A Dm Bb F C Gm Dm Bb F Gm A D5 Bb Dm Bb F C Gm D".split()      # 30 compases + coda
MEL = {6: "A3:2 D4:1", 7: "F4:2 D4:1", 8: "C4:2 A3:1", 9: "G3:1.5 E4:1.5", 10: "D4:2 A#3:1", 11: "A3:1.5 C#4:1.5", 12: "D4:3", 13: "F4:2 G4:1", 14: "A4:2 F4:1", 15: "E4:1.5 G4:1.5", 16: "G4:2 D4:1", 17: "A4:2 D5:1", 18: "F5:2 D5:1", 19: "C5:3", 20: "D5:1.5 A#4:1.5", 21: "C#5:1.5 E5:1.5", 24: "A4:2 D5:1", 25: "F5:2 D5:1", 26: "C5:2 A4:1", 27: "G4:1 C5:1 E5:1", 28: "D5:2 A#4:1", 29: "A4:4"}
def pista(prog, notas, des=0, tambor=False):
    """(inicio, fin, tono, fuerza) -> audio estéreo seco; des = desafinación en cents para engordar"""
    m = pm.PrettyMIDI(initial_tempo=80); i = pm.Instrument(prog, is_drum=tambor)
    if des: i.pitch_bends.append(pm.PitchBend(int(des / 200 * 8192), 0))
    for a, b, p, v in notas: a = max(0, a + rng.normal(0, .008)); i.notes.append(pm.Note(int(np.clip(v + rng.normal(0, 3), 8, 120)), int(p), a, max(a + .05, b)))
    m.instruments.append(i); d = tempfile.mkdtemp(); m.write(d + "/a.mid"); subprocess.run(["fluidsynth", "-ni", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-O", "float", "-T", "raw", "-F", d + "/a.raw", SF, d + "/a.mid"], check=True, capture_output=True); a = np.fromfile(d + "/a.raw", np.float32).reshape(-1, 2); r = np.zeros((N, 2), np.float32); k = min(N, len(a)); r[:k] = a[:k]; return r
def env(*p): return np.interp(T, [q[0] for q in p], [q[1] for q in p]).astype(np.float32)[:, None]
def filt(x, f, tipo, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output="sos"), x, axis=0).astype(np.float32)
comp = [(i * B, COMP[i]) for i in range(30)]; fin = lambda i: (i + 1) * B if i < 29 else DUR
col, coro, bajo, arpa, pulso, piano, cel, vio, trom = [[] for _ in range(9)]
for i, (t, a) in enumerate(comp):
    b, ch = AC[a]; ch = [n(q) for q in ch.split()]; b = n(b)
    for q in ch: col.append((t, fin(i) + .5, q, 66)); 
    if i >= 6 and i != 22: [coro.append((t, fin(i) + .4, q, 62)) for q in ch[1:]]
    bajo += [(t, fin(i) + .3, b, 78), (t, fin(i) + .3, b + 12, 62)]
    if 1 <= i < 29: esc = [ch[0], ch[1], ch[2], ch[-1], ch[2] + 0, ch[1]]; [arpa.append((t + k * .5, t + k * .5 + 1.6, esc[k] + (12 if 6 <= i < 24 else 0), 48 + 8 * (k == 0))) for k in range(6)]
    if i >= 7 and i not in (22, 29): [pulso.append((t + k * .25, t + k * .25 + .17, (b + 12 if k % 6 in (0, 1, 3, 4) else ch[0 if k % 6 == 2 else 1]), 64 + 26 * (k % 6 == 0) + 8 * (k % 3 == 0))) for k in range(12)]
for t, p in ((.4, "D5"), (1.9, "A4"), (3.4, "E5"), (6., "F5"), (7.5, "D5"), (9., "C5"), (10.5, "A4"), (12., "E5"), (13.5, "G4"), (15., "D5"), (16.5, "A#4"), (18., "A4"), (66.1, "D5"), (67., "A4"), (68., "E5"), (69., "F5"), (69.75, "D5"), (70.5, "G5"), (71.25, "E5"), (84., "D5"), (85.5, "A#4"), (87., "F#5"), (88.4, "A5")): piano += [(t, t + 3.2, n(p), 58), (t, t + 3.2, n(p) - 12, 40)]
for i, s in MEL.items():
    t = i * B
    for q in s.split():
        p, d = q.split(":"); d = float(d); e = (t, t + d + .12, n(p), 82)
        if i < 12: cel.append(e)
        elif i < 22: vio.append(e); cel.append((e[0], e[1], e[2] - 12, 66))
        else: vio += [e, (e[0], e[1], e[2] + 12, 62)]; trom.append((e[0], e[1], e[2] - 12 if e[2] > 64 else e[2], 84)); cel.append((e[0], e[1], e[2] - 12, 70))
        t += d
tim = [(20.95, 38, 58), (36., 38, 56), (50.95, 38, 62), (54., 34, 60), (57., 41, 64), (60., 43, 70), (61.5, 43, 58), (63., 45, 74), (64.5, 45, 66), (65.2, 45, 72), (72., 38, 104), (75., 34, 86), (78., 41, 88), (81., 36, 92), (83.2, 43, 60), (84., 43, 78), (87., 38, 72)] + [(70.5 + k * .125, 45 if k < 8 else 38, 34 + 4.6 * k) for k in range(12)]; tim = [(t, t + 2.5, p, v) for t, p, v in tim]
taiko = [(t, t + 2, p, v) for t, p, v in [(60., 40, 60), (61.5, 40, 48), (63., 40, 66), (64.5, 40, 56), (72., 36, 110), (73.5, 43, 62), (74.25, 43, 66), (75., 36, 96), (76.5, 43, 62), (77.25, 43, 68), (78., 36, 98), (79.5, 43, 64), (80.25, 43, 70), (81., 36, 102), (82.5, 43, 66), (83.25, 43, 72), (84., 36, 84)]]
crec = env((0, .0), (2.5, .42), (12, .60), (20, .62), (27, .72), (34, .66), (43, .80), (50, .70), (58, .90), (65.6, 1.05), (66.4, .30), (68.8, .36), (71.8, 1.0), (72.1, 1.2), (83.5, 1.2), (87, .72), (90.2, .0), (91, 0))
S = {}
cuerda = pista(48, col, -5) * .55 + pista(49, col, 6) * .55; S["cuerda"] = filt(cuerda, 6500, "low") * crec * .95
S["coro"] = filt(pista(52, coro, 4) * .6 + pista(91, coro, -4) * .22, 5200, "low") * env((0, 0), (18, 0), (24, .5), (34, .45), (43, .62), (50, .5), (59, .8), (65.6, .95), (66.3, .0), (69, .15), (72, 1.05), (83, 1.05), (88, .5), (90.5, 0), (91, 0)) * 1.9
S["bajo"] = filt(pista(43, bajo) * .8 + pista(48, [q for q in bajo], 3) * .5, 1400, "low") * crec * .62
S["arpa"] = pista(46, arpa) * env((0, 0), (3, .5), (20, .7), (58, .8), (66, .5), (69, .7), (72, .8), (84, .6), (88, 0), (91, 0)) * 1.9
S["pulso"] = filt(pista(48, pulso) * .6 + pista(45, pulso) * .35, 3800, "low") * env((0, 0), (20.5, 0), (24, .35), (28, .30), (35, .28), (42, .48), (49, .34), (57, .62), (65.8, .85), (66.05, .0), (69, .15), (71.9, .9), (83, .85), (84.2, .25), (87, 0), (91, 0)) * 1.5
S["piano"] = pista(0, piano) * env((0, 1), (91, 1)) * 2.1
S["chelo"] = filt(pista(42, cel) * .9 + pista(48, cel, 4) * .3, 5200, "low") * env((0, 0), (18, .9), (34, .8), (60, .7), (66, .0), (71.9, 0), (72, .8), (87, .6), (90.4, 0), (91, 0)) * 1.25
S["violin"] = filt(pista(48, vio, -4) * .8 + pista(49, vio, 5) * .6, 7000, "low") * env((0, 0), (36, .5), (50, .7), (60, .95), (65.8, 1.0), (66.1, 0), (71.9, 0), (72, 1.05), (84, 1.), (90.2, 0), (91, 0)) * .95
S["trompas"] = filt(pista(60, trom, 3) * .7 + pista(60, trom, -5) * .6, 3600, "low") * env((0, 1), (84, 1), (90, 0), (91, 0)) * .8
S["timbal"] = pista(47, tim) * 1.15; S["taiko"] = filt(pista(116, taiko), 2600, "low") * 1.05
sub = np.zeros(N, np.float32); fase = 0
f = np.concatenate([np.full(int(B * SR), pm.note_number_to_hz(n(AC[a][0]) if n(AC[a][0]) < 36 + 3 else n(AC[a][0]))) for _, a in comp] + [np.full(SR * 2, pm.note_number_to_hz(38))])[:N]; f = fftconvolve(np.pad(f, 4800, mode="edge"), np.hanning(4801) / np.hanning(4801).sum(), "same")[4800:4800 + N]; fase = 2 * np.pi * np.cumsum(f) / SR; sub = (np.sin(fase) + .25 * np.sin(2 * fase))[:, None].astype(np.float32); S["sub"] = np.repeat(sub, 2, 1) * crec * .024
# sala: respuesta de auditorio sintética, 3,4 s, más oscura en la cola
L = int(3.6 * SR); t = np.arange(L) / SR; ir = rng.standard_normal((L, 2)); ir = filt(ir, 5200, "low", 1) * np.exp(-t / .62)[:, None] * .5 + filt(ir, 1500, "low", 1) * np.exp(-t / .95)[:, None]; ir[: int(.018 * SR)] = 0; ir *= np.minimum(1, t / .05)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); env_ = {"cuerda": .55, "coro": .8, "bajo": .22, "arpa": .5, "pulso": .28, "piano": .6, "chelo": .5, "violin": .55, "trompas": .65, "timbal": .45, "taiko": .4, "sub": 0}
pan = {"cuerda": 0, "arpa": .25, "piano": -.12, "chelo": .22, "violin": -.22, "trompas": .10, "pulso": -.1}; seco = np.zeros((N, 2), np.float32); sala = np.zeros((N, 2), np.float32)
for k, x in S.items(): p = pan.get(k, 0); x = x * np.array([1 - max(0, p), 1 + min(0, p)], np.float32); print(f"{k:9s} pico {np.abs(x).max():.3f} rms {np.sqrt((x**2).mean()):.4f}"); seco += x; sala += x * env_[k]
hum = np.stack([fftconvolve(sala[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32); mez = filt(seco * .8 + hum * .9, 28, "high"); mez /= np.abs(mez).max(); mez = np.tanh(mez * 1.7) / np.tanh(1.7); mez *= env((0, 1), (89.4, 1), (90.95, 0), (91, 0)); os.makedirs("out", exist_ok=True); from scipy.io import wavfile
for k, x in S.items(): wavfile.write(f"out/stem_{k}.wav", SR, x[::1].astype(np.float32)) if os.environ.get("STEMS") else None
wavfile.write("out/musica_cruda.wav", SR, (mez * .9).astype(np.float32)); q = subprocess.run("ffmpeg -hide_banner -i out/musica_cruda.wav -af ebur128=framelog=quiet -f null -".split(), capture_output=True, text=True).stderr; lu = float(q.split("I:")[1].split()[0]); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/musica_cruda.wav", "-af", f"volume={-14 - lu:.2f}dB,aresample=192000,alimiter=limit=.84:attack=4:release=120:level=false,aresample=48000", "public/musica.wav"], check=True); print("de", lu, "a -14 LUFS")
from scipy.signal import welch
w, P = welch(mez.mean(1), SR, nperseg=16384); print("bandas dB:", [(a, round(10 * np.log10(P[(w >= a) & (w < 2 * a)].sum()), 1)) for a in (31, 62, 125, 250, 500, 1000, 2000, 4000)])
r = lambda a, b: 20 * np.log10(np.sqrt((mez[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9); print("nivel dB por tramo:", [(a, round(float(r(a, a + 3)), 1)) for a in range(0, 90, 3)])
