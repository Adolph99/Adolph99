"""Motor: hexágonos 3D con luz de cielo precalculada, sombras de sol en tiempo real (mapa de sombras), cámara en perspectiva, líneas sobre el suelo y resaltado por grupos."""
import numpy as np, moderngl
from prep import laea
HM, DM, RES, X0, Y1, NX, NY = 15., 46200., .03, -56., 76., 3700, 5050
# sol bajo por el noroeste: las sombras caen largas hacia la derecha y hacia la cámara
SOL = np.array([-.86, .34, .52]); SOL /= np.linalg.norm(SOL)
P = lambda lon, lat: tuple(float(k) / 100 for k in laea(np.float64(lon), np.float64(lat)))
COMUN = """#version 330
uniform float crece, osc, tcre; uniform vec3 ola; uniform vec4 gru[2]; uniform float tind; uniform vec2 cind;
const vec3 SOL=vec3(%f,%f,%f);
float rgb1(float c){return c<=.04045?c/12.92:pow((c+.055)/1.055,2.4);} vec3 hx(int h){return vec3(rgb1(float((h>>16)&255)/255.),rgb1(float((h>>8)&255)/255.),rgb1(float(h&255)/255.));}
vec3 rampa(float t){ float p[8]=float[8](.02,.06,.13,.24,.38,.55,.75,1.); int c[8]=int[8](0xFBF1EE,0xE9E3F1,0xC6C1EA,0xA9A0E0,0xC48FDC,0xF08FCB,0xFF5FA8,0xE8206F);
  if(t<=p[0]) return hx(c[0]); for(int i=1;i<8;i++) if(t<=p[i]) return mix(hx(c[i-1]),hx(c[i]),(t-p[i-1])/(p[i]-p[i-1])); return hx(c[7]); }
vec3 multi(float a,vec3 al){ vec3 x=2.0404*al-.3324, y=-4.7951*al+.6417, z=2.7552*al+.6903; return max(vec3(a),((a*x+y)*a+z)*a); }
vec3 luz(vec3 al,float sol,float cie,float nds){ return al*(.45*mix(.55,1.,nds)+.55*multi(clamp(cie,0.,1.),al)); }
float grupo(int g,vec2 p){ float r=0.; for(int i=0;i<8;i++) if((g&(1<<i))!=0) r=max(r,gru[i/4][i%%4]); return r; }
float sube(vec2 p){ float d=length(p-ola.xy); float x=clamp((tcre-d/ola.z)/1.1,0.,1.); return x>=1.?1.:1.-pow(1.-x,3.)*cos(x*5.5); }
float subeI(vec2 p){ float x=clamp((tind-length(p-cind)/16.)/1.1,0.,1.); return tind<=0.?0.:(x>=1.?1.:1.-pow(1.-x,3.)*cos(x*5.5)); }
bool enI(vec2 p){ return p.x<-5.5&&p.y<-9.&&p.x>-40.&&p.y>-44.; }
vec3 apaga(vec3 c,float h){ float k=osc*(1.-h); float l=dot(c,vec3(.3,.55,.15)); return mix(c,mix(vec3(.93,.86,.82),vec3(l),.30),k*.93); }
uniform sampler2DShadow som; uniform mat4 vpl; uniform float rad, texs, fsom;
float sombra(vec3 w,vec3 n){ vec4 q=vpl*vec4(w+n*texs*1.6+SOL*texs*1.2,1.); vec3 u=q.xyz*.5+.5; vec2 m=min(u.xy,1.-u.xy); float b=smoothstep(0.,.08,min(m.x,m.y)); if(b<=0.) return 1.;
  float a=0.; for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++) a+=texture(som,vec3(u.xy+vec2(i,j)*rad,u.z)); return mix(1.,a/9.,b); }
vec3 oscurece(vec3 c,float s){ return c*mix(vec3(1.),vec3(.46,.38,.60),(1.-s)*fsom); }
uniform float lejos; vec4 salida(vec3 c){ c=mix(clamp(c,0.,1.),FONDO,smoothstep(1.7,4.2,1./gl_FragCoord.w/lejos)); return vec4(mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c)),1.); }
""" % tuple(SOL)
COMUN = COMUN.replace("float rgb1", "const vec3 FONDO=vec3(1.,.9216,.8714);\nfloat rgb1", 1)
import re
COMUNV = COMUN.split("uniform sampler2DShadow")[0] + "\n"
VS = COMUNV + """uniform mat4 vp, vpl; uniform int pase; uniform float esc, pxu, minpx; in vec2 e; in float arr; in int cara;
in vec2 c, v0, v1; in vec4 lz; in vec2 dh; in int g; in int circulo;
out vec2 qp; out float t, z; flat out vec4 fl; flat out float fh, fhn, hi, cr; out vec3 nn, wp;
vec2 esq(int i){ i=i%6; vec2 r=i%3==0?v0:(i%3==1?v1:v1-v0); return i<3?r:-r; }
void main(){ int i=int(e.x); vec2 o=esq(i); float s=circulo==1?subeI(c):sube(c); float H=dh.x*esc*s*crece;
  vec4 q0=vp*vec4(c,0.,1.); float r=length(v0)*pxu/q0.w; float k=clamp(minpx/r,1.,mix(1.,3.2,smoothstep(.15,.9,dh.x)));
  vec3 w=vec3(c+o*k,arr*H); wp=w; gl_Position=(pase==1?vpl:vp)*vec4(w,1.); z=arr*dh.x*clamp(s*crece,0.,1.); t=arr; qp=c; fl=lz; fh=dh.x*esc; cr=clamp(s*crece,0.,1.); fhn=max(dh.y*1.25,.02); 
  hi=grupo(g,c); if(circulo==1){ hi=1.; if(tind<=0.) gl_Position=vec4(2.,2.,2.,1.); } vec2 a=esq(int(e.y)),b=esq(int(e.y)+1); nn=cara==0?vec3(0,0,1):vec3(normalize(a+b),0.); }"""
FS = COMUN + """in float t,z; in vec2 qp; flat in vec4 fl; flat in float fh,fhn,hi,cr; in vec3 nn, wp; uniform float hmax; out vec4 o;
void main(){ vec3 al=rampa(pow(clamp(z/hmax,0.,1.),.35)); vec2 l; float nds;
  if(nn.z>.5){ l=fl.xy; nds=1.; } else { float a=clamp(z/fhn,0.,1.); a=a*a*(3.-2.*a); l=mix(fl.zw*vec2(1.,.85),vec2(1.),a); l.y*=.60; nds=clamp(dot(nn,SOL)*1.25,0.,1.); }
  l=mix(vec2(1.),l,cr); vec3 c=apaga(luz(al,1.,l.y,nds),hi); float s=min(sombra(wp,nn),nn.z>.5?1.:smoothstep(-.05,.2,dot(nn,SOL))); o=salida(oscurece(c,mix(1.,s,nn.z>.5?.8*(1.-.3*osc):.20*(1.-.55*osc*(1.-hi))))); }"""
VG = COMUNV + """uniform mat4 vp; in vec2 e; out vec2 p; void main(){ p=e*400.; gl_Position=vp*vec4(p,-.004,1.); }"""
FG = COMUN + """in vec2 p; uniform sampler2D dens, lz, sd; uniform usampler2D gr; uniform vec4 marco; uniform float hmax, dmax, zona; out vec4 o;
void main(){ vec2 u=vec2((p.x-marco.x)/marco.z,(marco.y-p.y)/marco.w); bool f=any(lessThan(u,vec2(.002)))||any(greaterThan(u,vec2(.998)));
  vec3 q=texture(sd,u).rgb; float s=f?-9.:(q.r*255.-128.)/8.*.03, si=f?-9.:(q.g*255.-128.)/8.*.03; float aa=max(fwidth(p.x),fwidth(p.y))*.9; float vi=smoothstep(0.,.7,tind), tie=max(smoothstep(-aa,aa,s),smoothstep(-aa,aa,si)*vi);
  vec3 al=mix(hx(0xEFE9EE),hx(0xFFF6F0),tie); float sz=f?-9.:(q.b*255.-128.)/8.*.03; al=mix(al,hx(0xF7B9D2),zona*smoothstep(-aa,aa,sz)); al=mix(al,hx(0xCFC5D6),.55*max(smoothstep(aa*1.6,0.,abs(s)),smoothstep(aa*1.6,0.,abs(si))*vi)*(f?0.:1.));
  float d=f?0.:texture(dens,u).r; vec2 l=f?vec2(1.):texture(lz,u).rg; float k=clamp(enI(p)?subeI(p):sube(p),0.,1.)*crece; l=mix(vec2(1.),l,k); uint g=f?0u:texture(gr,u).r;
  float h=enI(p)?1.:grupo(int(g),p);
  if(d>1.) al=mix(al,rampa(pow(clamp(d*k/dmax,0.,1.),.35)),smoothstep(1.,4.,d)*smoothstep(0.,.05,k));
  vec3 c=luz(al,1.,l.y,1.); if(d>1.) c=apaga(c,h); o=salida(oscurece(c,mix(1.,sombra(vec3(p,0.),vec3(0,0,1)),.8*(1.-.3*osc)))); }"""
VL = """#version 330
uniform mat4 vp; uniform float pxu, ancho; uniform vec2 pant; in vec2 a,b,n; in float s,lado; out float ss,la; out float d;
void main(){ vec4 q=vp*vec4(a,.02,1.); float w=max(ancho*q.w/pxu,.0); vec2 p=a+n*lado*w; gl_Position=vp*vec4(p,.02,1.); ss=s; la=lado; d=0.; }"""
FL = """#version 330
in float ss,la; uniform float hasta, alfa; uniform vec3 col; uniform float guion; out vec4 o;
void main(){ float a=alfa*smoothstep(1.,.75,abs(la))*step(ss,hasta); if(guion>0.&&fract(ss/guion)>.62) a=0.; if(a<.01) discard; o=vec4(col*a,a); }"""

NS = 4096                        # lado del mapa de sombras
class Motor:
    def __init__(s, S, W, H, ss=2):
        s.W, s.H, s.ss = W, H, ss; C = s.C = moderngl.create_context(standalone=True, backend="egl"); z = np.load(S + "/cache/capas.npz")
        T = lambda a, n, dt, f: (lambda t: (setattr(t, "filter", f), t)[1])(C.texture((NX, NY), n, a.tobytes(), dtype=dt, alignment=1))
        s.lon, s.lat, s.c, d = z["lon"], z["lat"], z["c"], z["d"]; s.d = d
        L = moderngl.LINEAR; s.tex = [T(z["dens"], 1, "f2", (L, L)), T(np.dstack([z["ls"], z["lk"]]), 2, "f1", (L, L)), T(z["sd"], 3, "f1", (L, L))]
        for t in s.tex: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, L); t.anisotropy = 4
        # celdas por casillas de 6×6, de mayor a menor densidad
        k = (np.floor((s.c[:, 0] + 90) / 6).astype(int) * 100 + np.floor((s.c[:, 1] + 90) / 6).astype(int)); s.o = np.lexsort((-d, k)); ks = k[s.o]
        ini = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1]]); fin = np.r_[ini[1:], len(ks)]
        s.cas = [(a, b, s.c[s.o[a:b]].min(0), s.c[s.o[a:b]].max(0)) for a, b in zip(ini, fin)]
        o = s.o; s.dens = d[o]; f = np.concatenate([s.c[o], z["v0"][o], z["v1"][o], z["top"][o], z["base"][o], (d[o] / DM * HM)[:, None], z["hn"][o][:, None]], 1).astype("f4")
        s.inst = f; s.gid = np.zeros(len(d), "i4"); s.circ = z["ind"].astype("i4"); s.cind = s.c[z["ind"]].mean(0)
        # malla: tapa (6 triángulos en abanico → 4) y paredes
        V = []
        for a, b, c in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)): V += [(i, 0, 1., 0) for i in (a, b, c)]
        for i in range(6): j = (i + 1) % 6; V += [(i, i, 0., 1), (j, i, 0., 1), (j, i, 1., 1), (i, i, 0., 1), (j, i, 1., 1), (i, i, 1., 1)]
        s.malla = C.buffer(b"".join(np.array(v[:3], "f4").tobytes() + np.array(v[3:], "i4").tobytes() for v in V)); s.nv = len(V)
        s.pc = C.program(vertex_shader=VS, fragment_shader=FS); s.pg = C.program(vertex_shader=VG, fragment_shader=FG); s.pl = C.program(vertex_shader=VL, fragment_shader=FL)
        s.buf = C.buffer(reserve=len(d) * 56, dynamic=True); s.vc = C.vertex_array(s.pc, [(s.malla, "2f 1f 1i", "e", "arr", "cara"), (s.buf, "2f 2f 2f 4f 2f 1i 1i/i", "c", "v0", "v1", "lz", "dh", "g", "circulo")])
        s.suelo = C.vertex_array(s.pg, [(C.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4")), "2f", "e")])
        s.fb = C.framebuffer([C.texture((W * ss, H * ss), 4)], C.depth_renderbuffer((W * ss, H * ss))); s.lineas = {}
        s.ns = NS; s.ts = C.depth_texture((NS, NS)); s.ts.compare_func = "<="; s.ts.filter = (moderngl.LINEAR, moderngl.LINEAR); s.ts.repeat_x = s.ts.repeat_y = False; s.fs = C.framebuffer(depth_attachment=s.ts)
        s.po = C.program(vertex_shader=VS, fragment_shader="#version 330\nvoid main(){}"); s.bs = C.buffer(reserve=len(d) * 56, dynamic=True); s.vs = C.vertex_array(s.po, [(s.malla, "2f 1f 1i", "e", "arr", "cara"), (s.bs, "2f 2f 2f 4f 2f 1i 1i/i", "c", "v0", "v1", "lz", "dh", "g", "circulo")], skip_errors=True)
    def grupos(s, G):
        """G: hasta 8 máscaras booleanas por celda"""
        import cv2
        for i, m in enumerate(G): s.gid |= m.astype("i4") << i
        o = s.o; s.raw = np.concatenate([s.inst.view("i4"), s.gid[o][:, None], s.circ[o][:, None]], 1).astype("i4")
        b = s.gid.astype("u1"); R = np.zeros((NY, NX), "u1"); x = np.clip(((s.c[:, 0] - X0) / RES).astype(int), 0, NX - 1); y = np.clip(((Y1 - s.c[:, 1]) / RES).astype(int), 0, NY - 1)
        for dy in range(-1, 2):
            for dx in range(-1, 2): R[np.clip(y + dy, 0, NY - 1), np.clip(x + dx, 0, NX - 1)] = b
        s.tg = s.C.texture((NX, NY), 1, R.tobytes(), dtype="u1", alignment=1); s.tg.filter = (moderngl.NEAREST, moderngl.NEAREST)
    def linea(s, nombre, pts):
        p = np.array(pts, "f4"); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        v = np.zeros((len(p) * 2, 8), "f4"); v[:, :2] = np.repeat(p, 2, 0); v[:, 4:6] = np.repeat(n, 2, 0); v[:, 6] = np.repeat(q, 2); v[:, 7] = np.tile([-1, 1], len(p))
        s.lineas[nombre] = (s.C.vertex_array(s.pl, [(s.C.buffer(v.tobytes()), "2f 2x4 2f 1f 1f", "a", "n", "s", "lado")]), q[-1])
    def camara(s, x, y, dist, elev, rumbo, fov=30):
        e, r = np.radians(elev), np.radians(rumbo); f = np.array([np.sin(r) * np.cos(e), np.cos(r) * np.cos(e), -np.sin(e)]); rt = np.array([np.cos(r), -np.sin(r), 0]); up = np.cross(rt, f)
        o = np.array([x, y, 0]) - f * dist; V = np.eye(4); V[:3, :3] = [rt, up, -f]; V[:3, 3] = -V[:3, :3] @ o; n, fa = max(dist * .05, .2), dist * 6 + 60; a = 1 / np.tan(np.radians(fov) / 2)
        Pm = np.zeros((4, 4)); Pm[0, 0] = a; Pm[1, 1] = a * s.W / s.H; Pm[2, 2] = (fa + n) / (n - fa); Pm[2, 3] = 2 * fa * n / (n - fa); Pm[1, 2] = -.19; Pm[0, 2] = .07;   # centro óptico en (502, 778): zona segura
        Pm[3, 2] = -1   # fov horizontal
        s.vp = Pm @ V; s.pxu = a * s.W * s.ss / 2; s.dist = dist; s.foco = np.array([x, y]) + f[:2] / np.hypot(*f[:2]) * dist * .22; return s.vp
    def pantalla(s, p):
        q = s.vp @ np.array([*p, 1.]); return ((q[0] / q[3] + 1) / 2 * s.W, (1 - q[1] / q[3]) / 2 * s.H, q[3])
    def mapa_sombras(s, esc, u, com):
        """vista del sol: ortográfica, con el tamaño a saltos y ajustada a la rejilla para que la sombra no tiemble"""
        R = min(2 ** (np.ceil(np.log2(s.dist * .95) * 2) / 2), 96.); c = s.foco if R < 96 else np.array([0., -4.]); t = 2 * R / s.ns
        r = np.cross([0, 0, 1.], SOL); r /= np.linalg.norm(r); up = np.cross(SOL, r); p = np.array([*c, 0.]); M = np.eye(4); Z = R * 2 + 60
        M[0, :3] = r / R; M[1, :3] = up / R; M[2, :3] = -SOL / Z; M[0, 3] = -np.round(r @ p / t) * t / R; M[1, 3] = -np.round(up @ p / t) * t / R; M[2, 3] = SOL @ p / Z
        umb = max(1.5 * t, .0025 * s.dist) * .5 / (HM * esc) * DM; L = []
        for a, b, lo, hi in s.cas:
            if (np.maximum(lo, c - R * 1.5) > np.minimum(hi, c + R * 1.5)).any(): continue
            n = np.searchsorted(-s.dens[a:b], -umb, side="right")
            if n: L.append(s.raw[a:a + n])
        s.fs.use(); s.fs.clear(depth=1.); s.C.enable(moderngl.DEPTH_TEST); s.C.disable(moderngl.BLEND); com.update(vpl=M.T.astype("f4").tobytes(), texs=t, rad=float(max(.0011 * s.dist, .6 * t) / (2 * R)))
        if L: q = np.concatenate(L); s.bs.orphan(); s.bs.write(q.tobytes()); u(s.po, pase=1, minpx=.62 * s.ss * s.W / 1080 * 1.3, **com); s.vs.render(moderngl.TRIANGLES, vertices=s.nv, instances=len(q))
    def pinta(s, crece=1., esc=1., osc=0., grupos=(), tind=0., zona=0., tcre=99., ola=(0, 0, 60), lineas=(), fsom=1.):
        C = s.C; s.fb.use(); s.fb.clear(1, .965, .941, 1); C.enable(moderngl.DEPTH_TEST); C.disable(moderngl.BLEND); g = np.zeros(8, "f4"); g[:len(grupos)] = grupos; vp = s.vp.T.astype("f4").tobytes()
        def u(p, **k):
            for a, b in k.items():
                if a in p: p[a].write(b) if isinstance(b, bytes) else setattr(p[a], "value", b)
        com = dict(vp=vp, crece=crece, osc=osc, tcre=tcre, ola=tuple(ola), gru=g.tobytes(), tind=tind, zona=zona, cind=tuple(map(float, s.cind)), pxu=s.pxu, esc=esc, hmax=HM, dmax=DM, lejos=s.dist, fsom=fsom)
        s.mapa_sombras(esc, u, com); s.fb.use(); s.ts.use(5); com["som"] = 5; com["pase"] = 0
        for i, t in enumerate([*s.tex, s.tg]): t.use(i)
        u(s.pg, dens=0, lz=1, sd=2, gr=3, marco=(X0, Y1, NX * RES, NY * RES), **com); s.suelo.render(moderngl.TRIANGLE_STRIP)
        # solo casillas visibles y celdas cuya altura se note en pantalla
        L = []
        for a, b, lo, hi in s.cas:
            q = np.array([[x, y, h, 1] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for h in (0, HM * esc * 1.2)]) @ s.vp.T; w = q[:, 3]
            if (w < 0).all() or (q[:, 0] > w).all() or (q[:, 0] < -w).all() or (q[:, 1] > w).all() or (q[:, 1] < -w).all(): continue
            wm = max(w.min(), .5); umb = 1. if .065 * s.pxu / wm > 7 else .45 * wm / s.pxu / (HM * esc) * DM
            n = np.searchsorted(-s.dens[a:b], -umb, side="right")
            if n: L.append(s.raw[a:a + n])
        if L:
            q = np.concatenate(L); s.buf.orphan(); s.buf.write(q.tobytes()); u(s.pc, minpx=.62 * s.ss * s.W / 1080 * 1.3, **com); s.vc.render(moderngl.TRIANGLES, vertices=s.nv, instances=len(q)); s.n = len(q)
        C.enable(moderngl.BLEND); C.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.fb.depth_mask = False
        for nom, av, al, col, an, gu in lineas:
            v, lar = s.lineas[nom]; u(s.pl, vp=vp, pxu=s.pxu, ancho=an * s.ss * s.W / 1080, hasta=av * lar, alfa=al, col=col, guion=gu); v.render(moderngl.TRIANGLE_STRIP)
        s.fb.depth_mask = True; a = np.frombuffer(s.fb.read(components=3), "u1").reshape(s.H * s.ss, s.W * s.ss, 3)[::-1]
        return a.reshape(s.H, s.ss, s.W, s.ss, 3).mean((1, 3), dtype="f4") / 255
