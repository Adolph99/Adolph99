"""Músculos bajo la piel: relieve, contracción según la postura, rebote de la carne y respiración.
Cada músculo es un segmento sobre la piel (origen -> inserción). Su forma contraída es una clave de forma que actúa antes
de los huesos; cuánto se contrae sale de lo que se acorta entre sus dos anclajes y del peso que carga la pata."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from scipy.spatial import cKDTree
def lista(P, a):
    """nombre: (origen, inserción, radio, relieve, contracción, (hueso, punto), (hueso, punto), pata, carga, balanceo de la pata en el aire)"""
    zc, z0 = P['pec'][1], P['pel'][1]; q = {h: a[h + 'L'] for h in ('brazo', 'ante', 'mano', 'muslo', 'pierna', 'meta')}; B, C, M, H, R, T = (q[h] for h in ('brazo', 'ante', 'mano', 'muslo', 'pierna', 'meta')); y = B[1]; yh = H[1]; m = {}; X = 0 if P['lobo'] else P['cu2'][0] - .38; Z_ = 0 if P['lobo'] else P['cu2'][1] - .83
    ad = lambda n, o, i, r, re, co, A, Z, pata, ca=0., vu=0.: m.__setitem__(n, (V(*o), V(*i), r, re, co, (A[0], V(*A[1])), (Z[0], V(*Z[1])), pata, ca, vu))
    esc = lambda x, z: ('escap', (x, y * .8, z)); olec = ('ante', (C[0] - .045, y, C[2] + .015))
    ad('supra', (.155, y * .7, zc + .075), (B[0] + .015, y, B[2] + .0), .032, .010, .009, esc(.15, zc + .07), ('brazo', (B[0] + .02, y, B[2] - .02)), 'mano', .8, .1)
    ad('infra', (.055, y * .8, zc + .06), (B[0] - .035, y, B[2] - .005), .036, .011, .010, esc(.05, zc + .06), ('brazo', (B[0] - .02, y, B[2] - .02)), 'mano', .7)
    ad('tricepsL', (.005, y, zc - .055), (C[0] - .03, y, C[2] + .035), .046, .013, .018, esc(.02, zc - .0), olec, 'mano', .75)
    ad('tricepsl', (B[0] - .045, y, B[2] - .035), (C[0] + .01, y, C[2] + .01), .030, .010, .012, ('brazo', (B[0] - .02, y, B[2] - .02)), olec, 'mano', .75)
    ad('dorsal', (-.24, y * .8, zc + .035), (.0, y, zc - .04), .062, .007, .010, ('pecho', (-.20, y * .6, zc + .06)), ('brazo', (B[0] - .06, y, B[2] - .09)), 'mano', .3)
    ad('pectoral', (.285, .035, zc - .13), (.185, y * .75, C[2] + .075), .044, .012, .014, ('pecho', (.27, .0, zc - .14)), ('brazo', (B[0] - .05, y, B[2] - .07)), 'mano', .55)
    ad('braquio', (.36 + X, .10, zc + .115 + Z_), (B[0] + .03, y * .95, B[2] + .035), .038, .009, .012, ('cuello2', (.40 + X, .07, zc + .14 + Z_)), ('brazo', (B[0] - .03, y, B[2] - .05)), 'mano', 0, .7)
    ad('extensor', (C[0] + .03, y, C[2] - .01), (M[0] + .005, y, M[2] + .085), .023, .006, .007, ('brazo', (C[0] + .03, y, C[2] + .03)), ('mano', (M[0] + .03, y, M[2] - .03)), 'mano', .1, .8)
    ad('flexor', (C[0] - .02, y, C[2] - .025), (M[0] - .02, y, M[2] + .09), .021, .006, .007, ('brazo', (C[0] - .03, y, C[2] + .01)), ('mano', (M[0] - .03, y, M[2] - .01)), 'mano', .7)
    for i in range(3): ad(f'serrato{i}', (.005 - .055 * i, y, zc - .10 - .012 * i), (.045 - .055 * i, y, zc - .175 - .004 * i), .020, .006, .004, ('pecho', (0, y, zc)), esc(.05, zc), 'mano', .5)
    ad('gluteo', (-.335, yh * .75, z0 + .065), (-.455, yh, z0 - .035), .050, .001, .004, ('pelvis', (-.33, yh * .7, z0 + .08)), ('muslo', (H[0] - .05, yh, H[2] + .01)), 'meta', .8)
    ad('biceps', (-.505, yh, z0 - .055), (-.40, yh, R[2] + .025), .046, .002, .005, ('pelvis', (-.54, yh * .7, z0 - .04)), ('pierna', (R[0] + .01, yh, R[2] - .06)), 'meta', .75)
    ad('semiten', (-.55, yh * .75, z0 - .075), (-.455, yh * .9, R[2] - .05), .030, .001, .004, ('pelvis', (-.56, yh * .6, z0 - .05)), ('pierna', (R[0] - .06, yh, R[2] - .09)), 'meta', .6, .3)
    ad('vasto', (-.365, yh, z0 - .09), (-.335, yh, R[2] + .005), .050, .005, .007, ('pelvis', (-.37, yh, z0 - .05)), ('pierna', (R[0] + .045, yh, R[2] - .01)), 'meta', .8)
    ad('tensor', (-.285, yh * .85, z0 + .03), (-.295, yh, R[2] + .10), .032, .001, .005, ('pelvis', (-.27, yh * .8, z0 + .04)), ('muslo', (R[0] + .02, yh, R[2] + .06)), 'meta', 0, .9)
    ad('gastroc', (R[0] - .06, yh, R[2] - .015), (T[0] + .055, yh, T[2] + .085), .030, .010, .013, ('muslo', (R[0] - .03, yh, R[2] + .02)), ('meta', (T[0] - .035, yh, T[2] + .02)), 'meta', .8)
    ad('tibial', (R[0] - .005, yh, R[2] - .055), (T[0] + .075, yh, T[2] + .065), .020, .006, .007, ('pierna', (R[0], yh, R[2] - .02)), ('meta', (T[0] + .03, yh, T[2] - .04)), 'meta', .1, .8)
    ad('longisimo', (-.47, .050, z0 + .07), (.0, .055, zc + .12), .034, .008, .010, ('pelvis', (-.36, .06, z0 + .12)), ('pecho', (.06, .06, zc + .12)), 'meta', .35)
    ad('esplenio', (.33 + X, .075, zc + .19 + Z_), (.13, .06, zc + .115), .040, .006, .007, ('cuello2', (.42 + X, .05, zc + .22 + Z_)), ('pecho', (.10, .05, zc + .10)), 'mano', .4)
    if not P['lobo']: ad('esterno', (.315, .03, zc - .075), (.455 + X * 1.3, .075, zc + .185 + Z_ * 1.3), .028, .008, .008, ('pecho', (.29, .02, zc - .10)), ('cabeza', (.46 + X * 1.3, .07, zc + .21 + Z_ * 1.3)), 'mano', .2, .2)   # del pecho a detrás de la oreja: marca la garganta
    return m
class Musculos:
    def __init__(s, an, v, n, t, fuerza=1.):
        P = an.P; s.an = an; s.m = lista(P, an.rig.a); arb = cKDTree(v); s.campo = {}; rel = np.zeros(len(v)); w = P['ancho'] * .4 + .6
        for k, (o, i, r, re, co, A, Z, pata, ca, vu) in s.m.items():
            for l, sg in (('L', 1), ('R', -1)):
                e = V(1, sg, 1); O = v[arb.query(o * e)[1]]; I = v[arb.query(i * e)[1]]; d = I - O; D = np.linalg.norm(d); u = np.clip((v - O) @ d / D ** 2, -.25, 1.25); q = v - O - u[:, None] * d; h = np.einsum('ij,ij->i', q, n); tg = np.linalg.norm(q - n * h[:, None], axis=1); r_ = r * w
                lado = ss(-.004, .02, v[:, 1] * sg) * np.exp(-(np.maximum(np.abs(h) - .03, 0) / .03) ** 2); x = tg / (r_ * (.55 + .45 * np.sin(np.pi * np.clip(u * .9 + .05, 0, 1)))); largo = ss(-.20, .22, u) * (1 - ss(.72, 1.15, u))
                forma = np.exp(-x ** 2) - .42 * np.exp(-((x - 1.45) / .42) ** 2)          # vientre y surco que lo separa del vecino
                g = lado * largo; s.campo[k + '_' + l] = (g * forma, g * np.exp(-x ** 2) * np.sin(np.pi * np.clip(u, 0, 1)), d / D, co * fuerza); rel += re * g * forma * fuerza
        D_ = suaviza(np.concatenate([np.c_[g, c] for g, c, _, _ in s.campo.values()], 1).astype('f4'), t, 9, False)
        for j, k in enumerate(s.campo): s.campo[k] = (D_[:, 2 * j], D_[:, 2 * j + 1], *s.campo[k][2:])
        n = suaviza(n, t, 6, False); n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9); rel = suaviza(np.clip(rel, -.012, .022)[:, None].astype('f4'), t, 9, False)[:, 0] * 1.15; s.rel = rel; s.v = (v + n * rel[:, None]).astype('f4'); s.n = n; s.arb = cKDTree(s.v)
        x, y, z = v.T; zc = P['pec'][1]; pz = [(np.abs(n[:, 2]) * (n[:, 2] < -.1) * ss(.28, .36, z) * ss(-.40, -.2, x), 'panza'), (ss(.18, .28, x) * ss(zc - .22, zc - .08, z) * (n[:, 2] < .2), 'papada'), (ss(-.30, -.38, x) * ss(.42, .5, z) * (1 - ss(zc - .02, zc + .05, z)) * ss(.03, .08, np.abs(y)), 'anca'), (ss(-.02, .07, x) * (1 - ss(.16, .26, x)) * ss(zc - .26, zc - .15, z) * ss(.05, .1, np.abs(y)), 'hombro')]
        s.ondas = {k: w_ for w_, k in pz}; s.costillas = ss(-.26, -.12, x) * (1 - ss(.0, .12, x)) * ss(.03, .09, np.abs(y)) * ss(zc - .22, zc - .12, z)
        s.q = {}; s.vel = {}; s.f = None; s.hist = []
    def surco(s, p):
        """aclara los vientres y oscurece los surcos del pelo"""
        d, i = s.arb.query(p); return np.clip(1 + s.rel[i] * 26, .74, 1.22)[:, None]
    def claves(s, o):
        o.shape_key_add(name='base', from_mix=False); s.k = {}; v = s.v
        def pon(k, D, lo=-1.):
            b = o.shape_key_add(name=k, from_mix=False); b.slider_min, b.slider_max = lo, 2.; b.data.foreach_set('co', (v + D).astype('f4').ravel()); s.k[k] = b
        for k, (g, c, d, co) in s.campo.items(): pon(k, s.n * (g * co)[:, None] - d * (c * co * .55)[:, None])   # al contraerse sube hacia el origen
        for k, w in s.ondas.items(): pon(k, w[:, None] * V(0, 0, .010))
        pon('aire', s.n * (s.costillas * .009)[:, None])
    def tension(s, M, p):
        a = {}
        for k, (o, i, r, re, co, A, Z, pata, ca, vu) in s.m.items():
            for l, sg in (('L', 1), ('R', -1)):
                e = V(1, sg, 1); hu = lambda h: h if h in M else h + l; x, y = A[1] * e, Z[1] * e; L0 = np.linalg.norm(x - y); L = np.linalg.norm(ap(M[hu(A[0])], x) - ap(M[hu(Z[0])], y)); w = float(p['carga'][pata + l]); vuela = float(p['vuelo'].get(pata + l, 0))
                a[k + '_' + l] = np.clip(3.6 * (L0 / L - 1) + ca * (w - .45) * 1.25 + vu * vuela * .8, -.75, 1.45)
        return a
    def poner(s, M, p, f):
        a = s.tension(M, p); al = np.array([ap(M['pecho'], V(.1, 0, .6))[2], ap(M['pelvis'], V(-.42, 0, .6))[2]]); seg = s.f is not None and f == s.f + 1
        if not seg: s.hist = [al] * 2; s.q = dict(a); s.vel = {k: 0. for k in a}; [s.q.__setitem__(k, 0.) or s.vel.__setitem__(k, 0.) for k in s.ondas]
        s.hist = (s.hist + [al])[-3:]; dt = 1 / 24; ac = np.clip((s.hist[-1] - 2 * s.hist[-2] + s.hist[-3]) / dt ** 2, -22, 22) if len(s.hist) == 3 and seg else V(0, 0); n = 8; h = dt / n
        for k in s.q:
            ob, w0, z = (a[k], 2 * np.pi * 6.0, .42) if k in a else (0., 2 * np.pi * 3.6, .22)
            em = 0. if k in a else -(ac[1] if k == 'anca' else ac[0]) * dict(panza=44, papada=55, anca=12, hombro=32)[k]
            for _ in range(n): s.vel[k] += (w0 * w0 * (ob - s.q[k]) - 2 * z * w0 * s.vel[k] + em) * h; s.q[k] += s.vel[k] * h
            b = s.k[k]; b.value = float(np.clip(s.q[k], -1, 2)); b.keyframe_insert('value', frame=f)
        b = s.k['aire']; b.value = float(p.get('aire', 1.) * (.45 + .55 * np.sin(2 * np.pi * f / 24 / 1.05))); b.keyframe_insert('value', frame=f); s.f = f
