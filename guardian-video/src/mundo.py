"""Nieve, pinos, cabaña y luces."""
from persona import *
from mathutils import Vector
def limpia(): bpy.ops.wm.read_factory_settings(use_empty=True)
def altura(x, y):
    p = np.stack([x, y, 0 * x], -1); r = np.hypot(x, y); return (ruido(p, .9, 21, 2) - .5) * .12 + (ruido(p, .16, 22, 2) - .5) * 3.2 * ss(7, 22, r) + (ruido(p, 5, 23, 2) - .5) * .025
def nieve(huellas=(), monticulos=(), tono=(.80, .83, .90)):
    g = np.sign(np.linspace(-1, 1, 420)) * (np.abs(np.linspace(-1, 1, 420)) * .22 + .78 * np.abs(np.linspace(-1, 1, 420)) ** 3.2) * 45; X, Y = np.meshgrid(g, g, indexing='ij'); Z = altura(X, Y)
    for (x, y, r, h) in huellas: d = np.hypot(X - x, Y - y) / r; Z += -h * np.exp(-d ** 4) + h * .35 * np.exp(-((d - 1.45) / .35) ** 2)
    for (x, y, r, h) in monticulos: Z += h * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / r ** 2)
    n = len(g); i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); a = (i * n + j).ravel(); m = material('nieve', tono, rug=.55, spec=.3, bump=.35, bs=45); return objeto('nieve', np.c_[X.ravel(), Y.ravel(), Z.ravel()], np.c_[a, a + n, a + n + 1, a + 1], m)
def _pino(sem, h=6.):
    rg = np.random.default_rng(sem); v, f, mt, k = [], [], [], 0
    A = np.linspace(0, 2 * np.pi, 9, endpoint=False)
    for z, r in ((-.3, .15), (h * .95, .015)): v.append(np.c_[np.cos(A) * r, np.sin(A) * r, np.full(9, z)])
    f += [[j, (j + 1) % 9, 9 + (j + 1) % 9, 9 + j] for j in range(9)]; mt += [0] * 9; k = 18; z = h * .10
    while z < h * .97:
        q = 1 - z / h; R = (.30 * h * q ** .85 + .08) * (.85 + .3 * rg.random()); nb = int(7 + 5 * q)
        for b in range(nb):
            a = 2 * np.pi * (b + rg.random() * .7) / nb; L = R * (.75 + .4 * rg.random()); d = V(np.cos(a), np.sin(a), 0); s_ = V(-d[1], d[0], 0); m = 9; t = np.linspace(0, 1, m); ca = z - L * (.30 * t + .22 * t ** 2) + L * .10 * t; ax = d[None] * (t * L)[:, None] + np.c_[0 * t, 0 * t, ca]; W = L * .26 * np.sin(np.pi * np.clip(t * .9 + .12, 0, 1)) ** .7
            # rama con volumen: lomo nevado y agujas que cuelgan por los lados
            lom = ax + V(0, 0, .05) * (1 - t)[:, None] * 1.2; dl = W[:, None] * s_[None]; ja = rg.random((m, 2)) * .5 + .7; iz = ax + dl * ja[:, :1] - V(0, 0, 1) * (W * .55)[:, None]; de = ax - dl * ja[:, 1:] - V(0, 0, 1) * (W * .55)[:, None]; v += [lom, iz, de]
            for i in range(m - 1): f += [[k + i, k + i + 1, k + m + i + 1, k + m + i], [k + i + 1, k + i, k + 2 * m + i, k + 2 * m + i + 1]]; mt += [1, 1]
            k += 3 * m; ag = []
            for i in range(1, m):
                for sg in (1, -1):
                    for _ in range(3): p = ax[i] + dl[i] * sg * rg.uniform(.2, 1.) - V(0, 0, W[i] * .3); e = (s_ * sg * .5 + d * .7 + V(0, 0, -.55) + rg.normal(size=3) * .2) * L * .16; c = np.cross(e, V(0, 0, 1)) * .16; ag += [p - c, p + c, p + e]
            ag = np.array(ag); f += [[k + 3 * i, k + 3 * i + 1, k + 3 * i + 2] for i in range(len(ag) // 3)]; mt += [2] * (len(ag) // 3); v.append(ag); k += len(ag)
        z += h * (.050 + .028 * q)
    return np.concatenate(v), f, mt
def pinos(sitios, nevado=.62):
    mats = [material('tronco', (.05, .035, .025), rug=.9, bump=.8), material('rama', (.018, .040, .028), rug=.8, nieve=nevado, bump=.6, bs=30), material('aguja', (.014, .032, .022), rug=.8)]; base_ = []
    for i in range(4):
        v, f, mt = _pino(i + 3); o = objeto(f'pino{i}', v, f, None); [o.data.materials.append(m) for m in mats]; o.data.polygons.foreach_set('material_index', mt); o.location = (0, 0, -100); base_.append(o)
    for i, (x, y, e) in enumerate(sitios): c = nuevo(f'p{i}', base_[i % 4].data); c.location = (x, y, float(altura(np.array(x * 1.), np.array(y * 1.))) - .1); c.scale = (e,) * 3; c.rotation_euler = (0, 0, i * 2.4)
def bosque(sem=1, n=70, libre=lambda x, y: np.hypot(x, y) > 6, R=34, e=(.8, 1.5)):
    rg = np.random.default_rng(sem); r = []
    while len(r) < n:
        x, y = rg.uniform(-R, R, 2)
        if libre(x, y) and all((x - a) ** 2 + (y - b) ** 2 > 3.2 for a, b, _ in r): r.append((x, y, rg.uniform(*e)))
    pinos(r)
def caja_m(nom, c, s, mat, R=None):
    v = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * np.array(s); v = v if R is None else v @ R.T; o = objeto(nom, v + np.array(c), [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], mat, liso=False); b = o.modifiers.new('b', 'BEVEL'); b.width = min(s) * .35; b.segments = 3; return o
def cabana(x, y, yaw=0, puerta=1.):
    """frente hacia +x local"""
    e = bpy.data.objects.new('cabana', None); bpy.context.scene.collection.objects.link(e); md = material('madera', (.13, .062, .028), rug=.75, bump=.8, bs=26); mo = material('madera2', (.075, .036, .018), rug=.8, bump=.7, bs=30); nv = material('techo', (.80, .83, .90), rug=.6, bump=.3, bs=14); calor = material('calor', (1, .50, .16), emi=1.5); hijos = []; ad = lambda o: (hijos.append(o), o)[1]
    A = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    def tronco(p0, p1, r): p0, p1 = V(*p0), V(*p1); d = (p1 - p0) / np.linalg.norm(p1 - p0); u = np.cross(d, V(.3, .2, 1)); u /= np.linalg.norm(u); w = np.cross(d, u); c = r * (np.cos(A)[:, None] * u + np.sin(A)[:, None] * w); v = np.r_[p0 + c, p1 + c]; return objeto('tr', v, [[i, (i + 1) % 14, 14 + (i + 1) % 14, 14 + i] for i in range(14)] + [list(range(13, -1, -1)), list(range(14, 28))], md)
    for i in range(11):
        z = .12 + i * .225
        for a, b in (((0, -2.6), (0, -.55)), ((0, .55), (0, 2.6))):
            if a[1] > 0 and 1.0 < z < 1.9: ad(tronco((0, .55, z), (0, 1.05, z), .12)); ad(tronco((0, 1.95, z), (0, 2.7, z), .12)); continue
            if z < 2.05: ad(tronco((0, a[1] - (.12 if a[1] < 0 else 0), z), (0, b[1] + (.12 if b[1] > 0 else 0), z), .12))
        if z >= 2.05: ad(tronco((0, -2.7, z), (0, 2.7, z), .12))
        ad(tronco((.12, 2.6, z + .1), (-4.2, 2.6, z + .1), .12)); ad(tronco((.12, -2.6, z + .1), (-4.2, -2.6, z + .1), .12))
    ad(caja_m('hueco', (-.35, 0, 1.0), (.02, .55, 1.05), calor)); ad(caja_m('vent', (-.05, 1.5, 1.45), (.02, .45, .45), calor)); [ad(caja_m('marco', c, s, mo)) for c, s in (((.06, 1.5, 1.45), (.05, .025, .45)), ((.06, 1.5, 1.45), (.05, .45, .025)), ((.06, 1.03, 1.45), (.07, .05, .52)), ((.06, 1.97, 1.45), (.07, .05, .52)), ((.06, 1.5, 1.95), (.07, .52, .05)), ((.08, 1.5, .96), (.10, .55, .05)), ((.06, -.6, 1.02), (.07, .06, 1.05)), ((.06, .6, 1.02), (.07, .06, 1.05)), ((.06, 0, 2.08), (.07, .66, .07)))]
    an = 72 * puerta; R = rz(an); pc = V(.05, -.54, 1.0) + R @ V(0, .53, 0); ad(caja_m('puerta', pc, (.035, .53, .98), mo, R)); ad(caja_m('porche', (.95, 0, .03), (.95, 2.7, .06), mo)); ad(caja_m('nporche', (1.55, 0, .10), (.42, 2.75, .05), nv))
    for sg in (1, -1): ad(caja_m('techo', (-1.6, sg * 1.62, 3.22), (3.0, 1.98, .07), mo, rx(-sg * 34))); ad(caja_m('tnieve', (-1.6, sg * 1.60, 3.44), (3.08, 2.02, .17), nv, rx(-sg * 34)))
    for i in range(6): w = 2.55 - i * .45; ad(tronco((0, -w, 2.62 + i * .24), (0, w, 2.62 + i * .24), .12))
    ad(tronco((1.25, 2.45, 0), (1.25, 2.45, 2.6), .08)); ad(tronco((1.25, -2.45, 0), (1.25, -2.45, 2.6), .08))
    for o in hijos: o.parent = e
    e.location = (x, y, 0); e.rotation_euler = (0, 0, np.radians(yaw)); return e
def luz(tipo, loc, mira, e, col=(1, 1, 1), tam=2, **k):
    l = bpy.data.lights.new('l', tipo); l.energy = e; l.color = col
    if tipo == 'AREA': l.size = tam
    elif tipo == 'SUN': l.angle = np.radians(tam)
    else: l.shadow_soft_size = tam
    o = nuevo('l', l); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def cielo(c, e=1.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
    if not w.node_tree: w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e
def noche(luna=(-6, 5, 7), fl=2.2, amb=.30): cielo((.10, .17, .34), amb * 2.2); luz('SUN', luna, (0, 0, 0), fl, (.60, .75, 1.), 3)
def alba(sol=(-10, 6, 2.6), fl=3.6): cielo((.50, .50, .66), .62); luz('SUN', sol, (0, 0, 0), fl, (1., .60, .34), 2)
def camara(): c = nuevo('cam', bpy.data.cameras.new('cam')); c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.clip_end = 300; c.rotation_mode = 'QUATERNION'; bpy.context.scene.camera = c; return c
def mover(c, f, loc, mira, mm, foco=None, dia=None, rol=0):
    q = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y') @ Matrix.Rotation(np.radians(rol), 3, 'Z').to_quaternion()
    if f > 1 and c.rotation_quaternion.dot(q) < 0: q.negate()
    c.location = loc; c.rotation_quaternion = q; c.data.lens = mm; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f); c.data.keyframe_insert('lens', frame=f)
    if dia: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = dia; c.data.dof.focus_distance = foco if foco else float(np.linalg.norm(np.array(mira) - np.array(loc))); c.data.dof.keyframe_insert('focus_distance', frame=f)
