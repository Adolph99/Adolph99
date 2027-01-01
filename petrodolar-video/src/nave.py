"""Petrolero y portacontenedores: mallas 3D pequeñas que navegan sobre el mapa, vistas desde lejos, con su estela."""
import math, numpy as np, moderngl
import geo
V = "#version 330\nin vec3 q,n; in vec4 c; uniform mat4 vp; uniform mat3 M; uniform vec3 o; uniform float esc; out vec3 N,L; out vec4 C; void main(){N=M*n; C=c; L=q; gl_Position=vp*vec4(o+M*q*esc,1.);}"
F = """
#version 330
in vec3 N,L; in vec4 C; out vec4 o; uniform float a,t,pitch; uniform vec4 tinte; uniform int modo;      // modo 0 barco | 1 estela | 2 sombra | 3 solo luces (resplandor)
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float ru(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){
 if(modo==2){vec2 u=L.xy/vec2(.56,.115); o=vec4(0.,.006,.012,.72*a*smoothstep(1.15,.55,length(u))); return;}
 if(modo==1){      // espuma: bigotes de proa, surco de la hélice y olas en V que se abren y se apagan
  float x=-L.x, y=abs(L.y); float d=x+.5; if(d<0.) discard; vec2 f=vec2(L.x*15.+t*3.2,L.y*34.); float n=ru(f)*.6+ru(f*2.3+4.)*.4;
  float cola=max(x-.44,0.), aten=exp(-cola*1.15); float surco=smoothstep(.052+.040*cola,.0,y)*step(.44,x)*exp(-cola*1.5)*(.50+.75*n);
  float b=.018+.20*pow(max(d,0.),.86); float v1=exp(-pow((y-b)/(.010+.016*d),2.))*(.05+1.25*n*n)*aten*smoothstep(0.,.10,d)*smoothstep(1.5,.5,d)*.85; float fase=y*95.-d*36.+t*7.; float olas=max(0.,sin(fase))*smoothstep(b,b*.45,y)*smoothstep(.2,.7,d)*exp(-d*.95)*.20*(.5+n);
  float pro=exp(-pow((y-.088)/.018,2.))*smoothstep(.02,.16,d)*smoothstep(.95,.30,d)*(.25+.9*n)*.75;
  float q=clamp(surco*.95+v1*.62+olas+pro,0.,1.)*smoothstep(2.15,1.4,d); o=vec4(mix(vec3(.50,.68,.78),vec3(.96,.99,1.),q),q*a); return;}
 if(C.r>1.){float par=.86+.14*sin(t*3.+L.x*40.); o=vec4(modo==3?(C.rgb-.8)*.55*par*a:min(C.rgb,1.),modo==3?1.:a); return;}
 if(modo==3) discard;
 vec3 n=normalize(N); vec3 sol=normalize(vec3(-.55,.38,.74)),v=normalize(vec3(0.,-.35-pitch,1.)); float d=max(dot(n,sol),0.); float cie=.5+.5*n.z; float sp=pow(max(dot(n,normalize(sol+v)),0.),38.)*.55; float fr=pow(1.-max(dot(n,v),0.),3.);
 float uso=ru(L.xy*vec2(24.,90.))*.6+ru(L.xy*vec2(90.,160.)+3.)*.4; float ao=mix(.42,1.,smoothstep(-.02,.085,L.z));
 vec3 c=mix(C.rgb,tinte.rgb,tinte.a*step(.99,C.a)); c=c*c*.55+c*.45; vec3 k=c*(vec3(.17,.21,.28)*cie+vec3(1.18,1.08,.94)*d)*ao*mix(.80,1.08,uso)+vec3(1.,.96,.88)*sp+vec3(.20,.28,.38)*fr*.35; o=vec4(1.-exp(-k*1.45),a);}
"""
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
BLA, GRI = (.93, .93, .90), (.62, .64, .66); LUZ = (1.9, 1.55, 1.05)      # un color por encima de 1 es una luz encendida
def petrolero():
    T, caja, casco = _piezas(); z = .062; casco(.088, z, (.09, .11, .15), (.58, .21, .14))
    caja(-.45, -.36, -.070, .070, z, z + .085, BLA); caja(-.44, -.385, -.086, .086, z + .085, z + .105, BLA); caja(-.485, -.462, -.022, .022, z, z + .115, (.85, .45, .10))
    caja(-.33, .38, -.007, .007, z + .008, z + .022, GRI); caja(-.33, .34, -.034, -.026, z + .004, z + .013, GRI); caja(-.33, .34, .026, .034, z + .004, z + .013, GRI)
    for x in np.linspace(-.27, .33, 7): caja(x - .004, x + .004, -.070, .070, z, z + .012, (.72, .32, .22))
    for y in (-1, 1): caja(.015, .035, y * .045 - .006, y * .045 + .006, z, z + .060, GRI)
    caja(.02, .03, -.060, .060, z + .014, z + .024, GRI); caja(.395, .47, -.030, .030, z, z + .012, (.50, .18, .12)); caja(.43, .435, -.003, .003, z, z + .085, GRI)
    for y in (-.052, .052, -.016, .016): caja(-.33, .36, y - .0022, y + .0022, z + .004, z + .016, (.78, .70, .58))
    for x in np.linspace(-.30, .30, 6):
        for y in (-.050, .050): caja(x, x + .020, y - .010, y + .010, z, z + .016, (.70, .30, .20))
    for y in (-.060, .060): caja(-.350, -.345, y - .012, y + .012, z + .060, z + .072, LUZ)
    caja(-.3595, -.356, -.064, .064, z + .088, z + .098, LUZ); caja(.428, .438, -.005, .005, z + .085, z + .096, LUZ); caja(-.42, -.40, -.012, .012, z + .105, z + .150, GRI); return np.array(T, "f4")
def contenedores():
    T, caja, casco = _piezas(); z = .070; casco(.080, z, (.08, .17, .30), (.30, .32, .34)); P = [(.72, .18, .13), (.12, .36, .62), (.90, .55, .12), (.20, .50, .30), (.80, .80, .78), (.45, .20, .45)]; r = np.random.RandomState(4)
    caja(-.30, -.25, -.076, .076, z, z + .135, BLA); caja(-.44, -.415, -.03, .03, z, z + .13, (.85, .45, .10))
    for x in [*np.linspace(-.48, -.36, 2), *np.linspace(-.22, .36, 8)]:
        for j in range(6): y = -.074 + j * .0247; h = r.randint(2, 5) * .022; k = r.randint(6); [caja(x + .002, x + .062, y + .001, y + .0215, z + q * .022, z + q * .022 + .0205, P[(k + q * 2) % 6]) for q in range(int(round(h / .022)))]
    for y in (-.05, 0, .05): caja(-.2495, -.246, y - .016, y + .016, z + .112, z + .122, LUZ)
    for x in np.linspace(-.20, .34, 5): caja(x - .004, x, -.078, .078, z, z + .060, GRI)
    caja(.455, .460, -.003, .003, z, z + .07, GRI); return np.array(T, "f4")
def transatlantico():
    """buque de línea de los años sesenta: casco oscuro, cubierta blanca corrida y dos chimeneas"""
    T, caja, casco = _piezas(); z = .060; casco(.070, z, (.07, .08, .11), (.74, .66, .52)); caja(-.36, .28, -.056, .056, z, z + .030, BLA); caja(-.31, .22, -.046, .046, z + .030, z + .056, BLA); caja(-.05, .18, -.038, .038, z + .056, z + .076, BLA); caja(.12, .17, -.060, .060, z + .076, z + .090, BLA)
    for x in (-.17, .02): caja(x, x + .062, -.019, .019, z + .056, z + .150, (.80, .16, .10)); caja(x - .002, x + .064, -.021, .021, z + .150, z + .168, (.06, .06, .08))
    for x in np.linspace(-.30, .18, 8):
        for y in (-1, 1): caja(x, x + .038, y * .054 - .006, y * .054 + .006, z + .030, z + .044, (.92, .88, .80))
    for x in np.linspace(-.33, .25, 17):
        for y in (-1, 1): caja(x, x + .012, y * .0575 - .0015, y * .0575 + .0015, z + .010, z + .018, LUZ)
    caja(.221, .224, -.040, .040, z + .060, z + .068, LUZ); caja(.34, .345, -.003, .003, z, z + .15, GRI); caja(-.42, -.415, -.003, .003, z, z + .13, GRI); return np.array(T, "f4")
def avion():
    """avión de carga a reacción visto desde arriba"""
    T, caja, _ = _piezas(); tri = lambda a, b, c, col: T.extend([[*p, 0, 0, 1, *col, 1.] for p in (a, b, c)]); z = .20
    caja(-.44, .40, -.034, .034, z - .03, z + .03, BLA); tri((.40, .034, z + .03), (.40, -.034, z + .03), (.50, 0, z + .02), BLA); tri((-.44, .034, z + .03), (-.44, -.034, z + .03), (-.52, 0, z + .03), GRI)
    for s in (1, -1):
        tri((.12, s * .03, z), (-.08, s * .03, z), (-.20, s * .46, z), GRI); tri((.12, s * .03, z), (-.13, s * .46, z), (-.20, s * .46, z), GRI); tri((-.36, s * .03, z), (-.47, s * .03, z), (-.52, s * .17, z), GRI); [caja(x - .03, x + .05, s * y - .016, s * y + .016, z - .05, z - .005, (.30, .32, .36)) for x, y in ((.02, .17), (-.06, .30))]
    caja(-.50, -.38, -.006, .006, z + .03, z + .13, (.16, .30, .72)); caja(-.20, -.185, .455, .470, z - .008, z + .008, (1.2, .30, .25)); caja(-.20, -.185, -.470, -.455, z - .008, z + .008, (.3, 1.2, .5)); return np.array(T, "f4")
def _plano(x0, x1, y):
    return np.array([[a, b, .004, 0, 0, 1, .8, .9, 1., 1.] for a, b in ((x0, -y), (x1, -y), (x1, y), (x0, -y), (x1, y), (x0, y))], "f4")
def pinta(s, v, L, cm, k, t=0., bloom=False):
    """L = [(lon, lat, rumbo en el mapa en radianes desde el este, tamaño en anchos de cuadro, opacidad, tipo 0 petrolero | 1 contenedores | 3 transatlántico | 4 avión (+10 = sin estela), tinte rgba)]"""
    c = s.c
    if not hasattr(s, "nao"): s.pnv = c.program(vertex_shader=V, fragment_shader=F); f = lambda a: (c.vertex_array(s.pnv, [(c.buffer(a.tobytes()), "3f 3f 4f", "q", "n", "c")]), len(a)); s.nao = f(petrolero()), f(contenedores()), f(_plano(-1.75, .52, .42)), f(transatlantico()), f(avion()), f(_plano(-.70, .70, .16))
    vp = tuple(v.vp.T.astype("f4").ravel()); up = np.array([0, 0, 1.]); s.set(s.pnv, t=t, pitch=math.sin(v.p))
    for i, (lo, la, r, tam, a, tipo, tin) in enumerate(L):
        if a <= .004: continue
        o = np.array([(float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, .0006]); d = np.array([math.cos(r), math.sin(r), 0.]); M = np.stack([d, np.cross(up, d), up], 1)
        if max(abs(o[0]), abs(o[1])) > 1.6: continue
        c.enable(moderngl.BLEND); s.set(s.pnv, vp=vp, M=M, o=tuple(o), esc=tam, a=a, tinte=(0., 0., 0., 0.)); mar = tipo < 10
        if not bloom:
            c.disable(moderngl.DEPTH_TEST); mar and (s.set(s.pnv, modo=1), s.nao[2][0].render()); s.set(s.pnv, modo=2, a=a * (1 if mar else .5), o=tuple(o + (np.array([.012, -.014, 0]) * tam * 4 if not mar else np.array([.025, -.03, 0]) * tam))); s.nao[5][0].render(); c.enable(moderngl.DEPTH_TEST); s.fm.depth_mask = True
        al, ca = (.050 * math.sin(t * 1.7 + i * 2.1), .018 * math.sin(t * 1.25 + i)) if mar else (.10 * math.sin(t * .9 + i), 0.)      # balanceo y cabeceo suaves
        B = np.array([[1, 0, ca], [0, 1, -al], [-ca, al, 1.]]); s.set(s.pnv, M=M @ B, modo=3 if bloom else 0, a=a, o=tuple(o + np.array([0, 0, .02 * tam])), tinte=tuple(tin)); s.nao[tipo % 10][0].render(); s.fm.depth_mask = False
