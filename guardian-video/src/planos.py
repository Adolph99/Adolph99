"""Los planos. Cada uno monta su escena y devuelve anim(t) -> marcas para el acabado."""
from mundo import *
FPS = 24
def mez(a, b, k):
    if isinstance(a, dict): return {q: mez(a[q], b.get(q, a[q]), k) if q in a else b[q] for q in {**a, **b}}
    if isinstance(a, tuple): return tuple(mez(x, y, k) for x, y in zip(a, b))
    return a * (1 - k) + b * k
def S(x, y): return float(altura(np.array(float(x)), np.array(float(y)))) - .035
def F(x, y, yaw, dz=0.): return marco(x, y, S(x, y) + dz, yaw)
class Marcas(dict):
    def __init__(s): super().__init__(ojos=[], vaho=[], polvo=[])
    def mira(s, a, k=1., col=(1., .82, .35)):
        for g in (1, -1): s['ojos'].append([*ap(a.M['cabeza'], a.O + a.eo * V(1, g, 1) + V(.016, .004 * g, 0)), k, *col, *(a.M['cabeza'][:3, :3] @ rz(20 * g) @ V(1, 0, 0))])
        return s
    def furia(s, d): return s.mira(d, .38 * d.fz, (1., .07, .03)) if d.fz > .5 else s
    def alienta(s, a, k):
        per = hasattr(a, 'boca'); p = a.rig.a['cabeza'] + (V(.15, 0, .10) if per else V(.30, 0, -.04)); m = a.M['cabeza']; s['vaho'].append([*ap(m, p), *(m[:3, :3] @ V(1, 0, -.15)), float(k)]); return s
    def pisa(s, p, k=1.): s['polvo'].append([*p, float(k)]); return s
def sopla(t, T=1.6, k=1.): u = (t / T) % 1; return k * max(0., np.sin(2 * np.pi * u)) ** 1.5
def perro(n=80000, **k): return Animal('perro', PERRO, 'kangal', n=n, collar=True, **{'brilla': .5, **k})
def negro(n=70000, **k): return Animal('negro', LOBO, 'negro', n=n, ojo=(.85, .75, .45), **{'brilla': 1.2, **k})
def gris(i, n=36000, **k): return Animal(f'gris{i}', LOBO, 'gris', n=n, ojo=(.85, .55, .12), sem=5 + i, **{'brilla': 1., **k})
def relleno(e, col=(.78, .87, 1), tam=1.6):
    L = luz('AREA', (0, 0, 2), (0, 0, 0), e, col, tam); L.rotation_mode = 'QUATERNION'
    def pon(f, loc, mira): L.location = loc; L.rotation_quaternion = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y'); L.keyframe_insert('location', frame=f); L.keyframe_insert('rotation_quaternion', frame=f)
    return pon
def tiembla(t, a=1.): return V(np.sin(t * 61) + np.sin(t * 43 + 1), np.sin(t * 53 + 2) + np.sin(t * 37), np.sin(t * 71) + np.sin(t * 47 + 3)) * .5 * a
def polvo_patas(m, an, k, zmax=.10):
    for h in ('dedoL', 'dedoR', 'pieL', 'pieR'):
        q = ap(an.M[h], an.rig.a[h])
        if q[2] - S(q[0], q[1]) < zmax: m.pisa(q, k)
def pesa(p, mano, meta, aire=None):
    p['carga'] = {k + l: v for l in 'LR' for k, v in (('mano', mano), ('meta', meta))}
    if aire is not None: p['aire'] = aire
    return p
def grunir(an, t, fase=0., boca=9, baja=.045):
    p = pesa(an.reposo(), .85 + .12 * np.sin(t * 9 + fase), .85, 1.5); w = tiembla(t + fase, .003); p['pos'] = p['pos'] + V(-.04, 0, -baja) + w; p['giro'] = V(-5, 0, 0); p['pecho'] = V(-3, 2 * np.sin(t * 1.3 + fase)); p['cuello'] = V(8 + 2 * np.sin(t * 2 + fase), 4 * np.sin(t * 1.1 + fase)); p['cabeza'] = V(-4 + 1.5 * np.sin(t * 9 + fase), 5 * np.sin(t * 1.1 + fase), 0); p['boca'] = boca + 2.5 * np.sin(t * 16 + fase); p['orejas'] = 38.; p['cola'] = V(10, 5, 0, 0); p['parp'] = .5
    for h, d in (('manoL', .10), ('manoR', -.02), ('metaL', -.10), ('metaR', .04)): B, a, c = p['pies'][h]; p['pies'][h] = (B + V(d, .03 if h[-1] == 'L' else -.03, 0), a, c)
    return p
def salto(an, u):
    """u 0..1: despegue, vuelo, caída"""
    p = pesa(an.reposo(), .25 + .8 * float(ss(.75, 1, u)), 1.25 * float(1 - ss(.15, .5, u)) + .1); e = np.sin(np.pi * u); p['giro'] = V(26 - 50 * u, 0, 0); p['lomo'] = V(6 - 10 * u, 0); p['pecho'] = V(8 - 6 * u, 0); p['cuello'] = V(18 - 25 * u, 0); p['cabeza'] = V(4 - 14 * u, 0, 0); p['boca'] = 34.; p['orejas'] = 40.; p['cola'] = V(35, 5, -10, -10); p['parp'] = .3; R = rz(0) @ ry(-p['giro'][0]); O = p['pos']
    for l, g in (('L', 1), ('R', -1)):
        d = .06 * g; a = an.rig.a; p['pies']['mano' + l] = (O + R @ (a['dedo' + l] - O + V(.34 + d, 0, .30 - .12 * u)), 28 - 30 * u, 20.); p['pies']['meta' + l] = (O + R @ (a['pie' + l] - O + V(-.34 + d + .45 * u ** 2, 0, .06 + .12 * e)), 75 - 60 * u, 50 * (1 - u))
    return p
def tumbado(an, sem=0, lado=1):
    rg = np.random.default_rng(sem); p = pesa(an.reposo(), .2, .2, 0.); rol = 84 * lado; p['pos'] = V(-.42, 0, .13); p['giro'] = V(0, rol, 0); p['lomo'] = V(-8 + rg.uniform(-6, 6), 0); p['pecho'] = V(-6, 0); p['cuello'] = V(-2, 0); p['rolc'] = rol; p['cabeza'] = V(-4, rg.uniform(-14, 14), rol); p['parp'] = 1.; p['boca'] = 5.; p['orejas'] = 20.; R = rx(rol); p['Rpie'] = R; O = an.reposo()['pos']; p['cola'] = V(10, 5, 5, 0)
    for h, (B, _, _) in list(p['pies'].items()): p['pies'][h] = (p['pos'] + R @ (B - O + V(rg.uniform(-.12, .16), 0, rg.uniform(.04, .16))), rg.uniform(0, 30), 25.)
    return p
def echado(an, t=0., alto=1.):
    """esfinge; alto = cabeza levantada"""
    p = pesa(an.reposo(), .2, .2); r = .006 * np.sin(2 * np.pi * t / 2.2); p['pos'] = V(-.42, 0, .20); p['giro'] = V(3, 0, 0); p['lomo'] = V(3, 0); p['pecho'] = V(r * 200, 0); p['cuello'] = V(-18 + 66 * alto, 0); p['cabeza'] = V(-8 * (1 - alto), 0, 0); p['cola'] = V(5, 10, 12, 10); p['colaY'] = 22.; p['fiero'] = .3 if an.P['lobo'] == 0 else 0.; p['abre'] = .8
    for l, g in (('L', 1), ('R', -1)): p['pies']['mano' + l] = (V(.50 + .04 * g, .12 * g, .035), 82., 0.); p['pies']['meta' + l] = (V(-.12, .20 * g, .035), -72., 0.)
    return p
def nido(an, t=0., vivo=1., cab=0.):
    """enroscado alrededor del niño, que queda en el lado -y"""
    p = pesa(echado(an, t, 0), .2, .2, vivo); p['fiero'] = 0.; p['pos'] = V(-.46, .04, .19 + .004 * vivo * np.sin(2 * np.pi * t / 2.6)); p['giro'] = V(2, 8, 14); p['lomo'] = V(2, -16); p['pecho'] = V(1.2 * vivo * np.sin(2 * np.pi * t / 2.6), -24); p['cuello'] = V(-2 + 24 * cab, -52); p['rolc'] = 0; p['cabeza'] = V(-9 + 10 * cab, -92, 7); p['orejas'] = 0.; p['cola'] = V(-14, 4, 6, 4); p['colaY'] = 34.
    p['pies']['manoL'] = (V(.50, -.02, .04), 82., 0.); p['pies']['manoR'] = (V(.36, -.20, .04), 82., 0.); p['pyaw'] = {'manoL': -40, 'manoR': -50}; p['pies']['metaR'] = (V(-.22, -.30, .035), -72., 0.); p['pies']['metaL'] = (V(-.25, .24, .035), -72., 0.); return p
def dormido(pe, t=0., vivo=1.):
    p = sentado(pe, t, 0); p['pos'] = V(-.05, 0, .135); p['giro'] = V(16, 0, 0); p['vientre'] = V(-8, 4, 0); p['pecho'] = V(-6 + 1.2 * vivo * np.sin(2 * np.pi * t / 2.1), 6, 0); p['cabeza'] = V(-14, -14, 16); p['parp'] = 1.; p['ceja'] = -6.; return p
FN = dict(bufanda=(.62, .33, .05))
NOCHE = dict(niebla=(.060, .085, .135), dens=.075, copos=1., viento=(-2.2, 1.2, -1.3), tono='noche')
ALBA = dict(niebla=(.62, .50, .47), dens=.030, copos=.22, viento=(-.25, .15, -.45), tono='alba')
def pasos(x0, x1, y=0, d=.31, curva=0.): return [(x, y + curva * (x - x0) ** 2 + (.075 if i % 2 else -.075), .075, .07) for i, x in enumerate(np.arange(x0, x1, d))]
# ---------------------------------------------------------------- escenas
def p01():
    noche((-7, 3, 4.5), 3.2, .5); luz('AREA', (4, -3, 2.6), (0, 0, .7), 55, (.75, .85, 1), 2.5); nieve(pasos(-9, .2)); bosque(3, 60, lambda x, y: abs(y) > 2.4 + .16 * abs(x) and x < 9); n = Persona('nino', **FN); n.boca('triste'); L = [negro(22000), gris(0, 16000), gris(1, 16000)]; c = camara(); sit = [(-3.3, -.72, 0), (-4.4, 1.30, 1.35), (-6.2, -.95, 2.0)]
    def anim(t, f):
        x = -.6 + .60 * t; p = caminar(n, t, .95, .57, 1.); p['pos'] = p['pos'] + tiembla(t, .003); p['ceja'] = 14.; p['sube'] = .004; p['cabeza'] = p['cabeza'] + V(0, 0, 10 * np.sin(t * 1.5) - 34 * ss(2.5, 3.0, t)); n.poner(p, F(x, 0, 0), f); m = Marcas().alienta(n, sopla(t, 1.1, .9)); m.pisa(ap(n.M['pieL'], n.rig.a['pieL']), .12)
        for a, (lx, ly, t0) in zip(L, sit):
            q = andar(a, t * .8 + lx, 1.1, .62); q['cuello'] = V(12, 0); q['cabeza'] = V(-2, 0, 0); a.poner(q, F(lx + .45 * t, ly, 0), f); m.mira(a, 1.25 * float(ss(t0, t0 + .18, t)) * (0. if abs(t - t0 - .9) < .07 else 1.))
        mover(c, f, (x + 3.35 - .1 * t, -.45, .72), (x, -.04, .44), 47, dia=2.8); return m
    return anim, dict(NOCHE, dens=.13, texto=[(.35, 3.3, 'Se perdió\nen la tormenta…')])
def p02():
    noche((5, 7, 5), 1.0, .42); cabana(-3.2, .2); nieve(pasos(-1.4, 7, -.1, curva=.03)); bosque(5, 40, lambda x, y: x < -8 or abs(y) > 6.5); luz('POINT', (-2.2, .2, 1.5), (0, 0, 0), 75, (1, .55, .22), .5); luz('AREA', (-2.9, 1.7, 1.5), (0, .6, .5), 38, (1, .55, .22), 1.); luz('AREA', (2.5, -3.5, 2.5), (-1.5, -.6, .4), 95, (.75, .85, 1), 2); d = perro(90000); c = camara(); z = .10 - S(-1.9, -.6)
    def anim(t, f):
        a = echado(d, t, 0); b = echado(d, t, 1); b['orejas'] = 24.; b['cabeza'] = V(4, 8, 0); q = d.reposo(); q['orejas'] = 26.; q['cabeza'] = V(6, 6, 0); q['cuello'] = V(52, 4); q['boca'] = 6.; q['abre'] = 0.; p = mez(mez(a, b, float(ss(.5, .95, t))), q, float(ss(1.55, 2.25, t))); p['parp'] = float(1 - ss(.35, .55, t) * .75); d.poner(p, F(-1.75, -.62, -12, z + .035), f); m = Marcas().furia(d).alienta(d, sopla(t, 1.3, .6) * (t > .6)); mover(c, f, (2.75 - .22 * t, -2.3 + .1 * t, 1.12), (-1.30, -.62, .82 + .06 * ss(1.5, 2.3, t)), 47, dia=2.4); return m
    return anim, dict(NOCHE, dens=.022, copos=.8, viento=(-1.2, -.8, -1.2), texto=[(.45, 2.9, 'Y solo él\nse dio cuenta.')])
def p03():
    noche((6, 8, 5), 2.2, .5); cabana(-5.2, .4); nieve(pasos(-3.6, 16, -.5, .33)); bosque(6, 60, lambda x, y: (abs(y) > 3.2 and x > 0) and not (y < -2 and x < 14) or x < -11); luz('POINT', (-4.1, .4, 1.5), (0, 0, 0), 160, (1, .55, .22), .5); luz('AREA', (-4.6, 1.9, 1.5), (0, .6, .5), 70, (1, .55, .22), 1.); d = perro(80000); c = camara(); re_ = relleno(85)
    def anim(t, f):
        x = -3.9 + 5.2 * t; p = galope(d, t, .54); d.poner(p, F(x, 0, 0), f); m = Marcas().furia(d).alienta(d, sopla(t, .54, .8)); polvo_patas(m, d, 1.); re_(f, (x + 2.6, -2.6, 1.6), (x + .3, 0, .6)); mover(c, f, (x + 3.7 + .25 * t, -3.9, .66 + S(x, 0)), (x + .12, 0, .70 + S(x, 0)), 46, dia=3.5, rol=1.2 * np.sin(t * 9)); return m
    return anim, dict(NOCHE, dens=.045, viento=(-3.5, .6, -1.1))
def p04():
    noche((-8, 4, 4.5), 3., .5); nieve(pasos(-22, 8, .1, .33)); bosque(8, 120, lambda x, y: abs(y) > 2.7 and x < 9, e=(.8, 1.3)); d = perro(100000); c = camara(); re_ = relleno(62)
    def anim(t, f):
        T = t * .62; x = -8 + 5.4 * T; p = galope(d, T + .12, .52); p['cabeza'] = p['cabeza'] + V(-13, 0, 0); re_(f, (x + 3.0, -1.5, 1.3), (x + .4, 0, .65)); d.poner(p, F(x, 0, 0), f); m = Marcas().furia(d).alienta(d, sopla(T, .52, 1.)); polvo_patas(m, d, 1.3); k = tiembla(t * .5, .02); z = S(x, 0); mover(c, f, V(x + 4.0 - .25 * t, -.55, .46 + z) + k, V(x + .3, 0, .74 + z) + k * .4, 44, dia=2.6, rol=1.5 * np.sin(t * 5)); return m
    return anim, dict(NOCHE, dens=.085, viento=(-4., .8, -1.0), copos=1.2)
def p05():
    noche((-5, -6, 5), 2.2, .55); luz('AREA', (3, 2.5, 2.4), (0, 0, .6), 46, (.72, .85, 1), 2); nieve(pasos(-6, -.6)[:0], [(-.6, 0, .7, .12)]); pinos([(-3.6, 2.4, 1.2), (-4.2, -1.5, 1.25), (-5.5, .5, 1.3), (-6, 4, 1.2), (-7, -4, 1.4), (-9, -1, 1.5), (-9, 2, 1.3)]); n = Persona('nino', nieve=.6, **FN); c = camara()
    def anim(t, f):
        p = sentado(n, t, 2.2); u = float(ss(1.9, 2.2, t)); p['cabeza'] = V(-24 + 30 * u, 0, 0) + tiembla(t, .8); p['parp'] = .72 - .52 * u + (.5 if .9 < t < 1.05 else 0); p['ceja'] = 16.; p['sube'] = .008 * u; n.boca('triste' if t < 2.0 else 'abierta')
        for o in n.bocas.values(): o.keyframe_insert('hide_render', frame=f)
        n.poner(p, F(0, 0, 0), f); mover(c, f, (2.75 - .27 * t, -.55 + .05 * t, .72), (.06, 0, .50 + .03 * t), 52, dia=2.2); return Marcas().alienta(n, sopla(t, .8, .8))
    return anim, dict(NOCHE, dens=.06)
def p06():
    noche((-7, -4, 5), 3.8, .62); luz('AREA', (4.5, 3, 2.2), (0, 0, .7), 85, (.75, .86, 1), 2.5); nieve(); bosque(12, 60, lambda x, y: (y > 2.6 + .1 * abs(x) or y < -4.6) and x < 5); a = negro(110000); g = [gris(0), gris(1)]; c = camara(); re_ = relleno(95, (.80, .89, 1), .9)
    def anim(t, f):
        x = -2.2 + .72 * t; p = andar(a, t, 1.05, .76); p['cuello'] = V(10, 0) + p['cuello'] * .1; p['cabeza'] = V(-6, 0, 2 * np.sin(t * 3)); p['parp'] = .42; a.poner(p, F(x, 0, 0), f); m = Marcas().mira(a, .9, (1., .92, .62)).alienta(a, sopla(t, 1.7, .8))
        for q, dx, dy, k in ((g[0], -2.2, 1.15, .3), (g[1], -3.4, -.95, .7)): r = andar(q, t + k, 1.0, .70); r['cuello'] = V(14, 0); r['cabeza'] = V(-4, 0, 0); q.poner(r, F(x + dx, dy, 0), f); m.mira(q, .75)
        k = float(ss(.9, 2.9, t)); h = np.radians(-80 + 72 * k); R = 2.45 + 1.25 * k; O = V(x + .20 + .06 * k, 0, 0); re_(f, O + V(-1.5 + .6 * k, -1.7, 2.1), O + V(0, 0, .5))
        mover(c, f, O + V(R * np.cos(h), R * np.sin(h), .60 + .16 * k), O + V(0, -.02 * k, .50 + .07 * k), 43 + 23 * k, dia=2.8); return m
    return anim, dict(NOCHE, dens=.06, copos=.9, viento=(-1.0, .9, -1.1))
def p07():
    noche((7, 4, 5), 3.4, .55); luz('AREA', (-3, -3, 3), (0, 0, .5), 50, (.7, .82, 1), 2); nieve(); bosque(14, 60, lambda x, y: abs(y) > 3.2 + .12 * abs(x) and x > -1); n = Persona('nino', nieve=.6, **FN); a = negro(60000); g = [gris(0), gris(1), gris(2)]; c = camara()
    def anim(t, f):
        p = sentado(n, t, 2.5); p['pos'] = p['pos'] + V(-.10 * ss(.4, 1.6, t), 0, 0); p['cabeza'] = V(4, 0, 14 * np.sin(t * 2.4) - 8); n.poner(p, F(0, .02, 6), f); m = Marcas().alienta(n, sopla(t, .7, .7))
        for q, x0, y, yw, v, k in ((a, 2.75, .02, 184, .30, 0), (g[0], 3.7, 1.15, 198, .22, .4), (g[1], 3.5, -.62, 168, .25, .8), (g[2], 5.2, .42, 178, .3, .2)):
            A = andar(q, t + k, 1.3, v * 1.3, .07, .05); r = mez(A, grunir(q, t, k * 5), .6); r.update({z: A[z] for z in ('pies', 'carga', 'vuelo')}); q.poner(r, F(x0 - v * t, y, yw), f); m.mira(q, .9)
        mover(c, f, (-2.0 + .12 * t, -1.30, .84), (1.4, .20, .47), 35, dia=5.6, foco=3.2); return m
    return anim, dict(NOCHE, dens=.05)
def p08():
    noche((7, 3, 5), 3.6, .6); luz('AREA', (-1.5, -2, 1.8), (2, 0, .8), 50, (.75, .86, 1), 1.6); nieve(); bosque(14, 50, lambda x, y: abs(y) > 3.2 + .12 * abs(x) and x > 4); a = negro(110000); g = gris(0); c = camara()
    def anim(t, f):
        T = t * .55; u = np.clip((T - .12) / .55, 0, 1); x = 3.5 - 2.35 * u; h = .62 * np.sin(np.pi * u * .78); p = mez(grunir(a, t, 0, 16, .15), salto(a, u), float(ss(.05, .16, T))); q = float(ss(.05, .2, T)); p['cabeza'] = V(-24 * q, 0, 5 * np.sin(t * 9)); p['cuello'] = p['cuello'] - V(6 * q, 0); p['boca'] = 27.; p['orejas'] = 8.; a.poner(p, F(x, 0, 180, h), f); r = grunir(g, t, 2); g.poner(r, F(4.6, .95, 190), f); m = Marcas().mira(a, .8, (1., .92, .62)).mira(g, .7).alienta(a, sopla(t, .9, .8)); polvo_patas(m, a, 1.2); k = tiembla(t * .6, .012); mover(c, f, V(-.05, -.12, .52) + k, V(x - .4, 0, .62 + .62 * h), 33, dia=3.5, foco=float(x) - .4); return m
    return anim, dict(NOCHE, dens=.055, viento=(-3, .5, -.8))
def p09():
    noche((2, 8, 5), 3.8, .6); luz('AREA', (1, -5, 3.), (.3, 0, .8), 120, (.75, .85, 1), 3); nieve(); bosque(16, 70, lambda x, y: y > 3.2 or (abs(x) > 6 and y > 0)); n = Persona('nino', nieve=.6, **FN); a = negro(80000); d = perro(80000); c = camara()
    def anim(t, f):
        T = np.interp(t, [0, .55, 1.0, 2.2], [0, .30, .42, .98]); hit = .36; w = tiembla(t, .003)
        p = sentado(n, t, 3); p['cabeza'] = V(-26, 0, 0); p['giro'] = V(20, 0, 0); p['parp'] = 1.; n.poner(p, F(-.80, -.70, 0), f)
        ud = np.clip(T / .75, 0, 1); xd = -3.34 + 6.6 * T - 3.2 * max(T - hit, 0); hd = .36 * np.sin(np.pi * np.clip(T / .72, 0, 1)); q = salto(d, ud); q['boca'] = 26.; q['cabeza'] = V(4, 0, 0); d.poner(mez(q, grunir(d, t, 0, 9), float(ss(.74, .92, T))), F(xd, 0, 0, hd), f)
        k = max(T - hit, 0); xa = 1.34 - 2.6 * min(T, hit) + 4.4 * k; ha = .40 + .75 * T - 1.1 * T ** 2 + .7 * k - 2.6 * k ** 2; r = salto(a, .35 + .5 * min(T, hit)); M = F(xa, .05, 180, max(ha, .02)); g = np.eye(4); g[:3, :3] = ry(-150 * k) @ rx(140 * k); ce = V(0, 0, .62); g[:3, 3] = ce - g[:3, :3] @ ce + V(0, 0, -.32 * ss(.25, .55, k)); a.poner(r, M @ g, f)
        m = Marcas().furia(d).mira(a, .5, (1, .92, .62))
        if abs(T - hit) < .05: [m.pisa((xd + 1.02, -.05, hd + .84 + z), 5.) for z in (-.1, .1, .25)]
        if k > .3: m.pisa((xa, 0, .1), 3.)
        s = .05 * np.exp(-max(T - hit, 0) * 14) * (T > hit); mover(c, f, V(-.05 + 1.1 * k, -6.7, .84) + tiembla(t, s), V(-.07 + 1.5 * k, 0, .66) + tiembla(t + 3, s), 45, dia=5.6, rol=30 * s * np.sin(t * 50)); return m
    return anim, dict(NOCHE, dens=.045, golpe=.80, viento=(-1.5, .4, -.6))
def p10():
    noche((-6, 5, 5), 3.8, .6); luz('AREA', (3.2, -2.5, 1.8), (0, 0, .7), 75, (.78, .87, 1), 1.8); nieve(); bosque(18, 60, lambda x, y: abs(y) > 2.6 + .1 * abs(x) and x < 3); n = Persona('nino', nieve=.6, **FN); n.boca('abierta'); d = perro(120000); g = [gris(0, 26000), negro(30000)]; c = camara()
    def anim(t, f):
        u = float(ss(0, .30, t)); p = mez(salto(d, .95), grunir(d, t, 0, 13, .06), u); p['cabeza'] = V(-3 + 1.2 * np.sin(t * 13), 9 * np.sin(t * 1.9), 3 * np.sin(t * 2.3)); p['cuello'] = V(26, 5 * np.sin(t * 1.9)); d.poner(p, F(0, 0, 0, .14 * (1 - u)), f); q = sentado(n, t, 2); q['cabeza'] = V(2, 0, -8); q['ceja'] = 14.; n.poner(q, F(-1.35, .84, -8), f); m = Marcas().furia(d).alienta(d, sopla(t, .7, 1.)).alienta(n, sopla(t, .9, .5))
        if t < .2: polvo_patas(m, d, 3.)
        for a, x, y, yw, k in ((g[0], 2.35, .74, 196, 0.), (g[1], 2.2, -.98, 158, 3.)): r = grunir(a, t, k); a.poner(r, F(x - .12 * t, y, yw), f)
        mover(c, f, V(5.1 - .30 * t, -.22, .82) + tiembla(t, .008 * np.exp(-t * 3)), (0, .05, .74), 50, dia=2.6, foco=4.1 - .30 * t); return m
    return anim, dict(NOCHE, dens=.06, viento=(-1.8, .8, -1.))
def alzado(an, t, k=0.):
    """de pie sobre las patas de atrás, forcejeando"""
    p = pesa(an.reposo(), .7, 1.2, 1.6); w = np.sin(t * 13 + k); p['pos'] = V(-.30, 0, .66 + .02 * w); p['giro'] = V(52 + 5 * w, 5 * w, 4 * np.sin(t * 9 + k)); p['lomo'] = V(6, 0); p['pecho'] = V(4, 0); p['cuello'] = V(42 + 10 * w, 9 * np.sin(t * 11 + k)); p['cabeza'] = V(-12 - 10 * w, 14 * np.sin(t * 11 + k), 14 * w); p['boca'] = 26 + 9 * np.sin(t * 19 + k); p['orejas'] = 40.; p['parp'] = .5; p['cola'] = V(-20, 5, 10, 10)
    for l, g in (('L', 1), ('R', -1)): p['pies']['mano' + l] = (V(.42 + .05 * g * w, .12 * g, .98 + .07 * np.sin(t * 15 + g + k)), 60., 40.); p['pies']['meta' + l] = (V(-.36 + .10 * g, .15 * g, .04), 8., 0.)
    return p
def p11():
    noche((1, 8, 4.5), 4.2, .5); luz('AREA', (-3, -4, 2.6), (0, 0, .9), 70, (.75, .85, 1), 2.5); nieve(); bosque(20, 60, lambda x, y: y > 3 or (abs(x) > 6 and y > 0)); a = negro(80000); d = perro(80000); g = gris(0); c = camara()
    def anim(t, f):
        d.poner(alzado(d, t), F(-.68 + .10 * t, 0, 0), f); a.poner(alzado(a, t, 2.2), F(.52 + .10 * t, .02, 180), f); u = np.clip((t - .35) / .8, 0, 1); g.poner(salto(g, u), F(-3.4 + 2.3 * u, .75, -14, .4 * np.sin(np.pi * u)), f); m = Marcas().furia(d).mira(a, .5, (1, .92, .62)).mira(g, .5); polvo_patas(m, d, 1.6); polvo_patas(m, a, 1.6); k = tiembla(t * .8, .028); mover(c, f, V(.05 + .3 * t, -6.5, .62) + k, V(.0, 0, .88) + k * .5, 45, dia=5.6, rol=3 * np.sin(t * 6)); return m
    return anim, dict(NOCHE, dens=.045, viento=(-3, .5, -.6))
def p12():
    noche((-6, 3, 5), 4.2, .5); luz('AREA', (3, -3, 2.2), (0, 0, .7), 70, (.75, .85, 1), 2); nieve(); bosque(22, 60, lambda x, y: abs(y) > 2.8 and x < 3); d = perro(90000); g = gris(1, 50000); c = camara()
    def anim(t, f):
        w = np.sin(t * 14); p = grunir(d, t, 0, 12, .05); p['giro'] = V(-3, 9 * w, 9 * np.sin(t * 14 - .5)); p['cuello'] = V(24, 26 * w); p['cabeza'] = V(-5, 40 * w, 16 * np.sin(t * 14 + .5)); d.poner(p, F(-.1, 0, -14), f); k = np.clip(t / .8, 0, 1); M = F(.85 - .8 * k, .30 + 1.5 * k, 215, .42 + .75 * np.sin(np.pi * k * .9)); G = np.eye(4); G[:3, :3] = rx(-230 * k) @ ry(40 * k); ce = V(0, 0, .5); G[:3, 3] = ce - G[:3, :3] @ ce; g.poner(salto(g, .4), M @ G, f); m = Marcas().furia(d).alienta(d, sopla(t, .5, .9)); polvo_patas(m, d, 1.8); k = tiembla(t * .8, .03); mover(c, f, V(4.9, -1.9, .80) + k, V(.36, .15, .82) + k * .5, 40, dia=3.5, foco=3.9, rol=-4); return m
    return anim, dict(NOCHE, dens=.05, viento=(3, -1, -.6))
def p13():
    noche((-3, 7, 5), 4.4, .55); luz('AREA', (3, -4, 3.5), (0, 0, .6), 75, (.75, .85, 1), 3); nieve(); bosque(24, 70, lambda x, y: np.hypot(x, y) > 5.5 and not (y < -1 and abs(x) < 5)); d = perro(60000); n = Persona('nino', nieve=.6, **FN); L = [negro(40000), gris(0, 26000), gris(1, 26000), gris(2, 26000)]; c = camara()
    def anim(t, f):
        p = grunir(d, t, 0, 14, .05); y = 14 * t; p['cabeza'] = V(-3, 24 * np.sin(t * 5), 0); p['cuello'] = V(24, 14 * np.sin(t * 5)); d.poner(p, F(.18, .05, -58 + y), f); q = sentado(n, t, 2); q['cabeza'] = V(-26, 0, 0); n.poner(q, F(-.98, -.10, -62), f); m = Marcas().furia(d).alienta(d, sopla(t, .6, .8)); polvo_patas(m, d, .8)
        for i, (a, an0, r) in enumerate(zip(L, (-158, -28, 62, 128), (2.2, 2.0, 1.95, 1.95))):
            h = np.radians(an0 + 16 * t); u = np.clip((t - .55 - .1 * i) / .7, 0, 1) if i in (1, 3) else 0; rr = r - .75 * u; A = andar(a, t * 1.4 + i, 1.0, .30, .08, .05); r_ = mez(A, grunir(a, t, i * 2.), .5); r_.update({z: A[z] for z in ('pies', 'carga', 'vuelo')}); r_['cuello'] = r_['cuello'] + V(0, 32 * (1 - u)); r_['cabeza'] = r_['cabeza'] + V(0, 50 * (1 - u), 0); r_ = mez(r_, salto(a, .2 + .5 * u), float(ss(0, .15, u))); a.poner(r_, F(rr * np.cos(h), rr * np.sin(h), an0 + 16 * t + 180 - 55 * (1 - u), .45 * np.sin(np.pi * u * .7)), f); m.mira(a, .8); polvo_patas(m, a, .5)
        h = np.radians(-82 + 12 * t); mover(c, f, V(7.9 * np.cos(h), 7.9 * np.sin(h), 3.0) + tiembla(t * .6, .015), (0, .05, .42), 45, dia=8); return m
    return anim, dict(NOCHE, dens=.045, blanco=(1.45, 1.75), viento=(-3, .8, -.8))
def p14():
    noche((-6, 5, 5), 3., .55); luz('AREA', (2, -4, 2.6), (.6, 0, .5), 70, (.75, .85, 1), 2.5); nieve(); bosque(26, 60, lambda x, y: y > 4.8 or (abs(x) > 5 and y > 0)); d = perro(100000, nieve=.28, ceno=.4); n = Persona('nino', nieve=.65, **FN); n.boca('triste'); c = camara()
    def anim(t, f):
        T = 1.35; v = .52; tt = min(t, 2.35); x = -1.72 + v * tt; st = float(ss(2.1, 2.6, t)); p = andar(d, tt, T, v * T / d.P['altura'], .06, .012); co = np.cos(2 * np.pi * (tt / T - .61)); cb = max(0, np.cos(2 * np.pi * (tt / T - .11))); p['pos'] = p['pos'] + V(0, .012 * co, -.026 * cb); p['giro'] = p['giro'] + V(2.5 * co - 2 * cb, 0, 0); p['carga']['manoR'] *= .45; p['cuello'] = V(9 + 9 * co - 5 * cb, 0); p['cabeza'] = V(-20 + 4 * co, 0, 3); p['parp'] = .52; p['orejas'] = -4.; p['cola'] = V(-10, -5, 0, 0); p['colaY'] = 0.; q = d.reposo(); q['cuello'] = V(-14, 0); q['cabeza'] = V(-20, 0, 6); q['parp'] = .62; q['cola'] = V(-10, -5, 0, 0); q['pos'] = q['pos'] - V(0, 0, .05); p['fiero'] = q['fiero'] = .15; d.poner(mez(p, q, st), F(x, 0, 0), f)
        k = float(ss(2.2, 2.9, t)); s = sentado(n, t, 1.5 * (1 - k)); s['cabeza'] = V(4 + 6 * k, 0, 0); s['ceja'] = 14.; h = np.linalg.inv(F(1.02, .02, 180)) @ d.M['cabeza']; ho = ap(h, d.O + V(.10, 0, -.02))
        for l, g in (('L', 1), ('R', -1)): H, po = s['manos'][l]; s['manos'][l] = (mez(H, ho + V(-.02, .13 * g, .0), k), po)
        n.poner(s, F(1.02, .02, 180), f); mover(c, f, (.20 - .05 * t, -7.3 + .16 * t, .92), (.02 + .04 * t, 0, .60), 47, dia=3.2); return Marcas().furia(d).alienta(d, sopla(t, 1.5, .8)).alienta(n, sopla(t + .4, 1.1, .5))
    return anim, dict(NOCHE, dens=.045, copos=.8, viento=(-.9, .4, -.9))
CAM_N = lambda k: ((.62 - .1 * k, -3.65 + .5 * k, 1.05 - .06 * k), (.12, -.25, .38))
def p15():
    noche((-3, 6, 4.5), 3.2, .6); luz('AREA', (2, -4, 3), (0, 0, .3), 80, (.75, .85, 1), 2.5); nieve((), [(0, .1, .9, .05)]); bosque(28, 60, lambda x, y: y > 4.8 or (abs(x) > 5 and y > 0)); d = perro(100000, nieve=.3, ceno=.15); n = Persona('nino', nieve=.55, **FN); n.boca('sonrisa'); c = camara(); nvs = [d.mats[k].node_tree.nodes['nieve'].outputs[0] for k in ('pelo', 'cara')]
    def anim(t, f):
        k = float(ss(.5, 1.5, t)); v = float(1 - ss(2.0, 3.6, t)); p = nido(d, t, .4 + .6 * v, (1 - k)); p['aire'] = v; p['parp'] = float(.54 + .46 * ss(1.8, 3.0, t)); d.poner(p, F(0, 0, 0), f); q = dormido(n, t); q['parp'] = float(.45 + .55 * ss(.6, 1.4, t)); n.poner(q, F(.06, -.50, -90), f); [(setattr(nv, 'default_value', .30 + .10 * t), nv.keyframe_insert('default_value', frame=f)) for nv in nvs]; l, m = CAM_N(t / 4.2); mover(c, f, l, m, 47, dia=2.8); return Marcas().furia(d).alienta(d, sopla(t, 1.4, .8) * (t < 2.8)).alienta(n, sopla(t + .5, 1.7, .5))
    return anim, dict(NOCHE, dens=.04, copos=.9, viento=(-.5, .2, -.8), blanco=(3.75, 4.35))
LOBOS = [('negro', -1.75, -.95, 25, 1), ('gris0', 1.9, .9, 130, 2), ('gris1', -2.0, 1.5, 200, 3), ('gris2', 2.1, -1.25, 80, 4)]
def caidos(ox=0, n=36000):
    r = []
    for q, x, y, yw, s in LOBOS: a = (negro if q == 'negro' else (lambda **k: gris(int(q[-1]), **k)))(n=n, nieve=.72, brilla=0); a.poner(tumbado(a, s, 1 if s % 2 else -1), F(x + ox, y, yw), 1); r.append(a)
    return r
MONT = lambda ox=0: [(ox, .1, .9, .05)] + [(x + ox, y, .55, .07) for _, x, y, _, _ in LOBOS]
def p16():
    alba((9, 5, 2.6)); luz('AREA', (-4, -4, 4), (2, 0, .5), 160, (1, .85, .8), 4); nieve(pasos(-9, -2.6, 0, .55), MONT(2.6), (.84, .83, .86)); bosque(30, 70, lambda x, y: abs(y) > 4.2 and x > -2 or x > 11); caidos(2.6, 24000); d = perro(50000, nieve=.8, ceno=.15); d.poner(nido(d, 0, 0), F(2.6, 0, 0), 1); n = Persona('nino', nieve=.9, **FN); n.poner(dormido(n), F(2.66, -.50, -90), 1); pa = Persona('papa', True, abrigo=(.035, .06, .05), bufanda=(.10, .10, .13)); c = camara()
    def anim(t, f):
        tt = min(t, 2.0); st = float(ss(1.75, 2.25, t)); p = caminar(pa, tt * 1.0, 1.0, .85); q = pa.reposo(); q['cabeza'] = V(-9, 0, 0); q['pecho'] = V(-4, 0, 0); pa.poner(mez(p, q, st), F(-3.9 + .85 * tt, .52, -9), f); m = Marcas().alienta(pa, sopla(t, 1.2, .9)); mover(c, f, (-7.6 + .75 * t, -.62, 1.62 - .02 * t), (1.6, .42, .70), 38, dia=5.6, foco=5.5 + t * .8); return m
    return anim, dict(ALBA, texto=[(.5, 3.6, 'Al amanecer\nlos encontraron.')])
def escena_alba(extra=0):
    alba((-6, 7, 3.0), 3.4); luz('AREA', (3, -4, 3), (0, 0, .3), 95, (1, .86, .78), 3); nieve((), MONT(), (.84, .83, .86)); bosque(28, 60, lambda x, y: y > 5 or (abs(x) > 6 and y > 0)); return perro(110000, nieve=.55, ceno=.15), Persona('nino', nieve=.52, **FN)
def p17():
    d, n = escena_alba(); caidos(0, 22000); c = camara(); n.boca('seria')
    def anim(t, f):
        d.poner({**nido(d, 0, 0), 'parp': 1.}, F(0, 0, 0), f); k = float(ss(1.2, 2.1, t)); j = float(ss(2.4, 3.2, t)); q = dormido(n, t); q['parp'] = float(np.interp(t, [0, .8, 1.0, 1.15, 1.5, 3.4, 3.5, 3.62], [1, 1, .6, .9, .34, .34, 1, .34])); q['cabeza'] = mez(q['cabeza'], V(-10, 0, 48), k); q['ceja'] = float(14 * j); q['sube'] = .004 * k; h = np.linalg.inv(F(.06, -.50, -90)) @ d.M['cabeza']; ho = ap(h, d.O + V(.16, -.05, .055)); H, po = q['manos']['L']; q['manos']['L'] = (mez(H, ho + V(0, 0, .03), j), po); n.poner(q, F(.06, -.50, -90), f); n.boca('seria' if t < 2.6 else 'triste')
        for o in n.bocas.values(): o.keyframe_insert('hide_render', frame=f)
        mover(c, f, (.85 - .04 * t, -2.95 + .05 * t, .88), (.22, -.35, .43), 52, dia=2.6); return Marcas().alienta(n, sopla(t, 1.5, 1.))
    return anim, dict(ALBA, dens=.022, blanco=(-.9, .0))
def p18():
    d, n = escena_alba(); caidos(0, 30000); pa = Persona('papa', True, abrigo=(.035, .06, .05), bufanda=(.10, .10, .13)); pa.boca('triste'); n.boca('triste'); c = camara()
    def anim(t, f):
        d.poner({**nido(d, 0, 0), 'parp': 1.}, F(0, 0, 0), f); h = ap(d.M['cuello2'], (d.rig.a['cuello2'] + d.rig.b['cuello2']) / 2); B = F(.38, .42, -84); q = n.reposo(); s = .004 * np.sin(t * 9); q['pos'] = V(0, 0, .31 + s); q['giro'] = V(-24, 0, 0); q['vientre'] = V(-8, 0, 0); q['pecho'] = V(-8, 0, 0); q['cabeza'] = V(-34, 20, 10); q['parp'] = 1.; q['ceja'] = 16.; hh = ap(np.linalg.inv(B), h)
        for l, g in (('L', 1), ('R', -1)): q['pies'][l] = (V(-.13, .08 * g, .06), 70., V(1, .1 * g, -.2)); q['manos'][l] = (hh + V(.0, .15 * g, .06), V(-.2, .9 * g, .1))
        n.poner(q, B, f); P = pa.reposo(); w = .012 * np.sin(t * 1.8); P['pos'] = V(0, 0, .56 + w * .3); P['giro'] = V(-10, 0, 0); P['cabeza'] = V(-22, 0, 6); P['pecho'] = V(-6, 0, 0); P['parp'] = .8; P['ceja'] = 14.; Fp = F(-.16, .89, -50); tg = ap(np.linalg.inv(Fp), ap(n.M['pecho'], n.rig.a['pecho'] + V(-.10, -.07, .07)))
        for l, g in (('L', 1), ('R', -1)): P['pies'][l] = (V(-.30, .14 * g, .10), 75., V(1, .1 * g, -.2))
        P['manos']['L'] = (tg + V(0, 0, w), V(-.2, .9, -.3)); P['manos']['R'] = (V(.24, -.22, .52), V(-.4, -.8, -.3)); pa.poner(P, Fp, f); k = float(ss(0, 6.2, t)); mover(c, f, mez(V(1.1, -4.4, 1.20), V(1.9, -6.6, 3.6), k), mez(V(.05, 0, .52), V(0, .1, .20), k), 47 - 3 * k, dia=5.6); return Marcas().alienta(n, sopla(t, 1.2, .8)).alienta(pa, sopla(t + .3, 1.6, .7))
    return anim, dict(ALBA, dens=.020, texto=[(1.6, 5.7, 'Él no volvió a casa.\nEl niño sí.')], negro=(5.7, 6.5))
from planos_lista import PLANOS_D
PLANOS = [(q, globals()['p' + q], d) for q, d in PLANOS_D]
