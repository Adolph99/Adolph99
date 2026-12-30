"""Modelos 3D y escenas (Blender/bpy). Uso: modelos.py escena(tanque|fragata|submarino) ancho muestras salida f0 f1 [paso]
Recreaciones aproximadas: proporciones según medidas públicas, detalles simplificados."""
import bpy, sys, math, random, os
from mathutils import Vector
ESC, AN, MU, SAL, F0, F1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); PASO = int(sys.argv[7]) if len(sys.argv) > 7 else 1
FPS = 30; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection; random.seed(4)
suave = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))


def mat(n, col, rug=.6, met=0., sucio=0., esc=3., bump=.0, emi=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; b.inputs['Base Color'].default_value = (*col, 1)
    if emi: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emi
    if sucio or bump:
        co = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = esc; t.inputs['Detail'].default_value = 9; t.inputs['Roughness'].default_value = .65; L.new(co.outputs['Object'], t.inputs['Vector'])
        if sucio:
            r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[0].color = (*[c * (1 - sucio) for c in col], 1); r.color_ramp.elements[1].color = (*[min(1, c * (1 + sucio * .7) + .02 * sucio) for c in col], 1); L.new(t.outputs['Fac'], r.inputs['Fac']); L.new(r.outputs['Color'], b.inputs['Base Color'])
        if bump: q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .05; L.new(t.outputs['Fac'], q.inputs['Height']); L.new(q.outputs['Normal'], b.inputs['Normal'])
    return m


def fin(o, m, pa=None, bis=.0, liso=True):
    if m: o.data.materials.append(m)
    if bis: q = o.modifiers.new('b', 'BEVEL'); q.width = bis; q.segments = 2; q.limit_method = 'ANGLE'
    if liso:
        for p in o.data.polygons: p.use_smooth = True
        e = o.modifiers.new('n', 'WEIGHTED_NORMAL') if bis else None
        if not bis: o.data.set_sharp_from_angle(angle=.6)
    if pa: o.parent = pa
    return o


def malla(n, V, F, m, pa=None, bis=0., liso=True):
    d = bpy.data.meshes.new(n); d.from_pydata(V, [], F); d.update(); d.validate(); o = bpy.data.objects.new(n, d); C.objects.link(o)
    import bmesh; b = bmesh.new(); b.from_mesh(d); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(d); b.free(); return fin(o, m, pa, bis, liso)


def caja(x, y, z, a, b, c, m, pa=None, bis=.02, rot=(0, 0, 0)):
    V = [(i * a / 2, j * b / 2, k * c / 2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; o = malla('c', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, pa, bis); o.location = (x, y, z); o.rotation_euler = rot; return o


def torno(P, m, pa=None, eje='x', n=40, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Sólido de revolución: P = [(posición en el eje, radio)]."""
    V, F = [], []
    for a, r in P:
        for i in range(n):
            t = 2 * math.pi * i / n; u, v = r * math.cos(t), r * math.sin(t); V.append({'x': (a, u, v), 'y': (u, a, v), 'z': (u, v, a)}[eje])
    for j in range(len(P) - 1):
        for i in range(n): F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    F += [tuple(range(n)), tuple(range((len(P) - 1) * n, len(P) * n))]; o = malla('t', V, F, m, pa); o.location = loc; o.rotation_euler = rot; return o


def perfil(P, y0, y1, m, pa=None, bis=.02, x=0, z=0):
    """Extrusión en y de un polígono (x, z)."""
    n = len(P); V = [(a, y0, b) for a, b in P] + [(a, y1, b) for a, b in P]; o = malla('p', V, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, pa, bis); o.location = (x, 0, z); return o


def vacio(loc=(0, 0, 0), pa=None): o = bpy.data.objects.new('v', None); C.objects.link(o); o.location = loc; o.parent = pa; return o


def camara(foc=50):
    c = bpy.data.cameras.new('cam'); c.lens = foc; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 24; o = bpy.data.objects.new('cam', c); C.objects.link(o); S.camera = o; return o


def mira(c, de, a): c.location = de; c.rotation_euler = (Vector(a) - Vector(de)).to_track_quat('-Z', 'Y').to_euler()


def luz(tipo, loc, a, ener, col=(1, 1, 1), tam=4):
    l = bpy.data.lights.new('l', tipo); l.energy = ener; l.color = col
    if tipo == 'AREA': l.size = tam
    elif tipo == 'SUN': l.angle = math.radians(tam)
    o = bpy.data.objects.new('l', l); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def mundo(ab, ar, f=1.):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; g = N['Background']; t = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .0; e[0].color = (*ab, 1); e[1].position = .55; e[1].color = (*ar, 1)
    L.new(t.outputs['Generated'], s.inputs[0]); L.new(s.outputs['Z'], r.inputs[0]); L.new(r.outputs[0], g.inputs[0]); g.inputs[1].default_value = f


def misil_s125(pa, x, y, z, bl, os_, ro):
    """V-601: 6,1 m; acelerador de 0,55 m y cuerpo de 0,375 m de diámetro."""
    g = vacio((x, y, z), pa)
    torno([(0, .19), (.05, .25), (.12, .275), (1.72, .275), (1.95, .19), (2.05, .187), (4.9, .187), (5.3, .165), (5.75, .10), (6.05, .03), (6.09, .005)], bl, g)
    torno([(1.70, .279), (1.78, .279)], os_, g); torno([(4.86, .1905), (4.98, .1905)], ro, g); torno([(-.12, .15), (.02, .19)], os_, g)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; q = vacio((0, 0, 0), g); q.rotation_euler = (a, 0, 0)
        for P in ([(.05, .25), (.75, .25), (.75, .80), (.05, .80)], [(2.35, .17), (3.45, .17), (2.75, .60), (2.35, .60)], [(4.55, .17), (4.9, .17), (4.7, .36), (4.55, .36)]): perfil(P, -.014, .014, bl, q, .004)
    return g


def tanque():
    ver = mat('verde', (.105, .125, .055), .62, 0, .35, 2.2, .12); osc = mat('oscuro', (.03, .035, .025), .7, 0, .3, 5); goma = mat('goma', (.018, .018, .017), .85, 0, .4, 6); ace = mat('acero', (.13, .115, .10), .45, .8, .5, 7, .2); bl = mat('blanco', (.62, .63, .58), .42, 0, .12, 2.5); ro = mat('rojo', (.45, .03, .02), .5)
    T = vacio(); W = 1.32
    perfil([(-2.95, .62), (-2.75, .42), (2.35, .42), (3.0, .82), (2.32, 1.27), (-2.7, 1.27), (-3.0, 1.0)], -1.02, 1.02, ver, T, .03); perfil([(-3.0, 1.0), (2.72, 1.0), (2.32, 1.27), (-2.72, 1.27)], -1.05, 1.05, ver, T, .02)
    XR = [2.05, .98, .06, -.86, -1.78]; r = .405
    for s in (-1, 1):
        y = s * W
        for x in XR:
            torno([(-.25, r), (-.03, r), (-.03, r - .07), (.03, r - .07), (.03, r), (.25, r)], goma, T, 'y', 44, (x, y, r + .07)); torno([(-.262, r - .06), (-.27, r - .1), (-.20, r - .17), (-.20, .13), (-.29, .11), (-.29, .02), (.29, .02), (.29, .11), (.20, .13), (.20, r - .17), (.27, r - .1), (.262, r - .06)], ver, T, 'y', 44, (x, y, r + .07))
            for k in range(5): a = k * 1.2566; caja(x + .235 * math.cos(a), y + s * .235, r + .07 + .235 * math.sin(a), .10, .06, .10, osc, T, .02, (0, -a, 0))
        torno([(-.2, .30), (-.05, .30), (-.05, .22), (.05, .22), (.05, .30), (.2, .30)], ver, T, 'y', 36, (2.78, y, .72)); torno([(-.22, .29), (.22, .29)], ver, T, 'y', 26, (-2.62, y, .68)); torno([(-.27, .1), (.27, .1)], osc, T, 'y', 20, (2.78, y, .72)); torno([(-.27, .1), (.27, .1)], osc, T, 'y', 20, (-2.62, y, .68))
        # oruga: camino cerrado y eslabones
        P = []; arco = lambda cx, cz, R, a, b, n: [(cx + R * math.cos(a + (b - a) * i / n), cz + R * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]
        P += [(-1.78 + i * (3.83 / 30), .035) for i in range(31)] + arco(2.78, .72, .345, -1.1, 1.55, 14)
        for i in range(1, 30): u = i / 30; P.append((2.78 - u * 5.4, 1.055 - .10 * u - .10 * math.sin(math.pi * u) ** .7 + .012 * math.sin(u * 31)))
        P += arco(-2.62, .68, .335, 1.6, 4.1, 14); P.append(P[0]); D = [0]
        for a, b in zip(P, P[1:]): D.append(D[-1] + math.dist(a, b))
        n = 90; j = 0
        for i in range(n):
            d = D[-1] * i / n
            while D[j + 1] < d: j += 1
            u = (d - D[j]) / (D[j + 1] - D[j] or 1); a, b = P[j], P[j + 1]; an = math.atan2(b[1] - a[1], b[0] - a[0]); x, z = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            caja(x, y, z, D[-1] / n * .86, .56, .045, ace, T, .008, (0, -an, 0)); caja(x - .035 * math.sin(an) * -1, y, z - .035 * math.cos(an), .035, .50, .035, ace, T, 0, (0, -an, 0))
        caja(-.1, y, 1.13, 5.9, .60, .025, ver, T, .006); caja(2.98, y, 1.06, .34, .60, .022, ver, T, .006, (0, .45, 0)); caja(-3.12, y, 1.05, .26, .60, .022, ver, T, .006, (0, -.5, 0))
        for x, l, h in ((1.55, .95, .20), (.45, 1.0, .24), (-.75, 1.15, .24), (-2.0, 1.0, .20)): caja(x, y + s * .02, 1.145 + h / 2, l, .46, h, ver, T, .03); caja(x, y + s * .26, 1.145 + h / 2, .05, .02, h * .8, osc, T, .004)
    caja(2.45, 0, 1.13, .75, 1.5, .03, ver, T, .01, (0, .60, 0)); caja(2.62, .62, 1.28, .12, .2, .16, osc, T, .03); torno([(0, .09), (.07, .1), (.08, .08)], bl, T, 'x', 24, (2.68, .62, 1.3)); torno([(0, .20), (.05, .20)], ver, T, 'z', 30, (1.75, .55, 1.28)); torno([(-.6, .10), (.6, .10)], osc, T, 'y', 24, (-3.06, 0, .98))
    for i in range(7): caja(-1.65 - i * .16, 0, 1.285, .09, 1.5, .02, osc, T, .004)
    # lanzador cuádruple
    torno([(0, 1.02), (.10, 1.02), (.14, .92), (.20, .92)], ver, T, 'z', 56, (.05, 0, 1.27)); G = vacio((.05, 0, 1.47), T); torno([(0, .62), (.25, .55), (.42, .42)], ver, G, 'z', 48)
    for s in (-1, 1): perfil([(-.55, 0), (.45, 0), (.18, .98), (-.18, .98)], s * .52 - .06, s * .52 + .06, ver, G, .02); caja(-.62, s * .78, .22, .55, .34, .42, ver, G, .03)
    torno([(-.7, .13), (.7, .13)], osc, G, 'y', 28, (0, 0, .86)); E_ = vacio((0, 0, .86), G)
    for x in (-1.45, .15, 1.55): caja(x, 0, .10, .16, 3.35, .16, ver, E_, .02)
    for s in (-1, 1): torno([(0, .06), (1.35, .06)], ace, G, 'x', 18, (-.55, s * .3, .35), (0, -.95, 0))
    for i in range(4):
        y = (i - 1.5) * 1.02; caja(.1, y, .24, 4.7, .15, .15, ver, E_, .02); caja(-2.15, y, .24, .12, .3, .3, osc, E_, .02)
        for x in (-1.3, .9): caja(x, y, .36, .14, .09, .14, osc, E_, .01)
        misil_s125(E_, -2.55, y, .70, bl, osc, ro)
    # suelo
    su = mat('suelo', (.115, .098, .078), .93, 0, .45, 1.1, .9); malla('s', [(-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0)], [(0, 1, 2, 3)], su, None)
    pi = mat('piedra', (.13, .11, .09), .95, 0, .4, 5)
    for i in range(260):
        x, y = random.uniform(-9, 9), random.uniform(-9, 9); r_ = random.uniform(.015, .06)
        if abs(x) < 3.2 and abs(y) < 1.8: continue
        caja(x, y, r_ * .3, r_ * 2, r_ * 1.5, r_, pi, None, r_ * .3, (random.random(), random.random(), random.random() * 3))
    mundo((.62, .31, .15), (.045, .09, .20), .95); luz('SUN', (-9, -6, 5.0), (0, 0, 1), 6.2, (1, .68, .40), 1.2); luz('AREA', (7, -9, 6), (0, 0, 1.5), 1300, (.55, .72, 1), 5)
    k = camara(50)

    def anima(t):
        u = suave(t / 5.); G.rotation_euler = (0, 0, .5 - .55 * suave((t - .1) / 3.6)); E_.rotation_euler = (0, -(.10 + .50 * suave((t - .3) / 3.2)), 0); an = math.radians(-58 + 22 * u + t * .8); d = 18.6 - 1.6 * u; c_, s_ = math.cos(an), math.sin(an); q_ = .45; mira(k, (d * c_ - s_ * q_, d * s_ + c_ * q_, 1.5 + 1.5 * u), (.1 - s_ * q_, c_ * q_, 2.0 - .1 * u))
    return anima


def oceano(m, tam=700, n=2, vis=26.):
    o = bpy.data.objects.new('mar', bpy.data.meshes.new('mar')); C.objects.link(o); q = o.modifiers.new('o', 'OCEAN'); q.geometry_mode = 'GENERATE'; q.repeat_x = q.repeat_y = n; q.spatial_size = 160; q.size = 1; q.resolution = q.viewport_resolution = 11; o.location = (-80 * (n - 1), -80 * (n - 1), 0); q.wave_scale = 1.1; q.choppiness = 1.0; q.wind_velocity = 9; q.wave_alignment = .3; q.wave_scale_min = .3; o.data.materials.append(m); return o, q


def fragata():
    gr = mat('gris', (.34, .37, .39), .5, .1, .14, .25); cu = mat('cubierta', (.16, .18, .18), .8, 0, .3, .5); ne = mat('negro', (.02, .022, .025), .5); bl = mat('blanco', (.62, .62, .58), .5, 0, .2, .3); ox = mat('casco', (.16, .045, .03), .7, 0, .5, .3); cr = mat('cristal', (.02, .03, .04), .1, .2); am = mat('pintura', (.75, .72, .60), .6)
    B = vacio(); L = 104.; m = 9.
    # casco: secciones (x, media manga en cubierta, media manga en flotación, altura de cubierta)
    SEC = [(-52, 6.4, 5.4, 6.0), (-46, 7.2, 6.6, 6.0), (-25, 7.4, 7.1, 6.0), (0, 7.4, 7.2, 6.0), (18, 7.3, 6.8, 6.3), (30, 6.8, 5.3, 7.2), (40, 5.4, 3.0, 8.6), (47, 3.3, 1.1, 9.8), (52, .5, .06, 10.8)]; V, F = [], []
    for x, a, b, h in SEC: xb = x - (4.2 if x > 45 else 2.0 if x > 38 else 0); V += [(xb, -b * .8, -3), (xb + .3 * (x - xb), -b, 0), (x, -a, h), (x, -a, h + .9 if x > 20 else h + .25), (x, a, h + .9 if x > 20 else h + .25), (x, a, h), (xb + .3 * (x - xb), b, 0), (xb, b * .8, -3)]
    n = len(SEC)
    for i in range(n - 1):
        for j in range(7):
            if j != 3: F.append((i * 8 + j, i * 8 + j + 1, (i + 1) * 8 + j + 1, (i + 1) * 8 + j))
    F += [(0, 1, 2, 3, 4, 5, 6, 7), tuple(range((n - 1) * 8, n * 8))]; casco = malla('casco', V, F, None, B, 0, True); casco.data.materials.append(gr); casco.data.materials.append(ox)
    malla('cub', [v for x, a, b, h in SEC for v in ((x, -a, h + .05), (x, a, h + .05))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], cu, B)
    malla('lin', [v for x, a, b, h in SEC for s in (0,) for v in ((x - (4.2 if x > 45 else 2.0 if x > 38 else 0) * .7, -b - .06, .0), (x - (4.2 if x > 45 else 2.0 if x > 38 else 0) * .6, -b - (a - b) * .12 - .07, .9))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], ne, B)
    # superestructura de pesquero
    caja(10, 0, 8.6, 34, 12.4, 5.2, bl, B, .15); caja(13, 0, 12.4, 25, 11.2, 2.8, bl, B, .15); caja(17, 0, 15.1, 15, 12.6, 2.7, bl, B, .15); caja(17.1, 0, 15.5, 15, 12.7, .95, cr, B, .05); caja(16, 0, 16.7, 16.5, 13.2, .3, gr, B, .05)
    for s in (-1, 1):
        for i in range(11): torno([(-.05, .32), (.05, .32)], cr, B, 'y', 18, (-4 + i * 2.6, s * 6.2, 9.6)); 
        for i in range(8): caja(3 + i * 2.6, s * 5.62, 12.5, 1.1, .06, .8, cr, B, .05)
        caja(-2, s * 4.6, 13.9, 7, 2.2, 1.7, am if s > 0 else ox, B, .5)
    perfil([(-6, 0), (0, 0), (-1.2, 6), (-5.2, 6)], -2.1, 2.1, bl, B, .3, 3, 13.8); perfil([(-5.05, 4.8), (-1.0, 4.8), (-1.2, 6.05), (-5.2, 6.05)], -2.14, 2.14, ne, B, .3, 3, 13.8)
    torno([(0, .38), (11, .16)], bl, B, 'z', 20, (13, 0, 16.8)); caja(13, 0, 22.5, .3, 6.5, .25, bl, B, .05); caja(13, 0, 25.4, .3, 3.5, .2, bl, B, .05)
    # aparejos de pesca, que desaparecen
    PES = vacio((0, 0, 0), B); am2 = mat('grua', (.55, .33, .06), .6, 0, .3, .5); red = mat('red', (.05, .16, .13), .95, 0, .5, 1.5, .5)
    for s in (-1, 1): torno([(0, .42), (15, .3)], am2, PES, 'z', 18, (-46, s * 5.6, 6)); torno([(0, .3), (19, .16)], am2, PES, 'x', 16, (-9, s * 3.2, 7), (0, -2.2, 0))
    caja(-46, 0, 20.8, 1, 12.2, .9, am2, PES, .1); torno([(-4.6, 1.9), (4.6, 1.9)], red, PES, 'y', 26, (-22, 0, 8.2)); torno([(-4.9, 2.4), (-4.6, 2.4)], am2, PES, 'y', 26, (-22, 0, 8.2)); torno([(4.6, 2.4), (4.9, 2.4)], am2, PES, 'y', 26, (-22, 0, 8.2))
    # 1) cañón doble de 57 mm a proa  2) dos misiles P-15  3) plataforma de helicóptero
    ver = mat('torre', (.27, .30, .31), .5, .1, .15, .6); P1 = vacio((33, 0, 7.3), B); torno([(0, 2.3), (.7, 2.3)], ver, P1, 'z', 40); perfil([(-2.2, .7), (2.1, .7), (1.7, 2.6), (-1.6, 2.8)], -1.9, 1.9, ver, P1, .25)
    for s in (-1, 1): torno([(1.6, .20), (3.0, .16), (3.1, .10), (6.1, .085), (6.15, .16), (6.6, .16)], ne, P1, 'x', 18, (0, s * .55, 1.8), (0, -.16, 0))
    P2 = vacio((0, 0, 0), B); mb = mat('misil', (.66, .67, .64), .4, 0, .08, .5)
    for s in (-1, 1):
        g = vacio((-16.5, s * 4.1, 9.4), P2); g.rotation_euler = (0, -.24, 0); caja(.2, 0, -1.25, 7.6, 1.1, .35, ver, g, .08)
        for x in (-2.4, 2.4): caja(x, 0, -1.9, .4, 1.2, 1.5, ver, g, .08)
        torno([(-3.2, .25), (-3.1, .36), (-2.2, .39), (1.9, .39), (2.6, .34), (3.1, .20), (3.3, .03)], mb, g, 'x', 32); torno([(-3.5, .16), (-3.2, .24), (-1.3, .24), (-1.1, .05)], ver, g, 'x', 24, (0, 0, -.6))
        for a in (.35, math.pi - .35): q = vacio((0, 0, 0), g); q.rotation_euler = (a, 0, 0); perfil([(-.4, .3), (1.1, .3), (-.1, 1.3), (-.5, 1.3)], -.03, .03, mb, q, .01) if 0 else None
        for y_ in (-1, 1): malla('ala', [(1.1, y_ * .3, 0), (-.7, y_ * .3, 0), (-.7, y_ * 1.3, .05), (-.2, y_ * 1.3, .05), (1.1, y_ * .3, .06), (-.7, y_ * .3, .06), (-.7, y_ * 1.3, .1), (-.2, y_ * 1.3, .1)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mb, g)
        for a in (0, 2.0944, -2.0944): q = vacio((0, 0, 0), g); q.rotation_euler = (a, 0, 0); perfil([(-3.1, .3), (-2.2, .3), (-2.7, 1.0), (-3.1, 1.0)], -.03, .03, mb, q, .01)
    P3 = vacio((-38, 0, 9.1), B); caja(0, 0, 0, 25, 15.4, .45, cu, P3, .08)
    for x in (-9, 0, 9):
        for y in (-6, 6): torno([(-3.0, .22), (0, .22)], gr, P3, 'z', 14, (x, y, 0))
    def anillo(R, r, m, pa, z): V = [(q * math.cos(2 * math.pi * i / 64), q * math.sin(2 * math.pi * i / 64), z) for i in range(64) for q in (R, r)]; malla('a', V, [(2 * i, 2 * i + 1, 2 * ((i + 1) % 64) + 1, 2 * ((i + 1) % 64)) for i in range(64)], m, pa)
    anillo(6, 5.5, am, P3, .24); caja(-1.4, 0, .24, .5, 4.6, .02, am, P3, 0, (0, 0, 1.5708)).location = (0, -1.5, .25); caja(0, 1.5, .25, 4.6, .5, .02, am, P3, 0); caja(0, 0, .25, .5, 3, .02, am, P3, 0)
    for s in (-1, 1): caja(0, s * 7.5, .28, 24, .22, .03, am, P3, 0)
    mm = mat('mar', (.006, .030, .042), .10); mm.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.33; mar, q = oceano(mm, n=9); nt = mm.node_tree; no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .55; no.inputs['Detail'].default_value = 6; tc = nt.nodes.new('ShaderNodeTexCoord'); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .5; nt.links.new(tc.outputs['Object'], no.inputs['Vector']); nt.links.new(no.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal']); malla('lejos', [(-6000, -6000, -2.2), (6000, -6000, -2.2), (6000, 6000, -2.2), (-6000, 6000, -2.2)], [(0, 1, 2, 3)], mm)
    mundo((.72, .60, .50), (.06, .19, .44), 1.0); luz('SUN', (60, -70, 42), (0, 0, 0), 5.6, (1, .82, .60), 1.5); k = camara(50); kg = bpy.data.materials['blanco'].node_tree
    ap = lambda o, t, t0: setattr(o, 'scale', (1, 1, 1)) if t >= t0 else setattr(o, 'scale', (.0001,) * 3)

    def anima(t):  # 0-2,6 pesquero; 3,0 cañones, 3,95 misiles, 4,95 pista
        q.time = 1 + t * .9; B.rotation_euler = (.012 * math.sin(t * 1.1), .010 * math.sin(t * .8 + 1), 0); B.location = (0, 0, .25 * math.sin(t * .8))
        PES.location = (0, 0, 70 * suave((t - 2.55) / .7) ** 2); PES.scale = (.0001,) * 3 if t > 3.25 else (1,) * 3
        for o, t0, z in ((P1, 2.98, 7.3), (P2, 3.95, 0), (P3, 4.95, 9.1)): ap(o, t, t0); o.location.z = z + 34 * (1 - min(1, max(0, (t - t0) / .42))) ** 2
        g_ = suave((t - 1.5) / 4.0); an = math.radians(-42 - 4 * min(t, 1.5) - 78 * g_); d = 236 + 48 * math.sin(math.pi * g_) + 42 * g_ - 2.5 * t; c_, s_ = math.cos(an), math.sin(an); q_ = 7. - 8 * g_; mira(k, (d * c_ - s_ * q_, d * s_ + c_ * q_, 44 + 34 * g_), (-s_ * q_, c_ * q_, 5))
    return anima


def submarino():
    ne = mat('negro', (.030, .036, .042), .38, .1, .4, 1.2, .1); gr = mat('gris', (.09, .10, .11), .5, .2, .3, 2); br = mat('bronce', (.35, .20, .07), .35, .9, .3, 3); to = mat('torp', (.08, .13, .09), .4, .1, .2, 2); ar = mat('arena', (.20, .18, .13), .95, 0, .3, .15, .8)
    B = vacio(); torno([(-10.5, .10), (-9.6, .38), (-8, .78), (-6, 1.10), (-4, 1.22), (5.5, 1.22), (7.6, 1.15), (9.1, .92), (10.0, .58), (10.4, .28), (10.5, .03)], ne, B, 'x', 64)
    perfil([(-7.5, 0), (7.6, 0), (7.0, .34), (-6.6, .34)], -.42, .42, ne, B, .08, 0, 1.08); o = perfil([(-1.5, 0), (1.35, 0), (1.05, 1.55), (-1.2, 1.55)], -.40, .40, ne, B, .16, .9, 1.35)
    torno([(0, .055), (1.5, .045)], gr, B, 'z', 14, (1.1, 0, 2.9)); torno([(0, .04), (1.0, .03)], gr, B, 'z', 14, (.55, .12, 2.9)); caja(1.12, 0, 4.42, .16, .12, .16, gr, B, .03)
    for s in (-1, 1):
        g = vacio((1.0, s * 1.42, -.72), B); torno([(-3.4, .10), (-3.1, .20), (-2.6, .266), (3.0, .266), (3.3, .22), (3.42, .05)], to, g, 'x', 32); torno([(2.55, .27), (2.66, .27)], br, g, 'x', 32)
        for x in (-1.7, 1.7): caja(x, -s * .2, .15, .22, .5, .2, gr, g, .03, (s * .6, 0, 0))
        malla('tim', [(-8.6, s * .3, -.05), (-9.5, s * .3, -.05), (-9.5, s * 1.55, -.05), (-9.0, s * 1.55, -.05), (-8.6, s * .3, .05), (-9.5, s * .3, .05), (-9.5, s * 1.55, .05), (-9.0, s * 1.55, .05)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ne, B, .02); malla('pr', [(7.6, s * .9, .2), (6.9, s * .9, .2), (6.9, s * 1.9, .2), (7.3, s * 1.9, .2), (7.6, s * .9, .28), (6.9, s * .9, .28), (6.9, s * 1.9, .28), (7.3, s * 1.9, .28)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ne, B, .02)
    perfil([(-8.4, .2), (-9.6, .2), (-9.6, 1.75), (-9.0, 1.75)], -.05, .05, ne, B, .02); perfil([(-8.6, -.2), (-9.6, -.2), (-9.6, -1.4), (-9.1, -1.4)], -.05, .05, ne, B, .02); H = vacio((-10.45, 0, 0), B); torno([(-.18, .05), (0, .14), (.15, .14)], br, H, 'x', 20)
    for k_ in range(5):
        q = vacio((0, 0, 0), H); q.rotation_euler = (k_ * 1.2566, 0, 0); malla('pala', [(-.05, -.07, .1), (.05, .07, .1), (.12, .22, .5), (.02, .20, .82), (-.10, -.12, .82), (-.13, -.22, .5)], [(0, 1, 2, 3, 4, 5)], br, q)
    # fondo ondulado
    V, F = [], []; n = 90
    for i in range(n):
        for j in range(n): x, y = (i - n / 2) * 2.2, (j - n / 2) * 2.2; V.append((x, y, -8.5 + .5 * math.sin(x * .16 + 1) * math.cos(y * .13) + .22 * math.sin(x * .5 + y * .3)))
    malla('f', V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], ar)
    # agua: cada material se funde con el color del agua según la distancia a la cámara
    for m_ in (ne, gr, br, to, ar):
        N, Lk = m_.node_tree.nodes, m_.node_tree.links; cd = N.new('ShaderNodeCameraData'); mu_ = N.new('ShaderNodeMath'); mu_.operation = 'MULTIPLY'; mu_.inputs[1].default_value = -.021; ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.010, .105, .150, 1); mx = N.new('ShaderNodeMixShader')
        Lk.new(cd.outputs['View Distance'], mu_.inputs[0]); Lk.new(mu_.outputs[0], ex.inputs[0]); Lk.new(ex.outputs[0], mx.inputs[0]); Lk.new(em.outputs[0], mx.inputs[1]); Lk.new(N['Principled BSDF'].outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    s = luz('SPOT', (3, 2, 38), (0, 0, 0), 260000, (.62, .92, 1)); s.data.spot_size = 1.3; s.data.spot_blend = 1; s.data.shadow_soft_size = .3; s.data.use_nodes = True; N, Lk = s.data.node_tree.nodes, s.data.node_tree.links; e = N['Emission']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); vo = N.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '4D'; vo.feature = 'SMOOTH_F1'; mp.inputs['Scale'].default_value = (16, 16, 1); vo.inputs['Scale'].default_value = 1.; pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.4; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 3.2; mu.inputs[2].default_value = .15
    Lk.new(tc.outputs['Normal'], mp.inputs[0]); Lk.new(mp.outputs[0], vo.inputs['Vector']); Lk.new(vo.outputs['Distance'], pw.inputs[0]); Lk.new(pw.outputs[0], mu.inputs[0]); Lk.new(mu.outputs[0], e.inputs['Strength'])
    luz('AREA', (16, -22, 6), (0, 0, 0), 5200, (.35, .75, 1), 9); luz('AREA', (-6, 18, 7), (0, 0, .5), 5200, (.45, .85, 1), 5); mundo((.010, .105, .150), (.03, .30, .40), 1.); k = camara(50); S.cycles.volume_bounces = 0

    def anima(t):
        B.location = (-1.5 + .55 * t, 0, .12 * math.sin(t * .9)); H.rotation_euler = (t * 7, 0, 0); vo.inputs['W'].default_value = t * .8; an = math.radians(-32 - 3.6 * t); d = 48.5 + .15 * t; c_, s_ = math.cos(an), math.sin(an); q_ = 1.4; mira(k, (d * c_ - s_ * q_, d * s_ + c_ * q_, 3.6 + .3 * t), (-1 + .5 * t - s_ * q_, c_ * q_, -.1))
    return anima


S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; an = dict(tanque=tanque, fragata=fragata, submarino=submarino)[ESC]()
S.cycles.samples = MU; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
S.render.resolution_x, S.render.resolution_y = AN, AN * 16 // 9; S.render.resolution_percentage = 100; S.render.use_persistent_data = True; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.fps = FPS
os.makedirs(SAL, exist_ok=True)
for f in range(F0, F1, PASO):
    p = f'{SAL}/{f:04d}.jpg'
    if os.path.exists(p): continue
    an(f / FPS); S.frame_set(f); S.render.filepath = p; bpy.ops.render.render(write_still=True)
