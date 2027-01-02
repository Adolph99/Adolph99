"""Campos de distancia, mallas, pelo y utilidades de Blender."""
import os, numpy as np, bpy
PELO = float(os.environ.get("PELO", 1))  # densidad del pelo: 1 = final
from skimage import measure
from mathutils import Matrix
V = lambda *a: np.array(a, 'f8')
def elip(p, c, r, R=None):
    q = p - np.array(c, 'f4')
    if R is not None: q = q @ np.array(R, 'f4')
    r = np.array(r, 'f4'); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1) + 1e-6
    return k0 * (k0 - 1) / k1
def caps(p, a, b, ra, rb):
    a, b = np.array(a, 'f4'), np.array(b, 'f4'); d = b - a; h = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def caja(p, c, s, r, R=None):
    q = p - np.array(c, 'f4')
    if R is not None: q = q @ np.array(R, 'f4')
    q = np.abs(q) - (np.array(s, 'f4') - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def rx(g): g = np.radians(g); c, s = np.cos(g), np.sin(g); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(g): g = np.radians(g); c, s = np.cos(g), np.sin(g); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(g): g = np.radians(g); c, s = np.cos(g), np.sin(g); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grad(f, v, e=.003):
    N = np.stack([f(v + d) - f(v - d) for d in np.eye(3, dtype='f4') * e], -1); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
def malla(f, lo, hi, paso):
    lo, hi = np.array(lo, 'f4'), np.array(hi, 'f4'); n = np.ceil((hi - lo) / paso).astype(int) + 1
    ax = [lo[i] + np.arange(n[i], dtype='f4') * paso for i in range(3)]; W = np.empty(n, 'f4')
    yz = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1).reshape(-1, 2)
    for i, x in enumerate(ax[0]): W[i] = f(np.c_[np.full(len(yz), x, 'f4'), yz]).reshape(n[1], n[2])
    v, t, _, _ = measure.marching_cubes(W, 0., spacing=(paso,) * 3); v = (v + lo).astype('f4'); N = grad(f, v, paso * .6)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    if (np.einsum('ij,ij->i', np.cross(b - a, c - a), N[t[:, 0]]) < 0).mean() > .5: t = t[:, ::-1]
    return v, N.astype('f4'), t.astype('i4')
def pesos(P, piezas, huesos, k=.02, nh=4):
    W = np.zeros((len(P), len(huesos)), 'f4')
    for h, f in piezas: j = huesos.index(h); W[:, j] = np.maximum(W[:, j], np.exp(-np.clip(f(P), -.02, 9) / k))
    i = np.argsort(-W, 1)[:, :nh]; w = np.take_along_axis(W, i, 1) ** 1.5 + 1e-9; w /= w.sum(1, keepdims=True)
    R = np.zeros_like(W); np.put_along_axis(R, i, w.astype('f4'), 1); return R
def suaviza(W, t, n=8, normal=True):
    """reparte los pesos por la malla para que la piel resbale sobre las articulaciones"""
    from scipy.sparse import coo_matrix, diags
    i = np.r_[t[:, 0], t[:, 1], t[:, 2], t[:, 1], t[:, 2], t[:, 0]]; j = np.r_[t[:, 1], t[:, 2], t[:, 0], t[:, 0], t[:, 1], t[:, 2]]; A = coo_matrix((np.ones(len(i), 'f4'), (i, j)), shape=(len(W),) * 2).tocsr(); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for _ in range(n): W = .5 * W + .5 * (A @ W)
    if not normal: return W
    i = np.argsort(-W, 1)[:, :9]; w = np.take_along_axis(W, i, 1); R = np.zeros_like(W); np.put_along_axis(R, i, (w / w.sum(1, keepdims=True)).astype('f4'), 1); return R
def ruido(p, s=1., sem=0, oct=3):
    """ruido de valor suave en 3D"""
    p = np.asarray(p, 'f8') * s; r = np.zeros(p.shape[:-1]); a = 1.; tot = 0
    for o in range(oct):
        i = np.floor(p).astype('i8'); f = p - i; f = f * f * (3 - 2 * f); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    n = (i[..., 0] + dx) * 73856093 ^ (i[..., 1] + dy) * 19349663 ^ (i[..., 2] + dz) * 83492791 ^ (sem + o * 17) * 2654435
                    n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff; h = ((n ^ (n >> 16)) & 0xffff) / 65535.
                    v = v + h * np.where(dx, f[..., 0], 1 - f[..., 0]) * np.where(dy, f[..., 1], 1 - f[..., 1]) * np.where(dz, f[..., 2], 1 - f[..., 2])
        r = r + v * a; tot += a; a *= .5; p = p * 2.03 + 11.7
    return r / tot
# ---------- Blender
def nuevo(nombre, datos): o = bpy.data.objects.new(nombre, datos); bpy.context.scene.collection.objects.link(o); return o
def objeto(nombre, v, t, mat=None, col=None, uvtri=False, liso=True, attrs=None):
    m = bpy.data.meshes.new(nombre); m.from_pydata(np.asarray(v, 'f4'), [], np.asarray(t).tolist() if not isinstance(t, list) else t); 
    if liso: m.shade_smooth()
    if col is not None:
        a = m.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype('f4').ravel())
    for k, x in (attrs or {}).items(): a = m.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(x, 'f4'))
    if uvtri:
        n = len(t); g = int(np.ceil(np.sqrt(n))); i = np.arange(n); c = np.c_[i % g, i // g] / g
        uv = (c[:, None] + np.array([[.1, .1], [.9, .1], [.1, .9]])[None] / g).astype('f4'); m.uv_layers.new(name='UVMap'); m.uv_layers['UVMap'].uv.foreach_set('vector', uv.ravel())
    if mat: m.materials.append(mat)
    return nuevo(nombre, m)
def vestir(o, arm, huesos, W):
    for j, h in enumerate(huesos):
        g = o.vertex_groups.new(name=h); w = W[:, j]; idx = np.nonzero(w > .001)[0]
        # agrupa por peso redondeado para no llamar vértice a vértice
        q = np.round(w[idx] * 600).astype(int)
        for u in np.unique(q): 
            if u: g.add(idx[q == u].tolist(), u / 600, 'REPLACE')
    o.modifiers.new('arm', 'ARMATURE').object = arm; o.parent = arm
def _nodos_deforma(sup):
    g = bpy.data.node_groups.new('sigue_' + sup.name, 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    a, d, b = g.nodes.new('NodeGroupInput'), g.nodes.new('GeometryNodeDeformCurvesOnSurface'), g.nodes.new('NodeGroupOutput')
    N = g.nodes.new; L = g.links.new; oi = N('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = sup; no = N('GeometryNodeInputNormal'); su = N('GeometryNodeSampleUVSurface'); su.data_type = 'FLOAT_VECTOR'
    def at(k): x = N('GeometryNodeInputNamedAttribute'); x.data_type = 'FLOAT_VECTOR'; x.inputs['Name'].default_value = k; return x.outputs['Attribute']
    nm = lambda k: [i for i in su.inputs if i.name == k and i.enabled][0]
    L(oi.outputs['Geometry'], su.inputs[0]); L(no.outputs[0], nm('Value')); L(at('UVMap'), [i for i in su.inputs if 'UV Map' in i.name or i.name == 'Source UV Map'][0]); L(at('surface_uv_coordinate'), nm('Sample UV'))
    st = N('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT_VECTOR'; st.domain = 'CURVE'; st.inputs['Name'].default_value = 'npiel'; L(a.outputs[0], d.inputs[0]); L(d.outputs[0], st.inputs['Geometry']); L([o for o in su.outputs if o.name == 'Value' and o.enabled][0], [i for i in st.inputs if i.name == 'Value' and i.enabled][0]); L(st.outputs[0], b.inputs[0]); return g
def pelo(nombre, sup, v, t, n, mat, largo, dirf, colf, radio=.0007, puntos=5, sem=1, dens=None, rizo=.12, mechon=.25, nmech=None, cae=.0, sigue=True):
    """mechones peinados en reposo; largo(p,n), dirf(p,n) y colf(p,n) reciben arrays"""
    n = int(n * PELO); radio = radio * PELO ** -.42; rg = np.random.default_rng(sem); A = v[t]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1)
    if dens is not None: ar = ar * dens(A.mean(1))
    f = rg.choice(len(t), n, p=ar / ar.sum()); r1, r2 = np.sqrt(rg.random(n)), rg.random(n); bc = np.c_[1 - r1, r1 * (1 - r2), r1 * r2]
    P = np.einsum('ni,nij->nj', bc, A[f]); N = np.cross(A[f, 1] - A[f, 0], A[f, 2] - A[f, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    L = largo(P, N) * (.75 + .5 * rg.random(n)); D = dirf(P, N); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9
    J = rg.normal(size=(n, 3)) * rizo; s = np.linspace(0, 1, puntos)
    X = np.empty((n, puntos, 3)); X[:, 0] = P - N * .002; d = N * .8 + D * .6 + J
    for i in range(1, puntos):
        d = d / np.linalg.norm(d, axis=1, keepdims=True); X[:, i] = X[:, i - 1] + d * (L / (puntos - 1))[:, None]
        d = d + D * .8 + J * .3 + np.array([0, 0, -cae]); k = np.einsum('ij,ij->i', d, N); d = d - N * np.minimum(k - .06, 0)[:, None]
    from scipy.spatial import cKDTree
    nm = nmech or n // 14; g = rg.choice(n, nm, replace=False); _, c = cKDTree(P[g]).query(P); G = X[g][c]
    X += (G - X) * (mechon * s ** 1.5)[None, :, None] * (.4 + .6 * rg.random(n))[:, None, None]
    cu = bpy.data.hair_curves.new(nombre); cu.add_curves([puntos] * n); cu.attributes['position'].data.foreach_set('vector', X.astype('f4').ravel())
    R = np.tile(radio * np.array([1, .95, .85, .65, .2])[np.linspace(0, 4, puntos).round().astype(int)], n) * np.repeat(.7 + .6 * rg.random(n), puntos)
    (cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', R.astype('f4'))
    C = np.clip(colf(P, N) * (.82 + .36 * rg.random(n))[:, None], 0, 1); cu.attributes.new('col', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', np.c_[C, np.ones(n)].astype('f4').ravel())
    up = np.clip(N[:, 2], 0, 1) * (.5 + ruido(P, 14, 5)); cu.attributes.new('arriba', 'FLOAT', 'CURVE').data.foreach_set('value', up.astype('f4'))
    cu.materials.append(mat); o = nuevo(nombre, cu)
    if sigue:
        g_ = len(t); gg = int(np.ceil(np.sqrt(g_))); base = np.c_[f % gg, f // gg] / gg
        uv = base + (bc @ np.array([[.1, .1], [.9, .1], [.1, .9]])) / gg
        cu.attributes.new('surface_uv_coordinate', 'FLOAT2', 'CURVE').data.foreach_set('vector', uv.astype('f4').ravel())
        cu.surface = sup; cu.surface_uv_map = 'UVMap'; sup.add_rest_position_attribute = True
        o.modifiers.new('sigue', 'NODES').node_group = _nodos_deforma(sup); o.parent = sup.parent
    return o
class Rig:
    """huesos sueltos: cada uno recibe su matriz en el espacio del personaje"""
    def __init__(s, nombre, huesos):
        s.n = [h[0] for h in huesos]; s.padre = {h[0]: h[1] for h in huesos}; s.a = {h[0]: V(*h[2]) for h in huesos}; s.b = {h[0]: V(*h[3]) for h in huesos}
        ar = bpy.data.armatures.new(nombre); s.o = nuevo(nombre, ar); bpy.context.view_layer.objects.active = s.o; bpy.ops.object.mode_set(mode='EDIT')
        for h, p, a, b in huesos: e = ar.edit_bones.new(h); e.head = a; e.tail = b
        for h, p, a, b in huesos:
            if p: ar.edit_bones[h].parent = ar.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT'); s.rest = {b.name: np.array(b.matrix_local) for b in ar.bones}
        s.o.animation_data_clear(); s.o.hide_render = True
        for b in s.o.pose.bones: b.rotation_mode = 'QUATERNION'
    def poner(s, M, f):
        """M: hueso -> 4x4 que lleva el reposo a la postura"""
        for h in s.n:
            p = s.padre[h]; W = M[h] @ s.rest[h]
            if p: B = np.linalg.inv(np.linalg.inv(s.rest[p]) @ s.rest[h]) @ np.linalg.inv(M[p] @ s.rest[p]) @ W
            else: B = np.linalg.inv(s.rest[h]) @ W
            b = s.o.pose.bones[h]; l, q, _ = Matrix(B).decompose()
            if hasattr(b, '_x'): pass
            ant = s.__dict__.setdefault('q', {}).get(h)
            if ant is not None and ant.dot(q) < 0: q.negate()
            s.q[h] = q.copy(); b.location = l; b.rotation_quaternion = q; b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_quaternion', frame=f)
def M4(R, a, a0):
    """gira R alrededor de a0 (reposo) y lo lleva a a"""
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.asarray(a) - R @ np.asarray(a0); return M
def ap(M, p): return M[:3, :3] @ np.asarray(p) + M[:3, 3]
def base(d, lat): x = d / np.linalg.norm(d); y = lat - x * (lat @ x); y /= np.linalg.norm(y); return np.stack([x, y, np.cross(x, y)], 1)
def gira(d0, l0, d1, l1): return base(d1, l1) @ base(d0, l0).T
def ik(a, c, l1, l2, polo):
    """codo de una cadena de dos huesos; polo = hacia dónde dobla"""
    d = c - a; L = np.linalg.norm(d); Lm = np.clip(L, abs(l1 - l2) + 1e-3, (l1 + l2) * .999); u = d / (L + 1e-9); c = a + u * Lm
    x = (l1 * l1 - l2 * l2 + Lm * Lm) / (2 * Lm); h = np.sqrt(max(l1 * l1 - x * x, 0)); p = polo - u * (polo @ u); p /= np.linalg.norm(p) + 1e-9
    return a + u * x + p * h, c
# ---------- materiales
def material(nombre, color=(.8, .8, .8), rug=.6, attr=None, sss=0, emi=0, spec=.5, nieve=None, bump=0, bs=40, capa=0):
    m = bpy.data.materials.new(nombre); nt = m.node_tree if m.node_tree else (setattr(m, 'use_nodes', True), m.node_tree)[1]; b = nt.nodes['Principled BSDF']; L = nt.links.new
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = spec
    sal = None
    if attr: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = attr; sal = a.outputs['Color']
    if nieve is not None:
        g = nt.nodes.new('ShaderNodeNewGeometry'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], x.inputs[0]); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 18
        s = nt.nodes.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; L(nz.outputs[0], s.inputs[0]); s.inputs[1].default_value = .7; L(x.outputs[2], s.inputs[2])
        r = nt.nodes.new('ShaderNodeMapRange'); L(s.outputs[0], r.inputs[0]); r.inputs[1].default_value = 1.35 - nieve; r.inputs[2].default_value = 1.5 - nieve
        k = nt.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; L(r.outputs[0], k.inputs[0]); k.inputs[6].default_value = (*color, 1); k.inputs[7].default_value = (.85, .88, .93, 1)
        if sal: L(sal, k.inputs[6])
        sal = k.outputs[2]
    if sal: L(sal, b.inputs['Base Color'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.02, .008, .004); b.inputs['Subsurface Scale'].default_value = 1
    if emi: b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = emi
    if capa: b.inputs['Coat Weight'].default_value = capa; b.inputs['Coat Roughness'].default_value = .05
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bs; n.inputs['Detail'].default_value = 5; bb = nt.nodes.new('ShaderNodeBump'); bb.inputs['Strength'].default_value = bump; bb.inputs['Distance'].default_value = .01; L(n.outputs[0], bb.inputs['Height']); L(bb.outputs[0], b.inputs['Normal'])
    return m
def mat_pelo(nombre, rug=.45, nieve=0., brillo=.35, forma=.8):
    m = bpy.data.materials.new(nombre); nt = m.node_tree if m.node_tree else (setattr(m, 'use_nodes', True), m.node_tree)[1]; nt.nodes.remove(nt.nodes['Principled BSDF']); L = nt.links.new; out = nt.nodes['Material Output']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; u = nt.nodes.new('ShaderNodeAttribute'); u.attribute_name = 'arriba'
    v = nt.nodes.new('ShaderNodeValue'); v.name = 'nieve'; v.outputs[0].default_value = nieve
    k = nt.nodes.new('ShaderNodeMapRange'); L(u.outputs['Fac'], k.inputs[0]); s1 = nt.nodes.new('ShaderNodeMath'); s1.operation = 'SUBTRACT'; s1.inputs[0].default_value = 1.6; vm = nt.nodes.new('ShaderNodeMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = 1.6; L(v.outputs[0], vm.inputs[0]); L(vm.outputs[0], s1.inputs[1]); s2 = nt.nodes.new('ShaderNodeMath'); s2.operation = 'ADD'; s2.inputs[1].default_value = .3; L(s1.outputs[0], s2.inputs[0]); L(s1.outputs[0], k.inputs[1]); L(s2.outputs[0], k.inputs[2])
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; L(k.outputs[0], x.inputs[0]); L(a.outputs['Color'], x.inputs[6]); x.inputs[7].default_value = (.8, .84, .9, 1)
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; L(x.outputs[2], h.inputs['Color']); h.inputs['Roughness'].default_value = rug; h.inputs['Radial Roughness'].default_value = .5
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); L(x.outputs[2], d.inputs[0])
    np_ = nt.nodes.new('ShaderNodeAttribute'); np_.attribute_name = 'npiel'; ge = nt.nodes.new('ShaderNodeNewGeometry'); le = nt.nodes.new('ShaderNodeVectorMath'); le.operation = 'LENGTH'; L(np_.outputs['Vector'], le.inputs[0]); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; mu.inputs[1].default_value = forma; L(le.outputs['Value'], mu.inputs[0])
    mn = nt.nodes.new('ShaderNodeMix'); mn.data_type = 'VECTOR'; L(mu.outputs[0], mn.inputs[0]); L(ge.outputs['Normal'], mn.inputs[4]); L(np_.outputs['Vector'], mn.inputs[5]); nn = nt.nodes.new('ShaderNodeVectorMath'); nn.operation = 'NORMALIZE'; L(mn.outputs[1], nn.inputs[0]); L(nn.outputs[0], d.inputs['Normal'])
    mz = nt.nodes.new('ShaderNodeMixShader'); mz.inputs[0].default_value = 1 - brillo; L(h.outputs[0], mz.inputs[1]); L(d.outputs[0], mz.inputs[2]); L(mz.outputs[0], out.inputs[0]); return m
