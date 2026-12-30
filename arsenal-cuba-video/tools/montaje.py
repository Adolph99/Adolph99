"""Montaje vertical 9:16. Uso: montaje.py ver salida.jpg [guia] t1 t2 ... | montaje.py render [ancho]
Todo lo importante va en x 86-918, y 346-1344. Los tiempos salen de datos/frases.json (voz)."""
import os, sys, json, glob, functools, math, subprocess
os.environ['VERTICAL'] = '1'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor as mo
from motor import *
from multiprocessing import Pool
X0, X1, CX, AN = 86, 918, 502, 832
FR = json.load(open(R + '/datos/frases.json')); FIN = FR[-1][1] + 1.3
ini = lambda i: FR[i][0]


def cabe(s, p, w, an=AN):
    while max(fu(p, w).getlength(l) for l in s.split('\n')) > an: p -= 2
    return p


def tx(f, s, y, p, a=1., x=CX, w=700, **k): return pon(f, s, x, y, cabe(s, p, w, 2 * min(x - X0, X1 - x)) if k.get('ancla', 'c') == 'c' else p, a, w=w, **k)


def gran(f, s, y, p, t, t0=0., col=BLA, x=CX):
    """Texto grande que entra con un golpe corto."""
    e = ease((t - t0) / .28)
    if e <= 0: return f
    p = cabe(s, p, 800, 2 * min(x - X0, X1 - x)); return pon(f, s, x, y, int(p * (1.22 - .22 * e)) // 2 * 2, e, w=800, col=col)


def cred(f, s, a=1.): return pon(f, s, X0 - 14, 372, cabe(s, 25, 500, AN - 28), a, 'i', w=500, caja=(0, 0, 0, 150), pad=(12, 5), alin='left')


def rotulo(f, s, x, y, px, py, a, col=AMA, p=42, lado='c'):
    """Etiqueta con línea hasta el punto señalado (px, py)."""
    if a <= 0: return f
    linea(f, [(x, y), (px, py)], col, 4, min(1, a), 0, min(1, a)); cv2.circle(f, (int(px), int(py)), int(9 * min(1, a)), col[::-1], -1, cv2.LINE_AA)
    return pon(f, s, x, y, p, a, lado, w=700, caja=(10, 12, 16, 225), pad=(16, 7))


NUM = [('mil novecientos sesenta y dos', '1962'), ('ciento sesenta', '160'), ('cuatrocientos', '400'), ('doscientos', '200'), ('veintiún', '21'), ('veintiocho', '28')]


def palabras(o):
    """Palabras de la frase con sus tiempos y las cifras en número."""
    L = [list(w) for w in o[3]]
    for a, b in NUM:
        q = a.split(); n = len(q)
        for i in range(len(L) - n + 1):
            if [w[0].strip('.,') for w in L[i:i + n]] == q: c = L[i + n - 1][0]; L[i:i + n] = [[b + c[len(c.rstrip('.,')):], L[i][1], L[i + n - 1][2]]]; break
    return L


JUNTAS = {('¿por', 'qué'), ('esta', 'fragata'), ('esta', 'isla'), ('Estados', 'Unidos'), ('La', 'Habana'), ('ocho', 'cazas,'), ('corto', 'alcance.'), ('160', 'ojivas'), ('un', 'arma.'), ('un', 'plan.'), ('barco', 'pesquero.'), ('más', 'fuerte'), ('más', 'viejos'), ('más', 'raro'), ('años', 'cincuenta.'), ('diseño', 'soviético,'), ('dos', 'misiles'), ('dos', 'torpedos,'), ('28', 'de')}
SUB = []
for o in FR:
    L = palabras(o); N = len(L); C_ = [0] + [1e9] * N; A_ = [0] * (N + 1); T_ = [w[0] for w in L]
    for b in range(1, N + 1):
        for a in range(b):
            l = len(' '.join(T_[a:b]))
            if l > 31 and b - a > 1: continue
            c = C_[a] + 14 + (max(0, 15 - l) ** 2) * .5
            if b < N: c += -12 if T_[b - 1][-1] in ',?' else (40 if len(T_[b - 1]) <= 3 else 0) + (200 if (T_[b - 1], T_[b]) in JUNTAS else 0)
            if any(x[-1] == ',' for x in T_[a:b - 1]): c += 9
            if c < C_[b]: C_[b], A_[b] = c, a
    G, b = [], N
    while b: G.insert(0, (A_[b], b)); b = A_[b]
    for a, b in G: SUB.append([L[a][1], L[b - 1][2], ' '.join(T_[a:b])])


def subt(f, T):
    for i, (a, b, s) in enumerate(SUB):
        fin = SUB[i + 1][0] if i + 1 < len(SUB) and SUB[i + 1][0] - b < .5 else b + .3
        if a - .04 <= T < fin - .04: return pon(f, s, CX, 1262, cabe(s, 52, 700, AN - 48), 1, w=700, caja=(8, 10, 14, 205), pad=(22, 9), radio=12)
    return f


# ---------- imagen ----------
def lleno(n, z=1., cx=.5, cy=.5): return encuadra(img('img/' + n), z=z, cx=cx, cy=cy)


def panel(a, h=900, y=330, z=1., cx=.5, cy=.5, osc=.34):
    b = cv2.GaussianBlur(encuadra(a, 270, 480), (0, 0), 14); f = (cv2.resize(b, (W, H)) * osc).astype(np.uint8); pega(f, encuadra(a, W, h, z, cx, cy), 0, y); return f


CURVA = np.clip((np.arange(256) / 255. - .10) / .86, 0, 1) ** 1.45 * 255


def viejo(C, ss, t, c):
    """Noticiero de 1962, con más contraste."""
    k = ('n62', ss); q = C.get(k) or C.setdefault(k, Clip('crisis62.webm', ss, recorte='376:282:12:9', caja=(W, 900))); return cred(panel(cv2.LUT(q.cuadro(), CURVA.astype(np.uint8)), 900, 330), c)


def hay(n): return os.path.exists(f'{M}vid/{n}.webm')


def pan(n, **k): return panel(img('img/' + n), **k)


def clip(C, f, ss, t, c, recorte=None, h=None, y=330, osc=.34, cy=.5):
    q = C.get((f, ss)) or C.setdefault((f, ss), Clip(f, ss, recorte=recorte, caja=(W, h or H), cy=cy)); a = q.cuadro()
    if h: a = panel(a, h, y, osc=osc)
    return cred(a, c) if c else a


N3 = dict(tanque=204, fragata=188, submarino=208); PRE = '' if os.environ.get('FINAL') else 'l_'


@functools.lru_cache(4)
def _r3(n, k):
    p = f'{M}render/{PRE}{n}/{k:04d}.jpg'; return cv2.imread(p) if os.path.exists(p) and os.path.getsize(p) > 1000 else None


def render3d(n, t):
    """Fotograma del render; los impares que falten se calculan con flujo óptico entre sus vecinos."""
    k = min(N3[n], max(0, int(round(t * 30)))); a = _r3(n, k)
    if a is None:
        p, q = _r3(n, k - 1), _r3(n, k + 1)
        if p is not None and q is not None:
            g = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (p, q)]; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); u, v = D.calc(g[0], g[1], None), D.calc(g[1], g[0], None); h, w = g[0].shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
            m = lambda im, fl: cv2.remap(im, X - .5 * fl[..., 0], Y - .5 * fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); a = cv2.addWeighted(m(p, u), .5, m(q, v), .5, 0)
        else: a = next((_r3(n, z) for d in range(2, 210) for z in (k - d, k + d) if 0 <= z < 210 and _r3(n, z) is not None), None)
    return np.zeros((H, W, 3), np.uint8) if a is None else cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)


def mapa_cuba(lon, lat, an, y=780):
    k = W / an; B = (-93., 2., -67., 40.); lat = lat + (y - H / 2) / k; lon = min(max(lon + (W / 2 - CX) / k, B[0] + an / 2), B[2] - an / 2); lat = min(max(lat, B[1] + H / 2 / k), B[3] - H / 2 / k)
    f = np.zeros((H, W, 3), np.uint8); mo._capa_geo(f, 'img/mapa.jpg', B, lon, lat, an, 1, False); f = cv2.convertScaleAbs(f, alpha=1.12)
    return f, lambda lo, la: ((lo - lon) * k + W / 2, H / 2 - (la - lat) * k)


def degrada(f, y0=1000, y1=1500, k=.55):
    r = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1)[:, None, None] * k; return (f * (1 - r)).astype(np.uint8)


TANQ = np.float32([(-40, 14), (-44, 4), (-34, -4), (-14, -6), (-10, -18), (12, -18), (16, -13), (52, -13), (52, -9), (16, -8), (18, -5), (36, -4), (44, 4), (38, 14)])


def rejilla(f, n, cols, x0, y0, dx, dy, dib):
    for i in range(n): dib(x0 + (i % cols) * dx, y0 + (i // cols) * dy, i)


# ---------- planos: (inicio, función) ----------
P = []
def plano(t0):
    def d(fn): P.append((t0, fn)); return fn
    return d


@plano(0)
def tanque(t, d, C):
    f = degrada(render3d('tanque', t)); a = ease((t - 1.0) / .35) * (1 - ease((t - 4.2) / .3)); b = ease((t - 2.1) / .35) * (1 - ease((t - 4.2) / .3))
    q = suave((t - .3) / 3.2); f = rotulo(f, 'Misiles S-125', 270, 500, 470 + 60 * q, 760 - 110 * q, a) if a > 0 else f; f = rotulo(f, 'Tanque T-55', 720, 1165, 600, 1075, b) if b > 0 else f
    return cred(f, 'Recreación 3D aproximada', ease(t / .4))


@plano(ini(1) - .06)
def sa3(t, d, C): return cred(pan('sa3.jpg', z=1.02 + .02 * t / d, cx=.62), 'Misiles S-125 en un desfile en La Habana · Foto publicada en 1983')


@plano(ini(2) - .18)
def isla(t, d, C):
    cam = viaje((-79.6, 22.0, 17), (-79.6, 21.7, 13.6), t / d); f, g = mapa_cuba(*cam); f = oscurece(f, .85); cred(f, 'Satélite · NASA Blue Marble')
    return gran(f, '1962', 520, 230, t, .25)


@plano(ini(2) + 1.3)
def malecon(t, d, C): return viejo(C, 64.6, t, 'La Habana · Universal Newsreel, 25 oct. 1962')


@plano(ini(2) + 2.75)
def ojivas(t, d, C):
    f = oscurece(pan('misil62.jpg', z=1.02 + .02 * t / d, cx=.5, cy=.42), .55); cred(f, 'Base de misiles en San Cristóbal, octubre de 1962 · JFK Library')
    f = gran(f, f'~{int(160 * ease(t / 1.1))}', 700, 270, t, 0, AMA); return tx(f, 'ojivas nucleares', 880, 84, ease((t - .3) / .3), w=800)


@plano(ini(3) - .12)
def hoy(t, d, C): return gran(cred(pan('desfile17.jpg', z=1.02 + .02 * t / d), 'Desfile en La Habana, enero de 2017 · Gilbert Dréan (CC BY-SA)'), '¿Y hoy?', 1090, 130, t, .1)


@plano(ini(4) - .15)
def tanques(t, d, C):
    f = np.full((H, W, 3), (26, 22, 17), np.uint8); n = int(400 * ease((t - .1) / 1.6)); dx, dy = AN / 20, 25
    rejilla(f, n, 20, X0 + dx / 2, 720, dx, dy, lambda x, y, i: poli(f, TANQ * .36 + (x - 1, y), (150, 166, 98)))
    f = gran(f, f'{n}', 480, 220, t, 0, BLA); tx(f, 'tanques', 630, 78, ease((t - .3) / .3), w=800, col=AMA); return cred(f, 'Cifra aproximada · IISS, Military Balance 2026', ease(t / .4))


@plano(ini(5) - .1)
def viejos(t, d, C):
    f = clip(C, 't55.mp4', 0, t, None, None, 900); cred(f, 'T-55 en una exhibición · World of Tanks North America (CC BY 3.0)')
    return gran(f, 'Años 50 y 60', 1085, 110, t, 1.75, AMA)


@plano(ini(6) - .15)
def aviones(t, d, C):
    f = np.full((H, W, 3), (40, 28, 18), np.uint8); q = ease((t - .1) / 1.3); n = int(230 * q); cae = max(0, t - 2.9); cols = 16; dx, dy = AN / cols, 34; viv = set((68, 73, 86, 91, 100, 107, 118, 121)); r = np.random.RandomState(3); s = r.rand(230)
    def dib(x, y, i):
        u = max(0, cae - s[i] * .9); jet(f, x, y + (0 if i in viv else 900 * u * u), .27 if not (i in viv and cae > 0) else .27 + .09 * ease((cae - .8) / .4), 0 if i in viv else u * (3 if i % 2 else -3), AMA if i in viv and cae > .8 else (190, 200, 212), 1 if i in viv else max(0, 1 - u * 1.3))
    rejilla(f, n, cols, X0 + dx / 2, 690, dx, dy, dib)
    if cae < .9: f = gran(f, f'+{int(200 * q)}' if q >= 1 else f'{int(200 * q)}', 480, 200, t, 0); tx(f, 'aviones hacia 1990', 610, 62, ease((t - .3) / .3), col=AMA)
    else: f = gran(f, '8 cazas', 510, 200, cae, .9, AMA)
    return cred(f, 'Cuba Armed Forces Review · IISS, Military Balance 2026')


@plano(ini(7) + 1.45)
def mig(t, d, C):
    f = cred(pan('sab.jpg', z=1.02 + .02 * t / d, cy=.45), 'MiG-21 convertido en monumento · Alistair1978 (CC BY-SA)')
    return gran(f, '¿Pueden volar?', 1085, 110, t, .85, AMA)


@plano(ini(8) - .2)
def fragata(t, d, C):
    f = degrada(render3d('fragata', t)); cred(f, 'Fragata clase Río Damují · Recreación 3D aproximada', ease(t / .4)); a = ease((t - .7) / .3) * (1 - ease((t - 2.4) / .25))
    if a > 0: tx(f, 'Barco pesquero', 540, 92, a, w=800)
    for t0, s, c in ((3.05, 'Cañones', 0), (4.05, '2 misiles', 1), (5.05, 'Pista de helicóptero', 2)):
        if t > t0: pon(f, s, X0 - 14, 480 + c * 84, 54, ease((t - t0) / .25), 'i', w=800, col=AMA, caja=(10, 12, 16, 200), pad=(18, 6))
    return f


@plano(ini(10) - .15)
def submarino(t, d, C):
    f = degrada(render3d('submarino', t), k=.4); cred(f, 'Submarino Delfín · Recreación 3D aproximada', ease(t / .4)); a = ease((t - .2) / .3)
    if t < 2.2: f = gran(f, '1 submarino', 560, 130, t, .3)
    e = ease((t - 2.3) / .5)
    if e > 0: L = 610 * e; linea(f, [(CX - L / 2, 660), (CX + L / 2, 660)], AMA, 5); linea(f, [(CX - L / 2, 640), (CX - L / 2, 680)], AMA, 5); linea(f, [(CX + L / 2, 640), (CX + L / 2, 680)], AMA, 5); tx(f, '~21 metros', 595, 84, e, w=800, col=AMA)
    b = ease((t - 3.85) / .3)
    if b > 0: rotulo(f, '2 torpedos', 640, 1130, 455, 965, b)
    return f


@plano(ini(12) - .18)
def ataque(t, d, C):
    f = clip(C, 'destruido.webm', DES_[0], t, 'La Habana tras el ataque · ' + DES_[1], None, 900) if hay('destruido') else cred(pan('danos.jpg', z=1.02 + .01 * t), 'Instalación dañada por el ataque · teleSUR English'); return gran(f, '28 DIC 2026', 1085, 120, t, 2.95)


@plano(ini(13) - .08)
def drones(t, d, C): return gran(cred(pan('drmar.jpg', z=1.02 + .02 * t, cx=.36), 'Foto difundida por el gobierno de EE. UU.'), 'DRONES', 1085, 150, t, .05, AMA)


@plano(ini(14) - .08)
def trump(t, d, C): return cred(pan('dron1.jpg', z=1.04 + .01 * t, cx=.6), 'Foto difundida por el gobierno de EE. UU.') if not hay('trump') else cred(clip(C, 'trump.webm', TRU[0], t, None, None, 900), 'Vídeo: Casa Blanca, 28 dic. 2026')


@plano(ini(15) - .08)
def niega(t, d, C): return cred(pan('danos.jpg', z=1.3 + .01 * t), 'Instalación dañada por el ataque · teleSUR English') if not hay(NIE[0][:-5]) else clip(C, NIE[0], NIE[1], t, NIE[2], None, 900)


@plano(ini(16) - .08)
def crudos(t, d, C):
    n, z, c = (('dron2.jpg', t, .45) if t < 3.95 else ('dron1.jpg', t - 3.95, .3)); f = cred(pan(n, z=1.02 + .008 * z, cx=c), 'Foto difundida por el gobierno de EE. UU.')
    return gran(f, 'Rudimentarios', 1085, 110, t, 2.95, BLA) if t < 4.0 else gran(f, 'Corto alcance', 1085, 110, t, 4.0, AMA)


@plano(ini(17) - .15)
def soldados(t, d, C): return viejo(C, 95.8, t, 'Milicias cubanas · Universal Newsreel, 25 oct. 1962')


@plano(ini(19) - .1)
def plan(t, d, C): return gran(viejo(C, 103.2, t, 'Cuba · Universal Newsreel, 25 oct. 1962'), 'GUERRA DE TODO\nEL PUEBLO', 1070, 104, t, .55, AMA)


@functools.lru_cache(1)
def tierra():
    """Puntos repartidos por Cuba según el propio mapa (tierra = más verde/rojo que azul)."""
    a = img('img/mapa.jpg').astype(int); r = np.random.RandomState(8); O = []
    while len(O) < 900:
        lo, la = r.uniform(-85, -74.1), r.uniform(19.75, 23.3); x, y = int((lo + 93) / 26 * a.shape[1]), int((40 - la) / 38 * a.shape[0]); b, g, q = a[y - 1:y + 2, x - 1:x + 2].mean((0, 1))
        if g > b + 4 and not (lo > -78 and la > 22.0) and not (lo > -74.6): O.append((lo, la, math.hypot((lo + 82.36) * .92, la - 23.1)))
    return O


@plano(ini(20) - .1)
def pais(t, d, C):
    f, g = mapa_cuba(*viaje((-79.6, 21.7, 14.6), (-79.6, 21.7, 13.2), t / d)); f = oscurece(f, .62); cred(f, 'Satélite · NASA Blue Marble'); o = np.zeros_like(f); r = max(0, t - .3) * 3.1
    for lo, la, q in tierra():
        a = ease((r - q) / 1.2)
        if a > 0: x, y = g(lo, la); cv2.circle(o, (int(x * 16), int(y * 16)), int(16 * (2.2 + 2.2 * a)), tuple(int(c * a) for c in AMA[::-1]), -1, cv2.LINE_AA, 4)
    f = cv2.add(f, cv2.addWeighted(cv2.GaussianBlur(o, (0, 0), 9), 1.1, o, .9, 0)); return gran(f, 'EL PAÍS ENTERO', 560, 120, t, ini(21) - ini(20) + .1, AMA)


@plano(ini(22) - .15)
def museo(t, d, C): return cred(pan(MUS[0], z=1.02 + .02 * t / d), MUS[1])


@plano(ini(23) - .1)
def final(t, d, C):
    f = oscurece(degrada(render3d('tanque', 3.05 + t)), .72); cred(f, 'Recreación 3D aproximada'); return gran(f, '¿Frenaría una\ninvasión?', 492, 96, t, .35)


TRU = (30, ); DES_ = (3, 'teleSUR English'); NIE = ('destruido.webm', 10, 'Cuba'); SOL = ('Milicianos cubanos, 1964 · Rodrigo Moya', 'Fuerzas Armadas Revolucionarias, 2014 · Bogdan (CC0)'); MUS = ('museo2.jpg', 'Museo militar, La Habana · Christopher Holt (CC BY 2.0)')
if os.path.exists(R + '/datos/cortes.json'): globals().update(json.load(open(R + '/datos/cortes.json')))
T0 = [p[0] for p in P] + [FIN]


def cuadro(T, C, guia=False):
    i = max(k for k in range(len(P)) if T0[k] <= T + 1e-6); f = P[i][1](T - T0[i], T0[i + 1] - T0[i], C); f = subt(f, T)
    if T > FIN - .35: f = oscurece(f, max(0, (FIN - T) / .35))
    if guia: cv2.rectangle(f, (X0, 346), (X1, 1344), (0, 255, 0), 3)
    return f


def trozo(q):
    k, a, b, an = q; o = f'{R}/build/seg/{k:02d}.mp4'; h = an * 16 // 9; C = {}
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', f'scale={an}:{h}:flags=area', '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(np.ascontiguousarray(cuadro(n / 30, C)).tobytes())
    p.stdin.close(); p.wait(); [c.cierra() for c in C.values()]; return k


if __name__ == '__main__':
    if sys.argv[1] == 'ver':
        g = 'guia' in sys.argv; L = []
        for s in [float(x) for x in sys.argv[3:] if x != 'guia']:
            i = max(k for k in range(len(P)) if T0[k] <= s); mo.DES[0] = s - T0[i]; C = {}; L.append(cv2.resize(cuadro(s, C, g), (324, 576), interpolation=cv2.INTER_AREA)); [c.cierra() for c in C.values()]
        while len(L) % 6: L.append(np.zeros_like(L[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(L[i:i + 6]) for i in range(0, len(L), 6)]))
    else:
        an = int(sys.argv[2]) if len(sys.argv) > 2 else 1080; os.makedirs(R + '/build/seg', exist_ok=True); fr = [int(math.ceil(t * 30 - 1e-6)) for t in T0]; Q = [(k, fr[k], fr[k + 1], an) for k in range(len(P))]
        with Pool(4) as p:
            for k in p.imap_unordered(trozo, sorted(Q, key=lambda q: q[1] - q[2])): print(k, P[k][1].__name__, flush=True)
        open(R + '/build/seg/l.txt', 'w').write(''.join(f"file '{k:02d}.mp4'\n" for k in range(len(P))))
