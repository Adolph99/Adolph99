"""Nubes con volumen: densidad 3D recorrida rayo a rayo, con luz que las atraviesa y sombra sobre el terreno."""
import math, os, cv2, numpy as np, moderngl
import geo
VERT = "#version 330\nin vec2 q; out vec2 u; void main(){u=q; gl_Position=vec4(q,0.,1.);}"
FRAG = """
#version 330
in vec2 u; out vec4 o; uniform mat4 ivp; uniform sampler2D cob; uniform sampler3D rui; uniform vec4 caja; uniform vec4 alt; uniform float gr,tam,sig,ero,som; uniform vec3 mov,tinte; uniform vec2 pie;
const vec3 S=vec3(-.52,.50,.69); const int N=60;
vec4 C(vec2 p){vec2 k=(p-caja.xy)/(caja.zw-caja.xy); if(k.x<=0.||k.y<=0.||k.x>=1.||k.y>=1.) return vec4(0.); return texture(cob,k);}
float dens(vec3 p,bool fina){vec4 c=C(p.xy); if(c.r<=1e-4) return 0.; float z=(p.z-alt.x)*gr,h=z/c.r; if(h<=0.||h>=1.) return 0.;
 vec3 r=(vec3((p.xy+pie)*gr,z)+mov)/tam; float q=c.g*smoothstep(0.,.07,h)*pow(1.-h,.55); if(q<=.02) return 0.; float n=texture(rui,r).r; float u=1.-q*ero; float d=clamp((n-u)/(1.-u),0.,1.);
 if(fina&&d>0.){vec3 w=r+.05*(texture(rui,r*2.+.21).rgr-.5); float e=texture(rui,w*2.7+.37).g*.62+texture(rui,w*6.1+.11).g*.38; d=clamp((d-(1.-e)*.62*(1.-d*.55))/(1.-.40),0.,1.);} return d*(.35+.65*c.g);}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec4 a=ivp*vec4(u,-1.,1.),b=ivp*vec4(u,1.,1.); vec3 A=a.xyz/a.w,D=normalize(b.xyz/b.w-A); vec3 lo=vec3(caja.xy,alt.x),hi=vec3(caja.zw,alt.y),i=1./D,t0=(lo-A)*i,t1=(hi-A)*i,m=min(t0,t1),M=max(t0,t1); float tn=max(max(m.x,m.y),m.z),tf=min(min(M.x,M.y),M.z);
 float sh=0.; if(som>0.&&D.z<-.01){vec3 g=A-D*(A.z/D.z); for(int j=0;j<3;j++){vec2 p=g.xy+S.xy/S.z*(alt.x+(alt.y-alt.x)*(.08+.14*float(j))); vec4 c=C(p); float n=texture(rui,vec3((p+pie)*gr+mov.xy,.8+mov.z)/tam).r; float qq=c.g*ero*.9; sh+=clamp((n-1.+qq)/max(qq,.05),0.,1.)*min(1.,c.r/alt.z*2.)/3.;} sh=som*(1.-exp(-2.2*sh));}
 float T=1.; vec3 L=vec3(0.);
 if(tf>max(tn,0.)){float ds=(tf-tn)/float(N),x=tn+ds*ign(gl_FragCoord.xy); float mu=dot(D,S),fase=.80+.45*pow(max(mu,0.),6.)+.12*mu*mu;
  for(int k=0;k<N&&T>.015;k++,x+=ds){vec3 p=A+D*x; float d=dens(p,true); if(d<=.002) continue;
   float od=0.,l=alt.z/gr*.09; vec3 q=p; for(int j=0;j<5;j++){q+=S*l; od+=dens(q,false)*l*gr; l*=1.55;}
   float h=clamp((p.z-alt.x)*gr/max(C(p.xy).r,1e-3),0.,1.), e=od*sig, sol=exp(-e)*.86+exp(-e*.20)*.14, polvo=1.-.45*exp(-d*5.); float oc=0.; {vec3 z=p; float m=alt.z/gr*.10; for(int j=0;j<3;j++){z.z+=m; oc+=dens(z,false)*m*gr; m*=1.8;} oc=exp(-oc*sig*.55);}   // oclusión: cuánto cielo ve cada punto
   vec3 li=vec3(1.02,.96,.87)*sol*fase*polvo+mix(vec3(.10,.14,.21),vec3(.46,.55,.68),oc*(.35+.65*h))*.52; float ab=exp(-d*sig*ds*gr*1.7); L+=T*(1.-ab)*li; T*=ab;}}
 float al=1.-T; o=vec4(L*tinte,al+(1.-al)*sh);}
"""
PEGA = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D im; uniform vec2 px; void main(){vec2 k=u*.5+.5; vec4 s=texture(im,k)*.36; s+=(texture(im,k+vec2(px.x,0.))+texture(im,k-vec2(px.x,0.))+texture(im,k+vec2(0.,px.y))+texture(im,k-vec2(0.,px.y)))*.11; s+=(texture(im,k+px)+texture(im,k-px)+texture(im,k+px*vec2(1.,-1.))+texture(im,k-px*vec2(1.,-1.)))*.05; o=s;}"
def ruido(n=128):
    """textura 3D repetible: R = bultos (celdas + ondas), G = detalle de celdas pequeñas"""
    p = f"{geo.CACHE}/ruido3d_{n}.npy"
    if os.path.exists(p): return np.load(p)
    from scipy.spatial import cKDTree
    r = np.random.default_rng(8); g = np.stack(np.meshgrid(*[(np.arange(n) + .5) / n] * 3, indexing="ij"), -1).reshape(-1, 3)
    def cel(f): c = np.stack(np.meshgrid(*[np.arange(f)] * 3, indexing="ij"), -1).reshape(-1, 3); d = cKDTree((c + r.random(c.shape)) / f % 1, boxsize=1).query(g)[0].reshape(n, n, n); return np.clip(1 - d * f * 1.05, 0, 1)
    k = np.sqrt(sum(q ** 2 for q in np.meshgrid(*[np.fft.fftfreq(n) * n] * 3, indexing="ij"))); on = np.fft.ifftn(np.fft.fftn(r.standard_normal((n, n, n))) * np.where((k > 0) & (k < 22), 1 / np.maximum(k, 1) ** 2.1, 0)).real; on = (on - on.min()) / np.ptp(on)
    c = [cel(f) for f in (4, 8, 15, 22)]; R = .42 * on + .34 * c[0] + .16 * c[1] + .08 * c[2]; G = .5 * c[1] + .3 * c[2] + .2 * c[3]; nor = lambda x: np.clip((x - np.percentile(x, 1)) / (np.percentile(x, 99) - np.percentile(x, 1)), 0, 1)
    v = (np.stack([nor(R), nor(G)], -1) * 255).astype("u1"); np.save(p, v); return v
class Volumen:
    def __init__(s, e):
        c = s.c = e.c; s.e = e; n = ruido(); s.tr = c.texture3d(n.shape[:3], 2, n.tobytes()); s.tr.repeat_x = s.tr.repeat_y = s.tr.repeat_z = True; s.tr.filter = moderngl.LINEAR, moderngl.LINEAR; f = float(os.environ.get("VOL", 1)); r = (int(e.sal[0] * f), int(e.sal[1] * f)); s.im = c.texture(r, 4, dtype="f2"); s.im.filter = moderngl.LINEAR, moderngl.LINEAR; s.im.repeat_x = s.im.repeat_y = False; s.fb = c.framebuffer([s.im])
        s.pr, s.pp = c.program(vertex_shader=VERT, fragment_shader=FRAG), c.program(vertex_shader=VERT, fragment_shader=PEGA); q = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()); s.va, s.vp = c.vertex_array(s.pr, [(q, "2f", "q")]), c.vertex_array(s.pp, [(q, "2f", "q")]); s.tc = None
    def pinta(s, v, h0, P, base, tam, sig=1.5, ero=.8, som=.5, tinte=(1, 1, 1), mov=(0, 0, 0), ancla=(0, 0)):
        """P: filas lon, lat, radio, altura (grados) y densidad 0…1 de cada bulto; base: altura de la base en grados"""
        P = np.asarray(P, float); P = P[(P[:, 4] > .01) & (P[:, 2] > .0005)]
        if not len(P): return
        gr = v.w * 360; x, y = (geo.mx(P[:, 0]) - v.x) / v.w, -(geo.my(P[:, 1]) - v.y) / v.w; r = P[:, 2] / gr; b = np.array([(x - r * 1.1).min(), (y - r * 1.1).min(), (x + r * 1.1).max(), (y + r * 1.1).max()]); an = b[2:] - b[:2]; M = 512 / an.max(); w, h = np.maximum(8, (an * M).astype(int)); H, A = np.zeros((h, w), "f4"), np.zeros((h, w), "f4")
        for X, Y, R, hh, a in zip((x - b[0]) / an[0] * w, (y - b[1]) / an[1] * h, r * M, P[:, 3], P[:, 4]):
            i0, i1, j0, j1 = max(0, int(X - R)), min(w, int(X + R) + 2), max(0, int(Y - R)), min(h, int(Y + R) + 2)
            if i1 <= i0 or j1 <= j0: continue
            d = np.clip(1 - ((np.arange(i0, i1)[None] + .5 - X) ** 2 + (np.arange(j0, j1)[:, None] + .5 - Y) ** 2) / (R * R), 0, 1); q = hh * np.sqrt(d); z = H[j0:j1, i0:i1]; np.maximum(z, q, out=z); z = A[j0:j1, i0:i1]; z[...] = 1 - (1 - z) * (1 - a * d * .75)
        H = cv2.GaussianBlur(H, (0, 0), max(.8, float(np.median(r)) * M * .10)); c = s.c; T = c.texture((w, h), 2, np.stack([H, A], -1).tobytes(), dtype="f4"); T.repeat_x = T.repeat_y = False; T.filter = moderngl.LINEAR, moderngl.LINEAR; T.use(10); s.tr.use(11); hm = float(P[:, 3].max()); s.fb.use(); s.fb.clear(0, 0, 0, 0); c.disable(moderngl.BLEND | moderngl.DEPTH_TEST); suelo = h0 * v.kz
        s.e.set(s.pr, ivp=tuple(np.linalg.inv(v.vp).T.astype("f4").ravel()), cob=10, rui=11, caja=tuple(b), alt=(base / gr - suelo, (base + hm) / gr - suelo, hm, 0.), gr=gr, tam=tam, sig=sig / hm * 5, ero=ero, som=som, mov=tuple(mov), tinte=tuple(tinte), pie=((float(v.x) - float(geo.mx(ancla[0]))) / v.w, -(float(v.y) - float(geo.my(ancla[1]))) / v.w)); s.va.render(moderngl.TRIANGLE_STRIP)
        s.e.fm.use(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.im.use(10); s.e.set(s.pp, im=10, px=(1.25 / s.im.width, 1.25 / s.im.height)); s.vp.render(moderngl.TRIANGLE_STRIP); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; T.release()
