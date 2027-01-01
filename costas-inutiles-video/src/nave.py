"""Barcos en 3D apoyados en el mapa: giran, se inclinan y se acortan con él. Eslora = 1, proa hacia +y, z hacia arriba."""
import numpy as np, math, cv2, moderngl
from PIL import Image
V = """in vec3 q,n,c; uniform vec3 base; uniform float esc; uniform mat3 giro; out vec3 N,C,Q; out vec3 P;
void main(){Q=q; N=giro*n; C=c; P=vec3(base.xy,alt(base.xy)+base.z)+giro*q*esc; gl_Position=vp*vec4(P,1.);}"""
F = """
#version 330
in vec3 N,C,Q,P; out vec4 o; uniform float a,oxi; uniform vec3 eye;
float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);} float ru(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f); float r=0.; for(int k=0;k<8;k++){vec3 d=vec3(k&1,(k>>1)&1,(k>>2)&1),w=mix(1.-f,f,d); r+=h(i+d)*w.x*w.y*w.z;} return r;}
void main(){vec3 n=normalize(N),L=normalize(vec3(-.46,.52,.72)),W=normalize(eye-P); if(dot(n,W)<0.) n=-n; vec3 k=C;
 if(oxi>0.){float m=ru(Q*vec3(38.,26.,38.))*.6+ru(Q*vec3(90.,70.,120.))*.4; k=mix(k,vec3(.40,.215,.115)*(.55+.9*m),smoothstep(.36,.62,m)*oxi);}
 float d=max(dot(n,L),0.); float s=pow(max(dot(n,normalize(L+W)),0.),40.)*.25*(1.-oxi); k=k*(.34*mix(vec3(.55,.62,.75),vec3(.85,.95,1.1),n.z*.5+.5)+.95*d*vec3(1.08,1.01,.90))+s; o=vec4(k,a);}"""
def _malla(casco, franja, cubierta, caseta, tipo):
    T = []
    def tri(a, b, c, k): n = np.cross(np.subtract(b, a), np.subtract(c, a)); m = np.linalg.norm(n); m > 1e-9 and T.extend([[*p, *(n / m), *k] for p in (a, b, c)])
    def cuad(a, b, c, d, k): tri(a, b, c, k); tri(a, c, d, k)
    def caja(x0, x1, y0, y1, z0, z1, k, techo=None):
        p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4): a, b = p[i], p[(i + 1) % 4]; cuad((*a, z0), (*b, z0), (*b, z1), (*a, z1), k)
        cuad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), techo or k)
    u = np.linspace(0, 1, 34); y = -.5 + u; M = .098 if tipo != "rompe" else .125
    def semi(z):      # media manga a cada altura: proa afilada y lanzada, popa casi recta
        f = np.clip((1 - u) / .36, 0, 1); return M * (np.sin(f * math.pi / 2) ** (.95 - .25 * z) * (.86 + .14 * np.clip(u / .10, 0, 1))) * (.90 + .10 * z)
    al = .058 + .030 * np.clip((u - .78) / .22, 0, 1) ** 1.6      # la cubierta sube hacia la proa
    cap = [(-.03 * np.ones_like(u), semi(0.)), (.014 * np.ones_like(u), semi(.35)), (al, semi(1.)), (al + .008, semi(1.))]; col = (franja, casco, tuple(.5 + .5 * q for q in casco)); lan = lambda z: y + .03 * u ** 6 * z
    for j in range(3):
        (z0, a0), (z1, a1) = cap[j], cap[j + 1]; y0, y1 = lan(j / 2), lan((j + 1) / 2)
        for i in range(len(u) - 1):
            for s in (-1, 1): cuad((s * a0[i], y0[i], z0[i]), (s * a0[i + 1], y0[i + 1], z0[i + 1]), (s * a1[i + 1], y1[i + 1], z1[i + 1]), (s * a1[i], y1[i], z1[i]), col[j])
        cuad((-a0[0], y0[0], z0[0]), (a0[0], y0[0], z0[0]), (a1[0], y1[0], z1[0]), (-a1[0], y1[0], z1[0]), col[j])
    a, yy = semi(1.) * .97, lan(1.)
    for i in range(len(u) - 1): cuad((-a[i], yy[i], al[i]), (a[i], yy[i], al[i]), (a[i + 1], yy[i + 1], al[i + 1]), (-a[i + 1], yy[i + 1], al[i + 1]), cubierta)
    z = .058; vid = (.10, .14, .19); gris = tuple(.78 * q for q in caseta)
    if tipo == "carga":
        K = [(.72, .24, .16), (.16, .36, .58), (.86, .62, .20), (.24, .50, .38), (.80, .80, .78), (.50, .22, .20)]; g = np.random.default_rng(5)
        for i, y0 in enumerate(np.arange(-.235, .30, .088)):
            for j in range(4):
                x0 = -.080 + .0405 * j; alt = int(g.integers(1, 4)) if 0 < i < 5 else int(g.integers(1, 3))
                for h in range(alt): caja(x0, x0 + .037, y0, y0 + .080, z + .026 * h, z + .026 * h + .0245, K[int(g.integers(6))])
        caja(-.082, .082, -.415, -.290, z, z + .060, caseta); caja(-.072, .072, -.405, -.300, z + .060, z + .105, caseta); caja(-.090, .090, -.360, -.300, z + .105, z + .128, caseta); caja(-.088, .088, -.302, -.2985, z + .110, z + .123, vid); caja(-.022, .022, -.445, -.415, z, z + .125, casco, (.12, .12, .12))
    elif tipo == "rompe":
        caja(-.095, .095, -.26, .14, z, z + .050, caseta); caja(-.082, .082, -.20, .12, z + .050, z + .095, caseta); caja(-.108, .108, .03, .11, z + .095, z + .130, caseta); caja(-.104, .104, .1085, .1125, z + .103, z + .123, vid); caja(-.030, .030, -.16, -.08, z + .095, z + .165, casco, (.12, .12, .12)); caja(-.005, .005, .045, .055, z + .13, z + .21, gris); caja(-.060, .060, -.46, -.33, z, z + .004, (.20, .42, .34))
    else:      # pesquero varado
        caja(-.066, .066, -.36, -.13, z, z + .060, caseta); caja(-.056, .056, -.27, -.14, z + .060, z + .110, caseta); caja(-.054, .054, -.1415, -.138, z + .074, z + .098, vid); caja(-.018, .018, -.34, -.30, z + .060, z + .130, gris); caja(-.006, .006, .10, .112, z, z + .22, gris); caja(-.045, .045, -.06, .05, z, z + .020, gris, (.16, .13, .11)); caja(-.040, .040, .15, .24, z, z + .016, gris, (.16, .13, .11))
    return np.array(T, "f4")
TIPOS = dict(carga=((.07, .14, .27), (.50, .12, .09), (.44, .25, .18), (.93, .93, .90)), rompe=((.72, .13, .09), (.20, .08, .07), (.28, .40, .36), (.95, .95, .93)), oxi=((.30, .235, .205), (.27, .13, .08), (.40, .33, .28), (.60, .55, .50)))
def _sombra():
    w, h = 128, 256; y, x = np.mgrid[0:h, 0:w]; u = 1 - y / h; m = np.clip(.5 - np.abs(u - .5), 0, 1); d = np.zeros((h, w), np.float32); cv2.ellipse(d, (w // 2, h // 2), (17, 92), 0, 0, 360, 1., -1); return Image.fromarray((np.dstack([np.zeros((h, w, 3)), cv2.GaussianBlur(d, (0, 0), 7) * .62]) * 255).astype(np.uint8), "RGBA")
def _estela():
    """espuma que se abre y se deshace detrás de la popa (arriba = popa)"""
    w, h = 256, 512; y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = y / h; X = (x / w - .5) * 2; n = cv2.resize(np.random.default_rng(8).random((64, 32)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); ab = .10 + .62 * v; br = np.exp(-((np.abs(X) - ab) / (.035 + .07 * v)) ** 2) * .8; ce = np.exp(-(X / (.13 + .16 * v)) ** 2) * .75
    a = (br * (1 - v) ** 1.2 + ce * (1 - v) ** 2.2) * np.clip(.35 + 1.1 * n, 0, 1) * np.clip(v / .02, 0, 1); return Image.fromarray((np.dstack([np.full((h, w, 3), (.90, .96, 1.)), np.clip(a, 0, 1)]) * 255).astype(np.uint8), "RGBA")
def plano(s, v, q, cm, nom, mk, ancho, largo, cy, a):
    """dibujo tumbado sobre el mapa, en los ejes del barco"""
    tx, _, _ = s.img(nom, mk); tx.use(8); e = q["px"] / 1080; yaw = q["yaw"]; f = np.array([-math.sin(yaw), math.cos(yaw)]); c = np.array([(q["x"] - v.x) / v.w, -(q["y"] - v.y) / v.w]) + f * cy * e + np.array(q.get("_d", (0, 0))) * e
    s.set(s.ps, tx=8, anc=tuple(c), siz=(ancho * e, largo * e), pivot=(.5, .5), lift=.0006, rot=0., mode=0, res=s.res, right=(math.cos(yaw), math.sin(yaw)), col=(1., 1., 1., a), wipe=(2., 0)); s.vq.render(moderngl.TRIANGLE_STRIP, vertices=4)
def pinta(s, v, naves, cm):
    """naves: dict(tipo, x, y en mercator, px = eslora en píxeles de 1080, yaw = rumbo en el mapa, a, heel, estela)"""
    c = s.c
    if not hasattr(s, "_pn"): s._pn = c.program(vertex_shader=__import__('engine').COMMON + V, fragment_shader=F); s._vn = {k: c.vertex_array(s._pn, [(c.buffer(_malla(*q, k).tobytes()), "3f 3f 3f", "q", "n", "c")]) for k, q in TIPOS.items()}
    for q in naves:
        if q["a"] < .01: continue
        x, y = (q["x"] - v.x) / v.w, -(q["y"] - v.y) / v.w; e = q["px"] / 1080; c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); s.fm.depth_mask = False
        if q.get("estela"): plano(s, v, q, cm, "estela", _estela, .62, 1.5, -1.18, q["a"] * q["estela"])
        plano(s, v, {**q, "_d": (.035, -.040)}, cm, "sombra_n", _sombra, .5, 1.25, 0., q["a"])
        cs, sn = math.cos(q["yaw"]), math.sin(q["yaw"]); R = np.array([[cs, -sn, 0], [sn, cs, 0], [0, 0, 1.]]); ch, sh_ = math.cos(q.get("heel", 0.)), math.sin(q.get("heel", 0.)); R = R @ np.array([[ch, 0, sh_], [0, 1, 0], [-sh_, 0, ch]])
        s.set(s._pn, hA=3, hB=4, hC=5, **{k: cm[k] for k in ("h0", "uA", "uB", "uC", "wA", "kz", "vp")}, base=(x, y, q.get("sube", 0.) * e), esc=e, giro=tuple(R.T.flatten()), a=q["a"], oxi=1. if q["tipo"] == "oxi" else 0., eye=tuple(v.eye))
        c.enable(moderngl.DEPTH_TEST); s.fm.depth_mask = True; s.fm.color_mask = False, False, False, False; s._vn[q["tipo"]].render(); s.fm.color_mask = True, True, True, True; c.depth_func = "<="; s._vn[q["tipo"]].render(); c.depth_func = "<"; s.fm.depth_mask = False
    c.disable(moderngl.DEPTH_TEST)
