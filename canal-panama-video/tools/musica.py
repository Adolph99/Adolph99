"""Música original para el vídeo → public/musica.ogg. Partitura escrita aquí; suena con FluidSynth + FluidR3_GM (licencia MIT). 100 ppm, Re menor → Fa mayor."""
import mido, subprocess, os, random
random.seed(4); BPM, TPB = 100, 480; seg = 60 / BPM; DUR = 85.0
m = mido.MidiFile(ticks_per_beat=TPB); ev = []
INST = dict(marimba=(0, 12), pizz=(1, 45), piano=(2, 0), cuerdas=(3, 48), chelo=(4, 42), pad=(5, 89), arpa=(6, 46), trompa=(7, 60), campanas=(8, 9), tremolo=(10, 44), bajo=(11, 32))
def n(i, t, d, p, v): c = 9 if i == 'perc' else INST[i][0]; ev.append((t, 1, c, p, max(1, min(127, int(v))))); ev.append((t + d * .97, 0, c, p, 0))
# acordes por compás de 4 tiempos (2,4 s): [bajo, notas]
Dm, Bb, F, C, Gm, A = [38, 50, 57, 62, 65], [34, 53, 58, 62, 65], [41, 53, 57, 60, 65], [36, 52, 55, 60, 64], [43, 50, 58, 62, 67], [33, 49, 57, 61, 64]
B = 4 * seg; prog = [Dm, Bb, F, C] * 3 + [Gm, Bb, Dm, A] + [Dm, Bb, F, C] * 2 + [Gm, Dm, Bb, A] + [F, C, Dm, Bb] * 3
# intensidad por escena: (desde s, marimba, pizz, piano, cuerdas, percusión)
SEC = [(0, 62, 0, 40, 60, 60), (4.2, 66, 50, 0, 48, 52), (9.3, 50, 0, 46, 62, 0), (16, 64, 44, 0, 56, 50), (20.2, 58, 58, 0, 44, 42), (28.6, 70, 60, 0, 52, 58), (31.8, 0, 74, 0, 0, 0), (33.6, 72, 60, 0, 60, 62), (40.8, 0, 46, 40, 40, 0), (44.7, 62, 0, 52, 66, 48), (48.7, 48, 0, 62, 74, 0), (53.4, 66, 54, 0, 54, 54), (57, 46, 46, 44, 50, 0), (63.1, 64, 56, 0, 52, 52), (68.1, 74, 60, 0, 70, 66), (71, 68, 58, 0, 48, 56), (75.3, 72, 58, 52, 74, 66), (80.7, 0, 0, 60, 60, 0)]
def sec(t): return [s for s in SEC if s[0] <= t + .05][-1]
t, k = 0.0, 0
while t < DUR - .1:
    ch = prog[k % len(prog)]; _, ma, pz, pi, cu, pe = sec(t)
    for q in ch[1:4]: n('cuerdas', t, B, q, cu * .72); 
    n('chelo', t, B, ch[0] + 12, cu * .85); n('pad', t, B, ch[2], 38)
    pat = [1, 3, 2, 4, 3, 2, 4, 3]
    for e in range(8):
        a = t + e * seg / 2
        if a > DUR - 2.6: break
        _, ma, pz, pi, cu, pe = sec(a); no = ch[pat[e]] + 12
        if ma: n('marimba', a, seg / 2, no, ma + (9 if e % 4 == 0 else -6) + random.randint(-4, 4))
        if ma and e % 2: n('marimba', a + seg / 4, seg / 4, ch[pat[(e + 2) % 8]] + 12, ma - 20)
        if pz and e in (0, 3, 6): n('pizz', a, seg / 2, ch[0] + (12 if e == 3 else 0) + 12, pz + 8)
        if pi and e % 2 == 0: n('piano', a, seg * 1.6, ch[1 + (e // 2) % 4] + 12, pi + random.randint(-4, 4))
        if pe:
            if e in (0, 5): n('perc', a, .1, 36, pe + 12)
            if e == 4: n('perc', a, .1, 37, pe - 8)
            for q in (0, 1): n('perc', a + q * seg / 4, .05, 82, pe - 14 - 14 * q)
    t += B; k += 1
def sube(a, b, v=66):  # redoble de cuerdas hacia un corte
    for q in (50, 57, 62): n('tremolo', a, b - a, q, v)
def hit(a, ch, v=88):
    for q in ch: n('trompa', a, 1.4, q, v * .62); n('cuerdas', a, 1.2, q + 12, v * .7)
    n('perc', a, .5, 36, v); n('perc', a, 1, 49, v * .42); n('bajo', a, 1.2, ch[0], v)
sube(1.4, 2.78); hit(2.8, Dm, 100); sube(7.4, 8.8, 54); hit(16.05, F, 70); hit(24.95, C, 66); sube(38, 39.3, 62); hit(39.35, F, 90); hit(46.35, Dm, 72); sube(67.4, 68.9, 66); hit(69.2, Bb, 96); sube(76.3, 77.9, 60); hit(78.1, F, 96)
for i, p in enumerate((77, 81, 84)): n('campanas', 14.76 + i * .12, 1.2, p, 62)
for i, p in enumerate((65, 69, 72, 77, 81)): n('arpa', 48.7 + i * .09, 1.5, p, 66)
for i, p in enumerate((62, 65, 69, 74)): n('piano', 83.0 + i * .02, 2, p, 62)
ev = [(int(max(0, a) / seg * TPB), *r) for a, *r in ev]; ev.sort(key=lambda e: (e[0], e[1])); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
VOL = dict(marimba=96, pizz=92, piano=88, cuerdas=84, chelo=84, pad=62, arpa=92, trompa=80, campanas=70, tremolo=70, bajo=84); PAN = dict(marimba=44, pizz=84, piano=60, arpa=88, campanas=40, chelo=76)
for i, (c, p) in INST.items(): tr += [mido.Message('program_change', channel=c, program=p), mido.Message('control_change', channel=c, control=7, value=VOL[i]), mido.Message('control_change', channel=c, control=10, value=PAN.get(i, 64)), mido.Message('control_change', channel=c, control=91, value=58)]
u = 0
for a, on, c, p, v in ev: tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=p, velocity=v, time=a - u)); u = a
m.save('/tmp/m.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.7', '-r', '48000', '-o', 'synth.reverb.room-size=0.75', '-o', 'synth.reverb.level=0.5', '-F', '/tmp/m.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', '/tmp/m.mid'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/m.wav', '-t', str(DUR), '-c:a', 'libvorbis', '-q:a', '6', 'public/musica.ogg'], check=True); os.remove('/tmp/m.mid'); os.remove('/tmp/m.wav')
