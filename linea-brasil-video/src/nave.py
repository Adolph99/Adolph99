"""Nao de finales del siglo XV: malla 3D pequeña que navega sobre el mapa, con su estela."""
import math, numpy as np, moderngl
import geo
V = "#version 330\nin vec3 q,n; in vec4 c; uniform mat4 vp; uniform mat3 M; uniform vec3 o; uniform float esc; out vec3 N; out vec4 C; void main(){N=M*n; C=c; gl_Position=vp*vec4(o+M*q*esc,1.);}"
F = "#version 330\nin vec3 N; in vec4 C; out vec4 o; uniform float a; void main(){vec3 n=normalize(N); float d=max(dot(n,normalize(vec3(-.55,.35,.75))),0.),e=max(dot(-n,normalize(vec3(-.55,.35,.75))),0.); o=vec4(C.rgb*(.42+.75*max(d,e*.75))*mix(vec3(.9,.96,1.08),vec3(1.05,1.,.93),d),C.a*a);}"
MAD, OSC, CUB, VELA, CRUZ = (.40, .23, .11), (.20, .11, .055), (.62, .44, .25), (.96, .92, .82), (.80, .10, .08)
def malla():
    T = []
    def tri(a, b, c, col): a, b, c = (np.array(x, float) for x in (a, b, c)); n = np.cross(b - a, c - a); n /= np.linalg.norm(n) + 1e-9; T.extend([[*p, *n, *col, 1.] for p in (a, b, c)])
    def quad(a, b, c, d, col): tri(a, b, c, col); tri(a, c, d, col)
    def rej(f, U, W, col):
        for i in range(len(U) - 1):
            for j in range(len(W) - 1): quad(f(U[i], W[j]), f(U[i + 1], W[j]), f(U[i + 1], W[j + 1]), f(U[i], W[j + 1]), col((U[i] + U[i + 1]) / 2, (W[j] + W[j + 1]) / 2))
    an = lambda x: .155 * (1 - max(0, (x - .05) / .47) ** 2.3) if x > .05 else .155 - .045 * ((.05 - x) / .55) ** 2
    ba = lambda x: .115 + .16 * max(0, (-.12 - x) / .38) ** 1.4 + .10 * max(0, (x - .18) / .32) ** 1.6
    X = np.linspace(-.5, .515, 26)
    for sg in (1, -1): rej(lambda x, w: (x + (.03 * w if x > .4 else 0), sg * max(an(x), .004) * (.55 + .45 * min(1, w * 1.7)) * (1 - .10 * max(0, w - .6)), -.03 + (ba(x) + .03) * w), X, np.linspace(0, 1, 7), lambda x, w: OSC if .55 < w < .72 or w > .92 else MAD)
    cu = lambda x: ba(x) - .035
    rej(lambda x, w: (x, w * an(x) * .93, cu(x)), X, np.linspace(-1, 1, 5), lambda x, w: CUB)
    rej(lambda y, w: (-.5, y * an(-.5), -.03 + (ba(-.5) + .03) * w), np.linspace(-1, 1, 4), np.linspace(0, 1, 4), lambda y, w: OSC if w > .6 else MAD)
    def palo(x, z0, z1, r, y0=0., y1=0., x1=None, col=OSC):
        x1 = x if x1 is None else x1; a, b = np.array([x, y0, z0]), np.array([x1, y1, z1]); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); P = [(math.cos(t) * u + math.sin(t) * v) * r for t in np.linspace(0, 2 * math.pi, 7)]
        for p, q in zip(P, P[1:]): quad(a + p, a + q, b + q * .7, b + p * .7, col)
    palo(.02, .05, .80, .012); palo(.30, .08, .60, .010); palo(-.33, .15, .56, .009); palo(.46, .17, .30, .009, x1=.70)
    def vela(x, z0, z1, h, bar, cruz):     # vela cuadra hinchada
        U = np.linspace(-1, 1, 14); W = np.linspace(0, 1, 12); f = lambda u, w: (x + .02 + bar * (1 - u * u * .85) * math.sin(math.pi * (.12 + .80 * (1 - w))), u * h * (1 - .10 * w), z0 + (z1 - z0) * w)
        k = lambda u, w: CRUZ if cruz and ((abs(u) < .16 and .16 < w < .88) or (abs(w - .56) < .10 and abs(u) < .55)) else VELA
        rej(f, U, W, k); palo(x + .02, z1, z1, .008, -h * .98, h * .98)
    vela(.02, .24, .66, .235, .13, True); vela(.30, .25, .52, .155, .09, False); vela(.02, .68, .78, .09, .04, False)
    U = np.linspace(0, 1, 7); A, B, C = np.array([-.14, 0, .22]), np.array([-.40, 0, .60]), np.array([-.52, 0, .28])     # vela latina
    def lat(u, w): p = A * (1 - u) + (B * (1 - w) + C * w) * u; return (p[0], .05 * math.sin(math.pi * u) * math.sin(math.pi * w) + .012, p[2])
    rej(lat, U, U, lambda u, w: VELA); palo(-.12, .19, .64, .008, x1=-.42)
    return np.array(T, "f4")
def estela():
    """abanico de espuma: denso junto al casco y transparente hacia los bordes"""
    r = []; n = 14; p = lambda i, b: (lambda u: [-.40 - 1.35 * u, b * (.07 + .17 * u), .004, 0, 0, 1, .80, .91, .97, (0. if b else .50) * (1 - u) ** 1.5])(i / n)
    for i in range(n):
        for b in (-1, 1): r += [p(i, 0), p(i + 1, 0), p(i, b), p(i + 1, 0), p(i + 1, b), p(i, b)]
    return np.array(r, "f4")
def pinta(s, v, L, cm, k):
    """L = [(lon, lat, rumbo en el mapa en radianes desde el este, tamaño en anchos de cuadro, opacidad)]"""
    c = s.c
    if not hasattr(s, "nao"): s.pnv = c.program(vertex_shader=V, fragment_shader=F); f = lambda a: (c.vertex_array(s.pnv, [(c.buffer(a.tobytes()), "3f 3f 4f", "q", "n", "c")]), len(a)); s.nao = f(malla()), f(estela())
    vp = tuple(v.vp.T.astype("f4").ravel())
    for lo, la, r, t, a in L:
        if a <= .004: continue
        o = np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, .0006]); ex = math.radians(max(0., 52 - math.degrees(v.p))); fr = np.array([math.sin(v.b), math.cos(v.b), 0.]); up = np.array([0, 0, 1.]) * math.cos(ex) + fr * math.sin(ex)
        d = np.array([math.cos(r), math.sin(r), 0.]); d = d - up * (d @ up); d /= np.linalg.norm(d); M = np.stack([d, np.cross(up, d), up], 1); Mp = np.stack([np.array([math.cos(r), math.sin(r), 0]), np.array([-math.sin(r), math.cos(r), 0]), np.array([0, 0, 1.])], 1)
        c.enable(moderngl.BLEND); c.disable(moderngl.DEPTH_TEST); s.set(s.pnv, vp=vp, M=Mp, o=tuple(o), esc=t, a=a); s.nao[1][0].render()
        c.enable(moderngl.DEPTH_TEST); s.fm.depth_mask = True; s.set(s.pnv, M=M, o=tuple(o + np.array([0, 0, .10 * t]))); c.clear if False else None; s.nao[0][0].render(); s.fm.depth_mask = False
