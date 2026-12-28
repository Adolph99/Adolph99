"""python3 src/video.py hoja salida.jpg ancho t1 t2 …   |   python3 src/video.py tramo salida.mp4 ancho fps ss sub i0 i1 crf"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escenas as E
from motor import Motor, suave
from textos import Hoja
from PIL import Image, ImageDraw
# escena, inicio, fin, fundido de entrada (s)
# Primera parte: cortes del reel original, con su audio. De 25 a 31,9 el mismo audio casi inaudible, creciendo; en 31,9 vuelve el ritmo (tools/mezcla.py)
PLAN = [('sol', 0, 3.4, 0), ('viento', 3.4, 4.83, 0), ('venus', 4.83, 6.0, 0), ('marte', 6.0, 6.8, 0), ('nada', 6.8, 7.33, 0), ('escudo', 7.33, 9.56, 0), ('polon', 9.56, 10.93, 0), ('polos', 10.93, 11.73, 0), ('cuelan', 11.73, 13.93, 0), ('aurora', 13.93, 15.3, 0), ('orbita', 15.3, 16.1, 0),
        ('cola', 16.1, 18.3, 0), ('nucleo', 18.3, 19.66, 0), ('vanallen', 19.66, 20.46, 0), ('doble', 20.46, 21.83, 0), ('ancho', 21.83, 22.7, 0), ('final', 22.7, 24.0, 0), ('lejos', 24.0, 40.6, 0)]
FIN = 40.6; CORTES = [p[1] for p in PLAN[1:]] + [2.9]; ANGULOS = [8.19, 8.73, 9.01, 9.96, 10.37, 11.18, 16.92, 17.46, 19.09, 22.09, 23.45]
FN = dict(sol=E.e_sol, viento=E.e_viento, venus=E.e_venus, marte=E.e_marte, escudo=E.e_escudo, polon=lambda m, t, D: E.e_polo(m, t, D, 1), polos=lambda m, t, D: E.e_polo(m, t, D, -1), cuelan=E.e_cuelan, orbita=E.e_orbita, aurora=E.e_aurora, cola=E.e_cola, nucleo=E.e_nucleo, doble=E.e_doble, final=E.e_final, nada=E.e_nada, vanallen=E.e_vanallen, ancho=E.e_ancho, lejos=E.e_lejos)
B = (1., 1., 1.); OR = (1., .80, .48); AZ = (.62, .87, 1.); RO = (1., .58, .44); VE = (.50, 1., .72); VI = (.80, .74, 1.); GR = (.90, .92, .96)
# inicio, fin, línea base (px de 1920), tamaño, color, peso, texto
_T = [('sol', .55, -.55, [(1100, 108, B, 1, 'EL SOL')]), ('sol', .85, -.55, [(1162, 48, B, 0, 'lanza un millón de toneladas'), (1214, 48, B, 0, 'de plasma cada segundo')]), ('sol', 0, -.55, [(1312, 62, B, 1, '@km')]), ('sol', 2.93, 0, [(1110, 104, OR, 1, 'TORMENTA SOLAR')]),
      ('viento', .05, 0, [(1110, 104, OR, 1, 'VIENTO SOLAR')]), ('viento', .22, 0, [(1180, 56, B, 0, '1.500.000 km/h')]), ('venus', .04, 0, [(1110, 104, OR, 1, 'VENUS'), (1172, 48, GR, 0, 'sin escudo magnético')]), ('marte', .02, 0, [(1110, 104, RO, 1, 'MARTE'), (1172, 48, GR, 0, 'perdió su escudo y sus mares')]),
      ('nada', .03, 0, [(980, 104, B, 1, '¿Y LA TIERRA?')]), ('escudo', .30, 0, [(1110, 104, AZ, 1, 'ESCUDO MAGNÉTICO')]), ('escudo', .75, 0, [(1172, 48, GR, 0, 'desvía el golpe')]), ('polon', .25, 0, [(1130, 92, AZ, 1, 'POLO NORTE')]), ('polos', .05, 0, [(1130, 92, AZ, 1, 'POLO SUR')]),
      ('cuelan', .10, 0, [(1130, 92, B, 1, 'ALGUNAS SE CUELAN')]), ('cuelan', .50, 0, [(1190, 48, AZ, 0, 'bajan en espiral por el campo')]), ('aurora', .05, .8, [(1110, 104, VE, 1, 'AURORA')]), ('cola', .12, 0, [(1110, 104, AZ, 1, 'COLA MAGNÉTICA'), (1172, 48, GR, 0, 'llega más allá de la Luna')]),
      ('nucleo', .05, 0, [(1130, 104, OR, 1, 'EL GENERADOR'), (1192, 48, GR, 0, 'hierro líquido en movimiento')]), ('vanallen', .03, 0, [(1130, 104, VI, 1, 'VAN ALLEN'), (1192, 48, GR, 0, 'cinturones de partículas atrapadas')]), ('doble', .03, 0, [(812, 78, AZ, 1, 'CON ESCUDO'), (1322, 78, RO, 1, 'SIN ESCUDO')]),
      ('final', .10, .75, [(1110, 84, B, 1, 'EL ESCUDO DE LA TIERRA')]), ('final', .50, .75, [(1172, 48, RO, 0, 'se debilitó un 9 % en 200 años')]), ('lejos', E.GOLPE + .46, -5.6, [(1300, 96, VI, 1, 'RAYOS CÓSMICOS')])]
_P = {p[0]: p for p in PLAN}
TXT = [(_P[e][1] + a, _P[e][2] + z, *l) for e, a, z, L in _T for l in L]
def rotulos(W, H, t):
    h = Hoja(W, H)
    for a, z, y, tam, col, p, s in TXT:
        if not a - .02 <= t <= z: continue
        k = suave(a, a + .24, t) if a > 0 else 1.; o = k * suave(z, z - .14, t); tr = tam * .035 if p else 1.
        if s == '@km': v = np.exp(np.log(149_600_000) * (1 - suave(0, 2.75, t) ** 1.1) + np.log(1_440_000) * suave(0, 2.75, t) ** 1.1); s = f'{int(v):,} km'.replace(',', '.')
        h.linea(s, y, tam, col, o, p, tr, dy=(1 - k) * 14, cort=1.)
    return h
def cuadro(m, t, sub=1, fps=30):
    m.vista = (0, 0, m.W, m.H); t = min(t, FIN - 1e-3); act = [p for p in PLAN if p[1] <= t < p[2]]; O = {}; m.acum.use(); m.acum.clear(0, 0, 0, 1); n = sub; tags = []
    for j in range(n):
        ts = min(t + j / n * .5 / fps, FIN - 1e-3); w = 1.
        for i, (id_, a, z, f) in reversed(list(enumerate(act))):
            k = suave(a, a + f, t) if f else 1.; pe = w * k; w *= 1 - k
            if pe < .002: continue
            m.limpia(); o = FN[id_](m, ts - a, z - a)
            if id_ not in ('doble', 'aurora'): E.polvo(m, m._c, ts, .8 if id_ in ('sol', 'viento', 'nada') else 1.)
            m.suma(pe / n)
            if j == 0:
                tags += [(*q[:4], q[4] * pe) for q in o.pop('_tag', [])]
                for c, v in o.items(): O[c] = O.get(c, 0) + np.asarray(v, float) * pe
                O['_' + id_] = pe
    lim = dict(kana=0., kdest=0., negro=0.); O = {c: (tuple(v) if np.ndim(v) else float(v)) for c, v in O.items() if c[0] != '_'}; O['semi'] = (t * 7.13) % 5; pu, dd = ((t - 7.36) / .5455, 7.3 < t < 24.9) if t < 25.5 else ((t - 31.9) / .5455, t > 32.4); go = np.exp(-(pu % 1) * 4.5) * dd; fl = sum(np.exp(-(t - x) * 13) for x in CORTES if 0 <= t - x < .4) + .4 * sum(np.exp(-(t - x) * 16) for x in ANGULOS if 0 <= t - x < .4); O['expo'] = O.get('expo', 1.) * (1 + .06 * go + .45 * fl); O['gan'] = O.get('gan', .2) + .03 * go + .08 * fl
    h = rotulos(*m.sal, t)
    for s, x, y, tam, op in tags: h.linea(s, y, tam, B, op, 0, 1., x=x, sombra=.8)
    return m.revela(h.rgba(), **O), h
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
