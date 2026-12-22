"""Música original para el vídeo → public/musica.ogg. Partitura escrita aquí; suena con FluidSynth + FluidR3_GM (licencia MIT). 100 ppm, Re menor → Fa mayor."""
import mido, subprocess, os, random, json
J = json.loads(subprocess.run(["node", "tools/_timing.mjs", "--json"], capture_output=True, check=True, text=True).stdout); T = {c["id"]: c for c in J["CAPTIONS"]}; S = {x["id"]: x["from"] for x in J["SCENES"]}; a = lambda i: T[i]["a"]; b = lambda i: T[i]["b"]  # todo se engancha al guion
random.seed(4); BPM, TPB = 100, 480; seg = 60 / BPM; DUR = J['DURATION']
m = mido.MidiFile(ticks_per_beat=TPB); ev = []
INST = dict(marimba=(0, 12), pizz=(1, 45), piano=(2, 0), cuerdas=(3, 48), chelo=(4, 42), pad=(5, 89), arpa=(6, 46), trompa=(7, 60), campanas=(8, 9), tremolo=(10, 44), bajo=(11, 32))
def n(i, t, d, p, v): c = 9 if i == 'perc' else INST[i][0]; ev.append((t, 1, c, p, max(1, min(127, int(v))))); ev.append((t + d * .97, 0, c, p, 0))
# acordes por compás de 4 tiempos (2,4 s): [bajo, notas]
Dm, Bb, F, C, Gm, A = [38, 50, 57, 62, 65], [34, 53, 58, 62, 65], [41, 53, 57, 60, 65], [36, 52, 55, 60, 64], [43, 50, 58, 62, 67], [33, 49, 57, 61, 64]
B = 4 * seg; prog = ([Dm, Bb, F, C] * 3 + [Gm, Bb, Dm, A]) * 2 + [Dm, Bb, F, C] * 2 + [Gm, Dm, Bb, A] + [F, C, Dm, Bb] * 6
# intensidad por escena: (desde s, marimba, pizz, piano, cuerdas, percusión)
SEC = [(0, 62, 0, 40, 60, 60), (S['S02'], 66, 50, 0, 48, 52), (S['S03'], 50, 0, 46, 62, 0), (S['S05'], 64, 44, 0, 56, 50), (S['S06'], 52, 50, 44, 44, 0), (S['S07'], 58, 58, 0, 44, 42), (S['S09'], 70, 60, 0, 52, 58), (a('e7') - .1, 60, 74, 0, 40, 0), (S['S11'], 72, 60, 0, 60, 62), (S['S13'], 0, 46, 40, 40, 0), (S['S14'], 62, 0, 52, 66, 48), (S['S15'], 48, 0, 62, 74, 0), (S['S16'], 60, 50, 0, 50, 42), (a('n3'), 66, 54, 0, 54, 54), (S['S17'], 46, 46, 44, 50, 0), (a('o2'), 50, 50, 40, 46, 0), (S['S18'], 64, 56, 0, 52, 52), (S['S19'], 74, 60, 0, 70, 66), (S['S20'], 68, 58, 0, 48, 56), (S['S21'], 72, 58, 52, 74, 66), (S['S22'], 0, 0, 60, 60, 0)]
def sec(t): return [s for s in SEC if s[0] <= t + .05][-1]
t, k = 0.0, 0
while t < DUR - .1:
    ch = prog[k % len(prog)]; _, ma, pz, pi, cu, pe = sec(t)
    for q in ch[1:4]: n('cuerdas', t, B, q, cu * .72); 
    n('chelo', t, B, ch[0] + 12, cu * .85); n('pad', t, B, ch[2], 38)
    pat = [1, 3, 2, 4, 3, 2, 4, 3]
    for e in range(8):
        x = t + e * seg / 2
        if x > DUR - 2.8: break
        _, ma, pz, pi, cu, pe = sec(x); no = ch[pat[e]] + 12
        if ma: n('marimba', x, seg / 2, no, ma + (9 if e % 4 == 0 else -6) + random.randint(-4, 4))
        if ma and e % 2: n('marimba', x + seg / 4, seg / 4, ch[pat[(e + 2) % 8]] + 12, ma - 20)
        if pz and e in (0, 3, 6): n('pizz', x, seg / 2, ch[0] + (12 if e == 3 else 0) + 12, pz + 8)
        if pi and e % 2 == 0: n('piano', x, seg * 1.6, ch[1 + (e // 2) % 4] + 12, pi + random.randint(-4, 4))
        if pe:
            if e in (0, 5): n('perc', x, .1, 36, pe + 12)
            if e == 4: n('perc', x, .1, 37, pe - 8)
            for q in (0, 1): n('perc', x + q * seg / 4, .05, 82, pe - 14 - 14 * q)
    t += B; k += 1
def sube(p, q_, v=66):  # redoble de cuerdas hacia un corte
    for q in (50, 57, 62): n('tremolo', p, q_ - p, q, v)
def hit(x, ch, v=88):
    for q in ch: n('trompa', x, 1.4, q, v * .62); n('cuerdas', x, 1.2, q + 12, v * .7)
    n('perc', x, .5, 36, v); n('perc', x, 1, 49, v * .42); n('bajo', x, 1.2, ch[0], v)
sube(a('h2') - 1.4, a('h2') - .03); hit(a('h2'), Dm, 100); sube(a('h5') - 1.3, a('h5'), 54); hit(S['S05'], F, 70); hit(a('e3'), C, 62); sube(S['S12'] - 1.4, S['S12'], 62); hit(S['S12'], F, 88); hit(a('b4'), Dm, 72); sube(S['S19'] - 1.6, S['S19'], 66); hit(a('o5') + 1, Bb, 96); sube(a('c4') - 1.5, a('c4'), 60); hit(a('c4') + .1, F, 96)
for i, p in enumerate((77, 81, 84)): n('campanas', a('l2') + i * .12, 1.2, p, 62)
for i, p in enumerate((65, 69, 72, 77, 81)): n('arpa', S['S15'] + i * .09, 1.5, p, 66)
for i, p in enumerate((62, 65, 69, 74)): n('piano', DUR - 2.4 + i * .02, 2, p, 62)
ev = [(int(max(0, a) / seg * TPB), *r) for a, *r in ev]; ev.sort(key=lambda e: (e[0], e[1])); tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
VOL = dict(marimba=96, pizz=92, piano=88, cuerdas=84, chelo=84, pad=62, arpa=92, trompa=80, campanas=70, tremolo=70, bajo=84); PAN = dict(marimba=44, pizz=84, piano=60, arpa=88, campanas=40, chelo=76)
for i, (c, p) in INST.items(): tr += [mido.Message('program_change', channel=c, program=p), mido.Message('control_change', channel=c, control=7, value=VOL[i]), mido.Message('control_change', channel=c, control=10, value=PAN.get(i, 64)), mido.Message('control_change', channel=c, control=91, value=58)]
u = 0
for a, on, c, p, v in ev: tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=p, velocity=v, time=a - u)); u = a
m.save('/tmp/m.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.7', '-r', '48000', '-o', 'synth.reverb.room-size=0.75', '-o', 'synth.reverb.level=0.5', '-F', '/tmp/m.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', '/tmp/m.mid'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/m.wav', '-t', str(DUR), '-c:a', 'libvorbis', '-q:a', '6', 'public/musica.ogg'], check=True); os.remove('/tmp/m.mid'); os.remove('/tmp/m.wav')
