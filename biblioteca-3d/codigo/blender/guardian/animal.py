"""Perro guardián y lobos: modelo, pelo, huesos, posturas y andares."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from geo import *
from musculo import Musculos
from scipy.interpolate import PchipInterpolator
PERRO = dict(lobo=0, altura=1.4, pel=(-.42, .67), lom=(-.20, .685), pec=(.06, .67), cu1=(.26, .725), cu2=(.335, .80), cab=(.41, .872), ancho=1.12, grueso=1.16,
             largo=dict(cuerpo=.019, cuello=.024, cara=.006, pata=.010, cola=.055, vientre=.026))
LOBO = dict(lobo=1, altura=1., pel=(-.42, .70), lom=(-.20, .715), pec=(.06, .71), cu1=(.27, .74), cu2=(.38, .80), cab=(.47, .855), ancho=.82, grueso=.80,
            largo=dict(cuerpo=.034, cuello=.085, cara=.012, pata=.013, cola=.085, vientre=.042))
def espejo(q): return q * np.array([1, -1, 1], 'f4')
class Animal:
    def __init__(s, nombre, P, color='kangal', n=60000, res=.008, resc=.0045, radio=.0009, nieve=0., collar=False, ojo=(.60, .012, .008), brilla=0., sem=1, ceno=1.):
        s.caido = .27 if not P['lobo'] else .34; s.P = P; s.nom = nombre; s.color = color; s.ceno = ceno; lb = P['lobo']; w, g = P['ancho'], P['grueso']; X = lambda k, y=0: (P[k][0], y, P[k][1]); O = V(*X('cab')); s.O = O
        H = [('pelvis', None, X('pel'), X('lom')), ('lomo', 'pelvis', X('lom'), X('pec')), ('pecho', 'lomo', X('pec'), X('cu1')), ('cuello1', 'pecho', X('cu1'), X('cu2')), ('cuello2', 'cuello1', X('cu2'), X('cab')), ('cabeza', 'cuello2', X('cab'), tuple(O + V(.15, 0, 0))), ('mandibula', 'cabeza', tuple(O + V(.07, 0, -.045)), tuple(O + V(.25, 0, -.08)))]
        eo = V(.140, .049, .040) if not lb else V(.135, .046, .036); s.eo = eo; re = .0235 if not lb else .0145
        for l, sg in (('L', 1), ('R', -1)):
            m = lambda x, y, z: (x, sg * y, z)
            H += [('oreja' + l, 'cabeza', tuple(O + V(.03, sg * .075, .075)), tuple(O + (V(.05, sg * .13, 0) if not lb else V(.0, sg * .08, .19)))), ('parp' + l, 'cabeza', tuple(O + eo * V(1, sg, 1)), tuple(O + eo * V(1, sg, 1) + V(.03, 0, 0)))]
            zb = P['pec'][1]; yf, yh = .125 * w, .122 * w; zr, zt = .405 + .7 * (P['pel'][1] - .67), .207 + .3 * (P['pel'][1] - .67)   # rodilla y corvejón: fémur y tibia casi iguales, rodilla a unos 130°
            H += [('escap' + l, 'pecho', m(.105, yf * .55, zb + .075), m(.21, yf, zb - .11)), ('brazo' + l, 'escap' + l, m(.21, yf, zb - .11), m(.10, yf, zb - .25)), ('ante' + l, 'brazo' + l, m(.10, yf, zb - .25), m(.135, yf, .17)), ('mano' + l, 'ante' + l, m(.135, yf, .17), m(.155, yf, .045)), ('dedo' + l, 'mano' + l, m(.155, yf, .045), m(.23, yf, .03)),
                  ('muslo' + l, 'pelvis', m(-.43, yh, P['pel'][1] - .035), m(-.378, yh, zr)), ('pierna' + l, 'muslo' + l, m(-.378, yh, zr), m(-.502, yh, zt)), ('meta' + l, 'pierna' + l, m(-.502, yh, zt), m(-.475, yh, .045)), ('pie' + l, 'meta' + l, m(-.475, yh, .045), m(-.40, yh, .03))]
        z0 = P['pel'][1]; C = [(-.510, 0, z0 + .004), (-.635, 0, z0 - .045), (-.75, 0, z0 - .13), (-.80, 0, z0 - .25), (-.82, 0, z0 - .37)]
        for i in range(4): H.append((f'cola{i + 1}', 'pelvis' if i == 0 else f'cola{i}', C[i], C[i + 1]))
        s.rig = Rig(nombre, H); r = s.rig; a, b = r.a, r.b
        pz = []; ad = lambda h, f: pz.append((h, f)); E = lambda c, rr, R=None: (lambda p: elip(p, c, rr, R)); K = lambda p0, p1, r0, r1: (lambda p: caps(p, p0, p1, r0, r1))
        zc = P['pec'][1]
        ad('pecho', E((.09, 0, zc - .07), (.25, .150 * w, .205 * (1 if not lb else .92)))); ad('pecho', E((.25, 0, zc - .08), (.12, .115 * w, .15))); ad('lomo', E((-.14, 0, zc - .045), (.24, .147 * w, .165 if not lb else .135))); ad('pelvis', E((-.375, 0, z0 - .042), (.168, .140 * w, .130), ry(-10)))   # la grupa cae hacia la cola; ad('lomo', E((-.285, 0, z0 - .025), (.19, .149 * w, .148)))
        if lb: ad('cuello1', K(a['pecho'] + V(.14, 0, .0), a['cuello2'], .14 * g, .125 * g)); ad('cuello2', K(a['cuello2'], O + V(.02, 0, -.01), .122 * g, .098 * g))
        else:   # cuello más hondo que ancho y que se estrecha hacia la nuca: columna, cresta y garganta
            Kn = lambda p0, p1, r0, r1, k=.84: (lambda p: caps(p / np.array([1, k, 1], 'f4'), p0, p1, r0, r1) * k); c2 = a['cuello2']; nu = O + V(-.005, 0, .0)
            ad('cuello1', Kn(V(.17, 0, .665), c2 + V(.0, 0, -.004), .150, .098)); ad('cuello2', Kn(c2 + V(.0, 0, -.004), nu, .098, .084))
            ad('cuello1', Kn(V(.12, 0, .745), c2 + V(-.045, 0, .042), .072, .058, .8)); ad('cuello2', Kn(c2 + V(-.045, 0, .042), O + V(-.03, 0, .035), .058, .052, .8))
            ad('cuello1', Kn(V(.275, 0, .62), c2 + V(.04, 0, -.058), .085, .062, .95)); ad('cuello2', Kn(c2 + V(.04, 0, -.055), O + V(.02, 0, -.055), .058, .050, .95))
        for l, sg in (('L', 1), ('R', -1)):
            ad('escap' + l, E((a['escap' + l] + b['escap' + l]) / 2 + V(-.012, sg * .012, 0), (.062, .042, .135), ry(-30)))
            ad('brazo' + l, E(a['brazo' + l] + V(-.03, -sg * .02, .02), (.10, .06, .16), ry(20))); ad('brazo' + l, K(a['brazo' + l], b['brazo' + l], .068 * g, .055 * g)); ad('ante' + l, K(a['ante' + l], b['ante' + l], .052 * g, .034)); ad('mano' + l, K(a['mano' + l], b['mano' + l], .035, .036))
            pl = lambda p0, p1, r0, r1, k: (lambda p, c=V(0, sg * yh, 0).astype('f4'), e=np.array([1, 1 / k, 1], 'f4'): caps((p - c) * e + c, p0, p1, r0, r1) * k)   # muslo ancho de perfil y plano por fuera
            hd = lambda q, dy, k: V(q[0], sg * (yh - dy / k), q[2]); ad('muslo' + l, pl(hd(a['muslo' + l] + V(.010, 0, -.015), .031, .72), hd(b['muslo' + l], 0, .72), .098 * g, .058 * g, .72)); ad('muslo' + l, pl(hd(V(-.468, 0, z0 - .095), .046, .72), hd(b['muslo' + l] + V(-.050, 0, -.03), .008, .72), .046 * g, .040 * g, .72)); ad('muslo' + l, K(a['muslo' + l] * .35 + b['muslo' + l] * .65 + V(0, -sg * .012, 0), b['muslo' + l], .058 * g, .052 * g)); ad('pelvis', pl(hd(V(-.235, 0, z0 - .11), .022, .5), hd(b['muslo' + l] + V(.012, 0, .075), .018, .5), .050 * g, .034 * g, .5));   # pliegue del ijar
            ad('pierna' + l, K(a['pierna' + l], b['pierna' + l], .054 * g, .030)); ad('meta' + l, K(a['meta' + l], b['meta' + l], .027, .031)); T_ = a['meta' + l]; ad('meta' + l, K(T_ + V(-.024, 0, .016), T_ + V(-.008, 0, -.07), .017, .017)); ad('pierna' + l, K(a['pierna' + l] + V(-.062, 0, -.07), T_ + V(-.022, 0, .022), .022, .011))   # talón y tendón de Aquiles
            for h in ('dedo', 'pie'):
                c = a[h + l]
                for k, y in enumerate((-.031, -.011, .011, .031)): ad(h + l, K(c + V(0, y * .8, 0), c + V(.048 if k in (1, 2) else .034, y, -.014), .025, .019))
                ad(h + l, E(c + V(.01, 0, -.012), (.04, .042, .032)))
        for i in range(4): ad(f'cola{i + 1}', K(C[i], C[i + 1], (.042, .036, .03, .025)[i], (.036, .03, .025, .012)[i]))
        def cuerpo(p):
            gr = {}
            for h, f in pz: gr.setdefault(h if h[:-1] in ('dedo', 'pie') else 'c', []).append(f)
            d = None
            for f in gr['c']: x = f(p); d = x if d is None else smin(d, x, .035)
            for h, fs in gr.items():
                if h == 'c': continue
                e = None
                for f in fs: x = f(p); e = x if e is None else smin(e, x, .007)
                d = smin(d, e, .02)
            return d
        # ---- cabeza
        s.zc = zcut = -.052 if not lb else -.046
        if not lb:
            craneo = [E((.055, 0, .015), (.115, .098, .086)), lambda p: caja(p, (.040, 0, .012), (.088, .099, .078), .034), E((.088, .066, -.034), (.078, .048, .062)), E((.088, -.066, -.034), (.078, .048, .062)), E((.122, .042, .070), (.044, .036, .017), rx(24)), E((.122, -.042, .070), (.044, .036, .017), rx(-24))]   # cejas bajas hacia el hocico
            hoc = lambda p: smin(caja(p, (.203, 0, -.016), (.080, .064, .048), .031), np.minimum(elip(p, (.206, .046, -.050), (.064, .025, .036), rz(-6) @ ry(14)), elip(p, (.206, -.046, -.050), (.064, .025, .036), rz(6) @ ry(14))), .022)
            man = lambda p: smin(caja(p, (.166, 0, -.070), (.094, .041, .036), .014), elip(p, (.08, 0, -.07), (.07, .055, .04)), .03)
            ore = lambda p: smin(elip(p, (.03, .108, .062), (.05, .03, .022), rx(-35)), elip(p, (.045, .128, .008), (.042, .013, .060), rz(-18) @ ry(14)), .018); base = lambda p: elip(p, (.038, .092, .036), (.036, .030, .036))   # base de la oreja: cierra el hueco con el cráneo
        else:
            craneo = [E((.05, 0, .015), (.11, .078, .075)), E((.075, .045, -.015), (.075, .045, .06)), E((.075, -.045, -.015), (.075, .045, .06)), E((.115, .036, .052), (.045, .024, .018)), E((.115, -.036, .052), (.045, .024, .018))]
            hoc = lambda p: smin(caps(p, (.12, 0, -.005), (.275, 0, -.022), .046, .028), caja(p, (.20, 0, -.028), (.08, .034, .020), .017), .02)
            man = lambda p: smin(caps(p, (.09, 0, -.060), (.25, 0, -.057), .030, .019), elip(p, (.06, 0, -.055), (.07, .042, .035)), .03)
            ore = lambda p: smax(caps(p * np.array([1, 1, 1], 'f4'), (.02, .055, .062), (.0, .080, .160), .052, .006), np.abs((p - np.array([.012, .062, .10], 'f4')) @ np.array([.95, .25, .1], 'f4')) - .010, .008)
        def cabeza(p):
            h = p - O.astype('f4'); d = None
            for f in craneo: x = f(h); d = x if d is None else smin(d, x, .03)
            ay = np.abs(h[:, 1]); q = np.c_[h[:, 0], ay, h[:, 2]]
            d = smin(d, hoc(h), .035); d = smax(d, -(np.linalg.norm(q - eo.astype('f4'), axis=1) - re * 1.05), .008)
            suelo = zcut + .002 - (0 if lb else .034 * ss(.006, .036, ay)); d = np.maximum(d, np.where((h[:, 0] > .12) & (ay < (.036 if not lb else 9)), suelo - h[:, 2], -9))
            d = smin(d, ore(q), .014); d = d if lb else smin(d, base(q), .016) - .0022 * np.sin((h[:, 0] * .9 + h[:, 2] * .45 - ay * .3) * 285) * ss(.145, .165, h[:, 0]) * ss(.245, .215, h[:, 0]) * ss(-.02, .0, h[:, 2]) * ss(.068, .052, ay); return smin(d, caps(h, (-.08, 0, -.07), (.03, 0, -.01), .098 * g, .085 * g) if lb else caps(h / np.array([1, .88, 1], 'f4'), (-.05, 0, -.035), (.03, 0, -.01), .082, .092) * .88, .04)
        s.fc = cabeza; s.fb = cuerpo
        v1, n1, t1 = malla(cuerpo, (-.95, -.32, -.03), (.62, .32, 1.08), res * .9); v1 = suaviza(v1, t1, 4, False).astype('f4'); n1 = grad(cuerpo, v1, .006); W1 = suaviza(pesos(v1, pz, r.n, .03, 7), t1, 16); s.mus = Musculos(s, v1, n1, t1, 1. if not lb else 1.15); v1 = s.mus.v; col1 = lambda p, n: s.col_cuerpo(p, n) * s.mus.surco(p)
        v2, n2, t2 = malla(cabeza, O + V(-.2, -.19, -.2), O + V(.34, .19, .24), resc); h = v2 - O; W2 = np.zeros((len(v2), len(r.n)), 'f4'); ix = r.n.index
        mj = 0 * h[:, 0]; ej = np.c_[h[:, 0], np.abs(h[:, 1]), h[:, 2]].astype('f4'); eo_ = np.exp(-np.clip(ore(ej), 0, 1) / .006) * (ss(.07, .10, ej[:, 1]) if not lb else ss(.07, .10, h[:, 2]))
        kc = ss(-.02, -.10, h[:, 0]); 
        for l, sg in (('L', 1), ('R', -1)): W2[:, ix('oreja' + l)] = eo_ * (h[:, 1] * sg > 0) * (1 - mj)
        rs = np.clip(1 - W2.sum(1), 0, 1); W2[:, ix('cuello2')] = rs * kc; W2[:, ix('cabeza')] = rs * (1 - kc)
        s.mats = dict(cara=mat_pelo(nombre + '_cara', nieve=nieve, forma=.4 if not lb else .5), piel=material(nombre + '_piel', attr='col', rug=.7, spec=.2), pelo=mat_pelo(nombre + '_pelo', nieve=nieve))
        s.pelos = []; Lg = P['largo']; s.partes = []
        def largoC(p, n):
            x, z = p[:, 0], p[:, 2]; ay = np.abs(p[:, 1]); L = np.full(len(p), Lg['cuerpo']); L += (Lg['cuello'] - Lg['cuerpo']) * ss(.02, .28, x + (z - .6) * .3); L = np.where((n[:, 2] < -.3) & (z > .35) & (x > -.32), Lg['vientre'], L)
            pt = 1 - ss(.24, .50, z); L = L * (1 - pt) + Lg['pata'] * pt; L = np.where(z < .06, .009, L); return np.where(x < -.57, Lg['cola'], L)
        def dirC(p, n):
            D = np.tile(V(-1., 0, -.45), (len(p), 1)); D[:, 2] -= ss(.0, .3, p[:, 0]) * .9; pt = (1 - ss(.30, .48, p[:, 2]))[:, None]; D = D * (1 - pt) + V(-.25, 0, -1) * pt; D = np.where((p[:, 2] < .05)[:, None], V(1, 0, -.4), D); return np.where((p[:, 0] < -.57)[:, None], V(-.6, 0, -.9), D)
        o1 = objeto(nombre + '_cuerpo', v1, t1, s.mats['piel'], col=col1(v1, n1) * .6, uvtri=True); vestir(o1, r.o, r.n, W1); s.mus.claves(o1)
        visto = lambda p: np.where(cabeza(p.astype('f4')) < -.02, .02, 1.) * (1 + 1.2 * (p[:, 0] > .1))
        s.pelos.append(pelo(nombre + '_p1', o1, v1, t1, n, s.mats['pelo'], largoC, dirC, col1, radio, sem=sem, dens=visto, rizo=.16 if not lb else .22, mechon=.35 if not lb else .55, cae=.05))
        def largoK(p, n):
            h = p - O; q = np.c_[h[:, 0], np.abs(h[:, 1]), h[:, 2]]; L = Lg['cara'] + (Lg['cuello'] * .85 - Lg['cara']) * ss(.055, -.05, h[:, 0] - (.03 if lb else 0) * (np.abs(h[:, 1]) > .05)); L = np.where(ore(q.astype('f4')) < .004, .007 if not lb else .012, L); return L * (1 - .5 * ss(.10, .19, h[:, 0]))
        def dirK(p, n): h = p - O; D = np.c_[-np.ones(len(p)), h[:, 1] * 3, -.25 + h[:, 2] * 3]; q = np.c_[h[:, 0], np.abs(h[:, 1]), h[:, 2]].astype('f4'); return np.where((ore(q) < .004)[:, None], V(-.2, 0, -1) if not lb else V(-.2, 0, 1), D)
        o2 = objeto(nombre + '_cabeza', v2, t2, s.mats['piel'], col=s.col_cara(v2, n2), uvtri=True); vestir(o2, r.o, r.n, W2)
        def dens(p): h = p - O; q = np.c_[h[:, 0], np.abs(h[:, 1]), h[:, 2]]; return 1 * (np.linalg.norm(q - eo, axis=1) > re * 1.25) * ~((h[:, 0] > .12) & (h[:, 2] < zcut + .006) & (h[:, 2] > zcut - .034) & (np.abs(h[:, 1]) < (.030 if not lb else 9))) * ~(np.linalg.norm(h - (V(.286, 0, .010) if not lb else V(.292, 0, -.008)), axis=1) < .02)
        s.pelos.append(pelo(nombre + '_p2', o2, v2, t2, int(n * .75), s.mats['cara'], largoK, dirK, s.col_cara, radio * .75, puntos=4, sem=sem + 1, dens=dens, rizo=.12, mechon=.2))
        fm = lambda p: np.maximum(man(p - O.astype('f4')), p[:, 2] - (O[2] + zcut - .003)); v3, n3, t3 = malla(fm, O + V(-.02, -.1, -.16), O + V(.30, .1, -.02), .004); W3 = np.zeros((len(v3), len(r.n)), 'f4'); W3[:, ix('mandibula')] = 1
        def cm(p, n): return np.where((n[:, 2] > .6)[:, None], V(.10, .02, .02), s.col_cara(p + V(.02, 0, .0), -n))
        o3 = objeto(nombre + '_mand', v3, t3, s.mats['piel'], col=cm(v3, n3), uvtri=True); vestir(o3, r.o, r.n, W3); s.pelos.append(pelo(nombre + '_p3', o3, v3, t3, n // 8, s.mats['cara'], lambda p, n: np.where(n[:, 2] > .6, .0005, Lg['cara'] * .6), lambda p, n: np.tile(V(-1, 0, -.3), (len(p), 1)), cm, radio * .7, puntos=4, sem=9))
        # ---- ojos, párpados, nariz, dientes, lengua
        def rig(o, h): W = np.zeros((len(o.data.vertices), len(r.n)), 'f4'); W[:, ix(h)] = 1; vestir(o, r.o, r.n, W); s.partes.append(o); return o
        s.rig1 = rig; u, vv = np.meshgrid(np.linspace(0, np.pi, 33), np.linspace(0, 2 * np.pi, 48, endpoint=False), indexing='ij'); sp = np.stack([np.cos(u), np.sin(u) * np.cos(vv), np.sin(u) * np.sin(vv)], -1).reshape(-1, 3); q = [[i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j] for i in range(32) for j in range(48)]
        an = np.degrees(np.arccos(np.clip(sp[:, 0], -1, 1))); co = np.where((an < (17 if not lb else 11))[:, None], V(.002, .002, .002), np.where((an < (52 if not lb else 44))[:, None], V(*ojo) * (.55 + .8 * ss(14, 44 if not lb else 40, an))[:, None], np.where((an < (57 if not lb else 50))[:, None], V(.01, .006, .004), V(.35, .28, .24) if lb else V(.13, .025, .02)))); mo = material(nombre + '_ojo', attr='col', rug=.05, capa=1)
        if brilla:
            b_ = mo.node_tree.nodes['Principled BSDF']; at = [k for k in mo.node_tree.nodes if k.type == 'ATTRIBUTE'][0]; mo.node_tree.links.new(at.outputs['Color'], b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value = brilla; s.brillo = b_.inputs['Emission Strength'], brilla
        s.mats['ojo'] = mo; mp = material(nombre + '_parp', dict(kangal=(.17, .118, .078), negro=(.012, .010, .009), gris=(.04, .035, .03))[color], rug=.7); mp2 = material(nombre + '_parpb', dict(kangal=(.15, .102, .068), negro=(.012, .010, .009), gris=(.04, .035, .03))[color], rug=.7); neg = material(nombre + '_nariz', (.008, .008, .009), rug=.32, bump=.35, bs=260)
        for l, sg in (('L', 1), ('R', -1)):
            c = O + eo * V(1, sg, 1); R = rz(sg * (12 if not lb else 20)) @ ry(-4); rig(objeto(nombre + '_ojo' + l, (sp * re) @ R.T + c, q, mo, col=co), 'cabeza')
            k = sp[:, 2] > -.02; ks = [f for f in q if all(k[i] for i in f)]; rig(objeto(nombre + '_parp' + l, (sp * re * 1.12) @ R.T + c, ks, mp), 'parp' + l); rig(objeto(nombre + '_parpb' + l, (sp * re * 1.10) @ (R @ ry(-146)).T + c, ks, mp2), 'cabeza')
        nc = O + (V(.284, 0, .012) if not lb else V(.292, 0, -.006)); k = 1.08 if not lb else .8
        fn = lambda p: smax(smin(elip(p, nc, (.021 * k, .031 * k, .021 * k)), elip(p, nc + V(-.004, 0, -.014 * k), (.018 * k, .016 * k, .018 * k)), .012), -np.minimum(elip(p, nc + V(.016 * k, .013 * k, -.002), (.012, .006, .006)), elip(p, nc + V(.016 * k, -.013 * k, -.002), (.012, .006, .006))), .004)
        v, _, t = malla(fn, nc - .045, nc + .045, .0016); rig(objeto(nombre + '_nariz', v, t, neg), 'cabeza')
        md = material(nombre + '_diente', (.75, .70, .58), rug=.25); xs = .235 if lb else .228; ya = .022 if lb else .030
        def cono(c, L, r0, inc):
            a_ = np.linspace(0, 2 * np.pi, 10, endpoint=False); vs = [np.c_[np.cos(a_) * r0 * (1 - f) ** .7 + inc * f * f, np.sin(a_) * r0 * (1 - f) ** .7, np.full(10, L * f)] + c for f in (0, .35, .7, .97)]; fs = [[i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j] for i in range(3) for j in range(10)]; return np.concatenate(vs), fs
        def junta(cs): vv_, ff = [], []; k_ = 0; [(vv_.append(v_), ff.extend([[i + sum(map(len, vv_[:-1])) for i in f_] for f_ in t_])) for v_, t_ in cs]; return np.concatenate(vv_), ff
        arr = [cono(O + V(xs, sg * ya, zcut + .004), -.019 if lb else -.018, .004 if lb else .0052, -.006) for sg in (1, -1)] + [cono(O + V(xs + .018, y, zcut + .003), -.009 if lb else -.005, .0035, 0) for y in np.linspace(-.015, .015, 5)] + [cono(O + V(xs - .03 - .016 * i, sg * (ya + .001 * i), zcut + .003), -.011, .006, 0) for sg in (1, -1) for i in range(4)]
        aba = [cono(O + V(xs + .012, sg * (ya - .005), zcut - .006), .021 if lb else .019, .005, -.004) for sg in (1, -1)] + [cono(O + V(xs + .02, y, zcut - .005), .008, .003, 0) for y in np.linspace(-.011, .011, 4)] + [cono(O + V(xs - .025 - .016 * i, sg * (ya - .003), zcut - .006), .010, .005, 0) for sg in (1, -1) for i in range(4)]
        rig(objeto(nombre + '_d1', *junta(arr), md), 'cabeza'); rig(objeto(nombre + '_d2', *junta(aba), md), 'mandibula')
        ml = material(nombre + '_lengua', (.45, .10, .10) if not lb else (.26, .075, .08), rug=.35, sss=.2); lc = O + V(xs - .055, 0, zcut - .005); v, _, t = malla(lambda p: elip(p, lc - V(.018 * lb, 0, .002 * lb), (.075 - .020 * lb, .02 if lb else .027, .008)), lc - .1, lc + .1, .003); rig(objeto(nombre + '_lengua', v, t, ml), 'mandibula')
        if collar: s._collar()
        s.L = {(h, l): np.linalg.norm(b[h + l] - a[h + l]) for h in ('brazo', 'ante', 'muslo', 'pierna') for l in 'LR'}
    def _collar(s):
        a, b = s.rig.a['cuello2'], s.rig.b['cuello2']; d = (b - a) / np.linalg.norm(b - a); c = a + (b - a) * .10; y = V(0, 1, 0); z = np.cross(d, y); an = np.linspace(0, 2 * np.pi, 64, endpoint=False); mt = material('collar', (.10, .055, .03), rug=.55, bump=.4, bs=90); acero = material('acero', (.62, .62, .64), rug=.28); acero.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1
        ra = np.linspace(.04, .20, 161); eje = np.cos(an)[:, None] * y + np.sin(an)[:, None] * z; q_ = (c + eje[:, None] * ra[None, :, None]).reshape(-1, 3).astype('f4')
        den = np.minimum(s.fb(q_), s.fc(q_)).reshape(64, -1) < 0; R0 = ra[np.array([np.nonzero(k)[0].max() if k.any() else 60 for k in den])]; ft = np.fft.rfft(R0); ft[4:] = 0; R0 = np.fft.irfft(ft, 64); s.rcol = R0; print('collar', R0.min().round(3), R0.max().round(3))   # se ajusta al contorno del cuello
        aro = lambda q, r: c + d * q + (R0 + r)[:, None] * eje; perf = [(-.019, .005), (-.019, .021), (.019, .018), (.019, .003)]; v = np.concatenate([aro(*p) for p in perf]); f = [[i * 64 + j, i * 64 + (j + 1) % 64, ((i + 1) % 4) * 64 + (j + 1) % 64, ((i + 1) % 4) * 64 + j] for i in range(4) for j in range(64)]; s.rig1(objeto('collar', v, f, mt, liso=False), 'cuello2')
        vs, fs = [], []; k = 0
        for i in range(15):
            for q in (0,):
                g = 2 * np.pi * (i + .5) / 15; e = np.cos(g) * y + np.sin(g) * z; e = e + d * (.18 if i % 2 else -.12); e /= np.linalg.norm(e); p0 = c + d * q + e * (np.interp(g, np.r_[an, 2 * np.pi], np.r_[R0, R0[0]]) + .015); u = np.cross(e, d); u /= np.linalg.norm(u); w = np.cross(e, u); A = np.linspace(0, 2 * np.pi, 10, endpoint=False)
                for L, r in ((0, .0075), (.006, .0075), (.007, .0042), (.062, .0034), (.084, .0004)): vs.append(p0 + e * L + r * (np.cos(A)[:, None] * u + np.sin(A)[:, None] * w))
                for m in range(4): fs += [[k + m * 10 + j, k + m * 10 + (j + 1) % 10, k + (m + 1) * 10 + (j + 1) % 10, k + (m + 1) * 10 + j] for j in range(10)]
                k += 50
        s.rig1(objeto('puas', np.concatenate(vs), fs, acero), 'cuello2')
    # ---------- color del pelo
    def col_cuerpo(s, p, n):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]; u = ruido(p, 9, 3)[:, None]; m = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]
        if s.color == 'kangal':
            c = np.tile(V(.56, .41, .255), (len(p), 1)); c = m(c, V(.20, .145, .10), ss(.58, .84, z + .06 * n[:, 2]) * ss(.33, .62, u[:, 0]) * .85); c = m(c, V(.27, .20, .14), ss(.52, .7, ruido(p, 26, 9)) * ss(.45, .6, z) * .6); c = m(c, V(.70, .585, .43), ss(.42, .2, z) * .8); c = m(c, V(.66, .55, .42), ss(-.1, -.8, n[:, 2]) * .7); c = m(c, V(.13, .09, .06), ss(-.74, -.82, x) * .85); return c * (.86 + .28 * u)
        if s.color == 'negro':
            c = np.tile(V(.016, .016, .019), (len(p), 1)); c = m(c, V(.045, .043, .045), ss(.55, .8, u[:, 0])); raya = np.exp(-((x - .13 - .10 * (.8 - z)) / .022) ** 2) * ss(.45, .6, z) * ss(.04, .09, np.abs(y)) * ss(.35, .6, u[:, 0]); c = m(c, V(.55, .55, .56), raya * .75)
            pe = np.exp(-(y / .075) ** 2 - ((z - .60) / .045) ** 2) * ss(.24, .30, x); return m(c, V(.85, .85, .86), np.clip(pe * 1.5, 0, 1))
        c = np.tile(V(.26, .235, .21), (len(p), 1)); c = m(c, V(.07, .065, .065), ss(.60, .84, z + .05 * n[:, 2]) * ss(.25, .6, u[:, 0])); c = m(c, V(.50, .46, .40), ss(.5, .3, z) * .8); c = m(c, V(.5, .46, .41), ss(-.1, -.8, n[:, 2]) * .8); return m(c, V(.03, .03, .03), ss(-.74, -.82, x)) * (.8 + .4 * u)
    def col_cara(s, p, n):
        h = p - s.O; x, y, z = h[:, 0], np.abs(h[:, 1]), h[:, 2]; u = ruido(p, 16, 4)[:, None]; m = lambda a, b, k: a * (1 - k[:, None]) + b * k[:, None]; c = s.col_cuerpo(p, n); boca = (n[:, 2] < -.55) & (z > s.zc - .036) & (z < s.zc + .012) & (x > .12) & (y < (.034 if not s.P['lobo'] else 9))
        if s.color == 'kangal':
            k = ss(.125, .20, x + .25 * np.maximum(-z, 0)); c = m(np.tile(V(.56, .415, .265), (len(p), 1)), V(.40, .29, .19), ss(.3, .7, u[:, 0]) * .4); c = m(c, V(.052, .035, .025), k)
            oj = np.exp(-(np.linalg.norm(np.c_[x, y, z] - s.eo, axis=1) / .031) ** 4); c = m(c, V(.17, .118, .078), np.clip(oj, 0, 1)); ce = np.exp(-((z - (.073 + .75 * (y - .049))) / .0085) ** 2) * ss(.010, .022, y) * ss(.082, .066, y) * ss(.05, .08, x); c = m(c, V(.075, .050, .036), ce * .9 * s.ceno)
            son = np.exp(-((z - (s.zc + .004 - 2.5 * np.maximum(.150 - x, 0) ** 1.5)) / .0035) ** 2) * ss(.085, .10, x) * ss(.17, .14, x) * (y > .03); c = m(c, V(.02, .012, .010), son); c = m(c, V(.035, .024, .019), ss(.092, .112, y) * ss(-.09, -.06, z))
        elif s.color == 'negro': c = c * .8
        else:
            c = m(c, V(.55, .50, .43), ss(-.0, -.04, z) * ss(-.02, .05, x)); c = m(c, V(.08, .07, .065), np.exp(-(y / .02) ** 2) * ss(.0, .1, x) * (z > -.01)); c = m(c, V(.02, .018, .017), np.exp(-(np.linalg.norm(np.c_[x, y, z] - s.eo, axis=1) / .024) ** 2))
        return np.where(boca[:, None], V(.05, .012, .012), c)
    # ---------- posturas. Todo en el marco del animal (x adelante); F lo lleva al mundo
    def reposo(s):
        a = s.rig.a; P = s.P; r = dict(pos=V(P['pel'][0], 0, P['pel'][1]), giro=V(0, 0, 0), lomo=V(0, 0), pecho=V(0, 0), cuello=V(45 if not P['lobo'] else 28, 0), cabeza=V(0, 0, 0), boca=0., orejas=0., parp=0., cola=V(0, 0, 0, 0) if P['lobo'] else V(40, 25, 30, 35), colaY=0., pies={}, carga={}, vuelo={}, aire=1., fiero=0. if P['lobo'] else 1.)
        for l in 'LR': r['pies']['mano' + l] = (a['dedo' + l].copy(), 0., 0.); r['pies']['meta' + l] = (a['pie' + l].copy(), 0., 0.); r['carga'].update({'mano' + l: .55, 'meta' + l: .55}); r['vuelo'].update({'mano' + l: 0., 'meta' + l: 0.})
        return r
    def matrices(s, p, F=None):
        a, b = s.rig.a, s.rig.b; M = {}; r = lambda g: rz(g[2]) @ ry(-g[0]) @ rx(g[1]); R = r(p['giro']); M['pelvis'] = M4(R, p['pos'], a['pelvis']); hij = lambda pa, h, R: M.__setitem__(h, M4(R, ap(M[pa], a[h]), a[h]))
        hij('pelvis', 'lomo', M['pelvis'][:3, :3] @ rz(p['lomo'][1]) @ ry(-p['lomo'][0])); hij('lomo', 'pecho', M['lomo'][:3, :3] @ rz(p['pecho'][1]) @ ry(-p['pecho'][0]))
        nz = 45 if not s.P['lobo'] else 28; rol = p['giro'][1]; Rc = rz(p['cuello'][1]) @ ry(-(p['cuello'][0] - nz)) @ rx(p.get('rolc', rol)); Rp = M['pecho'][:3, :3]; U, _, Vt = np.linalg.svd(Rc + Rp); hij('pecho', 'cuello1', U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt); hij('cuello1', 'cuello2', Rc)
        c = p['cabeza']; hij('cuello2', 'cabeza', rz(c[1]) @ ry(-c[0]) @ rx(c[2])); Rk = M['cabeza'][:3, :3]; hij('cabeza', 'mandibula', Rk @ ry(p['boca']))
        for l, sg in (('L', 1), ('R', -1)): hij('cabeza', 'oreja' + l, Rk @ (rz(sg * p['orejas'] * .7) @ ry(-p['orejas']) if s.P['lobo'] else rx(sg * p['orejas']))); hij('cabeza', 'parp' + l, Rk @ rz(sg * 22) @ rx(sg * 20 * p['fiero']) @ ry(-85 + 118 * max(p['parp'], s.caido + .12 * p['fiero'])) @ rz(-sg * 22))
        k = M['pelvis'][:3, :3]; pa = 'pelvis'
        for i in range(4): k = k @ rz(np.ravel(p['colaY'])[min(i, np.size(p['colaY']) - 1)] * (.6 + .3 * i)) @ ry(-p['cola'][i]); hij(pa, f'cola{i + 1}', k); pa = f'cola{i + 1}'
        for l, sg in (('L', 1), ('R', -1)):
            for (h1, h2, h3, h4, pa, pol) in (('brazo', 'ante', 'mano', 'dedo', 'pecho', -1), ('muslo', 'pierna', 'meta', 'pie', 'pelvis', 1)):
                B, pi, cu = p['pies'][h3 + l]; Rb = M[pa][:3, :3]; lat = Rb @ V(0, 1, 0); yaw = p.get('pyaw', {}).get(h3 + l, 0); Rf = p.get('Rpie', np.eye(3)) @ rz(yaw); S = ap(M[pa], a[h1 + l])
                if pol < 0:   # el omóplato gira y sube con el peso; el hombro va detrás
                    es = 'escap' + l; e0 = a[es]; pv = e0 + (a[h1 + l] - e0) * .36; q = Rb.T @ (B - S); th = np.clip(.50 * np.degrees(np.arctan2(q[0] + .055, max(-q[2], .12))), -15, 17); ca = p['carga'][h3 + l] - .5
                    M[es] = M4(Rb @ ry(-th) @ rx(-sg * 3 * ca), ap(M[pa], pv + V(0, sg * .004 * ca, .026 * ca)), pv); S = ap(M[es], a[h1 + l])
                Rm = Rf @ ry(pi); W = B + Rm @ (a[h3 + l] - b[h3 + l]); E, W = ik(S, W, s.L[(h1, l)], s.L[(h2, l)], Rb @ V(pol, p.get('abre', 0) * sg, 0)); M[h1 + l] = M4(gira(b[h1 + l] - a[h1 + l], V(0, 1, 0), E - S, lat), S, a[h1 + l]); M[h2 + l] = M4(gira(b[h2 + l] - a[h2 + l], V(0, 1, 0), W - E, lat), E, a[h2 + l]); M[h3 + l] = M4(Rm, W, a[h3 + l]); M[h4 + l] = M4(Rf @ ry(cu), ap(M[h3 + l], a[h4 + l]), a[h4 + l])
        if F is not None: M = {h: F @ m for h, m in M.items()}
        return M
    def poner(s, p, F, f):
        e = s.P['altura']; s.rig.o.scale = (e, e, e); G = np.array(F, 'f8'); G[:3, 3] = G[:3, 3] / e   # el tamaño va en el objeto; huesos y músculos trabajan a escala 1
        M = s.matrices(p, G); s.rig.poner(M, f); s.mus.poner(M, p, f); E = np.diag([e, e, e, 1.]); s.M = {h: E @ m for h, m in M.items()}; s.fz = p['fiero']; s._ojos(f); return s.M
    def _ojos(s, f):
        """los ojos del perro arden cuando pelea y se apagan con el niño"""
        if hasattr(s, 'brillo') and not s.P['lobo']: q, b = s.brillo; q.default_value = b * (.10 + .90 * s.fz); q.keyframe_insert('default_value', frame=f)
def marco(x, y, z, yaw): M = np.eye(4); M[:3, :3] = rz(yaw); M[:3, 3] = (x, y, z); return M
def paso(fa, duty, zanc, alto, curl=55):
    """fase 0..1 de una pata: (dx, dz, giro del pie, dedos)"""
    fa = fa % 1
    if fa < duty: u = fa / duty; return zanc * duty * (.5 - u), 0., 38 * ss(.6, 1, u), 0.
    u = (fa - duty) / (1 - duty); return zanc * duty * (-.5 + ss(0, 1, u)), alto * np.sin(np.pi * u ** .8), 38 + (curl - 38) * ss(0, .35, u) - curl * ss(.45, 1, u), 60 * np.sin(np.pi * min(u * 1.3, 1))
def ciclo(x, y):
    """curva suave que se repite cada vuelta"""
    x, y = np.array(x, 'f8'), np.array(y, 'f8'); return PchipInterpolator(np.r_[x[-3:] - 1, x, x[:3] + 1], np.r_[y[-3:], y, y[:3]])
_C = {}
def pata(fa, duty, zanc, alto, del_, doblez=1.):
    """fase 0..1 (0 = pisa). Devuelve (dx, dz, giro del metacarpo, dedos, carga, vuelo). Apoya plana, rueda sobre los dedos,
    se recoge deprisa, se estira y vuelve a pisar yendo ya hacia atrás a la velocidad del suelo"""
    k = (duty, del_, doblez)
    if k not in _C:
        S_ = lambda u: u * duty; W = lambda u: duty + u * (1 - duty); q = doblez
        x = [S_(.02), S_(.12), S_(.4), S_(.68), S_(.90), W(.0), W(.14), W(.30), W(.48), W(.68), W(.86), W(.96)]
        gi = ([-15, -12, -5, 5, 22, 40, 74 * q, 98 * q, 80 * q, 30, -8, -16] if del_ else [-13, -11, -6, 3, 17, 34, 52 * q, 62 * q, 46 * q, 14, -9, -14])
        cu = ([-3, 0, 0, 0, 5, 26, 72 * q, 104 * q, 92 * q, 38, -10, -13] if del_ else [-3, 0, 0, 0, 5, 28, 58 * q, 74 * q, 54 * q, 14, -12, -12])
        dz = ([0, 0, 0, 0, .008, .030, .60, .97, .93, .46, .10, .02] if del_ else [0, 0, 0, 0, .009, .032, .55, .93, 1.0, .56, .13, .02])
        _C[k] = [ciclo(x, y) for y in (gi, cu, dz)]
    fa = fa % 1; gi, cu, dz = (float(c(fa)) for c in _C[k]); z = dz * (alto if fa > duty else 1.) + (0 if fa <= duty else .031 * (1 - alto) * max(0, 1 - (fa - duty) / (1 - duty) * 6)); R = zanc * duty
    if fa < duty: u = fa / duty; ca = np.sin(np.pi * u) ** .55 * (1 + .30 * np.exp(-((u - .16) / .10) ** 2)); return R * (.5 - u), z, gi, cu, ca, 0.
    u = (fa - duty) / (1 - duty); m = -zanc * (1 - duty) / R; h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return R * (-.5 * h00 + m * .8 * h10 + .5 * h01 + m * .8 * h11), z, gi, cu, 0., np.sin(np.pi * u)
def patas(p, fa, lista, duty, zanc, alto, junta=.0, doblez=1., tras=1.):
    """pone las cuatro patas; junta = cuánto se acercan las huellas a la línea del centro; tras = cuánto se recogen las de atrás"""
    p['carga'], p['vuelo'] = {}, {}
    for h, f, ad in lista:
        d = h[1] == 'a'; sg = 1 if h[-1] == 'L' else -1; dx, dz, gi, cu, ca, vu = pata(fa + f, duty, zanc, alto * (1. if d else .82 * tras), d, doblez * (1. if d else tras)); B = p['pies'][h][0]
        p['pies'][h] = (B + V(dx + ad, -sg * junta * (1 - .55 * vu), dz), gi, cu); p['carga'][h] = float(ca); p['vuelo'][h] = float(vu)
    return p
def andar(an, t, T=1.0, zanc=.80, alto=.10, baja=0.):
    """paso de cuatro tiempos en secuencia lateral, como perros y lobos: trasera izquierda, delantera izquierda, trasera
    derecha, delantera derecha. Avanza zanc/T por segundo"""
    p = an.reposo(); fa = t / T; w = 2 * np.pi * fa; D = .64; r = zanc / .75; fd = -.21; C = lambda f0, n=1: np.cos(n * (w - 2 * np.pi * f0))   # C = 1 en la fase f0
    ma, md = D / 2, D / 2 - fd                                     # a mitad de su apoyo la pata está vertical y el cuerpo, en lo más alto
    zp, zp2 = .013 * r * C(ma, 2), .015 * r * C(md, 2)             # caderas y cruz suben y bajan a destiempo
    p['pos'] = p['pos'] + V(.008 * C(ma + .12, 2), .016 * C(ma), -.003 - .020 * max(r - .8, 0) - baja + zp)
    p['giro'] = V(np.degrees(np.arctan2(zp2 - zp, .5)) - .7, 4.2 * C(ma + .03) * r, -5.0 * C(-.02) * r)    # la cadera cae del lado que va por el aire y adelanta esa pata
    p['lomo'] = V(1.0 * C(ma - .1, 2), 5.5 * C(.05) * r); p['pecho'] = V(.8 * C(md - .1, 2), 4.5 * C(.16) * r)   # el lomo serpentea y la cruz gira al revés que la cadera
    p['cuello'] = p['cuello'] + V(-3.2 * C(md + .07, 2) * r, -2.0 * C(.20)); p['cabeza'] = V(2.0 * C(md + .15, 2) * r, 1.2 * C(.26), 0)
    p['rolc'] = -1.5 * C(md); p['orejas'] = p['orejas'] + 3 * C(md + .18, 2)
    p['cola'] = p['cola'] * .35 + V(8, 0, -4, -6) + V(*[1.5 * C(ma + .1 + .06 * i, 2) for i in range(4)]); p['colaY'] = V(*[8 * C(.02 + .09 * i) for i in range(4)])
    return patas(p, fa, (('metaL', 0, 0), ('manoL', fd, .012), ('metaR', .5, 0), ('manoR', .5 + fd, .012)), D, zanc, alto, .030, .88, .70)
def galope(an, t, T=.46, zanc=2.5, fuerza=1.):
    p = an.reposo(); fa = t / T; w = 2 * np.pi * fa; c = np.cos(w - .25)  # c=1: recogido, con las traseras adelantadas
    p['pos'] = p['pos'] + V(.03 * c, 0, -.050 - .022 * np.sin(w - .1)); p['giro'] = V((4.5 * np.sin(w - .45) + 10.5 * c - 2.6) * fuerza, 2.5 * np.sin(w), 0); p['lomo'] = V(-15 * c + 3, 2 * np.sin(w)) * fuerza; p['pecho'] = V(-8 * c + 2, 0) * fuerza; p['cuello'] = V(30 + 7 * np.sin(w + .4), 0); p['cabeza'] = V(-3 + 4 * np.sin(w + .2), 0, 0); p['orejas'] = 25 + 18 * np.sin(w + 1.6); p['boca'] = 13 + 4 * np.sin(w); p['cola'] = V(42 + 10 * np.sin(w), 18 * np.sin(w - .7), 14 * np.sin(w - 1.3), 14 * np.sin(w - 1.9))
    return patas(p, fa, (('metaL', .0, .035), ('metaR', -.09, .035), ('manoL', -.47, .0), ('manoR', -.60, .0)), .25, zanc * .8, .25, .035, 1.05)
