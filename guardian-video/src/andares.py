"""python andares.py perro|negro|gris andar|galope carpeta ancho muestras a:b:paso [lado|tres|frente|sinpelo]: prueba de marcha en cinta"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from prueba import *
q, modo, dest, an_, mu, sel = sys.argv[1:7]; vista = sys.argv[7] if len(sys.argv) > 7 else 'lado'; limpia(); motor(int(mu)); os.makedirs(dest, exist_ok=True)
a = {'perro': lambda: Animal('perro', PERRO, 'kangal', n=90000, collar=True, brilla=.5), 'negro': lambda: Animal('negro', LOBO, 'negro', n=90000, ojo=(.85, .75, .45)), 'gris': lambda: Animal('gris', LOBO, 'gris', n=80000, ojo=(.85, .55, .12))}[q]()
if vista == 'sinpelo':
    for o in bpy.data.objects:
        if o.type == 'CURVES': o.hide_render = True
    m = a.mats['piel']; b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (.45, .32, .26, 1); b.inputs['Roughness'].default_value = .45
objeto('suelo', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [[0, 1, 2, 3]], material('s', (.55, .6, .7))); cielo((.5, .6, .8), .30); luz('AREA', (2.4, 2.2, 3.2), (0, 0, .5), 230, (1, .95, .88), 1.); luz('AREA', (-3, -2, 3), (0, 0, .5), 110, (.7, .8, 1))
T, Z = (1.0, .74) if modo == 'andar' else (.46, 2.5); N = 48 if modo == 'andar' else 22; idx = range(N)[slice(*[int(x) if x else None for x in sel.split(':')])]; I = np.eye(4); peor = 0
barras = [objeto(f'b{i}', [(x, y, z) for x in (-.01, .01) for y in (-.5, .5) for z in (0, .004)], [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]], material(f'b{i}', (.1, .1, .12))) for i in range(12)]
for f in range(N):
    p = (andar if modo == 'andar' else galope)(a, f / 24, T, Z); M = a.poner(p, I, f + 1)
    for h in p['pies']: k = 'dedo' if h[1] == 'a' else 'pie'; e = np.linalg.norm(ap(M[h], a.rig.b[h]) / a.P['altura'] - p['pies'][h][0]); peor = max(peor, e)
    for i, b in enumerate(barras): b.location = ((i * .4 - a.P['altura'] * Z / T * (1 if modo == 'andar' else .8) * f / 24) % 4.8 - 2.4, 0, 0); b.keyframe_insert('location', frame=f + 1)
print('mayor fallo de alcance', round(peor, 4), flush=True); w = int(an_); e_ = a.P['altura']; cam_ = camara; camara = lambda p, m, *k: cam_(tuple(np.array(p) * e_), tuple(np.array(m) * e_), *k)
{'lado': lambda: camara((-.05, 4.2, .62), (-.05, 0, .47), 78, (w, w * 3 // 4)), 'sinpelo': lambda: camara((-.05, 4.2, .62), (-.05, 0, .47), 78, (w, w * 3 // 4)), 'tres': lambda: camara((3.0, 2.2, .95), (0, 0, .47), 78, (w, w)), 'frente': lambda: camara((3.6, .35, .8), (0, 0, .47), 78, (w, w)), 'arriba': lambda: camara((-.05, .3, 4.4), (-.05, 0, .5), 78, (w, w * 3 // 4))}[vista]()
for i in idx: bpy.context.scene.frame_set(i + 1); foto(f'{dest}/{i:03d}.png')
