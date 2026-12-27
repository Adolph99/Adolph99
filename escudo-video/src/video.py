"""python3 src/video.py hoja salida.jpg ancho t1 t2 …   |   python3 src/video.py tramo salida.mp4 ancho fps ss sub i0 i1 crf"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escenas as E
from motor import Motor, suave
from textos import Hoja
from PIL import Image, ImageDraw
# escena, inicio, fin, fundido de entrada (s)
# Pulsos de la canción: 129 por minuto; se queda casi muda de 18,3 a 25,6 y vuelve de golpe en el pulso 55 (25,66 s)
def b(n): return .13 + .4642 * n
PLAN = [('sol', 0, b(6) + .1, 0), ('viento', b(6) - .1, b(10), .2), ('venus', b(10), b(13), 0), ('marte', b(13), b(16), 0), ('escudo', b(16), b(22), 0), ('polon', b(22), b(24), 0), ('polos', b(24), b(26), 0), ('cuelan', b(26), b(30), 0),
        ('orbita', b(30), b(33), 0), ('aurora', b(33), b(37) + .06, 0), ('cola', b(37) - .06, b(41) + .06, .12), ('nucleo', b(41) - .06, b(45), .12), ('doble', b(45), b(48) + .1, 0), ('final', b(48) - .1, b(55), .2), ('cosmicos', b(55), b(60), 0), ('burbuja', b(60), 35.0, 0)]
FIN = 35.0
FN = dict(sol=E.e_sol, viento=E.e_viento, venus=E.e_venus, marte=E.e_marte, escudo=E.e_escudo, polon=lambda m, t, D: E.e_polo(m, t, D, 1), polos=lambda m, t, D: E.e_polo(m, t, D, -1), cuelan=E.e_cuelan, orbita=E.e_orbita, aurora=E.e_aurora, cola=E.e_cola, nucleo=E.e_nucleo, doble=E.e_doble, final=E.e_final, cosmicos=E.e_cosmicos, burbuja=E.e_burbuja)
B = (1., 1., 1.); OR = (1., .80, .48); AZ = (.62, .87, 1.); RO = (1., .58, .44); VE = (.50, 1., .72); VI = (.80, .74, 1.); GR = (.90, .92, .96)
# inicio, fin, línea base (px de 1920), tamaño, color, peso, texto
_T = [('sol', .35, 0, [(1100, 108, B, 1, 'EL SOL')]), ('sol', .60, 0, [(1162, 48, B, 0, 'lanza un millón de toneladas'), (1214, 48, B, 0, 'de plasma cada segundo')]), ('sol', 0, 0, [(1312, 62, B, 1, '@km')]),
      ('viento', .2, 0, [(1110, 104, OR, 1, 'VIENTO SOLAR')]), ('viento', .42, 0, [(1180, 56, B, 0, '1.500.000 km/h')]),
      ('venus', .04, 0, [(1110, 104, OR, 1, 'VENUS'), (1172, 48, GR, 0, 'sin escudo magnético')]), ('marte', .04, 0, [(1110, 104, RO, 1, 'MARTE'), (1172, 48, GR, 0, 'lo perdió, y casi todo su aire')]),
      ('escudo', .46, 0, [(1110, 104, AZ, 1, 'ESCUDO MAGNÉTICO')]), ('escudo', .93, 0, [(1172, 48, GR, 0, 'la Tierra desvía el golpe')]), ('polon', .03, 0, [(1130, 92, AZ, 1, 'POLO NORTE')]), ('polos', .03, 0, [(1130, 92, AZ, 1, 'POLO SUR')]),
      ('cuelan', .10, 0, [(1130, 92, B, 1, 'ALGUNAS SE CUELAN')]), ('cuelan', .46, 0, [(1190, 48, AZ, 0, 'bajan en espiral por el campo')]), ('orbita', .10, b(37) - b(33) - .1, [(1110, 104, VE, 1, 'AURORA')]),
      ('cola', .15, 0, [(1110, 104, AZ, 1, 'COLA MAGNÉTICA'), (1172, 48, GR, 0, 'llega más allá de la Luna')]), ('nucleo', .15, 0, [(1130, 104, OR, 1, 'EL GENERADOR'), (1192, 48, GR, 0, 'hierro líquido en movimiento')]),
      ('doble', .03, 0, [(812, 78, AZ, 1, 'CON ESCUDO'), (1322, 78, RO, 1, 'SIN ESCUDO')]), ('final', .25, -1.05, [(1110, 84, B, 1, 'EL ESCUDO DE LA TIERRA')]), ('final', .75, -1.05, [(1172, 48, RO, 0, 'se debilitó un 9 % en 200 años')]),
      ('cosmicos', .46, 0, [(1110, 104, VI, 1, 'RAYOS CÓSMICOS')]), ('cosmicos', .80, 0, [(1172, 48, GR, 0, 'restos de estrellas que explotaron')]), ('burbuja', .10, -5.25, [(1130, 92, VI, 1, '¿QUIÉN LOS FRENA?')]),
      ('burbuja', 4 * .4642, -1.0, [(1130, 104, OR, 1, 'EL SOL NOS PROTEGE')]), ('burbuja', 5 * .4642, -1.0, [(1192, 48, GR, 0, 'su viento infla una burbuja'), (1244, 48, GR, 0, 'que frena unos 3 de cada 4')])]
_P = {p[0]: p for p in PLAN}
TXT = [(_P[e][1] + a, _P[e][2] + z - (.12 if e in ('sol', 'cola', 'doble') else 0), *l) for e, a, z, L in _T for l in L]
def rotulos(W, H, t):
    h = Hoja(W, H)
    for a, z, y, tam, col, p, s in TXT:
        if not a - .02 <= t <= z: continue
        k = suave(a, a + .24, t) if a > 0 else 1.; o = k * suave(z, z - .14, t); tr = tam * .035 if p else 1.
        if s == '@km': v = np.exp(np.log(149_600_000) * (1 - suave(0, 2.85, t) ** 1.1) + np.log(1_440_000) * suave(0, 2.85, t) ** 1.1); s = f'{int(v):,} km'.replace(',', '.')
        h.linea(s, y, tam, col, o, p, tr, dy=(1 - k) * 14, cort=1.)
    return h
def cuadro(m, t, sub=1, fps=30):
    m.vista = (0, 0, m.W, m.H); t = min(t, FIN - 1e-3); act = [p for p in PLAN if p[1] <= t < p[2]]; O = {}; m.acum.use(); m.acum.clear(0, 0, 0, 1); n = sub
    for j in range(n):
        ts = min(t + j / n * .5 / fps, FIN - 1e-3); w = 1.
        for i, (id_, a, z, f) in reversed(list(enumerate(act))):
            k = suave(a, a + f, t) if f else 1.; pe = w * k; w *= 1 - k
            if pe < .002: continue
            m.limpia(); o = FN[id_](m, ts - a, z - a); m.suma(pe / n)
            if j == 0:
                for c, v in o.items(): O[c] = O.get(c, 0) + np.asarray(v, float) * pe
                O['_' + id_] = pe
    lim = dict(kana=0., kdest=0., negro=0.); O = {c: (tuple(v) if np.ndim(v) else float(v)) for c, v in O.items() if c[0] != '_'}; O['semi'] = (t * 7.13) % 5; go = np.exp(-(((t - .13) / .4642) % 1) * 4.5) * (t < 18.3 or t > 25.6); O['expo'] = O.get('expo', 1.) * (1 + .07 * go); O['gan'] = O.get('gan', .2) + .035 * go
    h = rotulos(*m.sal, t); return m.revela(h.rgba(), **O), h
if __name__ == '__main__':
    q = sys.argv[1]
    if q == 'hoja':
        W = int(sys.argv[3]); ts = [float(x) for x in sys.argv[4:]]; m = Motor(W, W * 16 // 9, float(os.environ.get('SS', 1))); I = []
        for t in ts:
            f, h = cuadro(m, t); im = Image.fromarray(f); d = ImageDraw.Draw(im); s = W / 1080
            if os.environ.get('MARCO'): d.rectangle([86*s, 346*s, 918*s, 1344*s], outline=(255, 0, 80))
            if h.caja[0] < 86 or h.caja[1] < 346 or h.caja[2] > 918 or h.caja[3] > 1344: print('FUERA de la zona segura', t, [round(x) for x in h.caja])
            d.text((6, 4), f'{t:.2f}', fill=(120, 255, 120)); I.append(np.asarray(im))
        n = min(len(I), int(os.environ.get('COLS', 6))); I += [np.zeros_like(I[0])] * (-len(I) % n); Image.fromarray(np.vstack([np.hstack(I[i:i+n]) for i in range(0, len(I), n)])).save(sys.argv[2], quality=92)
    else:
        sal, W, fps, ss, sub, i0, i1, crf = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]), sys.argv[9]; H = W * 16 // 9; m = Motor(W, H, ss)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'medium', '-crf', crf, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', sal], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(cuadro(m, i / fps, sub, fps)[0].tobytes())
        p.stdin.close(); sys.exit(p.wait())
