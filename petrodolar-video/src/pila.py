"""Pila de lingotes de oro y pila de barriles: mallas 3D pequeñas apoyadas sobre el mapa. La de oro se va quedando sin lingotes, de arriba abajo."""
import math, numpy as np, moderngl
import geo, nave
V = nave.V.replace("vec4(o+M*q*esc,1.);}", "vec4(o+M*q*esc,1.); gl_Position.z=gl_Position.z*.05-.94*gl_Position.w;}")      # siempre por delante del relieve, aunque el país se levante
F = """
#version 330
in vec3 N; in vec4 C; out vec4 o; uniform float a,brillo;
void main(){vec3 n=normalize(N),l=normalize(vec3(-.55,.40,.74)),l2=normalize(vec3(.70,-.30,.45)); float d=max(dot(n,l),0.); float s=pow(max(dot(n,normalize(l+vec3(0.,-.25,1.))),0.),22.),s2=pow(max(dot(n,l2),0.),8.);
 vec3 k=C.rgb*mix(vec3(.16,.13,.12),vec3(1.02),smoothstep(.05,.95,d))+C.rgb*vec3(1.,.82,.50)*s2*.22*brillo+vec3(1.,.90,.66)*s*.42*brillo; o=vec4(k,C.a*a);}
"""
def _lingotes():
    """capas que se cruzan; dentro de cada una el orden es irregular para que se vacíe de forma natural"""
    r = np.random.default_rng(3); V = []; l, w, h = .300, .150, .098
    for k, (nx, ny) in enumerate(((3, 6), (3, 5), (2, 5), (2, 4), (2, 3), (1, 2))):
        P = [(i, j) for i in range(nx) for j in range(ny)]; r.shuffle(P)
        for i, j in P:
            x, y, z = (i - (nx - 1) / 2) * l * 1.04 + r.normal(0, .004), (j - (ny - 1) / 2) * w * 1.07 + r.normal(0, .004), k * h * 1.02; T, _, _ = nave._piezas(); c = np.array([.93, .62, .17]) * r.uniform(.84, 1.08); e = .028
            B = [(x + a * l / 2, y + b * w / 2, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; U = [(x + a * (l / 2 - e), y + b * (w / 2 - e), z + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            def q(a, b, c_, d, haz):
                for t in ((a, b, c_), (a, c_, d)):
                    n = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])); n = n / np.linalg.norm(n); n = -n if n @ np.array(haz) < 0 else n; T.extend([[*p, *n, *c, 1.] for p in t])
            q(*U, (0, 0, 1)); [q(B[m], B[(m + 1) % 4], U[(m + 1) % 4], U[m], hz) for m, hz in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))]; V.append(np.array(T, "f4"))
    return V
def _barriles():
    V = []; R, H, n = .150, .46, 22; an = np.linspace(0, 2 * np.pi, n + 1); hex_ = lambda nx, ny, z: [((i - (nx - 1) / 2 + .5 * (j % 2) - .25) * R * 2.06, (j - (ny - 1) / 2) * R * 1.80, z) for j in range(ny) for i in range(nx)]
    for x, y, z in hex_(3, 3, 0) + hex_(2, 2, H * 1.02):
        T = []
        for z0, z1, r, col in ((0, .30, 1, (.16, .17, .20)), (.30, .36, 1.05, (.30, .31, .34)), (.36, .64, 1, (1., .46, .07)), (.64, .70, 1.05, (.30, .31, .34)), (.70, 1, 1, (.16, .17, .20))):
            for a, b in zip(an, an[1:]):
                p = lambda t, zz: (x + R * r * math.cos(t), y + R * r * math.sin(t), z + H * zz); m = [(math.cos(t), math.sin(t), 0) for t in (a, b)]; T += [[*p(a, z0), *m[0], *col, 1.], [*p(b, z0), *m[1], *col, 1.], [*p(b, z1), *m[1], *col, 1.], [*p(a, z0), *m[0], *col, 1.], [*p(b, z1), *m[1], *col, 1.], [*p(a, z1), *m[0], *col, 1.]]
        for a, b in zip(an, an[1:]):
            for r0, zz, col, dx in ((1, 1, (.22, .23, .26), 0), (.86, 1.005, (.90, .38, .07), 0), (.74, 1.01, (.97, .45, .10), 0), (.15, 1.015, (.15, .16, .18), .48), (.09, 1.015, (.15, .16, .18), -.52)): T += [[x + R * dx, y, z + H * zz, 0, 0, 1, *col, 1.]] + [[x + R * (dx + r0 * math.cos(t)), y + R * r0 * math.sin(t), z + H * zz, 0, 0, 1, *col, 1.] for t in (a, b)]
        V.append(np.array(T, "f4"))
    return V
def _sombra():
    T = []; n = 36; an = np.linspace(0, 2 * np.pi, n + 1); f = lambda t, r, a: [r * math.cos(t) * .86 + .10, r * math.sin(t) * .80 - .09, .003, 0, 0, 1, 0, .01, .02, a]
    for a, b in zip(an, an[1:]):
        for r0, r1, a0, a1 in ((0, .55, .75, .62), (.55, 1, .62, 0)): T += [f(a, r0, a0), f(b, r1, a1), f(a, r1, a1), f(a, r0, a0), f(b, r0, a0), f(b, r1, a1)]
    return np.array(T, "f4")
def pinta(s, v, L):
    """L = [(lon, lat, tamaño en anchos de cuadro, fracción que queda 0…1, tipo 0 oro | 1 barriles, opacidad, giro, altura)]"""
    c = s.c
    if not hasattr(s, "pil"):
        s.ppi = c.program(vertex_shader=V, fragment_shader=F); f = lambda a: c.vertex_array(s.ppi, [(c.buffer(a.tobytes()), "3f 3f 4f", "q", "n", "c")]); P = [_lingotes(), _barriles()]; s.pil = [(f(np.concatenate(q)), len(q), len(q[0])) for q in P]; s.pso = f(_sombra())
    s.set(s.ppi, vp=tuple(v.vp.T.astype("f4").ravel()))
    for lo, la, t, fr, tipo, a, r, z in L:
        o = np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, .0012 + z]); M = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1.]])
        if a <= .004 or t <= 1e-4 or max(abs(o[0]), abs(o[1])) > 1.6: continue
        va, n, k = s.pil[tipo]; x = max(0., min(1., fr)) * n; m = int(x + 1e-6); u = x - m; q = min(1., fr * 6)
        c.enable(moderngl.BLEND); c.disable(moderngl.DEPTH_TEST); s.set(s.ppi, M=M, o=tuple(o), esc=t, a=a * q, brillo=0.); s.pso.render()
        c.enable(moderngl.DEPTH_TEST); s.fm.depth_mask = True; s.set(s.ppi, a=a, brillo=1. if tipo == 0 else .45); m and va.render(vertices=m * k)
        if u > .01 and m < n: s.set(s.ppi, o=tuple(o + np.array([0, 0, (1 - u) ** 2 * .9 * t])), a=a * min(1., u * 2)); va.render(vertices=k, first=m * k)     # el que llega o se va, en el aire
        s.fm.depth_mask = False
