import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
from animal import *
from mathutils import Vector
def limpia(): bpy.ops.wm.read_factory_settings(use_empty=True)
def camara(loc, mira, mm=50, asp=(540, 540)):
    s = bpy.context.scene; c = bpy.data.objects.get('cam') or nuevo('cam', bpy.data.cameras.new('cam')); c.location = loc; c.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = mm; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; s.camera = c; s.render.resolution_x, s.render.resolution_y = asp
def motor(m=24):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = m; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 4; s.view_settings.view_transform = 'AgX'
def luz(tipo, loc, mira, e, col=(1, 1, 1), tam=2):
    l = bpy.data.lights.new('l', tipo); l.energy = e; l.color = col; 
    if tipo == 'AREA': l.size = tam
    elif tipo == 'SUN': l.angle = tam
    o = nuevo('l', l); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def cielo(c, e=1): w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; b = w.node_tree.nodes['Background'] if w.node_tree else None; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e
def foto(f): bpy.context.scene.render.filepath = os.path.abspath(f); t = time.time(); bpy.ops.render.render(write_still=True); print('foto', f, round(time.time() - t, 1), flush=True)
if __name__ == '__main__':
    q = sys.argv[1]; limpia(); motor(); t = time.time(); os.makedirs('out/p', exist_ok=True); pe = None
    if q == 'perro': an = Animal('perro', PERRO, 'kangal', n=90000, collar=True, brilla=.5)
    elif q == 'negro': an = Animal('negro', LOBO, 'negro', n=90000, ojo=(.8, .75, .55))
    elif q == 'gris': an = Animal('gris', LOBO, 'gris', n=70000, ojo=(.8, .5, .1))
    else: from persona import *; pe = Persona(q, q == 'papa', **(dict(abrigo=(.05, .07, .05), bufanda=(.1, .1, .12)) if q == 'papa' else {}))
    print('modelo', time.time() - t, flush=True)
    objeto('suelo', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [[0, 1, 2, 3]], material('s', (.7, .73, .8))); cielo((.5, .6, .8), .5); luz('AREA', (2, 3, 3), (0, 0, .5), 160); luz('AREA', (-3, -2, 3), (0, 0, .5), 120, (.7, .8, 1))
    I = np.eye(4); f3 = bpy.context.scene.frame_set
    if 'cara' in sys.argv:
        bpy.context.scene.cycles.samples = 16
        if pe: pe.poner(pe.reposo(), I, 1); pe.poner(caminar(pe, .3, encoge=1), I, 2); f3(1); camara((1.1, .35, .965), (.05, 0, .915), 75, (420, 420)); foto(f'out/p/{q}c0.png'); f3(2); camara((1.2, 2.4, .7), (0, 0, .57), 60, (420, 420)); foto(f'out/p/{q}c1.png'); pe.boca('sonrisa'); f3(1); camara((1.2, .0, .9), (.05, 0, .915), 75, (420, 420)); foto(f'out/p/{q}c2.png')
        else:
            p = an.reposo(); an.poner(p, I, 1); p['boca'] = 12; p['cabeza'] = V(6, 25, 12); an.poner(p, I, 2)
            for i, (fr, l) in enumerate([(1, (1.75, .55, 1.0)), (1, (1.9, 0, .95)), (2, (1.8, .3, 1.05))]): f3(fr); camara(l, (.5, 0, .86), 80, (420, 420)); foto(f'out/p/{q}c{i}.png')
        sys.exit()
    if pe:
        k = 1.7 if pe.ad else 1; pe.poner(pe.reposo(), I, 1); pe.poner(caminar(pe, .2, encoge=0 if pe.ad else 1), I, 2); pe.poner(sentado(pe), I, 3); f3(1); z = .945 if not pe.ad else 1.65
        camara((2.4 * k, 1.2 * k, .8 * k), (0, 0, .57 * k), 60); foto(f'out/p/{q}0.png'); camara((1.1, .35, z + .02), (.05, 0, z - .03), 75); foto(f'out/p/{q}1.png'); f3(2); camara((1.2 * k, 2.4 * k, .7 * k), (0, 0, .57 * k), 60); foto(f'out/p/{q}2.png')
        if not pe.ad: f3(3); camara((2., 1.1, .7), (0, 0, .4), 60); foto(f'out/p/{q}3.png')
    else:
        an.poner(an.reposo(), I, 1); f3(1); camara((1.75, .55, 1.0), (.5, 0, .86), 80); foto(f'out/p/{q}1.png'); camara((.1, 3.6, .7), (-.1, 0, .55), 60)
        for i in range(2 if len(sys.argv) < 3 else 6): an.poner(galope(an, .46 * i / 6), I, 2 + i); f3(2 + i); foto(f'out/p/{q}g{i}.png')
