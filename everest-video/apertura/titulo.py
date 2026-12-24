"""Título de vidrio de la apertura, en Blender (Cycles): titulo.py base_dir salida_dir resto paso    (ESC, FPS, SPP, HILOS por entorno)
base_dir: cuadros del mapa y su cámara (src/render.py base). Letras de vidrio biselado que refractan ese mismo mapa, núcleo de luz, sol con sombra suave,
copos en el aire desenfocados por la óptica; el resplandor se añade al componer."""
import bpy, sys, os, math, time, numpy as np, cv2
from mathutils import Matrix, Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); ESC, FPS, SPP = float(os.environ.get("ESC", .5)), int(os.environ.get("FPS", 30)), int(os.environ.get("SPP", 64)); FOV = math.radians(34); FIN = 5.4
S = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(min(1., max(0., (x - a) / (b - a)))); li = lambda a, b, k: a + (b - a) * k
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
def une(o): col.objects.link(o); return o
# ---------- materiales ----------
def mat(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); return m, t
def nodo(t, k, ent=None, **p):
    n = t.nodes.new(k); [setattr(n, a, b) for a, b in p.items()]
    for a, b in (ent or {}).items():
        s = n.inputs[a]
        if isinstance(b, bpy.types.NodeSocket): t.links.new(b, s)
        else: s.default_value = b
    return n
def mates(t, op, a, b=0., c=0.): return nodo(t, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op).outputs[0]
# ---------- vidrio y luz ----------
def vidrio():
    m, t = mat("vidrio"); ab = nodo(t, "ShaderNodeBsdfPrincipled", {"Base Color": (.93, .97, 1., 1), "Roughness": .03, "IOR": 1.45, "Transmission Weight": 1., "Coat Weight": .4, "Coat Roughness": .02}); tr = nodo(t, "ShaderNodeBsdfTransparent", {0: (.93, .96, 1, 1)}); lp = nodo(t, "ShaderNodeLightPath"); v = nodo(t, "ShaderNodeValue", name="ver", label="ver"); v.outputs[0].default_value = 1.
    k = mates(t, "MULTIPLY", v.outputs[0], mates(t, "SUBTRACT", 1., lp.outputs["Is Shadow Ray"])); nodo(t, "ShaderNodeOutputMaterial", {0: nodo(t, "ShaderNodeMixShader", {0: k, 1: tr.outputs[0], 2: ab.outputs[0]}).outputs[0]}); return m
def luz(n, c):
    m, t = mat(n); e = nodo(t, "ShaderNodeEmission", {"Color": (*c, 1), "Strength": 0.}, name="e"); tr = nodo(t, "ShaderNodeBsdfTransparent"); v = nodo(t, "ShaderNodeValue", name="ver", label="ver"); nodo(t, "ShaderNodeOutputMaterial", {0: nodo(t, "ShaderNodeMixShader", {0: v.outputs[0], 1: tr.outputs[0], 2: e.outputs[0]}).outputs[0]}); return m
def rotulo(texto, m, ancho, grosor, bisel, engorde):
    c = bpy.data.curves.new(texto, "FONT"); c.body = texto; c.font = FUENTE; c.align_x, c.align_y = "CENTER", "BOTTOM_BASELINE"; c.size = 1.; c.space_character = 1.10; c.resolution_u = 12; c.extrude = grosor; c.bevel_depth = bisel; c.bevel_resolution = 5; c.offset = engorde; c.materials.append(m); return une(bpy.data.objects.new(texto, c))
def nucleo(texto, m, grosor, menos):
    """la misma letra adelgazada con shapely: esquinas limpias, sin las puntas que deja el «offset» negativo de Blender"""
    import shapely
    o = rotulo(texto, m, 1, 0., 0., 0.); g = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(g).to_mesh(); V = [(v.co.x, v.co.y) for v in me.vertices]; P = shapely.union_all([shapely.Polygon([V[i] for i in f.vertices]).buffer(1e-5) for f in me.polygons]); o.evaluated_get(g).to_mesh_clear(); bpy.data.objects.remove(o)
    P = P.buffer(-menos - .008, quad_segs=8).buffer(.008, quad_segs=8); c = bpy.data.curves.new("nucleo", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = grosor
    for q in getattr(P, "geoms", [P]):
        for a in (q.exterior, *q.interiors):
            a = np.array(a.coords)[:-1]; k = c.splines.new("POLY"); k.points.add(len(a) - 1); k.points.foreach_set("co", np.c_[a, np.zeros(len(a)), np.ones(len(a))].ravel()); k.use_cyclic_u = True
    c.materials.append(m); return une(bpy.data.objects.new("nucleo", c))
def barra(n, m, lados, r, bis):
    """prisma de alto 1 con bisel y subdivisión; el radio se fija aquí y la altura se anima"""
    a = [(r * math.cos(2 * math.pi * k / lados), r * math.sin(2 * math.pi * k / lados)) for k in range(lados)]; V = [(x, y, z) for z in (0, 1) for x, y in a]; F = [tuple(range(lados))[::-1], tuple(range(lados, 2 * lados))] + [(k, (k + 1) % lados, lados + (k + 1) % lados, lados + k) for k in range(lados)]
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.materials.append(m); o = une(bpy.data.objects.new(n, me)); return o
# ---------- copos: posición como función del tiempo, así cada cuadro se calcula suelto ----------
class Copos:
    def __init__(s, n=260):
        s.q = np.random.default_rng(3).random((n, 6)); m, t = mat("copo"); nodo(t, "ShaderNodeOutputMaterial", {0: nodo(t, "ShaderNodeEmission", {"Color": (.93, .96, 1, 1), "Strength": 1.1}).outputs[0]}); s.pc = bpy.data.pointclouds.new("copos"); s.pc.resize(n); s.pc.materials.append(m); s.ob = une(bpy.data.objects.new("copos", s.pc)); "radius" in s.pc.attributes or s.pc.attributes.new("radius", "FLOAT", "POINT")
    def pon(s, t, M, eye, D):
        q = s.q; h = q[:, 2] * .70 + .14; a = np.stack([((q[:, 0] + .040 * t * (.6 + q[:, 3])) % 1 - .5) * 1.25, ((q[:, 1] - .020 * t * (.5 + q[:, 4])) % 1 - .5) * 2.1], -1) * math.tan(FOV / 2) * 1.1; d = h * D
        P = np.stack([a[:, 0] * d, a[:, 1] * d, -d], -1) @ np.array(M.to_3x3()).T + np.array(eye); R = (.0005 + .0010 * q[:, 5]) * (.4 + h) * S(.0, .8, t) * (1 - S(4.3, 5.2, t)) + 1e-7
        s.pc.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); s.pc.attributes["radius"].data.foreach_set("value", R.astype(np.float32)); s.pc.update_tag()
# ---------- escena (unidades: anchos de cuadro) ----------
FUENTE = bpy.data.fonts.load(os.path.join(AQUI, "..", "public", "fonts", "barlow-condensed-latin-700-normal.ttf")); V = vidrio(); N1, N2 = luz("nucleo", (1., .84, .58)), luz("hilo", (1., .70, .32)); cp = Copos()
let = rotulo("EVEREST", V, 1, .080, .030, .010); alma = nucleo("EVEREST", N1, .006, .026); let.name, alma.name = "letras", "alma"
mv, mh = barra("mastil", V, 6, .0060, 0), barra("hilo", N2, 12, .0019, 0); b = mv.modifiers.new("bisel", "BEVEL"); b.width = .0014; b.segments = 3; mv.modifiers.new("sub", "SUBSURF").render_levels = 2
# telón: el propio mapa, visible solo a través del vidrio
me = bpy.data.meshes.new("telon"); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); tel = une(bpy.data.objects.new("telon", me)); mt, tt = mat("telon"); IMG = nodo(tt, "ShaderNodeTexImage", {0: nodo(tt, "ShaderNodeTexCoord").outputs["Window"]}, extension="MIRROR", interpolation="Cubic"); nodo(tt, "ShaderNodeOutputMaterial", {0: nodo(tt, "ShaderNodeEmission", {0: IMG.outputs[0], 1: 1.}).outputs[0]}); me.materials.append(mt); tel.visible_camera = tel.visible_diffuse = tel.visible_shadow = False
sol = une(bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))); sol.data.angle = math.radians(3); sol.data.color = (1., .93, .82)
camd = bpy.data.cameras.new("c"); cam = une(bpy.data.objects.new("c", camd)); sc.camera = cam; camd.sensor_fit = "VERTICAL"; camd.angle_y = FOV; camd.clip_start, camd.clip_end = .01, 200; camd.dof.use_dof = True; camd.dof.aperture_blades = 7
mu = bpy.data.worlds.new("cielo"); sc.world = mu; mu.use_nodes = True; fon = next(n for n in mu.node_tree.nodes if n.type == "BACKGROUND"); fon.inputs[0].default_value = (.42, .62, .95, 1); fon.inputs[1].default_value = .75
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.max_bounces = 10; cy.transmission_bounces = 8; cy.transparent_max_bounces = 24; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.use_light_tree = False
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = round(1080 * ESC), round(1920 * ESC), 100; r.use_persistent_data = True; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "16"; r.image_settings.color_mode = "RGBA"; r.film_transparent = True; cy.film_transparent_glass = False; r.threads_mode = "FIXED"; r.threads = int(os.environ.get("HILOS", 4)); sc.view_settings.view_transform = "Standard"
r.film_transparent = True; cy.film_transparent_glass = False; r.image_settings.color_mode = "RGBA"
def monta(base, n):
    t = n / FPS; q = np.load(f"{base}/{n:04d}.npz"); p, b = float(q["p"]), float(q["b"]); f = Vector((math.sin(b), math.cos(b), 0)); z = -math.sin(p) * f + Vector((0, 0, math.cos(p))); up = math.cos(p) * f + Vector((0, 0, math.sin(p))); rr = up.cross(z); ojo = Vector(q["ojo"]); D = ojo.length
    R = Matrix((rr, up, z)).transposed().to_4x4(); M = R.copy(); M.translation = ojo; cam.matrix_world = M; tel.matrix_world = Matrix.Translation(-z * .9 * D) @ R
    if IMG.image: bpy.data.images.remove(IMG.image)
    IMG.image = bpy.data.images.load(os.path.abspath(f"{base}/{n:04d}.png")); IMG.image.colorspace_settings.name = "sRGB"
    s = rr * -.62 + up * .55 + z * .75; sol.rotation_euler = s.to_track_quat("Z", "Y").to_euler(); sol.data.energy = li(2.0, 3.6, S(.3, 3.6, t))
    # el mástil crece cuando la voz dice que «todavía no ha terminado de crecer»
    cima = Vector(q["cima"]); e0 = S(.35, 1.4, t); crece = S(3.0, 4.8, t); alto = .085 * e0 + .055 * crece; pulso = S(3.0, 3.7, t) * (1 - .5 * S(4.1, 4.9, t)); sal = 1 - S(4.85, 5.35, t)
    for o in (mv, mh): o.matrix_world = Matrix.Translation(cima - up * .004) @ Matrix((rr, z, up)).transposed().to_4x4() @ Matrix.Diagonal((1, -1, max(1e-3, alto), 1)); o.hide_render = e0 <= .001 or sal <= .001
    esc = .205; G = Matrix.Translation(cima + up * (alto + .008) - rr * max(0., cima.dot(rr) * .55)) @ R @ Matrix.Rotation(math.radians(li(-20, 7, S(.4, 5.4, t) * .7 + .3 * S(.4, 1.8, t))), 4, "Y") @ Matrix.Diagonal((esc, esc, esc, 1)); a = S(.55, 1.5, t) * sal
    for o in (let, alma): o.matrix_world = G; o.hide_render = a <= .001
    V.node_tree.nodes["ver"].outputs[0].default_value = a
    for m, f_ in ((N1, li(0, 1.15, S(.8, 2.0, t)) + .45 * pulso), (N2, li(0, 2.4, S(.4, 1.2, t)) + 3 * pulso)): m.node_tree.nodes["ver"].outputs[0].default_value = a; m.node_tree.nodes["e"].inputs["Strength"].default_value = f_
    camd.dof.focus_distance = (cima - ojo).dot(-z); camd.dof.aperture_fstop = max(.02, camd.lens / 1000 / (.030 * (1 - S(4.2, 5.2, t)) + 1e-5)); cp.pon(t, M, ojo, D); return t
def compone(base, n, exr):
    f = cv2.imread(f"{base}/{n:04d}.png").astype(np.float32) / 255; im = bpy.data.images.load(exr, check_existing=False); h, w = f.shape[:2]; x = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(x); bpy.data.images.remove(im); x = np.nan_to_num(x.reshape(h, w, 4)[::-1]); al = np.clip(x[..., 3:], 0, 1); x = np.clip(x[..., 2::-1], 0, 12); k = w / 540
    lin = f ** 2.2; b = np.maximum(x - .62 * al, 0); g = lambda r: cv2.GaussianBlur(b, (0, 0), r * k); glow = g(1.5) * .22 + g(5) * .20 + g(14) * .16 + g(34) * .10; so = cv2.GaussianBlur(np.roll(np.clip((al[..., 0] - .8) * 5, 0, 1), (int(9 * k), int(7 * k)), (0, 1)), (0, 0), 7 * k)[..., None]      # resplandor y sombra suave del vidrio
    y = lin * (1 - .30 * so * (1 - al)) * (1 - al) + x / (1 + np.maximum(x - .8, 0) * .55); y = y + glow * (1 - np.clip(y, 0, 1)); y = np.clip(y, 0, 1) ** (1 / 2.2); return (y * 255 + np.random.default_rng(n).random(y.shape) - .0).clip(0, 255).astype(np.uint8)
if __name__ == "__main__":
    base, out, r0, paso = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
    for n in range(r0, math.ceil(FIN * FPS), paso):
        p = f"{out}/{n:04d}.png"
        if os.path.exists(p) or not os.path.exists(f"{base}/{n:04d}.png"): continue
        t0 = time.time(); monta(base, n); r.filepath = f"{out}/_{n:04d}.exr"; bpy.ops.render.render(write_still=True); cv2.imwrite(p[:-4] + "_.png", compone(base, n, r.filepath)); os.replace(p[:-4] + "_.png", p); os.remove(r.filepath); print("HECHO", n, f"{time.time() - t0:.0f}s", flush=True)
