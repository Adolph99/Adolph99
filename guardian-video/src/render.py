"""python render.py PLANO carpeta ancho muestras [cuadros: 0,10,20 | a:b:paso]"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(__file__))
from planos import *
q, dest, ancho, mu = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sel = sys.argv[5] if len(sys.argv) > 5 else '::1'
_, fn, dur = [p for p in PLANOS if p[0] == q][0]; N = round(dur * FPS)
idx = [int(x) for x in sel.split(',')] if ':' not in sel else list(range(N))[slice(*[int(x) if x else None for x in sel.split(':')])]
dest = os.path.abspath(f'{dest}/{q}'); os.makedirs(dest, exist_ok=True); t0 = time.time(); limpia(); anim, meta = fn(); s = bpy.context.scene; mk = []
todos = range(-1, N + 1) if len(idx) > 12 else sorted({j for i in idx for j in (i - 1, i, i + 1)})
for i in range(-1, N + 1):
    if i in todos: m = anim(max(i, 0) / FPS if i < N else N / FPS, i + 2)
    if 0 <= i < N and i in todos: mk.append(m)
c = s.camera; s.render.engine = 'CYCLES'; s.cycles.samples = mu; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transmission_bounces = 3; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 3
s.render.resolution_x, s.render.resolution_y = ancho, ancho * 16 // 9; s.render.use_persistent_data = False; LENTOS = '01 02 05 06 07 10 14 15 16 17 18'.split(); s.render.use_motion_blur = mu > 6 and q not in LENTOS; s.render.motion_blur_shutter = .45; s.view_layers[0].use_pass_z = True
im = s.render.image_settings; 
if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA'
cam = []; k = 0
for i in range(N):
    if i in todos: s.frame_set(i + 2); cam.append(dict(m=[list(r) for r in c.matrix_world], mm=c.data.lens, **mk[k])); k += 1
    else: cam.append(None)
if len(idx) > 12 or not os.path.exists(f'{dest}/meta.json') or len(todos) < N: json.dump(dict(meta=meta, N=N, dur=dur, cam=cam), open(f'{dest}/meta.json', 'w'), default=float)
print('montado', q, round(time.time() - t0, 1), flush=True); t1 = time.time(); h = 0
for i in idx:
    f = f'{dest}/{i:04d}.exr'
    if len(idx) > 12 and os.path.exists(f): continue
    s.frame_set(i + 2); s.render.filepath = f[:-4] + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(f[:-4] + '.tmp.exr', f); h += 1
    if h % 10 == 0 or len(idx) < 12: print(q, i, 'media', round((time.time() - t1) / h, 2), flush=True)
print('fin', q, round(time.time() - t0, 1), flush=True)
