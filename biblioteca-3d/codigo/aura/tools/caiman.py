"""El caimán: mira a +z, bisagra de la boca en z = 0. Huesos: 0 cuerpo, 1 cabeza, 2 mandíbula."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__)); from sdf import *
def plano(f, y0, k): return lambda p: f(np.c_[p[:, 0], (p[:, 1] - y0) / k + y0, p[:, 2]]) * k
def onda(z): return .035 * np.sin(z * 5.2 + .6) + .02 * np.sin(z * 11)
def morro(p, y0, r0, r1, k):   # planta en V con el borde ondulado
    h = np.clip(p[:, 2] / 1.85, 0, 1); r = r0 + (r1 - r0) * h ** .8 + onda(p[:, 2]); d = np.sqrt(p[:, 0] ** 2 + ((p[:, 1] - y0) / k) ** 2 + (p[:, 2] - h * 1.85) ** 2) - r; return d * k
def dientes(p, arriba):
    r = np.random.default_rng(3 + arriba); d = np.full(len(p), 9., 'f4'); x = np.abs(p[:, 0]); q = np.c_[x, p[:, 1:]]
    for i in range(13):
        z = .28 + i * .128 + (.064 if arriba else 0); h = z / 1.85; w = (.40 + (.215 - .40) * h ** .8 + onda(z)) * (.87 if arriba else .80); L = (.17 + .10 * abs(np.sin(i * 1.9 + arriba))) * (1.35 if i in (3, 9) else 1); y = .155 if arriba else .0; s = -1 if arriba else 1
        m = np.abs(p[:, 2] - z) < .2; 
        if m.any(): d[m] = np.minimum(d[m], caps(q[m], (w, y, z), (w + .035, y + s * L, z + .02), .040, .006))
    for i in range(3):
        a = i * .5; m = p[:, 2] > 1.6
        if m.any(): d[m] = np.minimum(d[m], caps(q[m], (.18 * np.sin(a) + .02, .155 if arriba else 0, 1.85 + .17 * np.cos(a)), (.18 * np.sin(a) + .02, (.155 - .2) if arriba else .2, 1.88 + .18 * np.cos(a)), .036, .006))
    return d
def esc(p, z0, z1, n, xs, a, y):
    d = np.full(len(p), 9., 'f4'); x = np.abs(p[:, 0])
    for i in range(n):
        z = z0 + (z1 - z0) * i / (n - 1); m = np.abs(p[:, 2] - z) < .4
        if not m.any(): continue
        for xx in xs: q = np.c_[x[m], p[m, 1:]]; yy = y(z, xx); d[m] = np.minimum(d[m], elip(q, (xx, yy, z), (.045 * a, .13 * a, .115 * a), rotx(-24)))
    return d
def alto(z, x): f = np.clip((-z - .3) / 3, 0, 1); g = np.clip((-z - 3.4) / 4.4, 0, 1); R = .50 + .22 * f - .62 * g ** .8; return .10 + .72 * np.sqrt(max(.0, R * R - x * x * .8))
def cuerpo(p):
    h = np.clip(-p[:, 2] / 3.2, 0, 1); a = plano(lambda q: caps(q, (0, .10, -.35), (0, .10, -3.2), .48, .72), .10, .72)(p); b = plano(lambda q: caps(q, (0, .10, -3.2), (0, .12, -7.8), .70, .07), .10, .8)(p); d = smin(a, b, .25)
    c = smin(morro(p, .20, .40, .215, .50), elip(p, (0, .22, -.10), (.47, .27, .52)), .12); c = smin(c, elip(np.c_[np.abs(p[:, 0]), p[:, 1:]], (.225, .43, .12), (.125, .125, .19)), .08); c = smin(c, elip(p, (0, .315, 1.84), (.15, .085, .15)), .07); c = -smin(-c, elip(np.c_[np.abs(p[:, 0]), p[:, 1:]], (.33, .455, .16), (.060, .055, .080)), .03)
    d = smin(d, c, .10); return smin(d, esc(p, -.55, -5.6, 21, (.09, .27, .44), 1.0, alto), .045)
def paladar(p): return np.maximum(cuerpo(p), .125 - p[:, 1] - 9 * (p[:, 2] < .02))
def quijada(p): d = morro(p, .04, .375, .19, .42); d = smin(d, elip(p, (0, .03, -.05), (.40, .17, .35)), .08); d = np.maximum(d, p[:, 1] - .055); return np.maximum(d, -.22 - p[:, 2])
if __name__ == '__main__':
    V, N, I, H, K = [], [], [], [], []; o = 0
    def mete(v, n, t, hue, tono):
        global o; V.append(v); N.append(n); I.append(t.ravel() + o); H.append(hue); K.append(tono); o += len(v)
    S = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1)
    for lo, hi, st in (((-.75, -.1, -.6), (.75, .75, 2.15), .017), ((-1, -.75, -8.0), (1, .85, -.6), .034)):
        v, n, t = malla(paladar, lo, hi, st); w = S(-.55, -.15, v[:, 2]); boca = ((n[:, 1] < -.5) & (v[:, 1] < .16) & (v[:, 2] > .0)).astype('f4'); mete(v, n, t, w, np.c_[boca, 0 * boca, 0 * boca])
    v, n, t = malla(quijada, (-.6, -.35, -.35), (.6, .2, 2.15), .017); boca = ((n[:, 1] > .5) & (v[:, 1] > .02)).astype('f4'); mete(v, n, t, np.full(len(v), 2., 'f4'), np.c_[boca, 0 * boca, 0 * boca])
    for a in (1, 0): v, n, t = malla(lambda p: dientes(p, a), (-.6, -.3, .1), (.6, .5, 2.2), .012); mete(v, n, t, np.full(len(v), 1. if a else 2., 'f4'), np.c_[0 * v[:, :1], 0 * v[:, :1] + 1, np.clip(np.abs(v[:, 1:2] - (.155 if a else 0)) / .2, 0, 1)])
    guarda(os.path.join(os.path.dirname(__file__), '../public/caiman'), {}, pos=np.vstack(V), nor=np.vstack(N), idx=np.concatenate(I).astype('u4'), hue=np.concatenate(H).astype('f4'), tono=(np.vstack(K) * 255).astype('u1'))
