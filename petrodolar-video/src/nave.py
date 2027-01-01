"""Petrolero y portacontenedores: mallas 3D pequeñas que navegan sobre el mapa, vistas desde lejos, con su estela."""
import math, numpy as np, moderngl
import geo
V = "#version 330\nin vec3 q,n; in vec4 c; uniform mat4 vp; uniform mat3 M; uniform vec3 o; uniform float esc; out vec3 N; out vec4 C; void main(){N=M*n; C=c; gl_Position=vp*vec4(o+M*q*esc,1.);}"
F = "#version 330\nin vec3 N; in vec4 C; out vec4 o; uniform float a; uniform vec4 tinte; void main(){vec3 n=normalize(N); float d=max(dot(n,normalize(vec3(-.55,.35,.75))),0.),e=max(dot(-n,normalize(vec3(-.55,.35,.75))),0.); vec3 k=C.rgb*(.40+.80*max(d,e*.6))*mix(vec3(.9,.96,1.08),vec3(1.05,1.,.93),d); o=vec4(mix(k,tinte.rgb*(.35+.8*max(d,e*.6)),tinte.a*step(.99,C.a)),C.a*a);}"
def _piezas():
    T = []
    def tri(a, b, c, col, haz=None):
        a, b, c = (np.array(x, float) for x in (a, b, c)); n = np.cross(b - a, c - a); n /= np.linalg.norm(n) + 1e-9
        if haz is not None and n @ np.array(haz) < 0: n = -n
        T.extend([[*p, *n, *col, 1.] for p in (a, b, c)])
    def quad(a, b, c, d, col, haz=None): tri(a, b, c, col, haz); tri(a, c, d, col, haz)
    def caja(x0, x1, y0, y1, z0, z1, col):
        quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), col, (0, 0, 1)); quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), col, (0, -1, 0)); quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), col, (0, 1, 0))
        quad((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1), col, (-1, 0, 0)); quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), col, (1, 0, 0))
    def casco(B, z1, lado, cub):
        an = lambda x: B * (1 - max(0, (x - .33) / .18) ** 2.2) if x > .33 else B * (1 - .22 * max(0, (-.42 - x) / .08)); X = np.linspace(-.5, .51, 30)
        for a, b in zip(X, X[1:]):
            for sg in (1, -1):
                quad((a, sg * an(a) * .92, -.02), (b, sg * an(b) * .92, -.02), (b, sg * an(b), z1 * .45), (a, sg * an(a), z1 * .45), (.50, .10, .07), (0, sg, 0)); quad((a, sg * an(a), z1 * .45), (b, sg * an(b), z1 * .45), (b, sg * an(b), z1), (a, sg * an(a), z1), lado, (0, sg, 0))
            quad((a, -an(a), z1), (b, -an(b), z1), (b, an(b), z1), (a, an(a), z1), cub, (0, 0, 1))
        quad((-.5, -an(-.5), -.02), (-.5, an(-.5), -.02), (-.5, an(-.5), z1), (-.5, -an(-.5), z1), lado, (-1, 0, 0))
    return T, caja, casco
BLA, GRI = (.93, .93, .90), (.62, .64, .66)
def petrolero():
    T, caja, casco = _piezas(); z = .062; casco(.088, z, (.09, .11, .15), (.58, .21, .14))
    caja(-.45, -.36, -.070, .070, z, z + .085, BLA); caja(-.44, -.385, -.086, .086, z + .085, z + .105, BLA); caja(-.485, -.462, -.022, .022, z, z + .115, (.85, .45, .10))
    caja(-.33, .38, -.007, .007, z + .008, z + .022, GRI); caja(-.33, .34, -.034, -.026, z + .004, z + .013, GRI); caja(-.33, .34, .026, .034, z + .004, z + .013, GRI)
    for x in np.linspace(-.27, .33, 7): caja(x - .004, x + .004, -.070, .070, z, z + .012, (.72, .32, .22))
    for y in (-1, 1): caja(.015, .035, y * .045 - .006, y * .045 + .006, z, z + .060, GRI)
    caja(.02, .03, -.060, .060, z + .014, z + .024, GRI); return np.array(T, "f4")
def contenedores():
    T, caja, casco = _piezas(); z = .070; casco(.080, z, (.08, .17, .30), (.30, .32, .34)); P = [(.72, .18, .13), (.12, .36, .62), (.90, .55, .12), (.20, .50, .30), (.80, .80, .78), (.45, .20, .45)]; r = np.random.RandomState(4)
    caja(-.30, -.25, -.076, .076, z, z + .135, BLA); caja(-.44, -.415, -.03, .03, z, z + .13, (.85, .45, .10))
    for x in [*np.linspace(-.48, -.36, 2), *np.linspace(-.22, .36, 8)]:
        for j in range(6): y = -.074 + j * .0247; h = r.randint(2, 5) * .022; k = r.randint(6); caja(x, x + .064, y, y + .0225, z, z + h, P[k])
    return np.array(T, "f4")
def transatlantico():
    """buque de línea de los años sesenta: casco oscuro, cubierta blanca corrida y dos chimeneas"""
    T, caja, casco = _piezas(); z = .060; casco(.070, z, (.07, .08, .11), (.74, .66, .52)); caja(-.36, .28, -.056, .056, z, z + .030, BLA); caja(-.31, .22, -.046, .046, z + .030, z + .056, BLA); caja(-.05, .18, -.038, .038, z + .056, z + .076, BLA); caja(.12, .17, -.060, .060, z + .076, z + .090, BLA)
    for x in (-.17, .02): caja(x, x + .062, -.019, .019, z + .056, z + .150, (.80, .16, .10)); caja(x - .002, x + .064, -.021, .021, z + .150, z + .168, (.06, .06, .08))
    for x in np.linspace(-.30, .18, 8):
        for y in (-1, 1): caja(x, x + .038, y * .054 - .006, y * .054 + .006, z + .030, z + .044, (.92, .62, .20))
    caja(.34, .345, -.003, .003, z, z + .15, GRI); caja(-.42, -.415, -.003, .003, z, z + .13, GRI); return np.array(T, "f4")
def avion():
    """avión de carga a reacción visto desde arriba"""
    T, caja, _ = _piezas(); tri = lambda a, b, c, col: T.extend([[*p, 0, 0, 1, *col, 1.] for p in (a, b, c)]); z = .20
    caja(-.44, .40, -.034, .034, z - .03, z + .03, BLA); tri((.40, .034, z + .03), (.40, -.034, z + .03), (.50, 0, z + .02), BLA); tri((-.44, .034, z + .03), (-.44, -.034, z + .03), (-.52, 0, z + .03), GRI)
    for s in (1, -1):
        tri((.12, s * .03, z), (-.08, s * .03, z), (-.20, s * .46, z), GRI); tri((.12, s * .03, z), (-.13, s * .46, z), (-.20, s * .46, z), GRI); tri((-.36, s * .03, z), (-.47, s * .03, z), (-.52, s * .17, z), GRI); [caja(x - .03, x + .05, s * y - .016, s * y + .016, z - .05, z - .005, (.30, .32, .36)) for x, y in ((.02, .17), (-.06, .30))]
    caja(-.50, -.38, -.006, .006, z + .03, z + .13, (.16, .30, .72)); return np.array(T, "f4")
def estela():
    """abanico de espuma: denso junto al casco y transparente hacia los bordes"""
    r = []; n = 14; p = lambda i, b: (lambda u: [-.42 - 1.7 * u, b * (.06 + .15 * u), .004, 0, 0, 1, .80, .91, .97, (0. if b else .55) * (1 - u) ** 1.5])(i / n)
    for i in range(n):
        for b in (-1, 1): r += [p(i, 0), p(i + 1, 0), p(i, b), p(i + 1, 0), p(i + 1, b), p(i, b)]
    return np.array(r, "f4")
def pinta(s, v, L, cm, k):
    """L = [(lon, lat, rumbo en el mapa en radianes desde el este, tamaño en anchos de cuadro, opacidad, tipo 0 petrolero | 1 contenedores | 3 transatlántico | 4 avión (+10 = sin estela), tinte rgba)]"""
    c = s.c
    if not hasattr(s, "nao"): s.pnv = c.program(vertex_shader=V, fragment_shader=F); f = lambda a: (c.vertex_array(s.pnv, [(c.buffer(a.tobytes()), "3f 3f 4f", "q", "n", "c")]), len(a)); s.nao = f(petrolero()), f(contenedores()), f(estela()), f(transatlantico()), f(avion())
    vp = tuple(v.vp.T.astype("f4").ravel()); up = np.array([0, 0, 1.])
    for lo, la, r, t, a, tipo, tin in L:
        if a <= .004: continue
        o = np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, .0006]); d = np.array([math.cos(r), math.sin(r), 0.]); M = np.stack([d, np.cross(up, d), up], 1)
        if max(abs(o[0]), abs(o[1])) > 1.6: continue
        c.enable(moderngl.BLEND); c.disable(moderngl.DEPTH_TEST); s.set(s.pnv, vp=vp, M=M, o=tuple(o), esc=t, a=a, tinte=(0., 0., 0., 0.)); tipo < 10 and s.nao[2][0].render()
        c.enable(moderngl.DEPTH_TEST); s.fm.depth_mask = True; s.set(s.pnv, o=tuple(o + np.array([0, 0, .02 * t])), tinte=tuple(tin)); s.nao[tipo % 10][0].render(); s.fm.depth_mask = False
