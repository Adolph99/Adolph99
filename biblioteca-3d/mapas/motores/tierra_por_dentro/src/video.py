"""python3 video.py plan | hoja salida.jpg ancho t1 t2 … | tramo salida.mp4 ancho fps ss sub i0 i1 crf"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escenas as X
from escenas import A, r, T1, T2, FIN
from motor import suave
from textos import Hoja, ancho
from tiempos import lineas
from PIL import Image, ImageDraw
B = (1., 1., 1.); GR = (.86, .89, .93); OR = (1., .80, .50); AZ = (.68, .88, 1.); TS = 60; YS = 1262
SUB = [(s, a, b) for s, a, b in lineas(lambda s: ancho(s, 1, TS, 1.), 800)]
miles = lambda v: f'{int(v):,}'.replace(',', '.')
def etiquetas(cam, t):
    """(texto, punto 3D, dx, dy, tamaño, color, opacidad): rótulos sujetos a su sitio, solo donde añaden algo."""
    a = A; f = lambda i, o, d=.35: r(i, i + d, t) * (1 - r(o - .3, o, t)); E = X.E; L = []
    L += [('2.900 km', E(20) * .79, 0, 0, 58, B, f(a['km'], a['hierro'] - .2))]
    L += [('dorsal del Pacífico', E(56) * 1.0, 0, -44, 42, GR, f(a['prim'] + .2, a['mar'] - .4) + f(a['pierde'] + .6, a['ciclo'] + .8)), ('200 km', E(56) * .850, 0, 0, 50, B, f(a['prim'] + .5, a['mar'] - .4))]
    L += [('Andes', E(91) * 1.02, 0, -46, 42, GR, f(a['hunde'] - .2, a['haw'] - .1)), ('Hawái', E(0) * 1.0, 0, -52, 46, B, f(a['haw'] + .6, a['fondo'] + .2) + f(a['rhaw'] - .6, a['rastros'] + .9)), ('fondo marino', E(76) * 1.0, 0, -84, 42, AZ, f(a['fondo'] + .1, a['cuenta'])), ('Hawái', E(0) * 1.0, 0, -48, 42, GR, f(a['hundio'], a['cuenta']))]
    return [(s, *X.proy(cam, p)[:2], dx, dy, z, c, o) for s, p, dx, dy, z, c, o in L if o > .01]
def rotulos(W, H, t, cam=None):
    h = Hoja(W, H)
    for s, a, b in SUB:
        if a - .06 <= t < b: k = r(a - .06, a + .10, t); h.linea(s, YS, TS, B, k, 1, 1., dy=(1 - k) * 8)
    if cam is not None:
        for s, x, y, dx, dy, z, c, o in etiquetas(cam, t):
            w = ancho(s, 1, z, 1.) / 2; x = np.clip(x + dx, 96 + w, 908 - w); y = np.clip(y + dy, 400, 1170); h.linea(s, y, z, c, o, 1, 1., x=x, sombra=.75)
        k = r(A['vaciar'] - .2, A['vaciar'] + .3, t) * (1 - r(A['calor'] - .3, A['calor'], t))
        if k > .01:
            v = X.vacio(t) * 30000; h.linea(miles(round(v / 100) * 100) + ' millones de años', 446, 84, OR, k, 1, 2.)
            u = r(A['doble'] - .1, A['doble'] + .3, t) * k; h.linea('edad del universo: 13.800 millones', 510, 46, AZ, u, 0, 1.)
    return h
def cuadro(m, t, sub=1, fps=30):
    m.vista = (0, 0, m.W, m.H); t = min(t, FIN - 1e-3); m.acum.use(); m.acum.clear(0, 0, 0, 1); O = {}; cam = None
    k = 1 - r(T1 - .35, T1 + .55, t) + r(T2 + .05, T2 + .75, t)       # 1 lago, 0 globo
    for j in range(sub):
        ts = min(t + j / sub * .5 / fps, FIN - 1e-3)
        for w, f in ((k, lambda: X.lago(m, ts, int(t > 30))), (1 - k, lambda: X.globo(m, ts))):
            if w < .002: continue
            m.limpia(); o = f(); m.suma(w / sub, m.foco)
            if j == 0:
                for c, v in o.items(): O[c] = O.get(c, 0) + v * w
    if k < .5: cam = m._cam
    O['semi'] = (t * 7.13) % 5; h = rotulos(*m.sal, t, cam); return m.revela(h.rgba(), **O), h
if __name__ == '__main__':
    q = sys.argv[1]
    if q == 'plan': print({k: round(v, 2) for k, v in A.items()}, 'T1', round(T1, 2), 'T2', round(T2, 2), 'FIN', round(FIN, 2)); print(*[f'{a:6.2f} {b:6.2f} {s}' for s, a, b in SUB], sep='\n'); sys.exit()
    from motor import Motor
    if q == 'hoja':
        import time; W = int(sys.argv[3]); ts = [float(A[x]) if x in A else float(x) for x in sys.argv[4:]]; m = Motor(W, W * 16 // 9, float(os.environ.get('SS', 1))); I = []
        for t in ts:
            z = time.time(); f, h = cuadro(m, t); im = Image.fromarray(f); d = ImageDraw.Draw(im); s = W / 1080
            if os.environ.get('MARCO'): d.rectangle([86*s, 346*s, 918*s, 1344*s], outline=(255, 0, 80))
            if h.caja[0] < 86 or h.caja[1] < 346 or h.caja[2] > 918 or h.caja[3] > 1344: print('FUERA de la zona segura', t, [round(x) for x in h.caja])
            d.text((6, 4), f'{t:.2f}', fill=(120, 255, 120)); I.append(np.asarray(im)); print(round(t, 2), 'en', round(time.time() - z, 2), 's', flush=True)
        n = min(len(I), int(os.environ.get('COLS', 6))); I += [np.zeros_like(I[0])] * (-len(I) % n); Image.fromarray(np.vstack([np.hstack(I[i:i+n]) for i in range(0, len(I), n)])).save(sys.argv[2], quality=92)
    else:
        sal, W, fps, ss, sub, i0, i1, crf = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]), sys.argv[9]; H = W * 16 // 9; m = Motor(W, H, ss)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'medium', '-crf', crf, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', sal], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(cuadro(m, i / fps, sub, fps)[0].tobytes())
        p.stdin.close(); sys.exit(p.wait())
