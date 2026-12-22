"""Coloca cada frase de la voz donde la pide el guion y la mezcla con música y efectos → public/mezcla.wav (−14 LUFS). Uso: python3 tools/mezcla.py"""
import subprocess, json, numpy as np
J = json.loads(subprocess.run(['node', 'tools/_timing.mjs', '--json'], capture_output=True, check=True, text=True).stdout); SR, DUR = 48000, J['DURATION']; N = int(SR * DUR); db = lambda x: 10 ** (x / 20)
def load(f, af=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'public/' + f] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def smooth(x, ms): k = int(SR * ms / 1000); c = np.cumsum(np.concatenate([np.zeros(k), x])); return (c[k:] - c[:-k]) / k
T = {c['id']: c for c in J['CAPTIONS']}; S = {s['id']: s for s in J['SCENES']}; V = J['VOZ']
src = load('voz.wav', 'highpass=f=70,acompressor=threshold=-22dB:ratio=2.2:attack=10:release=160:makeup=2'); voz = np.zeros((N, 2)); C = J['CAPTIONS']
amp = np.abs(src).max(1); W10 = SR // 100; niv = np.convolve(amp, np.ones(W10) / W10, 'same')
def calla(t0, t1): p, q = int(t0 * SR), int(t1 * SR); return (p + int(np.argmin(niv[p:q]))) / SR if q > p + W10 else t0  # punto más callado entre dos frases
grupos = []  # frases pegadas en la grabación van en un solo trozo: nunca se corta entre palabras
for i, c in enumerate(C):
    if i and abs(V[C[i - 1]['id']][1] - V[c['id']][0]) < .002 and abs(C[i - 1]['b'] - c['a']) < .002: grupos[-1].append(c)
    else: grupos.append([c])
for i, g in enumerate(grupos):  # cada trozo va de silencio a silencio: conserva ataque y cola de cada palabra
    a, b = V[g[0]['id']][0], V[g[-1]['id']][1]; p = calla(max(V[grupos[i - 1][-1]['id']][1], a - .25), a) if i else 0; q = calla(b, min(V[grupos[i + 1][0]['id']][0], b + .35)) if i + 1 < len(grupos) else len(src) / SR
    x = src[int(p * SR):int(q * SR)].copy(); k = int(.004 * SR); x[:k] *= np.linspace(0, 1, k)[:, None]; k = int(.02 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]
    j = int((g[0]['a'] - (a - p)) * SR); x = x[:N - j]; voz[j:j + len(x)] += x
mus = load('musica.ogg'); mus = np.vstack([mus, np.zeros((N, 2))])[:N]; mus *= db(-26.5) / np.sqrt((mus ** 2).mean())
# ---------- efectos: (segundo, sonido, dB, opciones) ----------
E = []
def fx(t, f, g, **o): E.append((R(t), f, g, o))
G = J['EN_GUION']; TG = {c['id']: c for c in G['CAPTIONS']}; SG = {x['id']: x for x in G['SCENES']}; R = lambda t: float(np.interp(t, G['TRAMOS'], np.arange(len(G['TRAMOS'])) / 50))  # efectos: se piensan en tiempo de guion, R los pasa a segundos de vídeo
a = lambda i: TG[i]['a']; b = lambda i: TG[i]['b']; s = lambda i: SG[i]['from']; e = lambda i: SG[i]['to']
# Solo sonidos tonales (tools/efectos.py): sin viento, olas ni nada que sople
def agua(t0, t1, g=-25): fx(t0, 'burbujas', g, dur=R(t1) - R(t0), ini=.3, fin=.7)
fx(b('h2') + .02, 'grave', -16); [fx(b('h2') + .25 + q * .75, 'marimba', -20, v=1 + .122 * q) for q in range(3)]; fx(e('S01') - 1.1, 'bocina', -25, fin=.5)
agua(a('h3') + .2, b('h4') + .3); [fx(a('h3') + .55 + q * (b('h4') - a('h3') - .3) / 7.6, 'marimba', -25, v=.75 + q * .07) for q in range(8)]; fx(b('h4') + .15, 'grave', -20)
fx(a('l2'), 'toque', -20)
[fx(a('l3') + .1 + q * .2, 'marimba', -20, v=.8 + .12 * q) for q in range(3)]; fx(b('l4') - .55, 'no', -17)
fx(a('e1') + .45, 'toque', -20); fx(b('e1') + 1, 'bocina', -26, v=1.05, fin=.5)
fx(a('e2') + .55, 'toque', -22); fx(b('e3') - .4, 'grave', -19)
fx(a('e4') + .5, 'toque', -22); fx(b('e4') + 1, 'compuerta', -13)
agua(a('e5') + .3, e('S09') - .4, -22); fx(a('e6') + .4, 'toque', -22); [fx(a('e7') + q * .22, 'gota', -18, v=1 + .12 * q) for q in range(4)]
fx(s('S11') + .4, 'compuerta', -19, v=1.15); fx(b('e9') + .6, 'compuerta', -18); agua(b('e9') + 1.1, e('S11') - 1.6)
[fx(a('e10') + q * .42, 'marimba', -15, v=1 + .122 * q) for q in range(3)]; fx(b('e10') - .3, 'brillo', -20)
fx(s('S13') + .3, 'toque', -21); fx(a('b2') + .7, 'no', -18); agua(b('b2') + .1, e('S13') - .4, -24)
agua(a('b3') + .5, e('S14') - .4, -22); fx(a('b4') + .4, 'grave', -16)
fx(a('n1') + .2, 'bocina', -24, fin=.5); fx(a('n2') + 1, 'toque', -22); fx(a('n2') + 1.6, 'toque', -22, v=1.1)
agua(a('n3') + .1, b('n3') + .6, -23); [fx(b('n3') + 1.1 + q * 2.1, 'compuerta', -19, v=1 - .06 * q) for q in range(2)]; fx(e('S16') - 1.4, 'brillo', -22, v=.9)
fx(a('o1') + .8, 'toque', -21); fx(a('o1') + 1.25, 'toque', -21, v=.9); fx(b('o2') - 1.1, 'marimba', -18)
agua(s('S18') + .4, a('o4') - .3, -26); fx(b('o4') - .7, 'marimba', -20, v=.9); agua(b('o5') - .6, b('o5') + 1.4, -21); [fx(b('o5') - .5 + q * .28, 'marimba', -20, v=.8 + .1 * q) for q in range(6)]; fx(b('o5') + 1.3, 'grave', -15)
fx(a('c1'), 'reloj', -23, dur=2.8, fin=.3); fx(b('c1') + .05, 'brillo', -21, v=1.1)
fx(s('S21') + 1, 'toque', -21); fx(a('c4') + .3, 'grave', -13); fx(b('c6') - .4, 'no', -19, v=1.05); fx(b('c6') + 1.1, 'brillo', -20, v=.85)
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
