"""Motor de mapas: plano mercator con relieve real, cámara cenital o inclinada, países que se levantan y rotulación."""
import math, os, pickle, numpy as np, moderngl, shapely, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo
W, H, FPS = 1080, 1920, 60; FOV = math.radians(34); ASP = H / W; DIST = ASP / 2 / math.tan(FOV / 2); HERE = os.path.dirname(__file__)
AMBAR, CIAN, ROJO, BLANCO = (1., .62, .14), (.45, .90, 1.), (1., .27, .20), (1., 1., 1.)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ss(t, a, b): x = clamp((t - a) / (b - a) if b != a else float(t >= a)); return x * x * x * (x * (6 * x - 15) + 10)
def out(t, a, d=.55): x = clamp((t - a) / (d * 1.2)); x = x * x * (3 - 2 * x); return 1 - (1 - x) ** 2
def pop(t, a, d=.6):
    """subida con un rebote mínimo y arranque suave"""
    x = clamp((t - a) / (d * 1.45)); return 0. if x <= 0 else 1 - math.exp(-6.2 * x) * (math.cos(4.2 * x) + 6.2 / 4.2 * math.sin(4.2 * x)) * (1 - x) ** .5
def vis(t, a, b, d=.35): return out(t, a, d) * (1 - ss(t, b - d, b))

# ---------- cámara ----------
def vuelo(a, b, u, rho=1.25):
    """trayectoria de van Wijk y Nuij: se aleja, viaja y se acerca a velocidad aparente constante"""
    d = math.hypot(b[0] - a[0], b[1] - a[1]); w0, w1 = a[2], b[2]
    if d < 1e-4 * min(w0, w1): return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, w0 * (w1 / w0) ** u
    r2 = rho * rho; b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d * d) / (2 * w0 * r2 * d); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d * d) / (2 * w1 * r2 * d); r0, r1 = -math.asinh(b0), -math.asinh(b1); q = r0 + (r1 - r0) * u
    f = w0 / r2 * (math.cosh(r0) * math.tanh(q) - math.sinh(r0)) / d; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, w0 * math.cosh(r0) / math.cosh(q)
class Cam:
    """un solo recorrido para todo el vídeo; el promedio de ±VENT s quita cualquier tirón al cambiar de tramo"""
    VENT = .42
    def __init__(s, keys): s.k = [(k[0], (float(geo.mx(k[1])), float(geo.my(k[2])), k[3] / 360, math.radians(k[4]), math.radians(k[5])), k[6] if len(k) > 6 else "v") for k in keys]; s.memo = {}
    def crudo(s, t):
        k = s.k; i = max(0, min(len(k) - 2, sum(t >= q[0] for q in k) - 1)); (t0, a, _), (t1, b, e) = k[i], k[i + 1]; u = clamp((t - t0) / (t1 - t0))
        if e != "l": u = u * u * (3 - 2 * u)
        x, y, w = vuelo(a, b, u); alto = clamp(math.log(max(1., w / max(a[2], b[2]))) / 1.2); return x, y, w, (a[3] + (b[3] - a[3]) * u) * (1 - .6 * alto), a[4] + (b[4] - a[4]) * u
    def at(s, t):
        n = 14; g = [(math.cos(math.pi * j / (n + 1) / 1.0 * .5) ** 2, s.crudo(t + s.VENT * j / n)) for j in range(-n, n + 1)]; G = sum(q[0] for q in g)
        w = math.exp(sum(h * math.log(c[2]) for h, c in g) / G); I = sum(h / c[2] for h, c in g); x, y = (sum(h * c[i] / c[2] for h, c in g) / I for i in (0, 1)); p, b = (sum(h * c[i] for h, c in g) / G for i in (3, 4)); return View(x, y, w, p, b)
class View:
    def __init__(s, x, y, w, p, b):
        s.x, s.y, s.w, s.p, s.b = x, y, w, p, b; f = np.array([math.sin(b), math.cos(b), 0]); eye = DIST * (-math.sin(p) * f + np.array([0, 0, math.cos(p)])); z = eye / DIST; up = math.cos(p) * f + np.array([0, 0, math.sin(p)]); r = np.cross(up, z)
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, up, z; V[:3, 3] = -V[:3, :3] @ eye; n, q = .05, 30; c = 1 / math.tan(FOV / 2)
        P = np.array([[c * ASP, 0, 0, 0], [0, c, 0, 0], [0, 0, -(q + n) / (q - n), -2 * q * n / (q - n)], [0, 0, -1, 0]]); s.vp = P @ V; s.eye = eye; s.hom = np.linalg.inv(s.vp[np.ix_([0, 1, 3], [0, 1, 3])])
        lat = float(geo.inv(0, y)[1]); s.kz = geo.exag(w) / (40075016 * math.cos(math.radians(lat))) / w; s.zc = math.log2(W / (256 * w))
    def foot(s, m=1.12):
        q = np.array([[a * m, b * m, 1] for a in (-1, 0, 1) for b in (-1, 1)]) @ s.hom.T; q = q[:, :2] / q[:, 2:]; return q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()   # unidades de cuadro, y norte
    def merc(s, m=1.12): a, b, c, d = s.foot(m); return s.x + a * s.w, s.y - d * s.w, s.x + c * s.w, s.y - b * s.w

def plan(cam, t0, t1):
    """qué recorte de cada nivel de zoom necesita la toma"""
    box = {}
    for t in np.arange(t0, t1 + 1e-6, 1 / 15):
        v = cam.at(t); f = v.zc - math.floor(v.zc); b = v.merc()
        for z, u in ((math.floor(v.zc), 1 - f), (math.floor(v.zc) + 1, f)):
            if u > .03: o = box.get(z, b); box[z] = (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
    r = []
    for z, b in sorted(box.items()):
        z = int(max(2, min(z, 14))); N = 256 << z; q = [math.floor(b[0] * N / 128) * 128, max(0, math.floor(b[1] * N / 128) * 128), math.ceil(b[2] * N / 128) * 128, min(N, math.ceil(b[3] * N / 128) * 128)]; r.append((z, *q))
    return r

COMMON = """
#version 330
uniform sampler2D hA,hB,hC; uniform vec4 uA,uB,uC; uniform float wA,kz,h0; uniform mat4 vp;
float ins(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.03,min(d.x,d.y));}
float alt(vec2 p){vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy;
 float h=texture(hC,c).r; h=mix(h,texture(hB,b).r,ins(b)); return (mix(h,texture(hA,a).r,ins(a)*wA)-h0)*kz;}
"""
TER_V = COMMON + "in vec2 g; uniform mat3 hom; uniform float lift,sesgo; out vec2 p; out float z; void main(){vec3 q=hom*vec3(g,1.); p=q.xy/q.z; z=alt(p); gl_Position=vp*vec4(p,z+lift,1.); gl_Position.z-=sesgo*gl_Position.w;}"
TER_F = """
#version 330
in vec2 p; in float z; out vec4 o; uniform sampler2D cA,cB,cC,m0,m1,m2; uniform vec4 uA,uB,uC,mk; uniform float wA,dim,desat,nite; uniform int G,ng; uniform vec4 tint[12]; uniform float lifts[12], glow[12]; uniform vec3 eye; uniform float haze;
float ins(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.03,min(d.x,d.y));}
float mval(int g,vec2 u,float l){vec4 a=g<4?textureLod(m0,u,l):g<8?textureLod(m1,u,l):textureLod(m2,u,l); return a[g&3];}
void main(){
 vec2 u=p*mk.zw+mk.xy; if(G>=0&&mval(G,u,0.)<.5) discard;
 vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy; float ib=ins(b); vec4 t=vec4(0.); if(ib<1.) t=texture(cC,c); t=mix(t,texture(cB,b),ib); t=mix(t,texture(cA,a),ins(a)*wA);
 float any=0.;
 vec3 k=t.rgb; float s=t.a*2.; float sh=1.; vec3 ad=vec3(0.); vec3 tn=vec3(1.); float tk=0.,bajo=0.;
 for(int i=0;i<ng;i++){ if(G>=0&&i!=G) continue; float m=G>=0?1.:mval(i,u,0.); float b3=mval(i,u,3.5),b5=mval(i,u,5.); any=max(any,m*tint[i].a);
  tn=mix(tn,tint[i].rgb,m); tk=max(tk,m*glow[i]*.62); ad+=tint[i].rgb*glow[i]*(m*pow(1.-b3,1.4)*.30+(1.-m)*(b5*.26+b3*.10));
  if(G<0&&lifts[i]>0.){float q=mval(i,u-vec2(.55,-.75)*lifts[i]*mk.zw*1.25,2.5+min(lifts[i]*40.,2.)); sh*=1.-.72*q*(1.-m)*min(1.,lifts[i]*60.); bajo=max(bajo,smoothstep(.08,.5,mval(i,u,1.2))*min(1.,lifts[i]*120.));} }
 if(tn.r>tn.b) tk*=1.-.8*smoothstep(.05,.13,t.b-1.3*t.r); float l=dot(k,vec3(.3,.55,.15)); float off=1.-any; k=mix(k,vec3(l),desat*off); k*=mix(1.,dim,off); k=mix(k,k*.36+tn*(.21+.40*pow(l,.55))*(1.-.34*smoothstep(.34,.72,l)),tk); k*=s*sh; 
 if(G>=0) k*=1.+.08*min(1.,lifts[G]*50.); k+=ad*(.55+.45*s)*.8; k*=1.-.93*bajo;
 float d=length(vec3(p,z)-eye)-length(eye); k=mix(k,vec3(.36,.45,.54)*.62,clamp(d*haze,0.,.55)); o=vec4(k,1.);}
"""
WALL_V = COMMON + "in vec3 q; uniform vec3 org; uniform float lift; out float s; out vec2 p; void main(){p=(q.xy+org.xy)*org.z*vec2(1.,-1.); s=q.z; gl_Position=vp*vec4(p,alt(p)+lift*(q.z*1.02-.02),1.);}"
WALL_F = """
#version 330
in float s; in vec2 p; out vec4 o; uniform vec4 col; uniform float glow; void main(){vec2 n=normalize(vec2(dFdx(p.x),dFdy(p.x))+1e-9); vec2 e=normalize(abs(dFdx(p))+abs(dFdy(p))+1e-9); float f=.62+.38*e.x; vec3 k=mix(vec3(.052,.046,.042),vec3(.27,.225,.185),pow(s,1.5))*f; k+=col.rgb*glow*.30*pow(s,5.); o=vec4(k,1.);}
"""
LINE_V = COMMON + """in vec4 q; in vec2 d; uniform vec3 org; uniform float lift,wpx; uniform vec2 res; out vec2 e; out float dd; out float len; out vec2 pp; uniform float cap;
void main(){int i=gl_VertexID; float en=float(i&1), sd=float((i>>1)&1)*2.-1.; vec2 a=(q.xy+org.xy)*org.z*vec2(1.,-1.),b=(q.zw+org.xy)*org.z*vec2(1.,-1.); vec4 A=vp*vec4(a,alt(a)+lift,1.),B=vp*vec4(b,alt(b)+lift,1.);
 if(A.w<.02||B.w<.02){gl_Position=vec4(9.);return;} vec2 sa=A.xy/A.w*res*.5,sb=B.xy/B.w*res*.5; vec2 v=sb-sa; float L=max(length(v),1e-4); v/=L; vec2 n=vec2(-v.y,v.x); float h=wpx*.5+1.; vec2 s=mix(sa,sb,en)+n*sd*h+v*(en*2.-1.)*h*cap; vec4 P=mix(A,B,en);
 e=vec2((en*2.-1.)*h*cap+en*L, sd*h); len=L; dd=mix(d.x,d.y,en); pp=mix(a,b,en); gl_Position=vec4(s/(res*.5)*P.w,P.z-.0005*P.w,P.w);}"""
LINE_F = """
#version 330
in vec2 e; in float dd; in float len; in vec2 pp; out vec4 o; uniform sampler2D m0,m1,m2; uniform vec4 al0,al1,al2,mk; uniform float tapa; uniform vec4 col; uniform float wpx,cap; uniform vec4 dash; uniform vec2 rng;
void main(){float x=cap>0.?max(max(-e.x,e.x-len),0.):0.; float r=length(vec2(x,e.y)); float a=clamp(wpx*.5+.5-r,0.,1.); if(dd<rng.x||dd>rng.y) discard; if(dash.x>0.){float f=mod(dd-dash.z,dash.x)/dash.x; float w=fwidth(dd)/dash.x; a*=smoothstep(0.,w*1.5+1e-4,f)*smoothstep(dash.y+w*1.5,dash.y,f);} if(tapa>0.){vec2 u=pp*mk.zw+mk.xy; float h=0.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++){vec2 q=u+vec2(i,j)*tapa*mk.zw; h=max(h,dot(textureLod(m0,q,1.),al0)+dot(textureLod(m1,q,1.),al1)+dot(textureLod(m2,q,1.),al2));} a*=1.-smoothstep(.02,.30,h);} if(a<.004) discard; o=vec4(col.rgb,col.a*a);}
"""
SPR_V = COMMON + """uniform vec2 anc,siz,pivot; uniform float lift,rot; uniform int mode; uniform vec2 res,right; out vec2 u;
void main(){vec2 c=vec2(gl_VertexID&1,(gl_VertexID>>1)&1); u=vec2(c.x,1.-c.y); vec2 d=(c-pivot)*siz; float cs=cos(rot),sn=sin(rot); d=vec2(d.x*cs-d.y*sn,d.x*sn+d.y*cs);
 if(mode==0){vec2 p=anc+right*d.x+vec2(-right.y,right.x)*d.y; gl_Position=vp*vec4(p,alt(anc)+lift,1.);} else if(mode==1){vec4 P=vp*vec4(anc,alt(anc)+lift,1.); gl_Position=vec4(P.xy/P.w+d/(res*.5),0.,1.);} else gl_Position=vec4(anc/(res*.5)-1.+d/(res*.5),0.,1.);}"""
SPR_F = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform vec4 col; uniform vec2 wipe; void main(){vec4 t=texture(tx,u,-.4); o=vec4(t.rgb*col.rgb,t.a*col.a*smoothstep(wipe.x+.04,wipe.x-.0001,u.x));}"
MASK_V = "#version 330\nin vec2 q; uniform vec3 org; uniform vec4 mk; void main(){vec2 p=(q+org.xy)*org.z*vec2(1.,-1.); gl_Position=vec4((p*mk.zw+mk.xy)*2.-1.,0.,1.);}"
MASK_F = "#version 330\nlayout(location=0) out vec4 a; layout(location=1) out vec4 b; layout(location=2) out vec4 c; uniform vec4 ca,cb,cc; void main(){a=ca;b=cb;c=cc;}"
POST_F = """
#version 330
in vec2 u; out vec4 o; uniform sampler2D tx; uniform float t,fade,vig; float h(vec2 p){p=fract(p*vec2(.1031,.1030)+t*.137); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
void main(){vec3 k=texture(tx,u).rgb; vec3 b=max(textureLod(tx,u,4.).rgb-.42,0.)*.10+max(textureLod(tx,u,6.).rgb-.36,0.)*.16; k+=b; k=pow(k,vec3(.90))*1.20; k=mix(k,k*k*(3.-2.*min(k,1.)),.34); vec3 x=max(k-.72,0.); k=min(k,.72)+.28*(1.-exp(-x/.28)); float l=dot(k,vec3(.3,.55,.15)); k=mix(vec3(l),k,1.10); k*=mix(vec3(.93,.99,1.07),vec3(1.05,1.,.94),smoothstep(.05,.6,l));
 vec2 q=(u-.5)*vec2(1.,1.15); k*=1.-vig*smoothstep(.28,.80,length(q)); k+=(h(gl_FragCoord.xy)-.5)*.007; o=vec4(k*fade,1.);}
"""

def _triang(q):
    """triángulos de un polígono; si al simplificarlo se cruza consigo mismo, se repara antes"""
    try: return list(shapely.constrained_delaunay_triangles(q).geoms)
    except shapely.errors.GEOSException: return [t for r in getattr(shapely.make_valid(q), "geoms", [shapely.make_valid(q)]) if r.geom_type in ("Polygon", "MultiPolygon") for u in getattr(r, "geoms", [r]) for t in shapely.constrained_delaunay_triangles(u).geoms]
class Engine:
    def __init__(s, ss_=1.0):
        s.c = c = moderngl.create_context(standalone=True, backend="egl", require=330); s.res = (int(W * ss_), int(H * ss_)); s.paises = geo.countries(); s.tri = {}; s.lin = {}; s.txt = {}; s.lev = []; s.org = (0., 0.)
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); s.pt, s.pw, s.pl, s.ps, s.pm = P(TER_V, TER_F), P(WALL_V, WALL_F), P(LINE_V, LINE_F), P(SPR_V, SPR_F), P(MASK_V, MASK_F); s.pp = P("#version 330\nout vec2 u; void main(){u=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.; gl_Position=vec4(u*2.-1.,0.,1.);}", POST_F)
        gx, gy = 300, 540; X, Y = np.meshgrid(np.linspace(-1.12, 1.12, gx + 1), np.linspace(-1.22, 1.12, gy + 1)); s.gy = gy; s.gx = gx; vb = c.buffer(np.dstack([X, Y]).astype("f4").tobytes())
        i = np.arange(gx) + np.arange(gy)[:, None] * (gx + 1); ib = np.stack([i, i + 1, i + gx + 1, i + 1, i + gx + 2, i + gx + 1], -1).astype("i4"); s.vt = c.vertex_array(s.pt, [(vb, "2f", "g")], c.buffer(ib.tobytes()))
        s.msc = c.renderbuffer(s.res, 4, samples=4); s.fm = c.framebuffer([s.msc], c.depth_renderbuffer(s.res, samples=4)); s.rt = c.texture(s.res, 4); s.rt.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.rt.repeat_x = s.rt.repeat_y = False; s.fr = c.framebuffer([s.rt])
        s.ot = c.texture((W, H), 3); s.fo = c.framebuffer([s.ot]); s.ms = (1300, 2100); s.mm = c.framebuffer([c.renderbuffer(s.ms, 4, samples=4) for _ in range(3)]); s.mt = [c.texture(s.ms, 4) for _ in range(3)]; s.mf = c.framebuffer(s.mt); s.mf1 = [c.framebuffer([q]) for q in s.mt]
        for q in s.mt: q.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); q.repeat_x = q.repeat_y = False
        s.vq = c.vertex_array(s.ps, []); s.vpst = c.vertex_array(s.pp, [])
    def set(s, p, **k):
        for a, v in k.items():
            if a in p: p[a].value = v if not isinstance(v, np.ndarray) else tuple(v.T.astype("f4").ravel())
    # ---------- toma ----------
    def load(s, cam, t0, t1):
        for l in s.lev: l["c"].release(); l["h"].release()
        s.lev = []; pl = plan(cam, t0, t1)
        for z, x0, y0, x1, y1 in pl:
            c, h = geo.level(z, x0, y0, x1, y1); N = 256 << z; a = s.c.texture((c.shape[1], c.shape[0]), 4, c.tobytes()); a.build_mipmaps(); a.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); b = s.c.texture((h.shape[1], h.shape[0]), 1, h.tobytes(), dtype="f2", alignment=1); b.build_mipmaps(); b.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            for q in (a, b): q.repeat_x = q.repeat_y = False
            hb = cv2.GaussianBlur(cv2.resize(h.astype(np.float32), (max(8, h.shape[1] // 32), max(8, h.shape[0] // 32)), interpolation=cv2.INTER_AREA), (0, 0), 5); s.lev.append(dict(hb=hb, z=z, c=a, h=b, b=(x0 / N, y0 / N, x1 / N, y1 / N)))
        s.caja = {}      # zona que se ve con cada nivel de detalle: fuera de ella no se cargan fronteras
        for t in np.arange(t0, t1 + .06, 1 / 15): v = cam.at(t); b = v.merc(1.3); o = s.caja.get(geo.nivel(v.w * 360), b); s.caja[geo.nivel(v.w * 360)] = (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
        v = cam.at((t0 + t1) / 2); s.org = (v.x, v.y); s.tri, s.lin = {}, {}
    def geom(s, name, simple):
        return (s.paises[name] if name in s.paises else s.extra[name])[simple]
    extra = {}
    def dentro(s, n):
        c = s.caja.get(n) or (0, 0, 1, 1); return lambda p: (p[..., 0].max(1) > c[0]) & (p[..., 0].min(1) < c[2]) & (p[..., 1].max(1) > c[1]) & (p[..., 1].min(1) < c[3])
    def rings(s, g):
        for q in getattr(g, "geoms", [g]):
            if q.geom_type == "Polygon": yield from (np.array(r.coords)[:, :2] for r in (q.exterior, *q.interiors))
    def contorno(s, g, n):
        """anillos que se dibujan con línea: los islotes de pocos píxeles solo emborronan (el mayor se queda siempre)"""
        r = list(s.rings(g)); d = np.array([np.hypot(*np.ptp(q, 0)) for q in r]); return [q for q, k in zip(r, d) if k >= min(d.max(), (4e-5, 5e-4, 1.4e-3, 2.6e-3)[n])]
    def tris(s, name, simple):
        k = (name, simple)
        if k not in s.tri:
            g = s.geom(name, simple); p = f"{geo.CACHE}/ne/osmc_{name}_{simple}.npy"
            if name in s.paises and os.path.exists(p): v = np.load(p)
            else:
                v = np.concatenate([np.array(t.exterior.coords)[:3, :2] for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" for t in _triang(q)])
                if name in s.paises: np.save(p[:-4] + f".{os.getpid()}.npy", v); os.replace(p[:-4] + f".{os.getpid()}.npy", p)
            w = []
            for r in s.rings(g): a, b = r[:-1], r[1:]; o, i = np.zeros(len(a)), np.ones(len(a)); w.append(np.stack([np.c_[a, o], np.c_[b, o], np.c_[a, i], np.c_[b, o], np.c_[b, i], np.c_[a, i]], 1).reshape(-1, 3))
            w = np.concatenate(w); dentro = s.dentro(simple); v = v[np.repeat(dentro(v.reshape(-1, 3, 2)), 3)]; w = w[np.repeat(dentro(w[:, :2].reshape(-1, 6, 2)), 6)]; O = np.array(s.org)
            if not len(v): v = np.zeros((3, 2)) + O
            if not len(w): w = np.zeros((6, 3)) + [*O, 0]
            vb = s.c.buffer((v - O).astype("f4").tobytes()); wb = s.c.buffer((w - np.array([*O, 0])).astype("f4").tobytes()); s.tri[k] = (s.c.vertex_array(s.pm, [(vb, "2f", "q")]), s.c.vertex_array(s.pw, [(wb, "3f", "q")]), g.bounds)
        return s.tri[k]
    def line_vao(s, key, make):
        if key not in s.lin:
            seg = []; 
            for r in make():
                r = np.asarray(r, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; seg.append(np.c_[r[:-1] - s.org, r[1:] - s.org, d[:-1], d[1:]])
            a = np.concatenate(seg)
            if key[0] == "b": a = a[s.dentro(key[2])((a[:, :4].reshape(-1, 2, 2) + s.org))]
            if not len(a): a = np.zeros((1, 6))
            s.lin[key] = (s.c.vertex_array(s.pl, [(s.c.buffer(a.astype("f4").tobytes()), "4f 2f/i", "q", "d")]), len(a), a[:, 5].max())
        return s.lin[key]
    # ---------- texto y dibujos ----------
    def text(s, st, font="barlow-condensed-latin-600-normal", px=150, track=.0, shadow=.75):
        k = (st, font, px, track)
        if k not in s.txt:
            f = ImageFont.truetype(f"{HERE}/../public/fonts/{font}.ttf", px); m = int(px * .35); wd = [f.getlength(c) + track * px for c in st]; asc, desc = f.getmetrics(); w = int(sum(wd) - track * px) + 2 * m; h = asc + desc + 2 * m; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
            if track: 
                x = m
                for c, q in zip(st, wd): d.text((x, m), c, 255, f); x += q
            else: d.text((m, m), st, 255, f)
            a = np.asarray(im, np.float32) / 255; b = cv2.GaussianBlur(a, (0, 0), px * .085) * 1.5 + cv2.GaussianBlur(a, (0, 0), px * .02) * .6; b = np.clip(b, 0, 1) * shadow; al = a + b * (1 - a); s.txt[k] = s.tex(np.dstack([np.repeat((a / np.maximum(al, 1e-4))[..., None], 3, 2), al]), (w, h), (h - 2 * m) / h)
        return s.txt[k]
    def tex(s, a, wh, extra=1):
        a = (np.clip(a, 0, 1) * 255).astype("u1"); t = s.c.texture((a.shape[1], a.shape[0]), 4, a.tobytes()); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; return t, wh, extra
    def img(s, key, make):
        if key not in s.txt: im = make(); s.txt[key] = s.tex(np.asarray(im.convert("RGBA"), np.float32) / 255, im.size)
        return s.txt[key]
    # ---------- fotograma ----------
    def frame(s, v, fr, t):
        c = s.c; z = v.zc; L = {l["z"]: l for l in s.lev}; f0 = math.floor(z); far = s.lev[0]; B = L.get(f0) or (far if f0 < far["z"] else s.lev[-1]); A = L.get(f0 + 1) or B; wa = z - f0
        def u(l): b = l["b"]; return ((v.x - b[0]) / (b[2] - b[0]), (v.y - b[1]) / (b[3] - b[1]), v.w / (b[2] - b[0]), v.w / (b[3] - b[1]))
        for i, (l, n) in enumerate(((A, "A"), (B, "B"), (far, "C"))): l["c"].use(i); l["h"].use(3 + i)
        
        def h0(l):
            q = u(l); H_ = l["hb"]; X = clamp(q[0]) * (H_.shape[1] - 1); Y = clamp(q[1]) * (H_.shape[0] - 1); return float(cv2.remap(H_, np.float32([[X]]), np.float32([[Y]]), cv2.INTER_LINEAR)[0, 0])
        cm = dict(h0=h0(B) * (1 - wa) + h0(A) * wa, uA=u(A), uB=u(B), uC=u(far), wA=wa, kz=v.kz, vp=v.vp); org = (s.org[0] - v.x, s.org[1] - v.y, 1 / v.w)
        for p in (s.pt, s.pw, s.pl, s.ps): s.set(p, hA=3, hB=4, hC=5, **cm)
        fb = v.foot(1.14); box = v.merc(1.14); mk = (-fb[0] / (fb[2] - fb[0]), -fb[1] / (fb[3] - fb[1]), 1 / (fb[2] - fb[0]), 1 / (fb[3] - fb[1])); simple = geo.nivel(v.w * 360); hit = lambda b: b[0] < box[2] and b[2] > box[0] and b[1] < box[3] and b[3] > box[1]
        gs = [g for g in fr.groups if g["k"] > .002 or g["lift"] > 1e-4]; assert len(gs) <= 12, (t, len(gs))
        s.mm.use(); s.mm.clear(0, 0, 0, 0); c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.set(s.pm, org=org, mk=mk)
        for i, g in enumerate(gs):
            e = [0.] * 12; e[i] = 1.; s.set(s.pm, ca=tuple(e[:4]), cb=tuple(e[4:8]), cc=tuple(e[8:]))
            for n in g["who"]:
                a = s.tris(n, simple)
                if hit(a[2]): a[0].render()
        for i in range(max(1, -(-len(gs) // 4))):
            s.mm_blit(i); s.mt[i].build_mipmaps(); s.mt[i].use((6, 7, 9)[i])
        c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.fm.use(); s.fm.clear(.02, .05, .08, 1, depth=1); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); pad = lambda q, d: q + [d] * (12 - len(q))
        s.set(s.pt, cA=0, cB=1, cC=2, m0=6, m1=7, m2=9, mk=mk, sesgo=0., dim=fr.dim, desat=fr.desat, hom=v.hom, ng=len(gs), tint=pad([(*g["col"], g["on"]) for g in gs], (0, 0, 0, 0)), lifts=pad([g["lift"] for g in gs], 0.), glow=pad([g["k"] for g in gs], 0.), eye=tuple(v.eye), haze=.09 * math.sin(v.p), G=-1, lift=0.); s.vt.render()
        for i, g in enumerate(gs):
            if g["lift"] <= 1e-4: continue
            s.set(s.pw, org=org, lift=g["lift"], col=(*g["col"], 1), glow=g["k"])
            for n in g["who"]:
                a = s.tris(n, simple)
                if hit(a[2]): a[1].render()
            s.set(s.pt, G=i, lift=g["lift"], sesgo=.00035); r0, r1, sc = s.zona(v, [s.geom(n, simple).bounds for n in g["who"]], g["lift"])
            if r1 > r0 and sc: s.fm.scissor = sc; s.vt.render(vertices=(r1 - r0) * s.gx * 6, first=r0 * s.gx * 6); s.fm.scissor = None
        c.enable(moderngl.BLEND); s.fm.depth_mask = False; k = s.res[0] / W; al = pad([min(1., g["lift"] * 160) for g in gs], 0.); s.set(s.pl, org=org, res=s.res, m0=6, m1=7, m2=9, mk=mk, al0=tuple(al[:4]), al1=tuple(al[4:8]), al2=tuple(al[8:]))
        def line(key, make, col, a, w, lift=0, dash=None, rng=(-1, 9), cap=0, depth=True, tapa=0.):
            va, n, _ = s.line_vao(key, make); (c.enable if depth else c.disable)(moderngl.DEPTH_TEST); s.set(s.pl, col=(*col, a), wpx=w * k, lift=lift, dash=(0, 0, 0, 0) if not dash else dash, rng=rng, cap=cap, tapa=tapa); va.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=n)
        if fr.borders > 0:
            for n, g in s.paises.items():
                if hit(g[0].bounds) and n != "ATA": line(("b", n, simple), lambda: s.contorno(s.geom(n, simple), simple), BLANCO, fr.borders, 1.5, tapa=.0045)
        for g in gs:
            if g["edge"] <= 0: continue
            for n in g["who"]:
                if hit(s.geom(n, simple).bounds): line(("b", n, simple), lambda: s.contorno(s.geom(n, simple), simple), g["col"], g["edge"], g["wpx"], g["lift"] * 1.004, cap=1, tapa=.0035 if g["lift"] < 1e-3 else 0.)
        for q in fr.lines:
            u_ = v.w
            if q.get("halo", 1): line(q["key"], q["make"], (0, .02, .04), q["a"] * .45, q["w"] + 7, q["lift"], q["dash"] and (q["dash"] * u_, q["duty"], q["ph"] * u_, 0), q["rng"], 1, False)
            line(q["key"], q["make"], q["col"], q["a"], q["w"], q["lift"], q["dash"] and (q["dash"] * u_, q["duty"], q["ph"] * u_, 0), q["rng"], 1, False)
        c.disable(moderngl.DEPTH_TEST); right = (math.cos(v.b), -math.sin(v.b))
        for q in fr.sprites:
            (tx, wh, ex) = q["tex"]; tx.use(8); hgt = q["size"] / ex; sz = (hgt * wh[0] / wh[1], hgt); md = q["mode"]
            if md: sz = (sz[0] * k, sz[1] * k)
            anc = ((q["x"] - v.x) / v.w, -(q["y"] - v.y) / v.w) if md < 2 else (q["x"] * k, (H - q["y"]) * k); s.set(s.ps, tx=8, anc=anc, siz=sz, pivot=q["pivot"], lift=q["lift"], rot=q["rot"], mode=md, res=s.res, right=right, col=(*q["col"], q["a"]), wipe=(q["wipe"], 0)); s.vq.render(moderngl.TRIANGLE_STRIP, vertices=4)
        s.fm.depth_mask = True; c.copy_framebuffer(s.fr, s.fm); s.rt.build_mipmaps(); s.rt.use(0); s.fo.use(); c.disable(moderngl.BLEND); s.set(s.pp, tx=0, t=(t * 7.13) % 5, fade=fr.fade, vig=.32); s.vpst.render(moderngl.TRIANGLES, vertices=3)
        return np.frombuffer(s.fo.read(components=3), np.uint8).reshape(H, W, 3)[::-1]
    def zona(s, v, bs, lift):
        """filas de la malla y recorte de pantalla que ocupa un grupo de países"""
        a, b = v.foot(1.2), np.array(bs); x0, y0, x1, y1 = np.clip((b[:, 0].min() - v.x) / v.w, a[0], a[2]), np.clip((v.y - b[:, 3].max()) / v.w, a[1], a[3]), np.clip((b[:, 2].max() - v.x) / v.w, a[0], a[2]), np.clip((v.y - b[:, 1].min()) / v.w, a[1], a[3])
        if x1 <= x0 or y1 <= y0: return 0, 0, None
        gx, gy = np.meshgrid(np.linspace(x0, x1, 9), np.linspace(y0, y1, 9)); q = lambda z: np.c_[gx.ravel(), gy.ravel(), np.full(81, z), np.ones(81)] @ v.vp.T
        lo, su, hi = (c[:, :2] / np.maximum(c[:, 3:], .05) for c in (q(-7000 * v.kz), q(0.), q(lift + 7000 * v.kz))); r = (su[:, 1] + 1.22) / 2.34 * s.gy; al = np.vstack([lo, su, hi]); X0, Y0, X1, Y1 = ((c * .5 + .5) for c in (*al.min(0), *al.max(0))); w, h = s.res
        k = lambda c, m: int(np.clip(c * m, 0, m)); sc = (k(X0 - .02, w), k(Y0 - .02, h), 0, 0); sc = (*sc[:2], k(X1 + .02, w) - sc[0], k(Y1 + .02, h) - sc[1]); return int(np.clip(r.min() - 3, 0, s.gy)), int(np.clip(r.max() + 4, 0, s.gy)), sc if sc[2] > 0 and sc[3] > 0 else None
    def mm_blit(s, i):
        from ctypes import c_int
        s.gl_blit(s.mm.glo, i, s.mf1[i].glo)
    def gl_blit(s, src, i, dst):
        import ctypes
        if not hasattr(s, "_gl"):
            e = ctypes.CDLL("libEGL.so.1"); e.eglGetProcAddress.restype = ctypes.c_void_p; f = lambda n, *a: ctypes.CFUNCTYPE(None, *a)(e.eglGetProcAddress(n)); I = ctypes.c_uint; s._gl = (f(b"glBindFramebuffer", I, I), f(b"glReadBuffer", I), f(b"glBlitFramebuffer", *[ctypes.c_int] * 8, I, I))
        b, r, bl = s._gl; b(0x8CA8, src); r(0x8CE0 + i); b(0x8CA9, dst); bl(0, 0, *s.ms, 0, 0, *s.ms, 0x4000, 0x2600); r(0x8CE0)

SUB = 1500      # altura fija de los subtítulos (la misma en tools/subtitulos.py)
class Frame:
    """lo que una escena pide dibujar en un instante"""
    def __init__(s, e, v): s.e, s.v, s.groups, s.lines, s.sprites = e, v, [], [], []; s.dim, s.desat, s.borders, s.fade = .72, .25, .30, 1.
    def grupo(s, who, k=1., lift=0., col=AMBAR, edge=None, w=3.4, on=None): s.groups.append(dict(who=who.split() if isinstance(who, str) else who, k=k, lift=lift, col=col, edge=k if edge is None else edge, wpx=w, on=min(1, k * 1.0) if on is None else on))
    def linea(s, key, pts, col=BLANCO, a=1., w=6, dash=.026, duty=.58, ini=0., fin=1., lift=0., ph=0., halo=1):
        """pts en lon/lat; ini..fin = tramo visible"""
        if a <= .003 or fin <= ini: return
        make = lambda: [np.c_[geo.mx(np.array(pts)[:, 0]), geo.my(np.array(pts)[:, 1])]]; L = s.e.line_vao(("r", key), make)[2]; s.lines.append(dict(key=("r", key), make=make, col=col, a=a, w=w, dash=dash, duty=duty, ph=ph, lift=lift, rng=(ini * L, fin * L), halo=halo))
    def spr(s, tex, lon, lat, size, a=1., mode=0, col=BLANCO, pivot=(.5, .5), lift=0., rot=0., wipe=2., px=None):
        if a <= .003: return
        x, y = (float(geo.mx(lon)), float(geo.my(lat))) if px is None else px; s.sprites.append(dict(tex=tex, x=x, y=y, size=size, a=a, mode=mode, col=col, pivot=pivot, lift=lift, rot=rot, wipe=wipe))
    def libre(s, lon, lat, lift=0.):
        """1 si el rótulo no pisa la franja fija de los subtítulos (altura SUB en pantalla); se apaga al cruzarla"""
        p = s.v.vp @ np.array([(float(geo.mx(lon)) - s.v.x) / s.v.w, -(float(geo.my(lat)) - s.v.y) / s.v.w, lift, 1.]); return ss(abs((1 - p[1] / p[3]) / 2 * H - SUB), 88, 135)
    def pais(s, st, lon, lat, size=.075, a=1., lift=0., wref=None, col=BLANCO, track=.10, rot=0.):
        """rótulo apoyado sobre el mapa; con wref (°) escala en parte con el zoom"""
        k = 1 if not wref else (wref / (s.v.w * 360)) ** .6; s.spr(s.e.text(st, track=track), lon, lat, size * k, a * s.libre(lon, lat, lift), 0, col, lift=lift + .004, rot=rot)
    def agua(s, st, lon, lat, size=.05, a=1., rot=0., wref=None): k = 1 if not wref else (wref / (s.v.w * 360)) ** .6; s.spr(s.e.text(st, "source-serif-4-latin-500-italic", track=.06, shadow=.3), lon, lat, size * k, a * .92 * s.libre(lon, lat), 0, (.72, .90, 1.), rot=rot)
    def cifra(s, st, x, y, size=150, a=1., col=BLANCO, font="barlow-condensed-latin-600-normal", track=0., pivot=(.5, .5)): s.spr(s.e.text(st, font, px=220 if size > 100 else 130, track=track, shadow=.5), 0, 0, size, a, 2, col, pivot, px=(x, y))

def _agrupa(d):
    r = {}
    for c, g in d.items(): r.setdefault(tuple(np.round([g["k"], g["lift"] * 20, g["edge"], g["wpx"] / 4, g["on"], *g["col"]], 2)), []).append(c)
    return [dict(d[c[0]], who=c) for c in r.values()]
def _porpais(q):
    """estado de cada país; si una toma lo nombra dos veces (p. ej. un latido del contorno) se suman"""
    r = {}
    for g in q.groups:
        if g["k"] > .002 or g["lift"] > 1e-4 or g["edge"] > .01:
            for c in g["who"]:
                h = r.get(c); r[c] = g if h is None else dict(h, **{n: max(h[n], g[n]) for n in ("k", "lift", "edge", "on")}, wpx=h["wpx"] + (g["wpx"] - h["wpx"]) * min(1, g["edge"]))
    return r
def funde(a, b, s):
    """de la toma a a la toma b (s = 0…1): cada país pasa de un estado al otro y los rótulos se relevan"""
    f = Frame(b.e, b.v); nada = lambda g: dict(g, k=0., lift=0., edge=0., on=0.); L = lambda x, y: x + (y - x) * s
    for n in ("dim", "desat", "borders", "fade"): setattr(f, n, L(getattr(a, n), getattr(b, n)))
    A, B = (_porpais(q) for q in (a, b)); d = {}
    for c in [*A, *[c for c in B if c not in A]]: x = A.get(c) or nada(B[c]); y = B.get(c) or nada(x); d[c] = dict(k=L(x["k"], y["k"]), lift=L(x["lift"], y["lift"]), edge=L(x["edge"], y["edge"]), wpx=L(x["wpx"], y["wpx"]), on=L(x["on"], y["on"]), col=tuple(L(p, q) for p, q in zip(x["col"], y["col"])))
    f.groups = _agrupa(d); va, ve = max(0, 1 - s * 1.9), max(0, s * 1.9 - .9)
    for q, m in ((a, va), (b, ve)): f.lines += [dict(l, a=l["a"] * m) for l in q.lines if m > .01]; f.sprites += [dict(l, a=l["a"] * m) for l in q.sprites if m > .01]
    return f

# ---------- dibujos ----------
def buque():
    """patrullera gris vista desde arriba, proa hacia arriba"""
    k = 4; w, h = 150 * k, 620 * k; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); X = lambda *p: [(75 * k + a * k, b * k) for a, b in p]
    ys = np.linspace(20, 600, 80); hw = np.array([46 * (1 - max(0, (250 - y) / 230) ** 2.3) * (1 - .16 * max(0, (y - 430) / 170) ** 2) for y in ys]); hull = [*zip(hw, ys), *zip(-hw[::-1], ys[::-1])]
    sh = Image.new("L", (w, h), 0); ImageDraw.Draw(sh).polygon(X(*[(a + 7, b + 6) for a, b in hull]), fill=150); im.putalpha(sh.filter(ImageFilter.GaussianBlur(5 * k))); d = ImageDraw.Draw(im)
    d.polygon(X(*hull), fill=(74, 82, 90, 255)); d.polygon(X(*[(a * .90, 310 + (b - 310) * .975) for a, b in hull]), fill=(128, 137, 144, 255))
    def box(x, y, a, b, c, s=5): d.rounded_rectangle([75 * k + (x - a + s) * k, (y - b + s) * k, 75 * k + (x + a + s) * k, (y + b + s) * k], 3 * k, fill=(62, 69, 76, 255)); d.rounded_rectangle([75 * k + (x - a) * k, (y - b) * k, 75 * k + (x + a) * k, (y + b) * k], 3 * k, fill=(*c, 255))
    box(0, 310, 31, 88, (163, 171, 177)); box(0, 262, 25, 30, (188, 195, 200)); box(0, 240, 27, 5, (38, 52, 64), 1); box(0, 330, 13, 26, (92, 99, 106)); box(0, 330, 7, 17, (30, 33, 36), 1); box(-19, 372, 5, 17, (205, 98, 52), 2); box(19, 372, 5, 17, (205, 98, 52), 2)
    d.ellipse([(75 - 17) * k, 152 * k, (75 + 17) * k, 186 * k], fill=(66, 73, 80, 255)); d.ellipse([(75 - 14) * k, 153 * k, (75 + 14) * k, 181 * k], fill=(172, 179, 184, 255)); d.rectangle([(75 - 2.2) * k, 112 * k, (75 + 2.2) * k, 160 * k], fill=(150, 158, 164, 255))
    d.ellipse([(75 - 31) * k, 464 * k, (75 + 31) * k, 526 * k], outline=(226, 230, 232, 255), width=int(2.4 * k)); f = ImageFont.truetype(f"{HERE}/../public/fonts/barlow-condensed-latin-600-normal.ttf", 40 * k); d.text((75 * k, 495 * k), "H", (226, 230, 232, 255), f, anchor="mm"); d.line([75 * k, 268 * k, 75 * k, 292 * k], fill=(235, 238, 240, 255), width=3 * k)
    return im.resize((w // 2, h // 2), Image.LANCZOS)
def estela():
    """estela en V + agua removida; la proa toca el borde superior"""
    w, h = 700, 1500; y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = (x - w / 2) / (w / 2); v = y / h; n = cv2.resize(np.random.default_rng(3).random((h // 9, w // 9)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); n2 = cv2.resize(np.random.default_rng(4).random((h // 28, w // 14)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    arm = np.exp(-((np.abs(x) - .10 - .72 * v) / (.018 + .05 * v)) ** 2) * (1 - v) ** 1.5 * np.clip(v * 12, 0, 1); mid = np.exp(-(x / (.085 + .10 * v)) ** 4) * np.clip((v - .19) * 25, 0, 1) * (1 - v) ** 1.2; a = np.clip(arm * (.35 + .8 * n) * .8 + mid * (.15 + .75 * n * n2 * 1.6) * .8, 0, 1); im = np.dstack([np.full_like(a, .90), np.full_like(a, .97), np.ones_like(a), a]); return Image.fromarray((im * 255).astype("u1"), "RGBA")
def icono(relleno=(255, 255, 255)):
    """icono de buque en planta, para vistas lejanas"""
    k = 4; w, h = 200 * k, 420 * k; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); P = lambda g: [(100 * k + a * (1 + g / 60) * k, 210 * k + (b - 210) * (1 + g / 190) * k) for a, b in [(0, 22), (22, 66), (38, 120), (45, 175), (45, 345), (36, 392), (-36, 392), (-45, 345), (-45, 175), (-38, 120), (-22, 66)]]; sh = Image.new("L", (w, h), 0); ImageDraw.Draw(sh).polygon(P(9), fill=190); im.putalpha(sh.filter(ImageFilter.GaussianBlur(6 * k))); d = ImageDraw.Draw(im); d.polygon(P(4), fill=(8, 24, 36, 255)); d.polygon(P(-6), fill=(*relleno, 255)); c = (8, 24, 36, 255); d.ellipse([84 * k, 112 * k, 116 * k, 144 * k], fill=c); d.rectangle([97 * k, 74 * k, 103 * k, 125 * k], fill=c); d.rounded_rectangle([76 * k, 178 * k, 124 * k, 286 * k], 6 * k, fill=c); d.rounded_rectangle([87 * k, 226 * k, 113 * k, 262 * k], 4 * k, fill=(*relleno, 255)); return im.resize((w // 4, h // 4), Image.LANCZOS)
def anillo():
    k = 4; r = 100 * k; im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([20 * k, 20 * k, 2 * r - 20 * k, 2 * r - 20 * k], outline=(255, 255, 255, 255), width=9 * k); return im.resize((200, 200), Image.LANCZOS)
def punto():
    k = 4; r = 50 * k; im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([12 * k, 12 * k, 2 * r - 12 * k, 2 * r - 12 * k], fill=(6, 20, 30, 255)); d.ellipse([20 * k, 20 * k, 2 * r - 20 * k, 2 * r - 20 * k], fill=(255, 255, 255, 255)); return im.resize((100, 100), Image.LANCZOS)
def equis():
    k = 4; r = 60 * k; im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for w, c in ((34, (6, 14, 20, 200)), (18, (255, 255, 255, 255))): 
        for a in ((26, 26, 94, 94), (94, 26, 26, 94)): d.line([q * k for q in a], fill=c, width=w * k)
    return im.resize((120, 120), Image.LANCZOS)
