"""Saca a GLB los modelos hechos con Blender.  python exporta_blender.py <modelo|todos>   (Python 3.11 con bpy 4.5, numpy, scipy, scikit-image)
El pelo de los animales es geometría de Cycles y no cabe en un GLB: se cambia por mechones planos que siguen a los huesos."""
import sys, os, subprocess
AQ = os.path.dirname(os.path.abspath(__file__)); B3 = os.path.dirname(AQ); COD = B3 + '/codigo/blender'
MIL = dict(lanzador_s125='tanque', fragata='fragata', pesquero_de_altura='fragata', submarino='submarino', misil_s125='misil'); ANI = ['perro_kangal', 'lobo_negro', 'lobo_gris']; PER = ['nino', 'papa']; MUN = ['pino_nevado', 'cabana_nevada']; MIN = ['maniqui', 'sillon', 'campana_de_cristal']
TODO = [*MIL, *ANI, *PER, *MUN, *MIN]; q = sys.argv[1] if len(sys.argv) > 1 else 'todos'
if q == 'todos':
    for m in TODO: print(m, 'bien' if subprocess.run([sys.executable, os.path.abspath(__file__), m]).returncode == 0 else 'FALLA', flush=True)
    sys.exit()
os.environ['PELO'] = '.18'
import bpy, numpy as np

def captura(f, *a, **k):
    """llama a f y devuelve (resultado, variables locales de f)"""
    L = {}
    def pr(fr, ev, arg):
        if ev == 'return' and fr.f_code is f.__code__: L.update(fr.f_locals)
    sys.setprofile(pr); r = f(*a, **k); sys.setprofile(None); return r, L
def familia(o): r = [o]; [r.extend(familia(c)) for c in o.children]; return r
def solo(raices):
    q = {o for r in raices for o in familia(r)}
    for o in list(bpy.data.objects):
        if o not in q: bpy.data.objects.remove(o)
def color_de(s):
    """color medio de un enlace: rampa, mezcla o atributo"""
    n = s.node
    if n.type == 'ATTRIBUTE': return 'col'
    if n.type == 'VALTORGB': e = n.color_ramp.elements; return np.mean([list(x.color) for x in e], 0)
    if n.type == 'MIX' and q in PER: a = n.inputs[6]; return color_de(a.links[0].from_socket) if a.is_linked else np.array(a.default_value)      # sin la nieve
    for i in n.inputs:
        if i.type == 'RGBA' and i.is_linked:
            r = color_de(i.links[0].from_socket)
            if r is not None: return r
    k = [np.array(i.default_value) for i in n.inputs if i.type == 'RGBA' and not i.is_linked and i.enabled]
    return np.mean(k, 0) if k else None
def aplana(tono=1.):
    """deja cada material en un PBR sencillo que GLTF entiende"""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        N = m.node_tree.nodes; b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None); d = dict(c=(.8, .8, .8, 1), r=.6, m=0., e=None, a=1.)
        if b:
            I = b.inputs; d.update(c=tuple(I['Base Color'].default_value), r=I['Roughness'].default_value, m=I['Metallic'].default_value)
            if I['Base Color'].is_linked: d['c'] = color_de(I['Base Color'].links[0].from_socket); d['c'] = d['c'] if d['c'] is not None else tuple(I['Base Color'].default_value)
            if I['Emission Strength'].default_value > 0 and not I['Emission Color'].is_linked: d['e'] = (tuple(I['Emission Color'].default_value), min(I['Emission Strength'].default_value, 2.))
        elif any(n.type in ('BSDF_HAIR_PRINCIPLED',) for n in N): d['c'] = 'col'
        elif any(n.type == 'BSDF_TRANSPARENT' for n in N): d.update(c=(.9, .97, 1, 1), r=.03, a=.16)
        m.use_nodes = True; N.clear(); L = m.node_tree.links; o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], o.inputs[0]); I = b.inputs
        if isinstance(d['c'], str): a = N.new('ShaderNodeVertexColor'); a.layer_name = 'col'; L.new(a.outputs[0], I['Base Color'])
        else: I['Base Color'].default_value = (*list(d['c'])[:3], 1)
        I['Roughness'].default_value = d['r']; I['Metallic'].default_value = d['m']; I['Alpha'].default_value = d['a']
        if d['e']: I['Emission Color'].default_value = d['e'][0]; I['Emission Strength'].default_value = d['e'][1]
        if d['a'] < 1: m.surface_render_method = 'BLENDED'
        m.use_backface_culling = False
def guarda(nom, carpeta, anim=False):
    f = f'{B3}/{carpeta}/{nom}.glb'; os.makedirs(os.path.dirname(f), exist_ok=True)
    for o in bpy.data.objects: o.hide_render = False; o.hide_viewport = False
    for m in bpy.data.meshes:
        for a in [a.name for a in m.attributes if a.name not in ('col', 'position') and not a.is_internal and not a.is_required and a.domain in ('POINT', 'CORNER') and a.data_type in ('FLOAT', 'FLOAT2', 'FLOAT_VECTOR')]: m.attributes.remove(m.attributes[a])
        if 'col' in m.attributes: m.attributes.active_color_name = 'col'; m.attributes.render_color_index = m.attributes.active_color_index
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_apply=True, export_yup=True, export_cameras=False, export_lights=False, export_animations=anim, export_animation_mode='NLA_TRACKS' if anim else 'ACTIONS', export_vertex_color='MATERIAL', export_tangents=False, export_texcoords=False, export_def_bones=False, export_optimize_animation_size=True, export_image_format='AUTO')
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'); print('hecho', carpeta, nom, tri, 'triángulos', os.path.getsize(f) // 1024, 'KB', flush=True)

def mechones(cu, sup, ancho=3.2):
    """curvas de pelo -> cintas estrechas con los pesos de la piel más cercana"""
    from scipy.spatial import cKDTree
    d = cu.data; n = len(d.curves); N = len(d.points); k = N // n; X = np.empty(N * 3, 'f4'); d.attributes['position'].data.foreach_get('vector', X); X = X.reshape(n, k, 3); R = np.empty(N, 'f4'); d.attributes['radius'].data.foreach_get('value', R); R = R.reshape(n, k)
    C = np.empty(n * 4, 'f4'); d.attributes['col'].data.foreach_get('color', C); C = C.reshape(n, 4)[:, :3]
    ix = [0, k // 2, k - 1]; X = X[:, ix]; R = R[:, ix]; me = sup.data; nv = len(me.vertices); V = np.empty(nv * 3, 'f4'); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); NO = np.empty(nv * 3, 'f4'); me.vertices.foreach_get('normal', NO); NO = NO.reshape(-1, 3)
    _, c = cKDTree(V).query(X[:, 0]); no = NO[c]; t = X[:, 2] - X[:, 0]; l = np.cross(t, no); l /= np.linalg.norm(l, axis=1, keepdims=True) + 1e-9; w = R * ancho
    P = np.stack([X[:, 0] - l * w[:, :1], X[:, 0] + l * w[:, :1], X[:, 1] - l * w[:, 1:2], X[:, 1] + l * w[:, 1:2], X[:, 2]], 1).reshape(-1, 3)
    b = np.arange(n)[:, None] * 5; F = np.concatenate([b + [0, 1, 3], b + [0, 3, 2], b + [2, 3, 4]]); m = bpy.data.meshes.new(cu.name + '_m'); m.from_pydata(P, [], F.tolist()); m.shade_smooth()
    s = np.array([.62, .62, .9, .9, 1.12]); col = (C[:, None] * s[None, :, None]).reshape(-1, 3); a = m.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(col, 0, 1), np.ones(len(col))].astype('f4').ravel())
    m.normals_split_custom_set_from_vertices(np.repeat(no, 5, 0).tolist()); o = bpy.data.objects.new(cu.name + '_m', m); bpy.context.scene.collection.objects.link(o); m.materials.append(cu.data.materials[0])
    G = [g.name for g in sup.vertex_groups]; W = np.zeros((nv, len(G)), 'f4')
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W = np.repeat(W[c], 5, 0)
    for j, g in enumerate(G):
        q_ = np.round(W[:, j] * 60).astype(int); i = np.nonzero(q_)[0]
        if not len(i): continue
        vg = o.vertex_groups.new(name=g)
        for u in np.unique(q_[i]): vg.add(i[q_[i] == u].tolist(), u / 60, 'REPLACE')
    arm = next(m_ for m_ in sup.modifiers if m_.type == 'ARMATURE').object; o.modifiers.new('arm', 'ARMATURE').object = arm; o.parent = arm
def quita_pelo():
    for o in [o for o in bpy.data.objects if o.type == 'CURVES']: mechones(o, o.data.surface); bpy.data.objects.remove(o)
def junta(arm):
    """une las piezas que comparten esqueleto y quita las claves de forma de los músculos"""
    ms = [o for o in familia(arm) if o.type == 'MESH']
    for o in ms:
        if o.data.shape_keys: o.shape_key_clear()
        if 'col' not in o.data.attributes:
            c = None; m = o.data.materials[0] if o.data.materials else None
    return ms
def marchas(arm, poses):
    """una pista de animación por marcha; poses = {nombre: (fotogramas, función(f))}"""
    for nom, (n, f) in poses.items():
        arm.animation_data_clear()
        for i in range(n + 1): f(i)
        ac = arm.animation_data.action; ac.name = nom; poses[nom] = ac
    arm.animation_data_clear(); ad = arm.animation_data_create()
    for nom, ac in poses.items():
        t = ad.nla_tracks.new(); t.name = nom; s = t.strips.new(nom, 1, ac); s.name = nom
        if hasattr(s, 'action_slot') and ac.slots: s.action_slot = ac.slots[0]
    bpy.context.scene.render.fps = 24

if q in MIL:
    src = open(COD + '/militar/modelos.py').read().split("S.render.engine = 'CYCLES'; S.cycles.device")[0]; sys.argv = ['x', MIL[q], '100', '1', '/tmp', '0', '0']; g = {'__name__': 'mil', '__file__': COD + '/militar/modelos.py'}; exec(compile(src, g['__file__'], 'exec'), g)
    if q == 'misil_s125':
        r = g['misil_s125'](None, 0, 0, 0, g['mat']('blanco', (.62, .62, .58), .5), g['mat']('osc', (.03, .035, .03), .6), g['mat']('rojo', (.45, .04, .03), .5))
    else: an, L = captura(g[MIL[q]]); an(6.5 if q == 'fragata' else 0); [bpy.data.objects.remove(o) for k in ('P1', 'P2', 'P3', 'PES') if k in L and L[k].scale.x < .01 for o in familia(L[k])[::-1]]; r = L['T' if q == 'lanzador_s125' else 'B']; r.location = (0, 0, 0); r.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update(); solo([r]); r.name = q; aplana(); guarda(q, 'modelos/militar')
elif q in ANI or q in PER:
    sys.path.insert(0, COD + '/guardian'); from animal import *; from persona import *; bpy.ops.wm.read_factory_settings(use_empty=True); I = np.eye(4)
    if q in ANI:
        a = {'perro_kangal': lambda: Animal('perro', PERRO, 'kangal', n=90000, collar=True, brilla=.5), 'lobo_negro': lambda: Animal('negro', LOBO, 'negro', n=90000, ojo=(.85, .75, .45)), 'lobo_gris': lambda: Animal('gris', LOBO, 'gris', n=90000, ojo=(.85, .55, .12))}[q]()
        def respira(i): p = a.reposo(); p['fiero'] = 0.; p['cabeza'] = V(2 * np.sin(2 * np.pi * i / 48), 0, 0); a.poner(p, I, i + 1)
        P = dict(quieto=(48, respira), andar=(24, lambda i: a.poner(andar(a, i / 24, 1.0, .74), I, i + 1)), galope=(11, lambda i: a.poner(galope(a, i / 24, 11 / 24, 2.5), I, i + 1)))
        arm = a.rig.o; carpeta = 'modelos/animales'
    else:
        ad = q == 'papa'; a = Persona(q, ad, **(dict(abrigo=(.05, .07, .05), bufanda=(.1, .1, .12)) if ad else {})); a.boca('seria' if 'seria' in a.bocas else list(a.bocas)[0]); [bpy.data.objects.remove(o) for k, o in a.bocas.items() if o.hide_render]
        def respira(i): p = a.reposo(); p['cabeza'] = V(2 * np.sin(2 * np.pi * i / 48), 0, 0); a.poner(p, I, i + 1)
        P = dict(quieto=(48, respira), andar=(24, lambda i: a.poner(caminar(a, i / 24, 1.0), I, i + 1)), sentado=(1, lambda i: a.poner(sentado(a), I, i + 1))); arm = a.rig.o; carpeta = 'personajes'
    marchas(arm, P); arm.name = q; quita_pelo(); junta(arm); solo([arm]); aplana(); guarda(q, carpeta, True)
elif q in MUN:
    sys.path.insert(0, COD + '/guardian'); from mundo import *; limpia()
    if q == 'pino_nevado': pinos([(0, 0, 1.)]); r = bpy.data.objects['p0']; r.location = (0, 0, 0)
    else: r = cabana(0, 0)
    bpy.context.view_layer.update(); solo([r]); r.name = q; aplana(); guarda(q, 'modelos/edificios' if q[0] == 'c' else 'modelos/objetos')
else:
    sys.path.insert(0, COD + '/miniaturas'); from escenas import *; limpia()
    if q == 'maniqui': r = [maniqui((0, 0, 0))[0]]
    elif q == 'sillon': r = [sillon((0, 0, 0))]
    else: r = campana(0, 0, 0)
    bpy.context.view_layer.update(); solo(r); aplana(); guarda(q, 'modelos/objetos')
