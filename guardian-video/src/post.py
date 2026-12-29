"""Acabado: niebla, copos, vaho, nieve que salta, ojos que brillan, color y textos."""
import sys, os, json, numpy as np, cv2, OpenEXR
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); FPS = 24
def lee(f):
    p = {k: v for q in OpenEXR.File(f, separate_channels=True).parts for k, v in q.channels.items()}; g = lambda s: next(v.pixels for k, v in p.items() if k.endswith(s))
    return np.stack([g('Combined.' + c) for c in 'RGB'], -1).astype('f4'), next(v.pixels for k, v in p.items() if k.endswith(('Depth.Z', 'Depth.V', 'Z.V'))).astype('f4')
def curva(x): return np.clip(np.clip(x, 0, 4) ** .45 * 160, 0, 255).astype('u1')
def medio(a, b):
    """cuadro intermedio por flujo óptico, antes de copos y vaho"""
    (A, Za), (B, Zb) = lee(a), lee(b); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(0); ga, gb = (cv2.cvtColor(curva(x), cv2.COLOR_RGB2GRAY) for x in (A, B)); f, r = D.calc(ga, gb, None), D.calc(gb, ga, None); H, W = ga.shape; X, Y = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4'))
    # el flujo se lleva al instante medio antes de muestrear
    fm = cv2.remap(f, X - f[..., 0] * .5, Y - f[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); rm = cv2.remap(r, X - r[..., 0] * .5, Y - r[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); w = lambda im, fl, m: cv2.remap(im, X - fl[..., 0] * .5, Y - fl[..., 1] * .5, m, borderMode=cv2.BORDER_REPLICATE)
    a1, b1 = w(A, fm, cv2.INTER_CUBIC), w(B, rm, cv2.INTER_CUBIC); return np.maximum((a1 + b1) / 2, 0), np.minimum(w(Za, fm, cv2.INTER_NEAREST), w(Zb, rm, cv2.INTER_NEAREST))
def trae(carp, i, N):
    f = lambda k: f'{carp}/{k:04d}.exr'
    if os.path.exists(f(i)): return lee(f(i))
    if i + 1 < N and os.path.exists(f(i + 1)) and os.path.exists(f(i - 1)): return medio(f(i - 1), f(i + 1))
    return lee(f(i - 1))
class Cam:
    def __init__(s, c, W, H): s.M = np.array(c['m']); s.I = np.linalg.inv(s.M); s.f = c['mm'] / 36 * H; s.W, s.H = W, H
    def pro(s, P): P = np.atleast_2d(P); q = P @ s.I[:3, :3].T + s.I[:3, 3]; z = -q[:, 2]; zz = np.maximum(z, 1e-3); return s.W / 2 + q[:, 0] / zz * s.f, s.H / 2 - q[:, 1] / zz * s.f, z
def mancha(im, x, y, r, a, col, Z=None, z=0, sop=1.2):
    H, W = im.shape[:2]; R = int(r * 2.6) + 2; x0, x1, y0, y1 = max(int(x) - R, 0), min(int(x) + R + 1, W), max(int(y) - R, 0), min(int(y) + R + 1, H)
    if x0 >= x1 or y0 >= y1: return
    Y, X = np.mgrid[y0:y1, x0:x1]; k = a * np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / (r * r)) ** sop)
    if Z is not None: k = k * np.clip((Z[y0:y1, x0:x1] - z) / .12 + .5, 0, 1)
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - k[..., None]) + np.array(col, 'f4') * k[..., None]
def copos(im, Z, c, c0, t, me, sem, col):
    H, W = im.shape[:2]; rg = np.random.default_rng(sem); n = int(5200 * me['copos']); B = np.array([9., 9., 6.]); P0 = rg.random((n, 3)) * B; v = np.array(me['viento']); fase = rg.random((n, 3)) * 6.28; tam = rg.uniform(.0022, .0056, n)
    def pos(tt): return P0 + v * tt * (.7 + .6 * (fase[:, :1] / 6.28)) + .12 * np.sin(fase + tt * 2.2)
    o = c.M[:3, 3] - c.M[:3, 2] * 4.; p = pos(t); q = np.floor((p - o + B / 2) / B) * B; a = p - q; b = pos(t - .45 / FPS) - q; x, y, z = c.pro(a); x0, y0, z0 = c0.pro(b) if c0 else c.pro(b); ok = (z > .35) & (z0 > .3) & (x > -60) & (x < W + 60) & (y > -60) & (y < H + 60)
    capa = np.zeros((H, W), 'f4'); cerca = np.zeros((H, W), 'f4')
    for i in np.nonzero(ok)[0]:
        r = tam[i] / z[i] * c.f; X, Y = int(np.clip(x[i], 0, W - 1)), int(np.clip(y[i], 0, H - 1))
        if Z[Y, X] < z[i]: continue
        d = np.array([x0[i] - x[i], y0[i] - y[i]]); L = np.hypot(*d); 
        if L > 45: d *= 45 / L; L = 45
        al = min(1., (r / .5) ** 1.2) * min(1., (2 * r + 1.2) / (L + 1.2) * 1.5) * np.exp(-.10 * z[i]); D = cerca if z[i] < 1.5 else capa; g = max(1, int(round(2 * r))); T = np.zeros((1, 1)); p1 = (int(x[i] * 8), int(y[i] * 8)); p2 = (int((x[i] + d[0]) * 8), int((y[i] + d[1]) * 8)); cv2.line(D, p1, p2, float(al * (.40 if z[i] < 1.5 else .85)), g, cv2.LINE_AA, 3)
    cerca = cv2.GaussianBlur(cerca, (0, 0), W / 200); capa = cv2.GaussianBlur(capa, (0, 0), max(.35, W / 720)); k = np.clip(capa + cerca, 0, 1)[..., None]; return im * (1 - k) + np.array(col, 'f4') * k
def puffs(im, Z, c, cams, i, col):
    """vaho de las bocas y nieve levantada"""
    for j in range(max(0, i - 34), i + 1):
        a = (i - j) / FPS; m = cams[j]
        if not m: continue
        for k, (px, py, pz, dx, dy, dz, f) in enumerate(m['vaho']):
            if f < .06: continue
            h = c.M[:3, 3] - np.array([px, py, pz]); f = f * (1 - .8 * max(0., float(h @ np.array([dx, dy, dz])) / np.linalg.norm(h))); rg = np.random.default_rng(j * 31 + k); p = np.array([px, py, pz]) + np.array([dx, dy, dz]) * .34 * (1 - np.exp(-a * 3)) + np.array([-.10 * a, .03 * a, .10 * a]) + rg.normal(size=3) * .05 * a ** .6; x, y, z = c.pro(p); r = (.018 + .13 * a ** .7) / max(z[0], .3) * c.f
            if z[0] > .4: mancha(im, x[0], y[0], r, .13 * f * (1 - a / 1.45) ** 1.4 * min(1, a * 14 + .25), col, Z, z[0], .9)
        if a < .85:
            for k, (px, py, pz, f) in enumerate(m['polvo']):
                rg = np.random.default_rng(j * 97 + k * 7 + 5); n = max(1, int(f * 5)) if rg.random() < f * 2 else 0; v = rg.normal(size=(n, 3)) * [.75, .75, .5] + [0, 0, 1.35]; g_ = f >= 4
                if g_: n = 110; v = rg.normal(size=(n, 3)) * [1.5, .9, 1.1] + [0, 0, .7]     # golpe fuerte: rocío fino y nube
                p = np.array([px, py, pz]) + v * (a if not g_ else .32 * (1 - np.exp(-a * 5))) - [[0, 0, (4.2 if not g_ else 2.2) * a * a]]

                if n:
                    x, y, z = c.pro(p)
                    for q in range(n):
                        if z[q] > .4 and p[q, 2] > -.05: mancha(im, x[q], y[q], (rg.uniform(.005, .016) if not g_ else rg.uniform(.002, .008)) / z[q] * c.f + .4, .85 * (1 - a / .85) ** (.5 if not g_ else 1.5), np.array(col) * 1.25, Z, z[q], 1.6)
                    x, y, z = c.pro([[px, py, pz + .12 + .1 * a]]); 
                    if z[0] > .4: mancha(im, x[0], y[0], (.06 + (.30 if not g_ else .75) * a) / z[0] * c.f, .07 * min(f, 2) * (1 - a / .85), col, Z, z[0] - .15, 1.)
def ojos(im, Z, c, m):
    G = np.zeros_like(im)
    for px, py, pz, k, r, g, b, nx, ny, nz in m['ojos']:
        P = np.array([px, py, pz]); d = c.M[:3, 3] - P; L = np.linalg.norm(d); f = np.clip((np.array([nx, ny, nz]) @ d / L - .12) / .35, 0, 1) * k; x, y, z = c.pro(P); X, Y = int(x[0]), int(y[0])
        if f <= 0 or z[0] < .3 or not (0 <= X < c.W and 0 <= Y < c.H): continue
        zz = np.median(Z[max(Y - 1, 0):Y + 2, max(X - 1, 0):X + 2])
        if zz < z[0] - .06: continue
        ra = max(.0075 / z[0] * c.f, .8); mancha(G, x[0], y[0], ra, 1., np.array([r, g, b]) * 1.5 * f, sop=1.3); mancha(G, x[0], y[0], ra * 3.6, .24 * f, np.array([r, g * .85, b * .7]) * f, sop=.75)
    return im + G
def aces(x): return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
def texto(im, s, k, W, H):
    if k <= 0: return im
    f = ImageFont.truetype(AQ + '/../fuentes/titulo.ttf', int(W * .066)); 
    try: f.set_variation_by_axes([600] if len(f.get_variation_axes()) == 1 else [a['default'] if a['name'] != b'Weight' else 600 for a in f.get_variation_axes()])
    except Exception: pass
    L = Image.new('L', (W, H)); O = Image.new('L', (W, H)); d = ImageDraw.Draw(L); o = ImageDraw.Draw(O); cx = W * .465; y = H * .622
    for l in s.split('\n'): o.text((cx, y), l, font=f, fill=255, anchor='mm', stroke_width=max(2, W // 180)); d.text((cx, y), l, font=f, fill=255, anchor='mm'); y += W * .088
    so = np.asarray(O, 'f4') / 255; so = np.clip(cv2.GaussianBlur(so, (0, 0), W / 90) * 1.5 + so * .55, 0, 1)[..., None] * k * .75; a = (np.asarray(L, 'f4') / 255)[..., None] * k; im = im * (1 - so); return im * (1 - a) + np.array([1., .975, .93]) * a
def penumbra(im, Z, no, me):
    """noche cerrada: la luz se queda en los personajes; cielo, bosque y nieve vacía caen a sombra"""
    H, W = Z.shape; X, Y = np.meshgrid(np.linspace(0, 1, W, dtype='f4'), np.linspace(0, 1, H, dtype='f4')); cy = .43 if no else .50
    d = np.sqrt(((X - .48) / .60) ** 2 + ((Y - cy) / np.where(Y > cy, .27, .33)) ** 2); k = np.clip(1.25 - d * .85, 0, 1); k = k * k * (3 - 2 * k)
    a, b = me.get('luz', (.17, .74) if no else (.20, .64)); a = np.where(Y > cy, a * (1 - .62 * np.clip((Y - cy - .12) / .30, 0, 1)), a); E = a + (b - a) * k; l = im.mean(-1, keepdims=True); p = .30 if no else .42
    im = im * np.minimum((l / p + 1e-4) ** .28, 1.25)          # hunde las sombras y deja vivas las luces
    frio = np.clip(1.6 - im[..., :1] / (im[..., 2:] + 1e-4), 0, 1); im = im / (1 + np.maximum(l - .38, 0) * 1.5 * frio)          # la nieve no deslumbra; ventanas y fuego sí
    return im * E[..., None], k
def cuadro(carp, i, J=None):
    J = J or json.load(open(f'{carp}/meta.json')); me = J['meta']; im, Z = trae(carp, i, J['N']); H, W = Z.shape; c = Cam(J['cam'][i], W, H); c0 = Cam(J['cam'][i - 1], W, H) if i and J['cam'][i - 1] else None; t = i / FPS; no = me['tono'] == 'noche'; Zf = cv2.medianBlur(np.minimum(Z, 60).astype('f4'), 5)
    Y = np.linspace(0, 1, H)[:, None]; fg = 1 - np.exp(-me['dens'] * np.maximum(Zf - 2.2, 0)); nb = np.array(me['niebla'], 'f4')[None, None] * (.45 + .95 * np.clip(Y * 1.9, 0, 1))[..., None] if no else np.array(me['niebla'], 'f4')[None, None] * (1.12 - .25 * Y)[..., None]; fg = np.where(Zf > 59, 1 - np.exp(-me['dens'] * 34), fg); im = im * (1 - fg[..., None]) + nb * fg[..., None]; im, foco = penumbra(im, Zf, no, me); Zd = cv2.erode(Z, np.ones((2, 2)))
    cv = (.17, .22, .32) if no else (.50, .46, .45); puffs(im, Z, c, J['cam'], i, cv); im = copos(im, Zd, c, c0, t + 40, me, 7, (.34, .42, .56) if no else (.56, .54, .53)); im = ojos(im, Z, c, J['cam'][i])
    im *= 1.18 if no else 1.02; b = np.maximum(im - .75, 0); b = np.minimum(b, 3); g = sum(cv2.GaussianBlur(b, (0, 0), W * s) * k for s, k in ((.008, .30), (.03, .22), (.09, .16))); im = im + g
    im = aces(im * .80) ** (1 / 2.2); l = im.mean(-1, keepdims=True); im = l + (im - l) * (.90 if no else .92); im = im * (np.array([.985, 1.0, 1.035]) if no else np.array([1.0, 1.0, 1.0])); X = np.linspace(-1, 1, W)[None]; im = im * (1 - .30 * np.clip(X ** 2 * .55 + (2 * Y - 1) ** 2 * .75 - .25, 0, 1))[..., None]
    if 'golpe' in me: d = t - me['golpe']; im = im + (.24 * np.exp(-d * 9) if d >= 0 else 0)
    if 'blanco' in me:
        a, b_ = me['blanco']; k = np.clip((t - a) / (b_ - a), 0, 1) if a >= 0 else np.clip(1 - (t - a) / 1.7, 0, 1) if a < 0 else 0; im = im * (1 - k) + np.array([.50, .53, .58]) * k   # ventisca gris, no blanco limpio
    if 'negro' in me: a, b_ = me['negro']; im = im * (1 - np.clip((t - a) / (b_ - a - .08), 0, 1))
    for a, b_, s in me.get('texto', []): im = texto(im, s, float(np.clip(min((t - a) / .35, (b_ - t) / .3), 0, 1)), W, H)
    rg = np.random.default_rng(i); im = im + rg.normal(size=(H, W, 1)) * .010; return (np.clip(im, 0, 1) * 255 + .5).astype('u1')
if __name__ == '__main__':
    from multiprocessing import Pool
    carp = sys.argv[1]; J = json.load(open(carp + '/meta.json')); fs = [int(f[:4]) for f in sorted(os.listdir(carp)) if f.endswith('.exr') and 'tmp' not in f]
    if len(fs) > J['N'] // 2 - 1 and '-solo' not in sys.argv: fs = list(range(J['N']))
    def uno(i): Image.fromarray(cuadro(carp, i, J)).save(f'{carp}/{i:04d}.png', compress_level=1)
    with Pool(4) as p: p.map(uno, fs); print('acabado', carp, len(fs), flush=True)
