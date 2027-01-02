"""Pila de lingotes de oro y pila de barriles: mallas 3D apoyadas sobre el mapa, con biseles, reflejos de estudio que se mueven y brillo (bloom). La de oro se va quedando sin lingotes, de arriba abajo."""
import math, numpy as np, moderngl
import geo
V = """
#version 330
in vec3 q,n; in vec4 c; in vec3 e; uniform mat4 vp; uniform mat3 M; uniform vec3 o; uniform float esc; out vec3 N,L,E; out vec4 C;
void main(){N=M*n; C=c; L=q; E=e; gl_Position=vp*vec4(o+M*q*esc,1.); gl_Position.z=gl_Position.z*.05-.94*gl_Position.w;}"""      # siempre por delante del relieve, aunque el país se levante
F = """
#version 330
in vec3 N,L,E; in vec4 C; out vec4 o; uniform float a,t,pitch; uniform int tipo,bloom;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float ru(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float caja(vec2 p,vec2 b,float r){vec2 d=abs(p)-b+r; return length(max(d,0.))+min(max(d.x,d.y),0.)-r;}
vec3 estudio(vec3 r){      // lo que se refleja: techo tenue, dos focos grandes y una barra de luz que pasa despacio
 vec3 k=mix(vec3(.035,.028,.022),vec3(.34,.33,.34),smoothstep(-.15,1.,r.z)); vec3 l1=normalize(vec3(-.52+.16*sin(t*.55),.40,.76)),l2=normalize(vec3(.72,-.18+.12*cos(t*.45),.60));
 k+=vec3(1.,.95,.86)*1.25*smoothstep(.93,.997,dot(r,l1))+vec3(.95,.97,1.)*.85*smoothstep(.84,.97,dot(r,l2)); float b=r.x*.80+r.y*.42-(fract(t*.11)*3.2-1.6); k+=vec3(1.,.96,.88)*.85*exp(-b*b*260.)*smoothstep(.15,.6,r.z); return k;}
void main(){
 if(tipo==2){if(bloom==1) discard; o=vec4(C.rgb,C.a*a); return;}
 vec3 n=normalize(N); vec2 m=vec2(atan(n.y,n.x)*.35+L.x+L.y*.3,L.z+L.y);
 vec3 v=normalize(vec3(-L.x*.75,-L.y*.75-.55-pitch,1.9)); vec3 k; float ao=C.a;
 if(tipo==0){
  vec2 g=L.xy*26.+E.z*7.; vec2 w=vec2(ru(g+.6)-ru(g-.6),ru(g.yx+3.7)-ru(g.yx+2.3)); vec2 w2=vec2(ru(L.xy*7.+E.z*3.)-.5,ru(L.yx*7.+E.z*5.)-.5); n=normalize(n+vec3(w*.045+w2*.16,0.));      // superficie fundida: ondas suaves
  float sello=0.; if(abs(E.x)<2.){vec2 u=E.xy*vec2(2.,1.); float d=caja(u,vec2(1.28,.56),.16); float s1=exp(-pow(d/.05,2.)); float z=0.; for(int i=0;i<4;i++){float d2=caja(u-vec2(-.66+.44*float(i),.10),vec2(.13,.24),.07); z=max(z,exp(-pow(d2/.045,2.)));} z=max(z,smoothstep(.05,.02,caja(u-vec2(0.,-.33),vec2(.62,.045),.02))); sello=max(s1,z); n=normalize(n+vec3(.35*sello*sign(u.y),-.35*sello,0.));}
  vec3 F0=vec3(1.,.735,.315); float fr=pow(1.-max(dot(n,v),0.),5.); vec3 e=estudio(reflect(-v,n)),e2=estudio(normalize(n+vec3(0.,0.,.25))); k=e*(F0+(1.-F0)*fr)*.95+e2*F0*.50+F0*vec3(.36,.29,.17); k*=mix(.16,1.,ao)*(1.-.42*sello)*C.rgb;}
 else {
  float sucio=ru(m*vec2(30.,11.))*.6+ru(m*vec2(80.,40.))*.4; n=normalize(n+vec3(ru(L.xy*40.)-.5,ru(L.yx*40.)-.5,0.)*.07); float d=max(dot(n,normalize(vec3(-.55,.40,.74))),0.); float fr=.05+.55*pow(1.-max(dot(n,v),0.),4.); vec3 e=estudio(reflect(-v,n));
  k=C.rgb*(.16+.95*d)*mix(.80,1.08,sucio)+e*fr*1.15+e*C.rgb*.22; k=mix(k,k*vec3(.62,.52,.46),smoothstep(.66,.86,sucio)*.5); k*=mix(.10,1.,ao);}
 if(bloom==1){vec3 x=max(k-(tipo==0?.98:1.05),0.); x=x/(1.+x*1.2); o=vec4(x*vec3(1.,.86,.62)*(tipo==0?.34:.35)*a,1.); return;}
 o=vec4(1.-exp(-k*1.25),a);}
"""
def _tri(T, P, n, c, ao, e):
    for p, m, x, u in zip(P, n if np.ndim(n) == 2 else [n] * 3, ao, e): T.append([*p, *m, *c, x, *u])
def _lingotes():
    """capas que se cruzan; dentro de cada una el orden es irregular para que se vacíe de forma natural"""
    r = np.random.default_rng(3); V_ = []; l, w, h = .300, .150, .098; Q = ((-1, -1), (1, -1), (1, 1), (-1, 1)); no = lambda q: q / np.linalg.norm(q)
    for k, (nx, ny) in enumerate(((3, 6), (3, 5), (2, 5), (2, 4), (2, 3), (1, 2))):
        P = [(i, j) for i in range(nx) for j in range(ny)]; r.shuffle(P)
        for i, j in P:
            x, y, z = (i - (nx - 1) / 2) * l * 1.05 + r.normal(0, .005), (j - (ny - 1) / 2) * w * 1.09 + r.normal(0, .005), k * h * 1.01; g = r.normal(0, .022); cg, sg = math.cos(g), math.sin(g); T = []; c = np.ones(3) * r.uniform(.90, 1.06); id_ = float(r.uniform(0, 9)); e, b = .026, .012
            R = lambda a, b_, zz: (x + a * cg - b_ * sg, y + a * sg + b_ * cg, z + zz); an = lambda s_, t_, q: (s_ * (l / 2 - q), t_ * (w / 2 - q))
            A = [R(*an(s_, t_, 0), 0) for s_, t_ in Q]; B = [R(*an(s_, t_, e * .86), h - b) for s_, t_ in Q]; U = [R(*an(s_, t_, e + b), h) for s_, t_ in Q]; lat = [no(np.array([*d, .26])) for d in ((0, -1), (1, 0), (0, 1), (-1, 0))]; up = np.array([0, 0, 1.]); fuera = (9., 9., id_); uv = [(s_ * .94, t_ * .90, id_) for s_, t_ in Q]
            for a_, b_, c_ in ((0, 1, 2), (0, 2, 3)): _tri(T, [U[a_], U[b_], U[c_]], up, c, (1, 1, 1), [uv[a_], uv[b_], uv[c_]])
            for m in range(4):
                n_ = (m + 1) % 4; L = np.array(lat[m])
                for (p, s_, t_), nn, ao in ((((A[m], A[n_], B[n_])), (L, L, L), (.06, .06, .85)), ((A[m], B[n_], B[m]), (L, L, L), (.06, .85, .85)), ((B[m], B[n_], U[n_]), (L, L, up), (.95, .95, 1)), ((B[m], U[n_], U[m]), (L, up, up), (.95, 1, 1))): _tri(T, (p, s_, t_), np.array(nn), c, ao, [fuera] * 3)
            V_.append(np.array(T, "f4"))
    return V_
def _barriles():
    """bidones de acero con aros, tapa hundida y tapones; franja naranja"""
    V_ = []; R, H, n = .150, .46, 40; an = np.linspace(0, 2 * np.pi, n + 1); hex_ = lambda nx, ny, z: [((i - (nx - 1) / 2 + .5 * (j % 2) - .25) * R * 2.10, (j - (ny - 1) / 2) * R * 1.84, z) for j in range(ny) for i in range(nx)]; AC, NA, NE = (.085, .10, .13), (1., .36, .04), (.05, .055, .065)
    pf = [(0, .97, NE, .05), (.03, 1.02, NE, .10), (.06, 1., AC, .15), (.29, 1., AC, .45), (.31, 1.035, AC, .5), (.345, 1.035, NA, .55), (.365, 1., NA, .6), (.635, 1., NA, .8), (.655, 1.035, NA, .82), (.69, 1.035, AC, .85), (.71, 1., AC, .88), (.95, 1., AC, 1.), (.965, 1.03, NE, 1.), (.995, 1.03, NE, 1.), (1.005, 1.00, NE, 1.), (1.0, .95, NE, .95), (.965, .93, NA, .45), (.962, .80, NA, .85), (.975, .76, NA, 1.), (.975, .0, NA, 1.)]
    for x, y, z in hex_(3, 3, 0) + hex_(2, 2, H * 1.02):
        T = []; f = (9., 9., x)
        for (z0, r0, c0, a0), (z1, r1, c1, a1) in zip(pf, pf[1:]):
            d = np.array([(z1 - z0) * H, (r0 - r1) * R]); d = d / (np.linalg.norm(d) + 1e-9)
            for a, b in zip(an, an[1:]):
                p = lambda t, zz, r_: (x + R * r_ * math.cos(t), y + R * r_ * math.sin(t), z + H * zz); m = lambda t: (math.cos(t) * d[0], math.sin(t) * d[0], d[1])
                _tri(T, (p(a, z0, r0), p(b, z0, r0), p(b, z1, r1)), np.array((m(a), m(b), m(b))), c1, (a0, a0, a1), [f] * 3); _tri(T, (p(a, z0, r0), p(b, z1, r1), p(a, z1, r1)), np.array((m(a), m(b), m(a))), c1, (a0, a1, a1), [f] * 3)
        for rr, dx, dy in ((.13, .66, .1),):
            for a, b in zip(an[::2], an[2::2]):
                p = lambda t, zz, q=1.: (x + R * (dx + rr * q * math.cos(t)), y + R * (dy + rr * q * math.sin(t)), z + H * zz); S = lambda t: (math.cos(t), math.sin(t), .2)
                _tri(T, (p(a, .97), p(b, .97), p(b, 1.01)), np.array((S(a), S(b), S(b))), NE, (.4, .4, 1), [f] * 3); _tri(T, (p(a, .97), p(b, 1.01), p(a, 1.01)), np.array((S(a), S(b), S(a))), NE, (.4, 1, 1), [f] * 3); _tri(T, (p(a, 1.01), p(b, 1.01), p(0, 1.01, 0)), (0, 0, 1), NE, (1, 1, 1), [f] * 3)
        V_.append(np.array(T, "f4"))
    return V_
def _mueve(a, x, y): a = a.copy(); a[:, 0] += x; a[:, 1] += y; return a
def _centra(a): return _mueve(a, *(-(a[:, :2].max(0) + a[:, :2].min(0)) / 2))
def _sombra():
    T = []; n = 48; an = np.linspace(0, 2 * np.pi, n + 1); f = lambda t, r, a: [r * math.cos(t) * .90 + .11, r * math.sin(t) * .84 - .10, .003, 0, 0, 1, 0, .006, .012, a, 0, 0, 0]
    for a, b in zip(an, an[1:]):
        for r0, r1, a0, a1 in ((0, .5, .88, .80), (.5, .72, .80, .42), (.72, 1.08, .42, 0)): T += [f(a, r0, a0), f(b, r1, a1), f(a, r1, a1), f(a, r0, a0), f(b, r0, a0), f(b, r1, a1)]
    return np.array(T, "f4")
def pinta(s, v, L, t=0., bloom=False, sombra=True):
    """L = [(lon, lat, tamaño en anchos de cuadro, fracción que queda 0…1, tipo 0 oro | 1 barriles, opacidad, giro, altura)]; bloom = solo el exceso de luz, a la textura del resplandor"""
    c = s.c
    if not hasattr(s, "pil"):
        s.ppi = c.program(vertex_shader=V, fragment_shader=F); f = lambda a: c.vertex_array(s.ppi, [(c.buffer(a.tobytes()), "3f 3f 4f 3f", "q", "n", "c", "e")]); G_, B_ = _lingotes(), _barriles(); uno = lambda q: _centra(q[0]); tres = lambda q: [np.concatenate([_mueve(_centra(q[0]), x, y) for x, y in ((-.27, .16), (.27, .16), (0, -.14))])]; P = [G_, B_, [uno(G_)], [uno(B_)], tres(B_)]; s.pil = [(f(np.concatenate(q)), len(q), len(q[0])) for q in P]; s.pso = f(_sombra())
    s.set(s.ppi, vp=tuple(v.vp.T.astype("f4").ravel()), t=t, pitch=math.sin(v.p) * 1.2, bloom=int(bloom))
    for lo, la, tam, fr, tipo, a, r, z in L:
        o = np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, .0012 + z]); M = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1.]])
        if a <= .004 or tam <= 1e-4 or max(abs(o[0]), abs(o[1])) > 1.6: continue
        va, n, k = s.pil[tipo]; x = max(0., min(1., fr)) * n; m = int(x + 1e-6); u = x - m; q = min(1., fr * 6)
        if not bloom: c.enable(moderngl.BLEND); c.disable(moderngl.DEPTH_TEST); s.set(s.ppi, M=M, o=tuple(o), esc=tam, a=a * q, tipo=2); sombra and s.pso.render(); c.enable(moderngl.DEPTH_TEST); s.fm.depth_mask = True
        s.set(s.ppi, M=M, o=tuple(o), esc=tam, a=a, tipo=int(tipo in (1, 3, 4))); m and va.render(vertices=m * k)
        if u > .01 and m < n: s.set(s.ppi, o=tuple(o + np.array([0, 0, (1 - u) ** 2 * .9 * tam])), a=a * min(1., u * 2)); va.render(vertices=k, first=m * k)     # el que llega o se va, en el aire
        if not bloom: s.fm.depth_mask = False
