"""Motor del mapa plano en 3D: un disco con grosor, relieve y muro de hielo que se dobla hasta cerrarse en globo.
k = 0 disco (acimutal equidistante, Polo Norte en el centro) … k = 1 esfera. 1 unidad = radio de la Tierra; las distancias al polo no cambian al doblar."""
import os, math, numpy as np, moderngl, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W, H = 1080, 1920; FOV = math.radians(34)
R = lambda x: x * (math.pi / 180); unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-30)

def curva(th, k):
    """perfil doblado: radio, altura, y seno y coseno de la inclinación de la superficie"""
    a = np.asarray(th, float) * k
    if k < 1e-7: return np.asarray(th, float) * 1., np.zeros_like(a), np.zeros_like(a), np.ones_like(a)
    return np.sin(a) / k, -2 * np.sin(a / 2) ** 2 / k, np.sin(a), np.cos(a)
def punto(lat, lon, k, h=0.):
    th = R(90 - np.asarray(lat, float)); la = R(np.asarray(lon, float)); r, z, s, c = curva(th, k); r = r + h * s; z = z + h * c
    return np.stack(np.broadcast_arrays(r * np.cos(la), r * np.sin(la), z), -1)
def marco(lat, lon, k):
    """punto, normal, norte y este de la superficie doblada"""
    th = R(90 - lat); la = R(lon); _, _, s, c = curva(th, k); cl, sl = math.cos(la), math.sin(la)
    return punto(lat, lon, k), np.array([s * cl, s * sl, c]), np.array([-c * cl, -c * sl, s]), np.array([-sl, cl, 0.])

class Camara:
    """mira al punto (lat, lon) desde `dist`; incl 0 = cenital, 90 = a ras; rumbo = hacia dónde mira; hondo = cuánto baja el objetivo hacia el centro"""
    def __init__(s, lat, lon, k, dist, incl=0., rumbo=0., hondo=0., fov=1., sube=0., lado=0., alza=0., mira=None, aspecto=H / W):
        P, N, T, E = marco(lat, lon, k); i, g = R(incl), R(rumbo); F = math.cos(g) * T + math.sin(g) * E; s.k = k; s.ancla = (lat, lon); s.dist = dist
        s.obj = P - N * hondo; s.off = dist * (N * math.cos(i) - F * math.sin(i)); s.ojo = s.obj + s.off; s.f = -unit(s.off); s.u = F * math.cos(i) + N * math.sin(i); s.r = np.cross(s.f, s.u); s.N = N
        if mira is not None and mira[1] > 0:                    # apunta a un punto del mundo (mezclado con el cabeceo)
            v = unit(np.asarray(mira[0]) - s.ojo); el = math.asin(np.clip(v @ N, -1, 1)); el = R(alza + incl - 90) * (1 - mira[1]) + (el + R(mira[2])) * mira[1]; hv = v - (v @ N) * N; hv = unit(hv); az = math.atan2(hv @ E, hv @ T); g2 = math.atan2(math.sin(az - g), math.cos(az - g)) * mira[1] + g; F2 = math.cos(g2) * T + math.sin(g2) * E; f2 = math.cos(el) * F2 + math.sin(el) * N; s.f = unit(f2); s.r = np.cross(F2, N); s.u = np.cross(s.r, s.f)
        elif alza: ca, sa = math.cos(R(alza)), math.sin(R(alza)); s.f, s.u = s.f * ca + s.u * sa, s.u * ca - s.f * sa
        s.t = math.tan(FOV / 2) / fov; s.a = 1 / aspecto; s.sube, s.lado = sube, lado
        alt = float(s.off @ N); near = max(min(dist * .2, max(alt, 1e-6) * .5), 1e-6); far = dist + 14
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = s.r, s.u, -s.f; Q = np.zeros((4, 4)); Q[0, 0] = 1 / (s.t * s.a); Q[1, 1] = 1 / s.t; Q[2, 2] = -(far + near) / (far - near); Q[2, 3] = -2 * far * near / (far - near); Q[3, 2] = -1; Q[1, 2] = -sube; Q[0, 2] = -lado
        s.VP = Q @ V                                           # se aplica a posiciones relativas al ojo
    def clip(s, P): q = np.asarray(P, float) - s.ojo; return np.concatenate([q, np.ones(q.shape[:-1] + (1,))], -1) @ s.VP.T
    def px(s, P): c = s.clip(P); w = c[..., 3:]; return np.concatenate([(c[..., :2] / w * [.5, -.5] + .5) * [W, H], w], -1)

RUIDO = """float h1(vec3 p){p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){float s=0.,a=.5; for(int i=0;i<5;i++){s+=a*vn(p); p=p*2.03+7.1; a*=.5;} return s;}
"""
TV = """#version 330
uniform sampler2D fil,col,alto; uniform int nc; uniform mat4 vp; uniform vec3 ojo0; uniform float exa,muro,k; uniform vec4 I0,I1,I2; out vec2 ll; out vec4 polo; out vec3 n,nw; out vec3 q; out vec2 i0,i1,i2; out float hg,hm;
""" + RUIDO + """
// fil: (r-r0, z-z0, sen, cos) (theta, v0, v1, v2) (r) ; col: (cos-cos0, sen-sen0, lon, dlon)
float alt(vec2 u){return textureLod(alto,u,1.).r;}
float wall(float a,float th,float la){if(muro<=0.||th<2.5) return 0.; float z=smoothstep(2.50,2.62,th); float c=smoothstep(30.,700.,a); float g=fb(vec3(cos(la)*17.,sin(la)*17.,th*13.)); return z*c*muro*(.085+.060*smoothstep(200.,3600.,a)+.085*(g-.42));}
float rel(vec2 u,float th,float la){float a=alt(u); return max(a,0.)/6371000.*exa+wall(a,th,la);}
void main(){int c=gl_VertexID%nc,f=gl_VertexID/nc; vec4 A=texelFetch(fil,ivec2(f,0),0),B=texelFetch(fil,ivec2(f,1),0),D=texelFetch(fil,ivec2(f,2),0),C=texelFetch(col,ivec2(c,0),0),G=texelFetch(col,ivec2(c,1),0);
 float th=B.x,la=C.z; vec2 u=vec2(la/6.2831853+.5,th/3.14159265); float h=rel(u,th,la); hg=h; hm=wall(alt(u),th,la);
 vec2 cs=vec2(C.x+D.y,C.y+D.z); n=vec3(A.z*cs,A.w); q=vec3(A.x*cs+D.x*C.xy,A.y)-ojo0+n*h;
 float e=.006; float s=max(sin(th),.15); float ht=rel(u+vec2(0.,e/3.14159265),th+e,la)-rel(u-vec2(0.,e/3.14159265),th-e,la),hl=rel(u+vec2(e/s/6.2831853,0.),th,la+e/s)-rel(u-vec2(e/s/6.2831853,0.),th,la-e/s);
 vec3 tt=vec3(A.w*cs,-A.z),te=vec3(-cs.y,cs.x,0.); float rr=max((A.x+D.x)/max(s,.001),1.); nw=normalize(n-tt*ht/(2.*e)-te*hl/(2.*e*rr));
 ll=u; polo=vec4(th*cs/(34./57.29578)*.5+.5,(3.14159265-th)*cs/(34./57.29578)*.5+.5);
 i0=vec2(C.w*I0.z+I0.x,B.y); i1=vec2(C.w*I1.z+I1.x,B.z); i2=vec2(C.w*I2.z+I2.x,B.w); gl_Position=vp*vec4(q,1.);}"""
TF = """#version 330
in vec2 ll; in vec4 polo; in vec3 n,nw,q; in vec2 i0,i1,i2; in float hg,hm; layout(location=0) out vec4 o; uniform sampler2D mundo,norte,sur,t0,t1,t2; uniform vec3 on; uniform float k,luzE,atm,noche,osc; uniform vec3 L; uniform vec4 foco; uniform vec3 focoC; uniform float limbo,claro,bruma,liso;
""" + RUIDO + """
float dentro(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.16,min(d.x,d.y));}
void main(){vec3 c=texture(mundo,ll).rgb; float lat=90.-ll.y*180.; vec3 cn=texture(norte,polo.xy).rgb,cs=texture(sur,polo.zw).rgb; c=mix(c,cn,smoothstep(58.,62.,lat)); c=mix(c,cs,smoothstep(58.,62.,-lat));
 if(on.x>0.) c=mix(c,texture(t0,i0).rgb,dentro(i0)*on.x); if(on.y>0.) c=mix(c,texture(t1,i1).rgb,dentro(i1)*on.y); if(on.z>0.) c=mix(c,texture(t2,i2).rgb,dentro(i2)*on.z);
 if(liso>0.){float az=smoothstep(8.,30.,(c.b-c.r)*255.)*liso; vec3 b=textureLod(mundo,ll,6.5).rgb; float dq=length(q); vec2 e=ll*vec2(sin(ll.y*3.14159)*2.,1.); float o1=fb(vec3(e*2600.,1.)),o2=fb(vec3(e*9000.,4.)); b=mix(b,vec3(.045,.135,.215),.55); b*=1.+((o1-.47)*1.1*exp(-dq*4.)+(o2-.47)*.9*exp(-dq*14.)); c=mix(c,b,az);}
 {float lq=dot(c,vec3(.3,.55,.15)); c*=1.-.24*smoothstep(.50,.95,lq)-.12*smoothstep(.75,.92,lq);}
 vec3 N=normalize(n),V=-normalize(q),M=normalize(nw); if(!gl_FrontFacing){o=vec4(vec3(.022,.030,.042)*(.5+.8*max(dot(-N,V),0.)),1.); return;}
 // muro de hielo: paredes azuladas y cumbres claras
 float w=smoothstep(.004,.05,hm); if(w>0.){float d=dot(M,L); float pared=1.-smoothstep(.35,.9,dot(M,N)); float g=fb(vec3(ll*vec2(700.,220.),hm*95.))*.6+fb(vec3(ll*vec2(2600.,800.),hm*330.))*.4; g=clamp((g-.49)*3.2*exp(-length(q)*.16)+.5,0.,1.); vec3 hielo=mix(vec3(.70,.80,.88),vec3(.22,.42,.56),pared*(.55+.7*g)); hielo*=.34+.80*clamp(d,0.,1.2); hielo*=.52+.95*g; c=mix(c,hielo,w*.88);} else if(hg>0.) c*=1.;
 float d=dot(N,L); float dia=mix(1.,clamp(.17+.96*smoothstep(-.22,.78,d),0.,1.15),luzE);
 float no=smoothstep(-.10,.16,d); dia=mix(dia,mix(.10,1.12,no),noche);
 vec3 lz=vec3(dia)*mix(vec3(1.),mix(vec3(.55,.75,1.25),vec3(1.06,1.,.93),smoothstep(0.,.8,dia)),max(luzE,noche)); lz*=1.-osc;
 if(foco.w>0.){vec3 a=foco.xyz-q; float r2=dot(a,a),z=max(dot(N,normalize(a)),0.); float f=z*exp(-r2*foco.w); lz+=focoC*f;}
 c*=lz*claro; float fr=pow(1.-max(dot(N,V),0.),3.2); float da=mix(clamp(.25+1.1*smoothstep(-.3,.7,d),0.,1.2),smoothstep(-.2,.4,d),noche); c=mix(c,vec3(.16,.40,.72)*da,clamp(fr*atm*.95,0.,.85)); c*=1.-limbo*fr*.35;
 if(bruma>0.) c=mix(c,vec3(.50,.66,.76),clamp((1.-exp(-length(q)*22.))*bruma*.92,0.,1.));
 o=vec4(c,1.);}"""
# canto y base de roca del disco
RV = """#version 330
in vec3 p; in vec3 nn; in float a; uniform mat4 vp; uniform vec3 ojo; uniform sampler2D alto; uniform float muro,exa; out vec3 q,n,w; out float v;
""" + RUIDO + """
void main(){vec3 P=p; if(a<.0001){float la=atan(p.y,p.x),A=textureLod(alto,vec2(la/6.2831853+.5,1.),1.).r,g=fb(vec3(cos(la)*17.,sin(la)*17.,3.14159265*13.)); P.z+=max(A,0.)/6371000.*exa+smoothstep(30.,700.,A)*muro*(.085+.060*smoothstep(200.,3600.,A)+.085*(g-.42)); P.xy*=1.001;} w=P; q=P-ojo; n=nn; v=a; gl_Position=vp*vec4(q,1.);}"""
RF = """#version 330
in vec3 q,n,w; in float v; out vec4 o; uniform vec3 L; uniform float osc;
""" + RUIDO + """
void main(){vec3 V=-normalize(q); float a=atan(w.y,w.x); vec3 s=vec3(cos(a)*9.,sin(a)*9.,w.z*7.); float g=fb(s*1.6),g2=fb(s*5.+3.); float e=.004; vec3 N=normalize(n+vec3(fb(s*3.+vec3(e*40.,0,0))-fb(s*3.),fb(s*3.+vec3(0,e*40.,0))-fb(s*3.),(g2-.5)*.7)*2.2);
 float capa=fract(w.z*13.+g*1.6); vec3 r=mix(vec3(.17,.135,.11),vec3(.33,.25,.185),g2); r=mix(r,vec3(.10,.085,.08),smoothstep(.62,.95,capa)*.7); r*=.55+.9*g; vec3 hi=mix(vec3(.24,.44,.58),vec3(.78,.86,.92),g2); r=mix(hi,r,smoothstep(.0,.035,v+.035*(g-.5)*2.));
 float d=clamp(dot(N,L),0.,1.); r*=(.42+1.5*d)*(1.-osc*.85); r*=mix(1.,.16,smoothstep(.10,.75,v)); r+=vec3(.05,.12,.2)*pow(1.-max(dot(normalize(n),V),0.),3.)*.35; o=vec4(r,1.);}"""
FV = "#version 330\nout vec2 u; void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); u=p; gl_Position=vec4(p*2.-1.,.99999,1.);}"
FF = """#version 330
in vec2 u; out vec4 o; uniform vec3 r,up,f,cen; uniform vec2 tt; uniform vec2 des; uniform float atm; uniform vec3 L; uniform float noche,cielo,dia; uniform vec3 NL;
""" + RUIDO + """
void main(){vec2 p=u*2.-1.; vec3 d=normalize(f+r*(p.x-des.x)*tt.x+up*(p.y-des.y)*tt.y); vec3 c=mix(vec3(.007,.011,.022),vec3(.014,.022,.042),.5+.5*p.y); c+=vec3(.010,.016,.034)*smoothstep(.35,.75,fb(d*3.1+4.));
 for(int i=0;i<2;i++){float e=i==0?150.:75.; vec3 g=d*e,ce=floor(g); vec3 of=vec3(h1(ce),h1(ce+3.),h1(ce+7.)); float s=h1(ce+11.); float l=length(g-ce-.2-.6*of); if(s>.965) c+=mix(vec3(.75,.85,1.),vec3(1.,.93,.82),of.x)*smoothstep(i==0?.16:.10,0.,l)*(.18+.6*pow(h1(ce+5.),4.))*cielo;}
 if(atm>0.){float b=dot(cen,d); vec3 m=d*b; float x=length(m-cen)-1.; if(b>0.&&x>-.02){vec3 no=normalize(m-cen); float da=mix(.35+.65*smoothstep(-.5,.7,dot(no,L)),smoothstep(-.25,.4,dot(no,L)),noche); c+=(vec3(.26,.55,1.)*exp(-max(x,0.)*34.)*.42+vec3(.10,.26,.62)*exp(-max(x,0.)*10.)*.24)*atm*da;}}
 if(dia>0.){float e=dot(d,NL); vec3 z=mix(vec3(.50,.66,.76),vec3(.10,.27,.50),smoothstep(-.02,.42,e)); c=mix(c,z,dia);}
 o=vec4(c,1.);}"""
OV = """#version 330
in vec3 p,nn,cc; uniform mat4 vp; uniform mat3 M; uniform vec3 t; out vec3 n,c,q; void main(){q=M*p+t; n=normalize(M*nn); c=cc; gl_Position=vp*vec4(q,1.);}"""
OF = """#version 330
in vec3 n,c,q; out vec4 o; uniform vec3 L,N; uniform float a,bri; void main(){vec3 V=-normalize(q),m=normalize(n); float d=clamp(dot(m,L),0.,1.); vec3 am=mix(vec3(.16,.19,.24),vec3(.42,.52,.66),.5+.5*dot(m,N)); vec3 h=normalize(L+V); vec3 k=pow(c,vec3(1.05))*(am*.62+d*vec3(1.10,1.02,.90)*.95)+pow(max(dot(m,h),0.),40.)*.22; o=vec4(k*bri*a,a);}"""
LV = "#version 330\nin vec4 p; in vec4 c; in vec2 s; out vec4 k; out vec2 v; void main(){gl_Position=p; k=c; v=s;}"
LF = "#version 330\nin vec4 k; in vec2 v; out vec4 o; uniform float bri; void main(){float a=k.a*smoothstep(1.,.62,abs(v.x)); o=vec4(k.rgb*a,a*(1.-bri));}"
BF = """#version 330
in vec4 k; in vec2 v; out vec4 o; uniform int tipo; void main(){float r=length(v); if(r>1.)discard; if(tipo==0){float n=exp(-r*r*90.)*2.2,g=exp(-r*7.)*.75+exp(-r*3.2)*.22; float e=smoothstep(.115,.095,r); vec3 c=mix(k.rgb,vec3(1.,.98,.92),e)*(g+n*.6)+vec3(1.,.97,.88)*e; o=vec4(c*k.a*smoothstep(1.,.7,r),e*k.a);}
 else if(tipo==1){float e=smoothstep(1.,.86,r); float b=smoothstep(.62,.55,r); vec3 c=mix(vec3(1.),k.rgb,b); o=vec4(c*e*k.a,e*k.a);} else {float a=exp(-r*r*4.)*smoothstep(1.,.7,r)*k.a; o=vec4(k.rgb*a,a);}}"""
PF = """#version 330
in vec2 u; out vec3 o; uniform sampler2D tx; uniform vec4 fun; void main(){vec3 k=texture(tx,u).rgb; vec3 b=max(textureLod(tx,u,3.).rgb-.55,0.)*.10+max(textureLod(tx,u,5.).rgb-.42,0.)*.16+max(textureLod(tx,u,6.5).rgb-.36,0.)*.14; k+=b; k=pow(k,vec3(.90))*1.18; k=mix(k,k*k*(3.-2.*min(k,1.)),.32); vec3 x=max(k-.74,0.); k=min(k,.74)+.26*(1.-exp(-x/.26)); float l=dot(k,vec3(.3,.55,.15)); k=mix(vec3(l),k,1.04); vec2 p=(u-.5)*vec2(.9,1.); k*=1.-.42*smoothstep(.30,.78,length(p)); k+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5)-.5)/255.; o=k;}"""
TXV = "#version 330\nin vec2 p,t; out vec2 u; void main(){u=t; gl_Position=vec4(p,0.,1.);}"
TXF = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform float a; void main(){o=texture(tx,u)*a;}"

NF, NC = 560, 840
class Motor:
    def __init__(s, esc=.5, tex="cache/tex"):
        s.c = c = moderngl.create_context(standalone=True, backend="egl"); s.esc = esc; s.tam = (int(W * esc), int(H * esc)); s.ss = max(1., min(1.5, 1.)); s.rs = s.tam
        s.ms = c.framebuffer([c.renderbuffer(s.rs, 4, samples=4, dtype="f2")], c.depth_renderbuffer(s.rs, samples=4)); s.rt = c.texture(s.rs, 4, dtype="f2"); s.rt.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.rt.repeat_x = s.rt.repeat_y = False; s.fr = c.framebuffer([s.rt]); s.sal = c.renderbuffer(s.tam, 3); s.fs = c.framebuffer([s.sal])
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f)
        s.pt, s.pr, s.pf, s.po, s.pl, s.pb, s.pp, s.px_ = P(TV, TF), P(RV, RF), P(FV, FF), P(OV, OF), P(LV, LF), P(LV, BF), P(FV, PF), P(TXV, TXF)
        i = np.arange(NF - 1)[:, None] * NC + np.arange(NC - 1)[None]; I = np.stack([i, i + NC, i + 1, i + 1, i + NC, i + NC + 1], -1).astype("u4").ravel(); s.vt = c.vertex_array(s.pt, [], c.buffer(I.tobytes())); s.nI = len(I)
        s.vf, s.vp_ = c.vertex_array(s.pf, []), c.vertex_array(s.pp, []); s.fil = c.texture((NF, 3), 4, dtype="f4"); s.col = c.texture((NC, 2), 4, dtype="f4")
        for t in (s.fil, s.col): t.filter = (moderngl.NEAREST, moderngl.NEAREST)
        s.T = {n: s.textura(np.load(f"{tex}/{n}.npy", mmap_mode="r"), n == "mundo") for n in ("mundo", "norte", "sur")}; a = np.load(f"{tex}/alto.npy"); a = cv2.GaussianBlur(a, (0, 0), 1.6); s.h = c.texture((a.shape[1], a.shape[0]), 1, a.astype("f4").tobytes(), dtype="f4"); s.h.build_mipmaps(); s.h.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.h.repeat_y = False
        s.ins = []; s.roca(); s.mod = {}; s.txt = {}; s.F = {}
    def textura(s, a, rep=False):
        t = s.c.texture((a.shape[1], a.shape[0]), 3, np.ascontiguousarray(a).tobytes(), alignment=1); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8.; t.repeat_x = rep; t.repeat_y = False; return t
    def recorte(s, im, x0, y0, x1, y1):
        """imagen mercator de detalle; x0..y1 en unidades mercator 0–1. Se pintan en orden: la última, la más fina"""
        s.ins.append((s.textura(im), x0, y0, x1, y1)); return len(s.ins) - 1
    def set(s, p, **k):
        for n, v in k.items():
            if n in p: p[n].value = tuple(map(float, v)) if isinstance(v, (tuple, list, np.ndarray)) else v
    # ---------- superficie ----------
    def tierra(s, cam, k, exa=9., muro=0., ins=(), **u):
        lat, lon = cam.ancla; t0, l0 = R(90 - lat), R(lon); w = min(3., max(cam.dist * .45, 2e-6)) if cam.dist < 4 else 3.; ex = u.pop("enfoque", None); w = ex or w
        g = lambda a, b, n, w: w * np.sinh(np.linspace(math.asinh(a / w), math.asinh(b / w), n)); dt = g(-t0, math.pi - t0, NF, w); dl = g(-math.pi, math.pi, NC, min(3., w / max(math.sin(t0), .05))); th = np.clip(t0 + dt, 0, math.pi)
        r, z, sn, cs = curva(th, k); r0, z0, *_ = curva(np.float64(t0), k); c0, s0 = math.cos(l0), math.sin(l0); F = np.zeros((3, NF, 4)); F[0] = np.stack([r - r0, z - z0, sn, cs], -1); F[1, :, 0] = th; F[2] = (r0, c0, s0, 0)
        # cos(l)-cos(l0) sin perder decimales
        m = l0 + dl / 2; C = np.zeros((2, NC, 4)); C[0] = np.stack([-2 * np.sin(m) * np.sin(dl / 2), 2 * np.cos(m) * np.sin(dl / 2), (l0 + dl), dl], -1); I = np.zeros((3, 4)); on = [0., 0., 0.]; my = .5 - np.log(np.tan(np.pi / 4 + (np.pi / 2 - np.clip(th, R(5), R(175))) / 2)) / (2 * np.pi)
        for j, (n, op) in enumerate(ins): tx, x0, y0, x1, y1 = s.ins[n]; F[1, :, 1 + j] = (my - y0) / (y1 - y0); I[j] = ((l0 / (2 * np.pi) + .5 - x0) / (x1 - x0), 0, 1 / (2 * np.pi) / (x1 - x0), 0); on[j] = op; tx.use(6 + j); s.pt[f"t{j}"].value = 6 + j
        s.fil.write(F.astype("f4").tobytes()); s.col.write(C.astype("f4").tobytes()); s.fil.use(0); s.col.use(1); s.h.use(2); s.T["mundo"].use(3); s.T["norte"].use(4); s.T["sur"].use(5); P = np.array([r0 * c0, r0 * s0, z0])
        p = dict(fil=0, col=1, alto=2, mundo=3, norte=4, sur=5, nc=NC, ojo0=cam.ojo - P, exa=exa, muro=muro, k=k, I0=I[0], I1=I[1], I2=I[2], on=on, luzE=.8, atm=0., noche=0., osc=0., L=(0, 0, 1), foco=(0, 0, 0, 0), focoC=(0, 0, 0), limbo=1., claro=1., bruma=0., liso=0.); p.update(u)
        if p["foco"][3] > 0: p["foco"] = (*(np.array(p["foco"][:3]) - cam.ojo), p["foco"][3])
        s.set(s.pt, **p); s.pt["vp"].write(cam.VP.T.astype("f4").tobytes()); s.c.enable(moderngl.DEPTH_TEST); s.c.disable(moderngl.BLEND); s.vt.render(moderngl.TRIANGLES, s.nI)
    def roca(s, n=720, m=46):
        """canto y base del disco: roca irregular que se estrecha hacia abajo"""
        a = np.linspace(0, 2 * np.pi, n + 1); v = np.linspace(0, 1, m); rs = np.random.default_rng(5); ru = lambda q, f: sum(np.sin(a * int(b) + c) * e for b, c, e in zip(rs.integers(*f, q), rs.uniform(0, 6.28, q), rs.uniform(.4, 1, q))) / q
        P = np.zeros((m, n + 1, 3)); j1, j2 = ru(9, (5, 24)), ru(12, (24, 90))
        for i, q in enumerate(v): d = q ** 1.15; rad = math.pi * (1 - .96 * max(0, (q - .16) / .84) ** 1.55) * (1 + (.020 * j1 + .012 * j2) * min(1, q * 9)); P[i] = np.stack([rad * np.cos(a), rad * np.sin(a), -d * (1 + .16 * j1 * min(1, q * 4) + .07 * j2 * min(1, q * 4))], -1)
        N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N *= np.sign((N[..., :2] * P[..., :2]).sum(-1).mean()); D = np.concatenate([P, N, np.broadcast_to(v[:, None, None], (m, n + 1, 1))], -1)
        i = np.arange(m - 1)[:, None] * (n + 1) + np.arange(n)[None]; I = np.stack([i, i + n + 1, i + 1, i + 1, i + n + 1, i + n + 2], -1).astype("u4").ravel(); s.dr = D; s.br = s.c.buffer(D.astype("f4").tobytes(), dynamic=True); s.vr = s.c.vertex_array(s.pr, [(s.br, "3f 3f 1f", "p", "nn", "a")], s.c.buffer(I.tobytes()))
    def canto(s, cam, grosor, L, muro, osc=0., exa=11.):
        if grosor < 1e-3: return
        D = s.dr.copy(); D[..., 2] = D[..., 2] * grosor
        if cam.k > 1e-6:                                        # la roca se dobla con el mapa
            th = np.minimum(np.hypot(D[..., 0], D[..., 1]), math.pi); a = np.arctan2(D[..., 1], D[..., 0]); r, z, sn, cs = curva(th, cam.k); h = D[..., 2].copy(); r = r + h * sn; D[..., 0], D[..., 1], D[..., 2] = r * np.cos(a), r * np.sin(a), z + h * cs
        s.h.use(2); s.br.write(D.astype("f4").tobytes()); s.set(s.pr, ojo=cam.ojo, L=L, osc=osc, alto=2, muro=muro, exa=exa); s.pr["vp"].write(cam.VP.T.astype("f4").tobytes()); s.c.enable(moderngl.DEPTH_TEST); s.vr.render()
    def fondo(s, cam, atm, L, noche=0., cielo=1., dia=0.):
        s.set(s.pf, r=cam.r, up=cam.u, f=cam.f, cen=np.array([0, 0, -1.]) - cam.ojo, tt=(cam.t * cam.a, cam.t), des=(cam.lado, cam.sube), atm=atm, L=L, noche=noche, cielo=cielo, dia=dia, NL=cam.N); s.c.enable(moderngl.DEPTH_TEST); s.ms.depth_mask = False; s.vf.render(moderngl.TRIANGLES, 3); s.ms.depth_mask = True
    # ---------- objetos ----------
    def modelo(s, n, D): b = s.c.buffer(np.asarray(D, "f4").tobytes()); s.mod[n] = s.c.vertex_array(s.po, [(b, "3f 3f 3f", "p", "nn", "cc")])
    def objeto(s, cam, n, P, X, Y, Z, esc, L, a=1., bri=1.):
        """X, Y, Z: ejes del modelo en el mundo"""
        if a <= .003: return
        M = np.stack([X, Y, Z], 1) * esc; s.set(s.po, t=np.asarray(P) - cam.ojo, L=L, N=Y, a=a, bri=bri); s.po["M"].write(M.T.astype("f4").tobytes()); s.po["vp"].write(cam.VP.T.astype("f4").tobytes()); s.c.enable(moderngl.DEPTH_TEST | moderngl.BLEND); s.c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.mod[n].render()
    def linea(s, cam, P, color, ancho=5., a=1., raya=0., fase=0., desde=0., hasta=1., brillo=0., prof=True, funde=0., acerca=.0):
        """línea de ancho constante en pantalla; raya = longitud del trazo en unidades del mundo (0 = continua)"""
        if a <= .003 or hasta <= desde: return
        P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = d[-1]
        if T <= 0: return
        if acerca: P = P + (cam.ojo - P) * acerca
        S = np.linspace(desde * T, hasta * T, max(3, min(900, len(P) * 2)));
        if raya: n = int(T / raya) + 2; e = np.concatenate([[(i * 2 + fase % 2 - 2) * raya, (i * 2 + fase % 2 - 1) * raya] for i in range(n)]); S = np.unique(np.concatenate([S, e[(e > desde * T) & (e < hasta * T)]]))
        Q = np.stack([np.interp(S, d, P[:, i]) for i in range(3)], -1); c = cam.clip(Q); ok = c[:, 3] > 1e-6; w = np.where(ok, c[:, 3], 1e-6); xy = c[:, :2] / w[:, None] * [W / 2, H / 2]; m = len(S); t = np.gradient(xy, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; nrm = np.stack([-t[:, 1], t[:, 0]], -1) * (ancho / 2 + .6)
        al = np.full(m, a);
        if funde: al = al * np.clip((S - S[0]) / (funde * T), 0, 1) * np.clip((S[-1] - S) / (funde * T), 0, 1)
        i = np.arange(m - 1); v = ok[:-1] & ok[1:]
        if raya: mid = (S[:-1] + S[1:]) / 2; v &= ((mid / raya - fase % 2) % 2) < 1
        i = i[v]
        if not len(i): return
        out = np.zeros((m, 2, 10));
        for j, sg in enumerate((-1, 1)): out[:, j, :2] = (xy + sg * nrm) / [W / 2, H / 2] * w[:, None]; out[:, j, 2:4] = np.stack([c[:, 2], w], -1); out[:, j, 4:7] = color; out[:, j, 7] = al; out[:, j, 8] = sg
        V = np.stack([out[i, 0], out[i, 1], out[i + 1, 0], out[i + 1, 0], out[i, 1], out[i + 1, 1]], 1).reshape(-1, 10).astype("f4"); s.tri(s.pl, V, prof, bri=brillo)
    def tri(s, p, V, prof, **u):
        b = s.c.buffer(V.tobytes()); va = s.c.vertex_array(p, [(b, "4f 4f 2f", "p", "c", "s")]); s.set(p, **u); s.c.enable(moderngl.BLEND); (s.c.enable if prof else s.c.disable)(moderngl.DEPTH_TEST); s.ms.depth_mask = False; s.c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; va.render(); s.ms.depth_mask = True; va.release(); b.release()
    def disco(s, cam, P, radio, color, a=1., tipo=1, prof=False):
        """sello redondo en pantalla (radio en px): 0 sol, 1 punto de ciudad, 2 resplandor"""
        c = cam.clip(P)
        if c[3] <= 1e-6 or a <= .003: return
        q = np.array([[-1, -1], [1, -1], [-1, 1], [-1, 1], [1, -1], [1, 1]], float); V = np.zeros((6, 10)); V[:, :2] = c[:2] + q * radio / np.array([W / 2, H / 2]) * c[3]; V[:, 2:4] = c[2:]; V[:, 4:7] = color; V[:, 7] = a; V[:, 8:] = q; s.tri(s.pb, V.astype("f4"), prof, tipo=tipo)
    def sombra(s, cam, P, X, Z, a, b, op):
        """mancha oscura tumbada en la superficie"""
        q = np.array([[-1, -1], [1, -1], [-1, 1], [-1, 1], [1, -1], [1, 1]], float); V = np.zeros((6, 10)); V[:, :4] = cam.clip(np.asarray(P) + q[:, :1] * X * a + q[:, 1:] * Z * b); V[:, 7] = op; V[:, 8:] = q; s.tri(s.pb, V.astype("f4"), True, tipo=2)
    # ---------- texto ----------
    def fuente(s, n, t):
        if (n, t) not in s.F: s.F[n, t] = ImageFont.truetype(f"{AQUI}/public/fonts/{n}.ttf", round(t * s.esc * 1.0))
        return s.F[n, t]
    def rotulo(s, x, y, txt, tam=54, color=(255, 255, 255), a=1., ancla="mm", f="barlow-condensed-latin-600-normal", sub=None, subcolor=(190, 208, 222)):
        if a <= .004: return
        k = (txt, tam, color, f, sub)
        if k not in s.txt:
            if len(s.txt) > 260: [t.release() for t, *_ in s.txt.values()]; s.txt.clear()
            e = s.esc; F1 = s.fuente(f, tam); F2 = s.fuente("barlow-condensed-latin-500-normal", tam * .62); b = F1.getbbox(txt, anchor="ls"); w = b[2] - b[0]; hh = tam * e; w2 = F2.getlength(sub) if sub else 0; h2 = tam * .74 * e if sub else 0; m = int(26 * e) + 2; im = Image.new("L", (int(max(w, w2)) + 2 * m, int(hh + h2) + 2 * m)); im2 = im.copy(); d = ImageDraw.Draw(im); cx = im.size[0] / 2; d.text((cx, m + hh * .80), txt, 255, F1, "ms"); T1 = np.asarray(im, float) / 255; T2 = T1 * 0
            if sub: ImageDraw.Draw(im2).text((cx, m + hh + h2 * .62), sub, 255, F2, "ms"); T2 = np.asarray(im2, float) / 255
            al = np.maximum(T1, T2); so = cv2.GaussianBlur(al, (0, 0), 7 * e + .5) * 1.15 + cv2.GaussianBlur(al, (0, 0), 2.2 * e + .3) * .7; so = np.clip(so, 0, .80); o = np.zeros(al.shape + (4,)); o[..., :3] = T1[..., None] * np.array(color) / 255 + (T2 * (1 - T1))[..., None] * np.array(subcolor) / 255; o[..., 3] = al + so * (1 - al)
            t = s.c.texture(im.size, 4, (np.clip(o, 0, 1) * 255).astype("u1").tobytes()); t.repeat_x = t.repeat_y = False; s.txt[k] = (t, im.size[0] / e, im.size[1] / e, 26)
        t, w, h, m = s.txt[k]; x0 = x - {"m": w / 2, "l": m, "r": w - m}[ancla[0]]; y0 = y - {"m": h / 2, "t": m, "b": h - m}[ancla[1]]; q = np.array([[0, 0], [1, 0], [0, 1], [1, 1]], float); V = np.concatenate([(np.array([x0, y0]) + q * [w, h]) / [W, H] * [2, -2] + [-1, 1], q], 1).astype("f4")
        b = s.c.buffer(V.tobytes()); va = s.c.vertex_array(s.px_, [(b, "2f 2f", "p", "t")]); t.use(0); s.set(s.px_, tx=0, a=float(a)); s.c.enable(moderngl.BLEND); s.c.disable(moderngl.DEPTH_TEST); s.c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; va.render(moderngl.TRIANGLE_STRIP); va.release(); b.release()
    # ---------- cuadro ----------
    def empieza(s): s.ms.use(); s.ms.clear(0, 0, 0, 1)
    def revela(s): s.c.copy_framebuffer(s.fr, s.ms); s.rt.build_mipmaps(); s.fs.use(); s.rt.use(0); s.set(s.pp, tx=0); s.c.disable(moderngl.DEPTH_TEST | moderngl.BLEND); s.vp_.render(moderngl.TRIANGLES, 3)
    def lee(s): return np.frombuffer(s.fs.read(components=3, alignment=1), np.uint8).reshape(s.tam[1], s.tam[0], 3)[::-1]
