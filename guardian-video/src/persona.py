"""El niño y, estirando las mismas piezas, su papá."""
from animal import *
class Persona:
    def __init__(s, nombre, adulto=False, abrigo=(.50, .022, .018), bufanda=(.62, .33, .05), pant=(.035, .05, .09), pelo_c=(.055, .028, .014), res=.006, nieve=.35):
        s.ad = adulto
        def w(p):
            p = np.array(p, 'f8'); one = p.ndim == 1; p = np.atleast_2d(p)
            if adulto:
                z = p[:, 2]; k = ss(.74, .82, z); e = 1.5 * (1 - k) + 1.10 * k; zz = np.interp(z, [-1, 0, .46, .79, 1.79], [-1.9, 0, .90, 1.47, 1.47 + 1.10]); p = np.c_[p[:, 0] * e, p[:, 1] * e, zz]
            return p[0] if one else p
        s.w = w; H = [('pelvis', None, (0, 0, .47), (0, 0, .56)), ('vientre', 'pelvis', (0, 0, .56), (0, 0, .66)), ('pecho', 'vientre', (0, 0, .66), (0, 0, .79)), ('cabeza', 'pecho', (0, 0, .79), (0, 0, .95))]
        for l, g in (('L', 1), ('R', -1)):
            H += [('brazo' + l, 'pecho', (0, g * .115, .725), (0, g * .215, .625)), ('ante' + l, 'brazo' + l, (0, g * .215, .625), (.02, g * .315, .53)), ('mano' + l, 'ante' + l, (.02, g * .315, .53), (.03, g * .370, .47)), ('muslo' + l, 'pelvis', (0, g * .062, .46), (.012, g * .066, .27)), ('pierna' + l, 'muslo' + l, (.012, g * .066, .27), (0, g * .068, .075)), ('pie' + l, 'pierna' + l, (0, g * .068, .075), (.09, g * .072, .03)), ('parp' + l, 'cabeza', (.092, g * .047, .945), (.12, g * .047, .945)), ('ceja' + l, 'cabeza', (.118, g * .047, .992), (.14, g * .047, .992))]
        s.rig = Rig(nombre, [(h, p, tuple(w(a)), tuple(w(b))) for h, p, a, b in H]); r = s.rig; a = {h[0]: V(*h[2]) for h in H}; b = {h[0]: V(*h[3]) for h in H}; ix = r.n.index
        E = lambda c, rr, R=None: (lambda p: elip(p, c, rr, R)); K = lambda p0, p1, r0, r1: (lambda p: caps(p, p0, p1, r0, r1)); LR = (('L', 1), ('R', -1))
        def une(pz, k):
            def f(p):
                d = None
                for _, g in pz: x = g(p); d = x if d is None else smin(d, x, k)
                return d
            return f
        def pieza(nom, pz, f, lo, hi, mat, rs=res, W=None, col=None, uvt=False, k=.02):
            v, n, t = malla(f, lo, hi, rs); P = pesos(v, pz, r.n, k) if W is None else W(v); o = objeto(nombre + '_' + nom, w(v), t, mat, uvtri=uvt, col=None if col is None else col(v, n)); vestir(o, r.o, r.n, P); return o, v, n, t
        s.m_abrigo = material(nombre + '_abrigo', abrigo, rug=.62, bump=.25, bs=70, nieve=nieve); mp, mb, mg, mbu = material(nombre + '_pant', pant, rug=.85, bump=.3, bs=200, nieve=nieve * .6), material(nombre + '_bota', (.09, .045, .02), rug=.5, bump=.2, nieve=nieve), material(nombre + '_guante', bufanda, rug=.95, bump=.8, bs=160), material(nombre + '_bufanda', bufanda, rug=.95, bump=.9, bs=130, nieve=nieve * .8)
        # abrigo con capucha
        tor = [('pecho', E((0, 0, .69), (.118, .135, .115))), ('vientre', E((.005, 0, .60), (.132, .145, .12))), ('pelvis', E((0, 0, .50), (.142, .152, .12)))]; br = []
        for l, g in LR: br += [('brazo' + l, K(a['brazo' + l], b['brazo' + l], .062, .056)), ('ante' + l, K(a['ante' + l], b['ante' + l] , .056, .05))]
        cap = ('cabeza', lambda p: smax(smax(elip(p, (-.018, 0, .955), (.165, .165, .178)), -elip(p, (.05, 0, .945), (.165, .128, .150)), .012), -elip(p, (.0, 0, .945), (.142, .142, .155)), .008))
        acol = lambda d, p: d - .007 * np.abs(np.sin(p[:, 2] * 44)) ** .7 * (p[:, 2] < .76) * (p[:, 2] > .42)
        def fab(p): t_ = smax(une(tor, .05)(p), .43 - p[:, 2], .012); m = une(br, .02)(p); return smin(acol(smin(t_, m, .018), p), cap[1](p), .03)
        pz = tor + br + [cap]; pieza('abrigo', pz, fab, (-.22, -.40, .38), (.22, .40, 1.16), s.m_abrigo)
        s.aro = []; an = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        c = np.c_[.098 - .05 * np.abs(np.sin(an)) ** 2, .134 * np.cos(an), .945 + .157 * np.sin(an)]; tg = np.roll(c, -1, 0) - np.roll(c, 1, 0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); rad = c - V(0, 0, .945); rad[:, 0] = 0; rad /= np.linalg.norm(rad, axis=1, keepdims=True); bi = np.cross(tg, rad); th = np.linspace(0, 2 * np.pi, 8, endpoint=False); v = (c[:, None] + .013 * (np.cos(th)[None, :, None] * rad[:, None] + np.sin(th)[None, :, None] * bi[:, None])).reshape(-1, 3); t = np.array([q for i in range(72) for j in range(8) for q in ([i * 8 + j, (i + 1) % 72 * 8 + j, (i + 1) % 72 * 8 + (j + 1) % 8], [i * 8 + j, (i + 1) % 72 * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8])])
        fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); 
        if (np.einsum('ij,ij->i', fn, v[t[:, 0]] - np.repeat(c, 8, 0)[t[:, 0]]) < 0).mean() > .5: t = t[:, ::-1]
        mpl = mat_pelo(nombre + '_ribete', nieve=.25, brillo=.2); W1 = lambda h: (lambda v: np.eye(len(r.n), dtype='f4')[[ix(h)] * len(v)]); vw = w(v); o = objeto(nombre + '_aro', vw, t, material(nombre + '_aro', (.4, .33, .25)), uvtri=True); vestir(o, r.o, r.n, W1('cabeza')(v)); cen = w(V(.05, 0, .945))
        pelo(nombre + '_ribete', o, vw, t, 9000, mpl, lambda p, n: np.full(len(p), .034), lambda p, n: (p - cen) * V(.0, 1, 1) + V(.05, 0, 0), lambda p, n: np.tile(V(.62, .52, .40), (len(p), 1)) * (.7 + .5 * ruido(p, 30, 2)[:, None]), .0008, sem=4, rizo=.28, mechon=.5)
        # pantalón, botas, manoplas, bufanda
        pi = [('pelvis', E((0, 0, .47), (.10, .115, .07)))]; bo = []; gu = []
        for l, g in LR:
            pi += [('muslo' + l, K(a['muslo' + l], b['muslo' + l], .068, .055)), ('pierna' + l, K(a['pierna' + l], b['pierna' + l] + V(0, 0, .06), .055, .05))]; an_ = a['pie' + l]; bo += [('pierna' + l, K(an_ + V(0, 0, .11), an_ + V(0, 0, .02), .052, .05)), ('pie' + l, E(an_ + V(.035, 0, -.035), (.088, .048, .042)))]
            h0, h1 = a['mano' + l], b['mano' + l]; gu += [('mano' + l, K(h0 - (h1 - h0) * .15, h0 + (h1 - h0) * .25, .036, .034)), ('mano' + l, E((h0 + h1) / 2 + V(.004, 0, 0), (.034, .036, .036))), ('mano' + l, K(h0 + V(.020, g * .01, -.010), h0 + V(.050, g * .024, -.024), .014, .012))]
        pieza('pant', pi, une(pi, .02), (-.2, -.2, .08), (.2, .2, .60), mp); fb = une(bo, .02); pieza('botas', bo, lambda p: np.maximum(fb(p), np.abs(p[:, 1]) * -1 + .004), (-.15, -.2, -.01), (.2, .2, .27), mb); pieza('guantes', gu, une(gu, .012), (-.1, -.46, .38), (.16, .46, .60), mg, rs=.005)
        bf = lambda p: smin(smin(elip(np.c_[np.abs(np.hypot(p[:, 0] * .95, p[:, 1]) - .092), p[:, 2] * 1., p[:, 1] * 0], (0, .800, 0), (.034, .034, 1)), elip(np.c_[np.abs(np.hypot((p[:, 0] - .01) * .95, p[:, 1]) - .088), p[:, 2] - .15 * p[:, 1], p[:, 1] * 0], (0, .835, 0), (.028, .026, 1)), .006), caja(p, (.128, .045, .70), (.013, .032, .09), .0125, ry(8) @ rx(5)), .01)
        def Wb(v): P = np.zeros((len(v), len(r.n)), 'f4'); k = ss(.80, .86, v[:, 2]); P[:, ix('cabeza')] = k * .7; P[:, ix('pecho')] = 1 - k * .7; return P
        pieza('bufanda', None, bf, (-.16, -.16, .58), (.2, .16, .90), mbu, rs=.0045, W=Wb)
        # cabeza
        eo = V(.082, .046, .944); re = .034 if not adulto else .027
        def cab(p):
            q = np.c_[p[:, 0], np.abs(p[:, 1]), p[:, 2]].astype('f4'); d = elip(p, (.005, 0, .952), (.120, .122, .132)); d = smin(d, elip(q, (.066, .046, .902), (.052, .046, .042)), .03); d = smin(d, elip(p, (.072, 0, .862), (.040, .042, .030)), .035)
            d = smax(d, -elip(q, eo + V(.030, .004, 0), (.018, .034, .029)), .02); d = smin(d, elip(q, eo + V(.012, 0, .044), (.028, .036, .012)), .02); d = smin(d, elip(p, (.132, 0, .916), (.018, .0165, .0145)), .014); d = smin(d, caps(p, (.112, 0, .95), (.128, 0, .922), .010, .011), .015); return smin(d, caps(p, (-.01, 0, .78), (0, 0, .86), .05, .055), .03)
        def cc(v, n):
            c = np.tile(V(.66, .39, .27), (len(v), 1)); y = np.abs(v[:, 1]); k = np.exp(-(np.linalg.norm(np.c_[v[:, 0], y, v[:, 2]] - V(.10, .060, .902), axis=1) / .030) ** 2) * .75; k = np.maximum(k, np.exp(-(np.linalg.norm(v - V(.145, 0, .915), axis=1) / .02) ** 2) * .85); c = c * (1 - k[:, None]) + V(.72, .20, .14) * k[:, None]
            if adulto: k = (ss(.905, .885, v[:, 2]) * ss(.0, .05, v[:, 0]))[:, None]; c = c * (1 - k) + V(.09, .05, .03) * k
            return c
        mpi = material(nombre + '_piel', attr='col', rug=.48, sss=.25, spec=.35); oc, vc, nc, tc = pieza('cara', None, cab, (-.16, -.16, .75), (.17, .16, 1.11), mpi, rs=.0035, W=W1('cabeza'), col=cc, uvt=True); s.cab = cab
        cw_ = 1.1 if adulto else 1; mh = mat_pelo(nombre + '_melena', brillo=.5); vv = w(vc); cw = w(V(0, 0, .95)); zf = w(V(0, 0, 1.012))[2]; dn = lambda p: (p[:, 2] > zf + .0 - .25 * np.maximum(np.abs(p[:, 1]) - .06, 0)) * (p[:, 0] > .035 * cw_) * 1.
        pelo(nombre + '_flequillo', oc, vv, tc, 7000, mh, lambda p, n: np.full(len(p), .040), lambda p, n: np.c_[np.full(len(p), .5), .5 + p[:, 1] * 6, np.full(len(p), -.5)], lambda p, n: np.tile(V(*pelo_c), (len(p), 1)), .0010, sem=7, dens=dn, mechon=.75, rizo=.10, nmech=170, puntos=6)
        # ojos, párpados, cejas, bocas
        u, q_ = np.meshgrid(np.linspace(0, np.pi, 41), np.linspace(0, 2 * np.pi, 56, endpoint=False), indexing='ij'); sp = np.stack([np.cos(u), np.sin(u) * np.cos(q_), np.sin(u) * np.sin(q_)], -1).reshape(-1, 3); q = [[i * 56 + j, i * 56 + (j + 1) % 56, (i + 1) * 56 + (j + 1) % 56, (i + 1) * 56 + j] for i in range(40) for j in range(56)]
        g_ = np.degrees(np.arccos(np.clip(sp[:, 0], -1, 1))); co = np.where((g_ < 22)[:, None], V(.003, .002, .002), np.where((g_ < 40)[:, None], V(.20, .085, .03) * (.35 + 1.2 * ss(20, 39, g_))[:, None], np.where((g_ < 43)[:, None], V(.03, .015, .01), V(.80, .78, .76)))); mo = material(nombre + '_ojo', attr='col', rug=.04, capa=1); s.ojos = []
        def rg(o, h): vestir(o, r.o, r.n, W1(h)(o.data.vertices)); return o
        k = sp[:, 2] > -.02; ks = [f for f in q if all(k[i] for i in f)]; mps = material(nombre + '_parp', (.62, .34, .235), rug=.5); mce = material(nombre + '_ceja', pelo_c, rug=.8); ks_ = 1.10 if adulto else 1.
        for l, g in LR:
            c = w(eo * V(1, g, 1)); R = rz(g * 9); o = rg(objeto(nombre + '_ojo' + l, (sp * re * ks_) @ R.T + c, q, mo, col=co), 'cabeza'); s.ojos.append(o); rg(objeto(nombre + '_parp' + l, (sp * re * ks_ * 1.07) @ R.T + c, ks, mps), 'parp' + l); rg(objeto(nombre + '_parpb' + l, (sp * re * ks_ * 1.05) @ (R @ ry(-140)).T + c, ks, mps), 'cabeza')
            f = lambda p: smin(caps(p, (.118, g * .020, .990), (.120, g * .046, .999), .0045, .0055), caps(p, (.120, g * .046, .999), (.098, g * .074, .990), .0055, .003), .004); vx, _, tx = malla(f, (.06, min(g * .01, g * .09), .97), (.14, max(g * .01, g * .09), 1.02), .002); rg(objeto(nombre + '_ceja' + l, w(vx), tx, mce), 'ceja' + l)
        def sup(y, z):
            lo, hi = np.zeros(len(y)), np.full(len(y), .2)
            for _ in range(24): m = (lo + hi) / 2; dd = cab(np.c_[m, y, z].astype('f4')); lo, hi = np.where(dd < 0, m, lo), np.where(dd < 0, hi, m)
            return lo
        s.bocas = {}; mbo = material(nombre + '_boca', (.30, .075, .055), rug=.6); mos = material(nombre + '_bocad', (.05, .008, .008), rug=.5)
        for nom, an_c, cur, al in (('seria', .020, -.002, .0022), ('triste', .021, -.007, .0024), ('sonrisa', .026, .008, .0024), ('abierta', .017, -.003, .013)):
            x_ = np.linspace(-1, 1, 25); T = np.linspace(-1, 1, 7); Y, Tt = np.meshgrid(x_, T, indexing='ij'); yy = Y * an_c; zz = .886 + cur * Y ** 2 - cur * .4 + Tt * al * np.sqrt(np.clip(1 - Y ** 2, 0, 1)); xx = sup(yy.ravel(), zz.ravel()) + .0012; vb = np.c_[xx, yy.ravel(), zz.ravel()]; fb_ = [[i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1] for i in range(24) for j in range(6)]; s.bocas[nom] = rg(objeto(nombre + '_b_' + nom, w(vb), fb_, mos if nom == 'abierta' else mbo), 'cabeza')
        s.boca('seria'); a, b = r.a, r.b; s.L = {(h, l): np.linalg.norm(b[h + l] - a[h + l]) for h in ('brazo', 'ante', 'muslo', 'pierna') for l in 'LR'}
    def boca(s, n):
        for k, o in s.bocas.items(): o.hide_render = k != n
    def reposo(s):
        a = s.rig.a; g = {'L': 1, 'R': -1}; return dict(pos=a['pelvis'].copy(), giro=V(0, 0, 0), vientre=V(0, 0, 0), pecho=V(0, 0, 0), cabeza=V(0, 0, 0), parp=.42 if s.ad else .36, ceja=0., manos={l: (s.w(V(.045, g[l] * .205, .475)), V(-.6, .5 * g[l], -.4)) for l in 'LR'}, pies={l: (a['pie' + l].copy(), 0., V(1, .05 * g[l], 0)) for l in 'LR'})
    def matrices(s, p, F=None):
        a, b = s.rig.a, s.rig.b; r = lambda g: rz(g[2]) @ ry(-g[0]) @ rx(g[1]); M = {'pelvis': M4(r(p['giro']), p['pos'], a['pelvis'])}; hij = lambda pa, h, R: M.__setitem__(h, M4(R, ap(M[pa], a[h]), a[h])); R = lambda h: M[h][:3, :3]
        hij('pelvis', 'vientre', R('pelvis') @ r(p['vientre'])); hij('vientre', 'pecho', R('vientre') @ r(p['pecho'])); hij('pecho', 'cabeza', r(p['cabeza']))
        for l, g in (('L', 1), ('R', -1)):
            hij('cabeza', 'parp' + l, R('cabeza') @ rz(g * 9) @ ry(-78 + 104 * p['parp']) @ rz(-g * 9)); hij('cabeza', 'ceja' + l, R('cabeza') @ rx(-g * p['ceja'])); M['ceja' + l][:3, 3] += R('cabeza') @ V(0, 0, p.get('sube', 0))
            for h1, h2, h3, pa, (T, *ex), sg in (('brazo', 'ante', 'mano', 'pecho', p['manos'][l], -1), ('muslo', 'pierna', 'pie', 'pelvis', p['pies'][l], 1)):
                T = np.asarray(T); S = ap(M[pa], a[h1 + l]); pol = R('pelvis') @ (ex[0] if sg < 0 else ex[1]); E, W = ik(S, T, s.L[(h1, l)], s.L[(h2, l)], pol); lat = R(pa) @ V(0, 1, 0) if sg > 0 else np.cross(E - S, W - E + V(1e-4, 0, 0)); lat = lat if sg > 0 else (lat if lat @ (R(pa) @ V(0, -1, 0)) > 0 else -lat) * -1
                lat = R(pa) @ V(0, 1, 0) if np.linalg.norm(lat) < 1e-3 or sg > 0 else lat / np.linalg.norm(lat); d1, d2 = E - S, W - E
                if abs(lat @ d1) / np.linalg.norm(d1) > .9: lat = R(pa) @ V(1, 0, 0)
                M[h1 + l] = M4(gira(b[h1 + l] - a[h1 + l], V(0, 1, 0), d1, lat), S, a[h1 + l]); M[h2 + l] = M4(gira(b[h2 + l] - a[h2 + l], V(0, 1, 0), d2, lat), E, a[h2 + l])
                M[h3 + l] = M4(R(h2 + l) if sg < 0 else rz(p['giro'][2]) @ ry(ex[0]), W, a[h3 + l])
        if F is not None: M = {h: F @ m for h, m in M.items()}
        return M
    def poner(s, p, F, f): M = s.matrices(p, F); s.rig.poner(M, f); s.M = M; return M
def caminar(pe, t, T=.8, zanc=.62, encoge=0.):
    """andar cansado en la nieve; avanza zanc/T por segundo"""
    p = pe.reposo(); w = 2 * np.pi * t / T; k = 1.55 if pe.ad else 1.; p['pos'] = p['pos'] + V(0, .012 * np.sin(w), -.008 + .008 * np.cos(2 * w)) * k; p['giro'] = V(-8, 2 * np.sin(w), 5 * np.sin(w)); p['pecho'] = V(-5, 0, -8 * np.sin(w)); p['cabeza'] = V(-6 + 2 * np.sin(2 * w), 3 * np.sin(w), 0)
    for l, f, g in (('L', 0, 1), ('R', .5, -1)):
        dx, dz, gi, _ = paso(t / T + f, .6, zanc, .09 * k, 45); A, _, po = p['pies'][l]; p['pies'][l] = (A + V(dx, 0, dz + .05 * k * np.sin(np.radians(min(gi, 40))) * .8), gi, po); H, q = p['manos'][l]; sw = np.sin(w + (np.pi if g < 0 else 0)); p['manos'][l] = (H + V(.10 * sw * (1 - encoge), 0, .02) * k, q)
        if encoge: H = p['manos'][l][0]; Z = pe.rig.a['pecho'] + V(.165, g * .055, -.02 + .006 * np.sin(4 * w)) * V(k, k, 1); p['manos'][l] = (H * (1 - encoge) + Z * encoge, V(-.3, .8 * g, -.6))
    return p
def sentado(pe, t=0, tir=1.):
    """encogido, abrazándose las rodillas"""
    p = pe.reposo(); y = .0025 * np.sin(2 * np.pi * 7 * t) * tir; p['pos'] = V(-.05, y, .135); p['giro'] = V(8, 0, 0); p['vientre'] = V(-16, 0, 0); p['pecho'] = V(-14, 0, 0); p['cabeza'] = V(-4, 0, 0)
    for l, g in (('L', 1), ('R', -1)): p['pies'][l] = (V(.205, .075 * g, .075), 0, V(.5, .12 * g, 1)); p['manos'][l] = (V(.235, .035 * g, .235 + .02 * (g > 0)), V(.1, .9 * g, -.3))
    return p
