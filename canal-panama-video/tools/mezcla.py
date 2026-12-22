"""Coloca cada frase de la voz donde la pide el guion y la mezcla con música y efectos → public/mezcla.wav (−14 LUFS). Uso: python3 tools/mezcla.py"""
import subprocess, json, numpy as np
J = json.loads(subprocess.run(['node', 'tools/_timing.mjs', '--json'], capture_output=True, check=True, text=True).stdout); SR, DUR = 48000, J['DURATION']; N = int(SR * DUR); db = lambda x: 10 ** (x / 20)
def load(f, af=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'public/' + f] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def smooth(x, ms): k = int(SR * ms / 1000); c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
T = {c['id']: c for c in J['CAPTIONS']}; S = {s['id']: s for s in J['SCENES']}; V = J['VOZ']
src = load('voz.wav', 'highpass=f=70,acompressor=threshold=-22dB:ratio=2.2:attack=10:release=160:makeup=2'); voz = np.zeros((N, 2)); C = J['CAPTIONS']
for i, c in enumerate(C):  # frases seguidas en la voz y en el guion se unen sin costura
    a, b = V[c['id']]; pre = 0 if i and abs(V[C[i - 1]['id']][1] - a) < .002 and abs(C[i - 1]['b'] - c['a']) < .002 else .05; sig = C[i + 1] if i + 1 < len(C) else None; post = 0 if sig and abs(V[sig['id']][0] - b) < .002 and abs(sig['a'] - c['b']) < .002 else .09
    if i and pre and abs(V[C[i - 1]['id']][1] - a) < .002: pre = .012  # frase partida con una pausa nueva: corte justo en el silencio
    if sig and post and abs(V[sig['id']][0] - b) < .002: post = .012
    x = src[int(max(0, a - pre) * SR):int((b + post) * SR)].copy(); pre = min(pre, a, c['a'])
    if pre: k = int(pre * SR); x[:k] *= np.linspace(0, 1, k)[:, None]
    if post: k = int(post * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
    j = int((c['a'] - pre) * SR); x = x[:N - j]; voz[j:j + len(x)] += x
mus = load('musica.ogg'); mus = np.vstack([mus, np.zeros((N, 2))])[:N]; mus *= db(-26.5) / np.sqrt((mus ** 2).mean())
# ---------- efectos: (segundo, sonido, dB, opciones) ----------
E = []
def fx(t, f, g, **o): E.append((t, f, g, o))
a = lambda i: T[i]['a']; b = lambda i: T[i]['b']; s = lambda i: S[i]['from']; e = lambda i: S[i]['to']
fx(0, 'aire_largo', -17, v=.6, fin=.8); fx(a('h2') - .1, 'golpe', -13); fx(a('h2'), 'splash_02', -18); fx(a('h2') + .1, 'rumor', -24, dur=3.2, fin=.6)
fx(a('h3'), 'rumor', -21, dur=6, fin=1, ini=.4); fx(a('h3') + .3, 'ola1', -20, fin=.6); fx(a('h4'), 'ola2', -21, fin=.6); fx(a('h5'), 'ola1', -21, v=.9, fin=.7)
for q in range(8): fx(a('h3') + .55 + q * (b('h4') - a('h3') - .3) / 7.6, 'campanita', -29 + q * .4, v=.8 + q * .07, dur=.4, fin=.3)
fx(s('S03') - .1, 'aire_largo', -15, v=.8, fin=.6); fx(a('l2') - .1, 'campanita', -20)
fx(s('S05'), 'aire', -17, v=.7); [fx(s('S05') + .5 + q * .2, 'golpe', -21 + q, v=1.3, dur=.3, fin=.2) for q in range(3)]; fx(b('l4') - .45, 'slam_01', -14, v=.75); fx(b('l4') - .4, 'metal_05', -18, v=.7)
fx(s('S06'), 'aire_largo', -18, v=1, fin=.5); fx(a('e1') + .5, 'ola1', -22, fin=.6); fx(b('e1') + .4, 'ola2', -23, fin=.8)
fx(s('S07'), 'rumor', -23, dur=5.6, fin=.8, ini=.4); fx(s('S07') + .3, 'ola2', -23, fin=.7); fx(a('e3') + .6, 'golpe', -19, v=1.2); fx(b('e3') + .5, 'ola1', -23, fin=.7)
fx(s('S08'), 'machine_01', -20, fin=.4); fx(b('e4') - .2, 'machine_01', -21, v=.9, fin=.4); fx(a('e4') + .3, 'metal_01', -18, v=.6); fx(b('e4') + 1.1, 'slam_01', -11, v=.6); fx(b('e4') + 1.12, 'golpe', -14, v=.8)
fx(a('e5') + .3, 'splash_01', -17); [fx(a('e5') + .5 + q * .85, 'ola2' if q % 2 else 'splash_02', -20, v=.8 + .07 * q, fin=.5, ini=.1) for q in range(7)]; fx(a('e5') + .3, 'rumor', -21, dur=6.6, fin=.8); fx(a('e7') + .7, 'campanita', -24, v=1.3)
fx(s('S11'), 'metal_05', -18, v=.65); fx(s('S11') + .2, 'machine_01', -22, fin=.4); fx(b('e8') + .7, 'rumor', -24, dur=5.5, fin=.8, ini=.4); fx(b('e9') + .5, 'slam_01', -17, v=.7); [fx(b('e9') + .9 + q * .8, 'ola2' if q % 2 else 'ola1', -20, v=.9, fin=.5, ini=.1) for q in range(3)]
[fx(a('e10') + q * .42, 'golpe', -16 + q, v=1.1 + .12 * q, dur=.5, fin=.3) for q in range(3)]; fx(b('e10') - .4, 'campanita', -18); fx(b('e10') + .3, 'ola1', -21, fin=.8)
fx(s('S13'), 'aire_largo', -17, fin=.5); fx(a('b2') + .35, 'machine_01', -20, dur=.6, fin=.1); fx(a('b2') + .75, 'slam_01', -15, v=1.2); fx(b('b2') + .2, 'ola2', -21, fin=.6)
fx(a('b3') + .2, 'splash_01', -18, v=.7); [fx(a('b3') + .4 + q * .8, 'ola1' if q % 2 else 'ola2', -20, v=.85, fin=.5, ini=.15) for q in range(8)]; fx(a('b3') + .4, 'rumor', -23, dur=6, fin=.9, ini=.5)
fx(s('S15'), 'pajaros', -23, dur=4, fin=1, ini=.3); fx(s('S15'), 'ola1', -20, fin=.6); fx(b('n1') + .3, 'ola2', -22, fin=.8); fx(s('S16'), 'aire', -19, v=.8); fx(b('n2') + .2, 'ola1', -23, fin=.6)
fx(a('n3'), 'splash_02', -19, v=.7); fx(a('n3') + .3, 'rumor', -22, dur=6.6, fin=.8); [fx(a('n3') + 1 + q * 1.1, 'ola2' if q % 2 else 'ola1', -21, v=.8, fin=.5, ini=.1) for q in range(6)]; fx(e('S16') - 1.2, 'splash_01', -18)
fx(s('S17'), 'aire_largo', -18, fin=.6); fx(a('o2') - .15, 'ola2', -19, fin=.7); fx(b('o2') - .9, 'campanita', -21); fx(b('o2') + .4, 'ola1', -22, fin=.7); fx(s('S18'), 'aire', -20)
[fx(s('S18') + q * 1.5, 'ola1' if q % 2 else 'ola2', -22, v=.9, fin=.7, ini=.4, pan=-.3) for q in range(5)]; fx(s('S18') + 1, 'gaviota1', -25, pan=.4); fx(b('o5') - .8, 'splash_01', -13, v=.6); fx(b('o5') - .7, 'ola1', -14, v=.6, fin=.8); fx(b('o5') + .9, 'ola2', -18, v=.8, fin=.8)
fx(s('S20'), 'tictac', -20, v=1.7, dur=3.7, fin=.5); fx(a('c1') + 1.7, 'campanita', -20)
fx(s('S21') - .2, 'aire_largo', -14, v=.7, fin=.6); fx(a('c4') + .15, 'golpe', -14); fx(s('S22'), 'aire', -18, v=.8); fx(b('c6') - .5, 'golpe', -18, v=1.2); fx(b('c6') + 1.2, 'aire_largo', -18, v=.65, fin=.8)
sfx = np.zeros((N + SR * 12, 2)); cache = {}
for t, f, g, o in E:
    x = cache.setdefault(f, load(f'sfx/{f}.ogg').mean(1)); v = o.get('v', 1); x = np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
    if d := o.get('dur'): x = np.resize(x, int(d * SR))
    x = x.copy(); k = min(len(x), int(o.get('fin', .03) * SR)); x[-k:] *= np.linspace(1, 0, k); k = min(len(x), int(o.get('ini', .003) * SR)); x[:k] *= np.linspace(0, 1, k)
    w = SR // 10; pk = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same').max()) + 1e-9; p = (o.get('pan', 0) + 1) * np.pi / 4; i = max(0, int(t * SR)); y = (x * db(g) / pk)[:, None] * np.array([np.cos(p), np.sin(p)]) * np.sqrt(2); sfx[i:i + len(y)] += y[:len(sfx) - i]
sfx = sfx[:N] * db(-4); env = np.clip(smooth(np.abs(voz).max(1), 200) / db(-27), 0, 1); env = np.roll(smooth(env, 260), -int(.1 * SR))[:, None]
sfx *= 1 - .45 * env; mus *= 1 - .52 * env; out = np.clip((N - np.arange(N)) / SR / .9, 0, 1)[:, None]; mus *= out; sfx *= out
m = env[:, 0] > .8; r = lambda x: 20 * np.log10(np.sqrt((x[m] ** 2).mean())); print('con voz → voz %.1f  música %.1f  efectos %.1f dB' % (r(voz), r(mus), r(sfx)))
raw = (voz + mus + sfx).astype(np.float32).tobytes(); ff = lambda af, *o: subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, *o], input=raw, capture_output=True, check=True).stderr.decode()
z = ff('loudnorm=I=-14:TP=-1.5:print_format=json', '-f', 'null', '-'); j = json.loads(z[z.rindex('{'):z.rindex('}') + 1]); ff(f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.84:attack=4:release=80:level=false", '-c:a', 'pcm_s16le', 'public/mezcla.wav')
