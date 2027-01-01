"""Motor de mapas: plano mercator con relieve real, cámara cenital o inclinada, países que se levantan y rotulación."""
import math, os, pickle, numpy as np, moderngl, shapely, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo
W, H, FPS = 1080, 1920, int(os.environ.get("FPS", 60)); ESC = float(os.environ.get("ESC", 1)); FOV = math.radians(34); ASP = H / W; DIST = ASP / 2 / math.tan(FOV / 2); HERE = os.path.dirname(__file__)
NARANJA, VERDE_, AMARILLO = (1., .47, .10), (.16, .78, .26), (1., .92, .22)
AMBAR, CIAN, ROJO, BLANCO = (1., .62, .14), (.45, .90, 1.), (1., .27, .20), (1., 1., 1.)
ALZA = .165      # la zona segura (8-85 % de ancho, 18-70 % de alto) queda por encima y a la izquierda del centro
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ss(t, a, b): x = clamp((t - a) / (b - a) if b != a else float(t >= a)); return x * x * x * (x * (6 * x - 15) + 10)
def out(t, a, d=.55): x = clamp((t - a) / (d * 1.2)); x = x * x * (3 - 2 * x); return 1 - (1 - x) ** 2
def pop(t, a, d=.6):
    """subida con un rebote mínimo y arranque suave"""
    x = clamp((t - a) / (d * 1.45)); return 0. if x <= 0 else 1 - math.exp(-6.2 * x) * (math.cos(4.2 * x) + 6.2 / 4.2 * math.sin(4.2 * x)) * (1 - x) ** .5
def vis(t, a, b, d=.6): return out(t, a, d) * (1 - ss(t, b - d, b))

# ---------- cámara ----------
def vuelo(a, b, u, rho=1.25):
    """trayectoria de van Wijk y Nuij: se aleja, viaja y se acerca a velocidad aparente constante"""
    d = math.hypot(b[0] - a[0], b[1] - a[1]); w0, w1 = a[2], b[2]
    if d < 1e-4 * min(w0, w1): return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, w0 * (w1 / w0) ** u
    r2 = rho * rho; b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d * d) / (2 * w0 * r2 * d); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d * d) / (2 * w1 * r2 * d); r0, r1 = -math.asinh(b0), -math.asinh(b1); q = r0 + (r1 - r0) * u
    f = w0 / r2 * (math.cosh(r0) * math.tanh(q) - math.sinh(r0)) / d; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, w0 * math.cosh(r0) / math.cosh(q)
class Cam:
    """un solo recorrido para todo el vídeo; el promedio de ±VENT s quita cualquier tirón al cambiar de tramo"""
    VENT = .60
    def __init__(s, keys): s.k = [(k[0], (float(geo.mx(k[1])), float(geo.my(k[2])), k[3] / 360, math.radians(k[4]), math.radians(k[5])), k[6] if len(k) > 6 else "v") for k in keys]; s.memo = {}
    def crudo(s, t):
        k = s.k; i = max(0, min(len(k) - 2, sum(t >= q[0] for q in k) - 1)); (t0, a, _), (t1, b, e) = k[i], k[i + 1]; u = clamp((t - t0) / (t1 - t0))
        if e != "l": u = u * u * (3 - 2 * u)
        if e != "l":     # la deriva de antes y la de después siguen vivas durante el viaje: ni se para ni arranca de golpe
            if i > 0 and k[i][2] == "l": a = s.deriva(k[i - 1], k[i], t, 1)
            if i + 2 < len(k) and k[i + 2][2] == "l": b = s.deriva(k[i + 1], k[i + 2], t, 0)
        x, y, w = vuelo(a, b, u); alto = clamp(math.log(max(1., w / max(a[2], b[2]))) / 1.2); return x, y, w, (a[3] + (b[3] - a[3]) * u) * (1 - .6 * alto), a[4] + (b[4] - a[4]) * u
    def deriva(s, p, q, t, fin):
        (t0, a, _), (t1, b, _) = p, q; d = t - (t1 if fin else t0); d = 3 * math.tanh(d / 3) / (t1 - t0); o = b if fin else a; g = [y - x for x, y in zip(a, b)]
        return (o[0] + g[0] * d, o[1] + g[1] * d, o[2] * (b[2] / a[2]) ** d, o[3] + g[3] * d, o[4] + g[4] * d)
    def at(s, t):
        n = 14; g = [(math.cos(math.pi * j / (n + 1) / 1.0 * .5) ** 2, s.crudo(t + s.VENT * j / n)) for j in range(-n, n + 1)]; G = sum(q[0] for q in g)
        w = math.exp(sum(h * math.log(c[2]) for h, c in g) / G); I = sum(h / c[2] for h, c in g); x, y = (sum(h * c[i] / c[2] for h, c in g) / I for i in (0, 1)); p, b = (sum(h * c[i] for h, c in g) / G for i in (3, 4)); return View(x + .035 * w, y + ALZA * w, w, p, b)
def _zc(z, d=math.log2(ESC) + 1):
    """el paso de Blue Marble (nivel 8) a Sentinel-2 (nivel 9) ocurre con el mismo encuadre en la versión ligera (ESC=.5) y en la final: si no, los planos medios cambian de color y de mar"""
    return z if d <= 0 or z <= 8 or z >= 9 + d else 8. if z <= 8 + d else 8 + (z - 8 - d) * (1 + d)
class View:
    def __init__(s, x, y, w, p, b):
        s.x, s.y, s.w, s.p, s.b = x, y, w, p, b; f = np.array([math.sin(b), math.cos(b), 0]); eye = DIST * (-math.sin(p) * f + np.array([0, 0, math.cos(p)])); z = eye / DIST; up = math.cos(p) * f + np.array([0, 0, math.sin(p)]); r = np.cross(up, z)
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, up, z; V[:3, 3] = -V[:3, :3] @ eye; n, q = .05, 30; c = 1 / math.tan(FOV / 2)
        P = np.array([[c * ASP, 0, 0, 0], [0, c, 0, 0], [0, 0, -(q + n) / (q - n), -2 * q * n / (q - n)], [0, 0, -1, 0]]); s.vp = P @ V; s.eye = eye; s.hom = np.linalg.inv(s.vp[np.ix_([0, 1, 3], [0, 1, 3])])
        lat = float(geo.inv(0, y)[1]); s.kz = geo.exag(w) * (1 + 2.1 * (1 - ss(w * 360, .10, .45))) / (40075016 * math.cos(math.radians(lat))) / w; s.zc = _zc(math.log2(W * ESC / (256 * w)) + .45)
    def hacia(s, o): j = [0, 1, 3]; return o.vp[np.ix_(j, j)] @ np.array([[s.w / o.w, 0, (s.x - o.x) / o.w], [0, s.w / o.w, (o.y - s.y) / o.w], [0, 0, 1]]) @ s.hom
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

CASPIO = """
uniform sampler2D tpar,tfon; uniform vec4 pbox,fbox,gqm; uniform float nivel;
vec2 mun(vec2 q){return vec2(gqm.x+q.x*gqm.z,gqm.y-q.y*gqm.z);}
vec2 par(vec2 p){if(nivel<=0.) return vec2(0.); vec2 u=(mun(p)-pbox.xy)*pbox.zw; if(u.x<0.||u.y<0.||u.x>1.||u.y>1.) return vec2(0.); vec2 c=texture(tpar,u).rg; return vec2(smoothstep(1.-nivel-.010,1.-nivel+.010,c.r),c.g);}
vec2 fon(vec2 p){vec2 u=(mun(p)-fbox.xy)*fbox.zw; if(u.x<0.||u.y<0.||u.x>1.||u.y>1.) return vec2(0.); return texture(tfon,u).rg;}
"""
COMMON = """
#version 330
uniform sampler2D hA,hB,hC; uniform vec4 uA,uB,uC; uniform float wA,kz,h0; uniform mat4 vp;
float ins(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.03,min(d.x,d.y));}
float alt(vec2 p){vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy;
 float h=texture(hC,c).r; h=mix(h,texture(hB,b).r,ins(b)); return (mix(h,texture(hA,a).r,ins(a)*wA)-h0)*kz;}
"""
TER_V = COMMON + CASPIO + "in vec2 g; uniform mat3 hom; uniform float lift,sesgo; out vec2 p; out float z; void main(){vec3 q=hom*vec3(g,1.); p=q.xy/q.z; z=alt(p); z=mix(z,-h0*kz,par(p).x); gl_Position=vp*vec4(p,z+lift,1.); gl_Position.z-=sesgo*gl_Position.w;}"
TER_F = """
#version 330
//DEFS
in vec2 p; in float z; out vec4 o; uniform sampler2D hB; uniform float kz,h0; uniform sampler2D cA,cB,cC,m0,m1,m2; uniform vec4 uA,uB,uC,mk; uniform float wA,dim,desat,nite; uniform int G,ng; uniform vec4 tint[12]; uniform float lifts[12], glow[12], luz[12], noche; uniform sampler2D campo; uniform vec2 kfoc; uniform vec3 eye; uniform float haze; uniform vec4 gq,capa;
uniform sampler2D tcap,tmar,tcrece; uniform float amer; uniform vec4 mer[3]; uniform vec4 merc[3]; uniform vec4 lado; uniform vec3 cO,cE; uniform vec4 crece; uniform float crec[12]; uniform float tpx,solido;
vec2 mundo(vec2 q){return vec2(gq.x+q.x*gq.z,gq.y-q.y*gq.z);}
"""+CASPIO+"""
uniform float vacia,olas,seca,thr,seg,aleon; uniform sampler2D tale; uniform vec4 alea;
float hh(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);} float ru(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}
#if MARX
uniform float marx,grz,baj; uniform vec4 wv0,wv1; uniform sampler2D trf,hA,tono; uniform vec2 tam; uniform float apag,paso;
vec2 onda(vec2 x,vec2 d,float f,float ts){float q=dot(d,x)*f+ts,w=exp(sin(q)-1.); return vec2(w,-w*cos(q));}
float ola(vec2 x){float ph=.6,f=1.,tm=1.1,w=1.,a=0.,sw=0.; for(int i=0;i<9;i++){vec2 d=vec2(sin(ph),cos(ph)),r=onda(x,d,f,seg*tm+ph); x+=d*r.y*w*.34; a+=r.x*w; sw+=w; w*=.79; f*=1.21; tm*=1.10; ph+=1232.4;} return a/sw;}
vec2 pend(vec2 x){const float e=.05; x+=7.*vec2(ru(x*.09),ru(x*.09+37.))+2.2*vec2(ru(x*.31+5.),ru(x*.31+71.)); float h=ola(x); return vec2(ola(x+vec2(e,0.))-h,ola(x+vec2(0.,e))-h)/e;}
float caus(vec2 p_,float T){vec3 k_=vec3(p_*.55,T*.55); const mat3 m=mat3(-2.,-1.,2.,3.,-2.,1.,1.,2.,2.); vec3 a_=m*k_*.5,b_=m*a_*.4,c_=m*b_*.3; float d=min(min(length(.5-fract(a_)),length(.5-fract(b_))),length(.5-fract(c_))); return pow(d,7.)*25.;}
#endif
float borra(vec2 q){float h=texture(tcap,mundo(q)).r; if(amer<=0.||h<=0.) return 0.; vec2 m=mundo(q)*26.; float n=ru(m)*.55+ru(m*2.7+5.)*.3+ru(m*6.1+9.)*.15; return h*smoothstep(n-.16,n+.16,amer*1.34-.17);}
float avance(vec2 q){vec2 u=(mundo(q)-crece.xy)*crece.zw; return textureLod(tcrece,u,0.).r;}
vec2 frente(float v,vec2 q){vec2 u=(mundo(q)-crece.xy)*crece.zw; float s=abs(v); vec2 c=textureLod(tcrece,u,0.).rg; return s>5.?vec2(s-10.,c.g):vec2(s,c.r);}
float banda(float la,float c,float w){float q=(la-c)/w; return exp(-q*q);}   // sin borde: luz en el centro que se deshace hacia afuera
float ins(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.03,min(d.x,d.y));}
float mval(int g,vec2 u,float l){
#if NM==1
 return textureLod(m0,u,l)[g&3];
#elif NM==2
 vec4 a=g<4?textureLod(m0,u,l):textureLod(m1,u,l); return a[g&3];
#else
 vec4 a=g<4?textureLod(m0,u,l):g<8?textureLod(m1,u,l):textureLod(m2,u,l); return a[g&3];
#endif
}
float alto(vec2 q){return texture(hB,q*vec2(uB.z,-uB.w)+uB.xy).r;}
void main(){
 vec2 u=p*mk.zw+mk.xy; 
#if GP>=0
 if(mval(GP,u,0.)<.5) discard;
#endif

 vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy; float ib=ins(b); vec4 t=vec4(0.); if(ib<1.) t=texture(cC,c); t=mix(t,texture(cB,b),ib); t=mix(t,texture(cA,a),ins(a)*wA);
#if GP>=0
 if(aleon>.5) t=texture(tale,p*alea.zw+alea.xy);      // el país que viaja lleva su propio terreno
#endif
 float any=0.; vec2 fo=fon(p); if(vacia>.001&&fo.r>.0004) discard;
 vec2 pa=par(p); vec4 t0=t; if(pa.x>0.){vec2 m=mundo(p)*900.; float n=ru(m*vec2(1.,1.3))*.6+ru(m*2.7+9.)*.4; vec3 w=mix(vec3(.118,.318,.415),vec3(.050,.170,.262),smoothstep(0.,.95,pa.y))*(1.02+.10*(n-.5)); t=mix(t,vec4(w,.5),pa.x);}
 if(seca>0.&&fo.g>.0){vec2 m=(mundo(p)-vec2(.567,.28))*9000.; float n=ru(m*.35)*.6+ru(m*1.1)*.4-.5; float q=smoothstep(seca+.035,seca-.035,fo.r+n*.16)*smoothstep(.45,.8,fo.g); vec2 w=m+1.6*vec2(ru(m*.5),ru(m*.5+7.)); float g1=abs(ru(w*.55)-.5),g2=abs(ru(w*1.5+20.)-.5); float gr=1.-smoothstep(.0,.030,g1)*.75-.25*(1.-smoothstep(.0,.035,g2)); gr=clamp(smoothstep(0.,.028,g1)*(.72+.28*smoothstep(0.,.05,g2)),0.,1.); vec3 ar=mix(vec3(.34,.52,.63),vec3(.80,.89,.95)*(.90+.14*ru(m*2.3)),gr); t=mix(t,vec4(ar,.5),q*.93);}
 vec3 k=t.rgb; {vec3 g=textureLod(cC,c,3.2).rgb; if(ib>=1.) g=mix(textureLod(cB,b,4.2).rgb,textureLod(cA,a,5.2).rgb,ins(a)*wA); float ar=smoothstep(.36,.62,k.r)*smoothstep(1.08,1.25,k.r/max(k.b,.01)); g=mix(g,t.rgb,max(pa.x,seca*fo.g));
#if GP>=0
 if(aleon>.5) g=textureLod(tale,p*alea.zw+alea.xy,3.).rgb;
#endif
 k=max(k+(k-g)*(.35+.30*ar),0.); k=mix(k,vec3(dot(k,vec3(.3,.55,.15))),.14*ar)*(1.-.17*ar);} float s=t.a*2.; float sh=1.; vec3 ad=vec3(0.); vec3 tn=vec3(1.); float tk=0.,bajo=0.,lz=0.;
//GRUPOS
 {float som=0.,zr=(texture(hB,b).r-h0)*kz; vec2 D=normalize(vec2(-.72,.69)); for(int j=1;j<8;j++){float e=.0016*pow(float(j),1.55); vec2 pp=p+D*e,uu=pp*vec2(uB.z,-uB.w)+uB.xy; som=max(som,smoothstep(0.,.35,((texture(hB,uu).r-h0)*kz-zr-e*.62)/e));} sh*=1.-.58*(1.-pa.x)*som*smoothstep(62.,57.,abs(degrees(atan(sinh(3.14159265*(1.-2.*(gq.y-p.y*gq.z)))))));}
 float l=dot(k,vec3(.3,.55,.15)); float off=1.-any; {float aw=(1.-aleon)*max(smoothstep(.0,.06,t.b-1.1*t.r),fo.g)*smoothstep(.1,.5,tn.r-tn.b)*min(1.,tk*1.5); k=mix(k,vec3(.26+l*1.2),aw); l=mix(l,.26+l*1.2,aw);} k=mix(k,vec3(l),desat*off); k*=mix(1.,dim,off); k=mix(k,k*(.60+tn*.40)*1.02,min(1.,tk*1.15)); {float lk=dot(k,vec3(.3,.55,.15)); k=mix(k,tn*(.12+1.02*pow(lk,.68)),min(1.,tk*1.7)*solido);} vec3 alb=k*mix(1.,s,.35); float lu=s*sh; k*=lu*mix(vec3(.84,.97,1.18),vec3(1.06,1.01,.92),smoothstep(.30,1.15,lu));   // sombra fría, luz cálida

#if GP>=0
 k*=1.+.08*min(1.,lifts[GP]*50.);
#endif
 k+=ad*(.55+.45*s)*.8; k*=1.-.93*bajo;

#if NOCHE
 if(noche>0.){   // de noche: cada desierto es un foco; el campo de luz (dirección y fuerza) baña el relieve y las montañas dan sombra
  vec3 V=texture(campo,u).rgb; float I=length(V); vec3 L=V/max(I,1e-5); L=normalize(vec3(L.xy,max(L.z,.16)));
  vec3 n=vec3(0.); for(int j=0;j<2;j++){float e=j==0?.0011:.0032; vec2 q=vec2(alto(p+vec2(e,0.))-alto(p-vec2(e,0.)),alto(p+vec2(0.,e))-alto(p-vec2(0.,e)))*kz/(2.*e); n+=normalize(vec3(-q*1.6,1.));} n=normalize(n);
  float som=0.,z0=alto(p); if(length(L.xy)>.05) for(int j=1;j<9;j++){float e=.0022*pow(float(j),1.35); som=max(som,smoothstep(.0,.5,((alto(p+normalize(L.xy)*e)-z0)*kz-e*L.z/length(L.xy)-.0004)/e));}
  float agua0=smoothstep(.0,.06,t.b-1.15*t.r); float E=I*max(dot(n,L),0.)*(1.-.85*som*(1.-min(lz,1.)))*mix(1.,.45,agua0);
  float rel=.55+.45*clamp(dot(n,normalize(vec3(-.45,.45,.75)))*1.25,0.,1.3);
  vec3 foco=vec3(1.28,1.01,.42); vec3 noc=k*vec3(.25,.30,.39)+alb*foco*((1.-exp(-E*kfoc.x))*.62*(1.-.85*min(lz*1.6,1.))+lz*rel*kfoc.y)+vec3(.040,.024,.004)*lz; k=mix(k,noc,noche);}
#endif
 float la=degrees(atan(sinh(3.14159265*(1.-2.*(gq.y-p.y*gq.z))))),lo=(gq.x+p.x*gq.z)*360.-180.; float agua=smoothstep(.0,.06,t.b-1.15*t.r);
 float bd=capa.x*banda(la,28.,7.5)+capa.y*banda(la,-28.,7.5); float lb=1.-.80*smoothstep(.12,.50,dot(k,vec3(.3,.55,.15))); k=k*(1.+.40*bd*lb)+vec3(.27,.140,.032)*bd*lb;
 k=k*(1.+capa.z*exp(-la*la/70.)*.35)+vec3(.46,.15,.025)*capa.z*exp(-la*la/55.)*.62;
 float cst=mix(-71.3,-81.,smoothstep(-20.,-4.,la)); cst=mix(cst,-75.,smoothstep(-30.,-46.,la)); k+=vec3(.01,.10,.17)*capa.w*agua*smoothstep(8.,0.,abs(lo-cst+3.))*smoothstep(-52.,-38.,la)*smoothstep(-2.,-10.,la);
 k=mix(vec3(.022,.048,.082),k,smoothstep(84.,76.,la)*smoothstep(-63.,-54.,la));

#if OLAS
 {float en=smoothstep(.45,.9,fo.g); if(en>0.){vec2 m=(mundo(p)-vec2(.64,.36))*3000.; float al=.32*(ru(m*.05+3.)-.5)+.62, c=cos(al),sn=sin(al); m=vec2(c*m.x-sn*m.y,sn*m.x+c*m.y);
  float w1=ru(m*vec2(.16,.30)+vec2(0.,-seg*.25)),w2=ru(m*vec2(.45,.8)+vec2(3.,-seg*.6)); float f1=m.y*1.15+w1*7.+w2*1.6-seg*2.6, f2=m.y*2.7+m.x*.35+w1*9.+w2*3.-seg*4.4; float a=.5+.5*sin(f1),b=.5+.5*sin(f2);
  float parche=smoothstep(.42,.72,ru(m*vec2(.35,.6)+vec2(-seg*.15,-seg*.5))*.65+ru(m*vec2(1.1,1.9)+vec2(0.,-seg*1.1))*.35); float esp=ru(m*vec2(3.2,6.5)+vec2(0.,-seg*2.)); float cr=pow(a,9.)*parche*(.35+.9*esp)+pow(b,12.)*parche*.35*esp;
  k*=1.+(.55*(pow(a,2.)-.38)+.28*(b-.5))*olas*en; k+=vec3(.42,.50,.55)*cr*olas*en;}}
#endif
#if AMER
 float bo=0.; if(bo>0.){vec2 m=mundo(p)*tpx; m=1.-abs(1.-mod(m,2.)); vec4 q=texture(tmar,m); k=mix(k,q.rgb*q.a*2.*vec3(.92,.98,1.04),bo);}
#endif
#if LADO
 {float x=p.x-lado.x; float lq=dot(k,vec3(.3,.55,.15)); float gr=.90+.10*ru(mundo(p)*180.); float o1=lado.y*smoothstep(0.,-.004,x)*(.28+.72*exp(x*2.1))*gr,e1=lado.z*smoothstep(0.,.004,x)*(.28+.72*exp(-x*2.1))*gr; k=mix(k,cO*(lq*.95+.105),o1*.60); k=mix(k,cE*(lq*.95+.105),e1*.60);}
#endif
 for(int i=0;i<NMER;i++){if(mer[i].w<=0.) continue; float px=fwidth(p.x)+1e-7, x=abs(p.x-mer[i].x), yy=mundo(p).y; float tr=smoothstep(mer[i].y-.0004,mer[i].y,yy)*smoothstep(mer[i].z,mer[i].z-.0004,yy); float an=abs(merc[i].w); bool tr_=merc[i].w<0.; float hw=an*.5; float core=clamp(hw+.5-x/px,0.,1.); float al=mer[i].w*tr;
  if(tr_){float f=fract(yy*46.); core*=smoothstep(.0,.03,f)*smoothstep(.55,.52,f);} float gl=exp(-x/(px*an*1.3))*.42+exp(-x/(px*an*5.))*.13; if(tr_) gl*=.35; float so=smoothstep(an*2.2,an*.4,x/px)*.35; k*=1.-so*al*(1.-core); k=mix(k,merc[i].rgb*.55+vec3(.45),core*al); k+=merc[i].rgb*gl*al*(1.-core);
  float pt=mer[i].z<.985?exp(-dot(vec2(x,(yy-mer[i].z)/gq.z),vec2(x,(yy-mer[i].z)/gq.z))/.00045):0.; k+=(merc[i].rgb*.6+.4)*pt*mer[i].w*.9;}
#if MARX
 {   // mar: oleaje animado, destellos, reflejo del terreno (pasada aparte con el relieve invertido) y cáusticas en los bajos
  float hm=mix(texture(hB,b).r,texture(hA,a).r,ins(a)*wA); float wz=max(smoothstep(.012,.045,t.b-1.15*t.r)*smoothstep(9.,2.,hm),pa.x)*smoothstep(.34,.20,t.r)*(1.-aleon)*marx*smoothstep(-61.,-54.,la);
  if(wz>.01){
   vec2 gr=vec2(0.); vec2 q0=wv0.xy+p*vec2(1.,-1.)*wv0.z,q1=wv1.xy+p*vec2(1.,-1.)*wv1.z; if(wv0.w>.02) gr+=pend(q0)*wv0.w; if(wv1.w>.02) gr+=pend(q1)*wv1.w; gr.y=-gr.y;
   {vec2 qf=(wv1.w>wv0.w?q1:q0)*2.3+gr; gr+=(vec2(ru(qf+vec2(seg*.7,0.)),ru(qf+vec2(31.,seg*.6)))-.5)*.34;} vec3 n=normalize(vec3(-gr*.50,1.)),V=normalize(eye-vec3(p,z)),L=normalize(vec3(-.46,.52,.72)),H=normalize(L+V); float nv=max(dot(n,V),0.);
   float lB=log2(paso*uB.z*float(textureSize(cB,0).x)),lC=log2(paso*uC.z*float(textureSize(cC,0).x)); float cer=0.; for(int j=0;j<3;j++){vec3 m=mix(textureLod(cC,c,max(0.,lC+float(j))).rgb,textureLod(cB,b,max(0.,lB+float(j))).rgb,ib); cer+=smoothstep(.055,.0,m.b-1.15*m.r);} cer=mix(clamp(cer/3.*1.7,0.,1.),1.-smoothstep(0.,.16,pa.y),pa.x);
   vec3 m0_=mix(textureLod(cC,c,max(0.,lC-2.9)).rgb,textureLod(cB,b,max(0.,lB-2.9)).rgb,ib); float cer0=smoothstep(.05,.0,m0_.b-1.15*m0_.r)*(1.-pa.x);
   vec3 tm=texture(tono,mundo(p)).rgb*(1.+.22*(s-1.))*mix(1.,sh,.8); tm=mix(tm,vec3(dot(tm,vec3(.3,.55,.15))),.62*apag)*(1.-.42*apag);      // un solo tono de mar, atado al mundo: no depende del nivel de detalle ni de la escena
   vec3 w=tm*(1.+.34*(dot(n.xy,vec2(-.6,.7)))+.34*(ru((wv1.w>wv0.w?q1:q0)*.055+seg*.05)*.6+ru((wv1.w>wv0.w?q1:q0)*.017+4.)*.4-.5)); w+=vec3(.009,.088,.098)*pow(cer,1.8)*baj;
   vec2 qc=(wv1.w>wv0.w?q1:q0)*.50+gr*.30; float c1=caus(qc,seg*.55),c2=caus(qc*1.31+7.,seg*.47+3.); w+=vec3(.22,.50,.48)*min(c1,c2*1.5+.16*c1)*(.002+1.9*pow(cer,1.25))*baj*mix(1.,nv,.4);
   float F=clamp(.035+.95*pow(1.-nv,2.6),0.,.85); vec3 cielo=mix(tm*1.9+.04,tm*1.15+.01,clamp(nv*1.15,0.,1.)); vec2 uf=gl_FragCoord.xy/tam+n.xy*vec2(.016,.040)*grz; vec4 rf=(texture(trf,uf)*2.+texture(trf,uf+vec2(0.,.006))+texture(trf,uf-vec2(0.,.006)))*.25; rf.rgb/=max(rf.a,.01); vec3 R=mix(cielo,rf.rgb*.62+tm*.38,rf.a); F=mix(F,min(.92,F*1.5+.38),rf.a*grz); w=mix(w,R,F*(.35+.65*grz));
   float sp=pow(max(dot(n,H),0.),170.)*.20*smoothstep(.42,.78,ru((wv1.w>wv0.w?q1:q0)*.045+vec2(seg*.06,0.))*.7+ru((wv1.w>wv0.w?q1:q0)*.16-seg*.1)*.3)+pow(max(dot(n,H),0.),22.)*.08; w+=vec3(1.,.95,.84)*sp*.62;
   float esp=cer0*smoothstep(.25,.75,.5+.5*sin(cer0*9.-seg*1.5+5.*ru(qc*.8)))*ru(qc*3.+seg*.4); w+=vec3(.55,.60,.60)*esp*.55*baj; w=mix(vec3(.022,.048,.082),w,smoothstep(-62.,-34.,la)); k=mix(k,w,wz);}}
#endif
 float d=length(vec3(p,z)-eye)-length(eye); k=mix(k,vec3(.17,.27,.39),1.-exp(-max(d,0.)*haze*(1.+.9*max(d,0.)))); o=vec4(k,1.);}
"""
TER_G = """{

#if GP>=0 && I_!=GP
{float o_=mval(I_,u,0.)*(1.-aleon); 
#if CREC_
 {vec2 fr=frente(crec[I_],p); float q=smoothstep(-.002,.002,fr.x-fr.y); o_*=crec[I_]<0.?1.-q:q;}
#endif
 tn=mix(tn,tint[I_].rgb,o_*glow[I_]*.62/(glow[I_]*.62+tk+1e-5)); tk=max(tk,o_*glow[I_]*.62);}
#else
 
#if GP>=0
 float m=1.;
#else
 float m=mval(I_,u,0.);
#endif
 float b3=mval(I_,u,3.5),b5=mval(I_,u,5.); 
#if CREC_
{vec2 fr=frente(crec[I_],p); float f=fr.x-fr.y,q=smoothstep(-.002,.002,f); if(crec[I_]<0.) q=1.-q; else {float px=abs(f)/(fwidth(fr.y)+1e-6); ad+=(vec3(1.,.86,.42)*(1.-smoothstep(1.6,3.2,px*tpx))*1.7+vec3(1.,.72,.25)*exp(-px*tpx/9.)*.45)*m*smoothstep(-.03,.0,fr.x)*smoothstep(1.03,1.,fr.x);} m*=q; b3*=q; b5*=q;}
#endif
 any=max(any,m*tint[I_].a); 
#if NOCHE
 if(luz[I_]>0.){lz=max(lz,luz[I_]*smoothstep(.0,.9,m*.45+b3*.6)*(.62+.38*b5)); }
#endif

  tn=mix(tn,tint[I_].rgb,m*glow[I_]*.62/(glow[I_]*.62+tk+1e-5)); tk=max(tk,m*glow[I_]*.62); ad+=tint[I_].rgb*glow[I_]*(m*pow(1.-b3,1.4)*.16+(1.-m)*(b5*.13+b3*.05));
  
#if GP<0 && LIFT_
{float q=0.; for(int j=1;j<7;j++){float e=float(j)/6.; q=max(q,mval(I_,u-vec2(.86,-.42)*lifts[I_]*mk.zw*1.75*e,.8+2.6*e)*(1.-.35*e));} sh*=(1.-.80*q*(1.-m)*min(1.,lifts[I_]*60.))*(1.-.75*max(b5,b3)*(1.-m)*min(1.,lifts[I_]*70.)); bajo=max(bajo,smoothstep(.08,.5,mval(I_,u,1.2))*min(1.,lifts[I_]*120.));}
#endif
#endif
}
"""
REF_V = COMMON + "in vec2 g; uniform mat3 hom; out vec2 p; out float hs; void main(){vec3 q=hom*vec3(g*1.06,1.); p=q.xy/q.z; float z=alt(p); hs=z/kz+h0; gl_Position=vp*vec4(p,-h0*kz-(z+h0*kz)*3.2,1.);}"      # el relieve boca abajo respecto al nivel del mar, estirado para que unas laderas suaves también se reflejen
REF_F = """
#version 330
in vec2 p; in float hs; out vec4 o; uniform sampler2D cA,cB,cC; uniform vec4 uA,uB,uC; uniform float wA,dim;
float ins(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.03,min(d.x,d.y));}
void main(){if(hs<1.5) discard; vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy; vec4 t=mix(texture(cC,c),texture(cB,b),ins(b)); t=mix(t,texture(cA,a),ins(a)*wA); o=vec4(t.rgb*t.a*2.*dim*.92,smoothstep(1.5,9.,hs));}
"""
WALL_V = COMMON + "in vec3 q; uniform vec3 org; uniform float lift; out float s; out vec2 p; out vec3 P; out vec2 gd; void main(){p=(q.xy+org.xy)*org.z*vec2(1.,-1.); s=q.z; gd=q.xy*360.; P=vec3(p,alt(p)+lift*(q.z*1.03-.03)); gl_Position=vp*vec4(P,1.);}"
WALL_F = """
#version 330
uniform float noche; in float s; in vec2 p,gd; in vec3 P; out vec4 o; uniform vec4 col; uniform float glow,lift,haze; uniform vec3 eye;
void main(){vec2 e=normalize(abs(dFdx(p))+abs(dFdy(p))+1e-9); vec3 k=mix(vec3(.050,.040,.032),vec3(.30,.225,.155),pow(s,1.3))*(.66+.34*e.x); k+=col.rgb*glow*.10*pow(s,8.); k*=1.-.6*noche;
 float d=length(P-eye)-length(eye); k=mix(k,vec3(.17,.27,.39),1.-exp(-max(d,0.)*haze*(1.+.9*max(d,0.)))); o=vec4(k,1.);}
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
PROF_G = 1.5      # grados de mapa que mide en pantalla el punto más hondo: escala vertical exagerada (la torre usa la misma)
FOSO_V = COMMON + CASPIO + """in vec2 q; uniform float kf,vac; uniform int modo; out vec2 p; out vec3 P; void main(){vec2 m=fbox.xy+q/fbox.zw; p=vec2(m.x-gqm.x,gqm.y-m.y)/gqm.z; float d=texture(tfon,q).r; float z=modo==0?alt(p)-d*kf*vac:-h0*kz+.0006; P=vec3(p,z); gl_Position=vp*vec4(P,1.);}"""
FOSO_F = "#version 330\n" + CASPIO + """in vec2 p; in vec3 P; out vec4 o; uniform float kf,vac,dim,wA,seg; uniform int modo; uniform sampler2D cA,cB,cC; uniform vec4 uA,uB,uC;
float ins(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.03,min(d.x,d.y));} float hh(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);} float ru(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}
void main(){float d=fon(p).r; if(d<=.0004) discard; vec2 m=mun(p)-vec2(.64,.36);
 if(modo==1){float n=ru(m*vec2(900.,1300.)+vec2(seg*.3,seg*.2))*.7+ru(m*2300.-seg*.35)*.3; o=vec4(vec3(.10,.36,.54)*(.88+.30*n),(.21+.05*n)*smoothstep(0.,.35,vac)); return;}
 vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy; vec4 t=mix(texture(cC,c),texture(cB,b),ins(b)); t=mix(t,texture(cA,a),ins(a)*wA); vec3 mar=t.rgb*dim*min(t.a*2.,1.4)*mix(vec3(.84,.97,1.18),vec3(1.06,1.01,.92),.7);
 float e=.0026; vec2 g=vec2(fon(p+vec2(e,0.)).r-fon(p-vec2(e,0.)).r,fon(p+vec2(0.,e)).r-fon(p-vec2(0.,e)).r)*kf*vac/(2.*e); vec3 n=normalize(vec3(g*.8,1.)); float l=clamp(dot(n,normalize(vec3(-.60,.52,.61))),0.,1.)/.61; float x=d/1.025;
 vec3 f=mix(vec3(.62,.54,.41),vec3(.45,.38,.29),smoothstep(0.,.30,x)); f=mix(f,vec3(.27,.25,.24),smoothstep(.25,.75,x)); f=mix(f,vec3(.16,.18,.22),smoothstep(.75,1.,x)); f*=.88+.12*ru(m*3000.)+.12*ru(m*11000.); f*=.20+.88*l; o=vec4(mix(mar,f,smoothstep(0.,.5,vac)),1.);}"""
TORRE_V = "#version 330\nin vec3 q,n; uniform mat4 vp; uniform vec3 base; uniform float kf; out vec3 N,Q; void main(){Q=q; N=n; gl_Position=vp*vec4(base+q*kf,1.);}"
TORRE_F = "#version 330\nin vec3 N,Q; out vec4 o; uniform float crece; void main(){if(Q.z>crece*830.) discard; vec3 n=normalize(N); float l=.42+.62*max(dot(n,normalize(vec3(-.55,-.35,.62))),0.)+.16*max(dot(n,normalize(vec3(.8,-.5,.1))),0.); float f=abs(fract(Q.z/26.)-.5); vec3 k=mix(vec3(.80,.86,.93),vec3(.42,.52,.64),smoothstep(.20,.32,f)*(1.-abs(n.z))); o=vec4(k*l*1.25+vec3(1.,.75,.35)*.9*smoothstep(crece*830.-22.,crece*830.,Q.z)*step(crece,.995),1.);}"
MASK_V = "#version 330\nin vec2 q; uniform vec3 org; uniform vec4 mk; void main(){vec2 p=(q+org.xy)*org.z*vec2(1.,-1.); gl_Position=vec4((p*mk.zw+mk.xy)*2.-1.,0.,1.);}"
MASK_F = "#version 330\nlayout(location=0) out vec4 a; layout(location=1) out vec4 b; layout(location=2) out vec4 c; uniform vec4 ca,cb,cc; void main(){a=ca;b=cb;c=cc;}"
AIR_V = "#version 330\nin vec3 pos,sig; in vec4 col; in vec2 lado; uniform mat4 vp; uniform vec2 res; uniform float w; out vec4 c; out float l; void main(){vec4 A=vp*vec4(pos,1.),B=vp*vec4(sig,1.); vec2 d=(B.xy/B.w-A.xy/A.w)*res; d=length(d)>1e-4?normalize(d):vec2(1.,0.); A.xy+=vec2(-d.y,d.x)*lado.x*lado.y*w/res*A.w; gl_Position=A; c=col; l=lado.x;}"
AIR_F = "#version 330\nin vec4 c; in float l; out vec4 o; void main(){o=vec4(c.rgb,c.a*pow(1.-l*l,1.2));}"
NUB_V = "#version 330\nin vec3 cen; in vec4 dat; in vec2 esq; uniform mat4 vp; uniform vec2 pr; out vec2 u; out vec3 t; void main(){u=esq; gl_Position=vp*vec4(cen,1.); gl_Position.xy+=esq*pr*dat.x*vec2(1.,.62); t=dat.yzw;}"
NUB_F = """
#version 330
in vec2 u; in vec3 t; out vec4 o; float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
uniform vec3 tinte; float fb(vec2 p){return n(p)*.44+n(p*2.03+7.)*.26+n(p*4.1+3.)*.16+n(p*8.3)*.09+n(p*16.7)*.05;}
void main(){float r=length(u)*2.; vec2 p=(u+.5)*3.2+t.z*37.; p+=.55*vec2(n(p*1.3+11.),n(p*1.3+29.)); float f=fb(p); float d=smoothstep(.22,.92,f*1.35+.40-r*.98)*smoothstep(1.,.72,r); vec2 q=p+vec2(-.22,.30); float lz=f-fb(q); o=vec4(tinte*t.y*clamp(.74+.30*u.y+1.7*lz,.42,1.08),d*t.x);}
"""
TAP_V = "#version 330\nin vec3 pos; in vec2 uv; uniform mat4 vp; out vec2 u; void main(){u=uv; gl_Position=vp*vec4(pos,1.);}"
TAP_F = "#version 330\nin vec2 u; out vec4 o; uniform float a; void main(){vec2 d=u*2.-1.; float q=dot(d*d,vec2(1.)); o=vec4(1.,.80,.50,a*.34*exp(-2.6*q)*smoothstep(1.,.55,max(abs(d.x),abs(d.y))));}"
POST_F = """
#version 330
in vec2 u; out vec4 o; uniform sampler2D tx; uniform mat3 mov; uniform float mueve; uniform float t,fade,vig; float h(vec2 p){p=fract(p*vec2(.1031,.1030)+t*.137); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
void main(){vec3 k=texture(tx,u).rgb; if(mueve>0.){vec3 q=mov*vec3(u*2.-1.,1.); vec2 d=(q.xy/q.z*.5+.5-u); vec2 px=d*vec2(textureSize(tx,0)); if(dot(px,px)>.36){float j=h(gl_FragCoord.xy)-.5; k=vec3(0.); for(int i=0;i<13;i++) k+=texture(tx,u+d*((float(i)+j)/12.-.5)).rgb; k/=13.;}} vec3 b=max(textureLod(tx,u,4.).rgb-.42,0.)*.10+max(textureLod(tx,u,6.).rgb-.36,0.)*.16; k+=b; k=pow(k,vec3(.90))*1.20; k=mix(k,k*k*(3.-2.*min(k,1.)),.34); vec3 x=max(k-.72,0.); k=min(k,.72)+.28*(1.-exp(-x/.28)); float l=dot(k,vec3(.3,.55,.15)); k=mix(vec3(l),k,1.04); k*=mix(vec3(.93,.99,1.07),vec3(1.05,1.,.94),smoothstep(.05,.6,l));
 vec2 q=(u-.5)*vec2(1.,1.15); k*=1.-vig*smoothstep(.28,.80,length(q)); k+=(h(gl_FragCoord.xy)-.5)*.018; o=vec4(k*fade,1.);}
"""

def trocea(q):
    """triángulos de un polígono; si un vértice degenerado lo impide, se limpia y se reintenta"""
    for f in (lambda q: q, lambda q: q.buffer(2e-7).buffer(-2e-7), lambda q: q.simplify(1e-6).buffer(1e-6), lambda q: q.simplify(5e-6).buffer(2e-6)):
        try: return [t for y in getattr(f(q), "geoms", [f(q)]) if y.geom_type == "Polygon" for t in shapely.constrained_delaunay_triangles(y).geoms]
        except shapely.errors.GEOSException: pass
    return []
class Engine:
    def __init__(s, ss_=1.0):
        s.c = c = moderngl.create_context(standalone=True, backend="egl", require=330); s.res = (int(W * ss_), int(H * ss_)); s.paises = geo.countries(); s.tri = {}; s.lin = {}; s.txt = {}; s.lev = []; s.org = (0., 0.)
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); s.pt, s.pw, s.pl, s.ps, s.pm = None, P(WALL_V, WALL_F), P(LINE_V, LINE_F), P(SPR_V, SPR_F), P(MASK_V, MASK_F); s.pa, s.pn, s.ptp = P(AIR_V, AIR_F), P(NUB_V, NUB_F), P(TAP_V, TAP_F); s.ix = {}; s.pp = P("#version 330\nout vec2 u; void main(){u=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.; gl_Position=vec4(u*2.-1.,0.,1.);}", POST_F)
        gx, gy = map(int, os.environ.get("MALLA", "300,540").split(",")); X, Y = np.meshgrid(np.linspace(-1.12, 1.12, gx + 1), np.linspace(-1.22, 1.12, gy + 1)); s.gy = gy; s.gx = gx; vb = c.buffer(np.dstack([X, Y]).astype("f4").tobytes())
        i = np.arange(gx) + np.arange(gy)[:, None] * (gx + 1); ib = np.stack([i, i + 1, i + gx + 1, i + 1, i + gx + 2, i + gx + 1], -1).astype("i4"); s.mb = (vb, c.buffer(ib.tobytes())); s.var = {}
        s.msc = c.renderbuffer(s.res, 4, samples=4); s.fm = c.framebuffer([s.msc], c.depth_renderbuffer(s.res, samples=4)); s.rt = c.texture(s.res, 4); s.rt.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.rt.repeat_x = s.rt.repeat_y = False; s.fr = c.framebuffer([s.rt])
        s.sal = (int(W * ss_), int(H * ss_)); s.ot = c.texture(s.sal, 3); s.fo = c.framebuffer([s.ot]); s.ms = (1300, 2100); s.mm = c.framebuffer([c.renderbuffer(s.ms, 4, samples=4) for _ in range(3)]); s.mt = [c.texture(s.ms, 4) for _ in range(3)]; s.mf = c.framebuffer(s.mt); s.mf1 = [c.framebuffer([q]) for q in s.mt]
        for q in s.mt: q.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); q.repeat_x = q.repeat_y = False
        s.prf = P(REF_V, REF_F); s.vrf = c.vertex_array(s.prf, [(s.mb[0], '2f', 'g')], s.mb[1]); s.trf = c.texture((s.res[0] // 2, s.res[1] // 2), 4); s.trf.filter = (moderngl.LINEAR, moderngl.LINEAR); s.trf.repeat_x = s.trf.repeat_y = False; s.frf = c.framebuffer([s.trf], c.depth_renderbuffer(s.trf.size))
        s.vq = c.vertex_array(s.ps, []); s.vpst = c.vertex_array(s.pp, [])
    def terreno(s, G, n, noche, amer, lado, nmer, lifts, crec, olas, marx):
        """variante del sombreador del mapa con solo lo que pide el fotograma: misma imagen, sin calcular lo que está apagado"""
        k = (G, n, noche, amer, lado, nmer, () if G >= 0 else lifts, crec, olas, marx and G < 0)
        if k not in s.var:
            d = f"#define GP {G}\n#define NM {max(1, -(-n // 4))}\n#define NOCHE {int(noche)}\n#define AMER {int(amer)}\n#define LADO {int(lado)}\n#define NMER {nmer}\n#define OLAS {int(olas)}\n#define MARX {int(marx and G < 0)}"; q = "".join(f"\n#define I_ {i}\n#define LIFT_ {int(i in lifts)}\n#define CREC_ {int(i in crec)}\n{TER_G}\n#undef I_\n#undef LIFT_\n#undef CREC_\n" for i in range(n))
            p = s.c.program(vertex_shader=TER_V, fragment_shader=TER_F.replace("//DEFS", d).replace("//GRUPOS", q)); s.var[k] = p, s.c.vertex_array(p, [(s.mb[0], "2f", "g")], s.mb[1])
        return s.var[k]
    def set(s, p, **k):
        for a, v in k.items():
            if a in p and isinstance(v, list): v = v[:p[a].array_length]; v = v[0] if p[a].array_length == 1 else v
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
            g = s.geom(name, simple); p = f"{geo.CACHE}/ne/osmc_{name}_{simple}{'f6' if not simple and name in ('BIH', 'HRV', 'PER') else ''}.npy" if name in s.paises else f"{geo.CACHE}/ne/z3_{name}_{simple}.npy"
            if os.path.exists(p): v = np.load(p)
            else:
                v = np.concatenate([np.array(t.exterior.coords)[:3, :2] for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" for t in trocea(q)])
                np.save(p[:-4] + f".{os.getpid()}.npy", v); os.replace(p[:-4] + f".{os.getpid()}.npy", p)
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
    def frame(s, v, fr, t, v2=None):
        """v2 = cámara al cerrar el obturador: el mapa deja el rastro real de su movimiento"""
        c = s.c; z = v.zc; L = {l["z"]: l for l in s.lev}; f0 = math.floor(z); far = s.lev[0]; B = L.get(f0) or (far if f0 < far["z"] else s.lev[-1]); A = L.get(f0 + 1) or B; wa = z - f0
        def u(l): b = l["b"]; return ((v.x - b[0]) / (b[2] - b[0]), (v.y - b[1]) / (b[3] - b[1]), v.w / (b[2] - b[0]), v.w / (b[3] - b[1]))
        for i, (l, n) in enumerate(((A, "A"), (B, "B"), (far, "C"))): l["c"].use(i); l["h"].use(3 + i)
        
        def h0(l):
            q = u(l); H_ = l["hb"]; X = clamp(q[0]) * (H_.shape[1] - 1); Y = clamp(q[1]) * (H_.shape[0] - 1); return float(cv2.remap(H_, np.float32([[X]]), np.float32([[Y]]), cv2.INTER_LINEAR)[0, 0])
        cm = dict(h0=h0(B) * (1 - wa) + h0(A) * wa, uA=u(A), uB=u(B), uC=u(far), wA=wa, kz=v.kz, vp=v.vp); org = (s.org[0] - v.x, s.org[1] - v.y, 1 / v.w)
        for p in (s.pw, s.pl, s.ps): s.set(p, hA=3, hB=4, hC=5, **cm)
        s.previo(); cas = dict(tpar=12, tfon=13, pbox=s.pb, fbox=s.fb_, gqm=(v.x, v.y, v.w, 0.), nivel=fr.nivel); cm.update(cas); ub = dict(hA=3, hB=4, hC=5, tcap=15, tmar=15, tcrece=15, vacia=fr.vacia, olas=fr.olas, seca=fr.seca, thr=s.thr, seg=t % 600, aleon=0., tale=14, **cm)
        fb = v.foot(1.14); box = v.merc(1.14); mk = (-fb[0] / (fb[2] - fb[0]), -fb[1] / (fb[3] - fb[1]), 1 / (fb[2] - fb[0]), 1 / (fb[3] - fb[1])); simple = geo.nivel(v.w * 360); hit = lambda b: b[0] < box[2] and b[2] > box[0] and b[1] < box[3] and b[3] > box[1]
        gs = [g for g in fr.groups if g["k"] > .002 or g["lift"] > 1e-4]; assert len(gs) <= 12, (t, len(gs))
        s.mm.use(); s.mm.clear(0, 0, 0, 0); c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.set(s.pm, org=org, mk=mk)
        def mueve(g):
            """México viaja: posición y tamaño respecto a su geometría, ya colocada en el destino"""
            if not g.get("off"): return org
            c1, c2, k0 = s.extra["_ale"]; u = g["off"]; e = k0 + (1 - k0) * u; q = [c2[i] + (c1[i] - c2[i]) * (1 - u) for i in (0, 1)]
            return tuple((q[i] - (v.x, v.y)[i]) / e + s.org[i] - c2[i] for i in (0, 1)) + (e / v.w,)
        for i, g in enumerate(gs):
            s.set(s.pm, org=mueve(g)); e = [0.] * 12; e[i] = 1.; s.set(s.pm, ca=tuple(e[:4]), cb=tuple(e[4:8]), cc=tuple(e[8:]))
            for n in g["who"]:
                a = s.tris(n, simple)
                if hit(a[2]) or g.get("off"): a[0].render()
        for i in range(max(1, -(-len(gs) // 4))):
            s.mm_blit(i); s.mt[i].build_mipmaps(); s.mt[i].use((6, 7, 9)[i])
        if fr.noche > 0: s.campo(gs, mk)
        c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.fm.use(); s.fm.clear(.02, .05, .08, 1, depth=1); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); pad = lambda q, d: q + [d] * (12 - len(q))
        ub.update(cA=0, cB=1, cC=2, m0=6, m1=7, m2=9, mk=mk, sesgo=0., dim=fr.dim, desat=fr.desat, hom=v.hom, ng=len(gs), tint=pad([(*g["col"], g["on"]) for g in gs], (0, 0, 0, 0)), lifts=pad([g["lift"] for g in gs], 0.), glow=pad([g["k"] for g in gs], 0.), luz=pad([g.get("luz", 0.) for g in gs], 0.), noche=fr.noche, campo=11, kfoc=(6.5, .84), eye=tuple(v.eye), haze=.075 * max(0., math.sin(v.p)) ** 1.5, gq=(v.x, v.y, v.w, 0.), capa=tuple(fr.capa), lift=0.)
        me = (fr.mer + [None] * 3)[:3]; ub["mer"] = [((float(geo.mx(m[0])) - v.x) / v.w, m[1], m[2], m[3]) if m else (0., 0., 0., 0.) for m in me]; ub["merc"] = [(*m[4], m[5] * k_) if m else (0., 0., 0., 0.) for k_ in (s.res[0] / W,) for m in me]
        la = fr.lado; ub.update(amer=fr.amer, lado=((float(geo.mx(la[0])) - v.x) / v.w, la[1], la[2], 0.), cO=NARANJA, cE=VERDE_, crece=(0., 0., 1., 1.), tpx=1080. / s.res[0], solido=.42, crec=pad([g.get("crec", 0.) for g in gs], 0.))
        base = (len(gs), fr.noche > 0, fr.amer > 0, la[1] > 0 or la[2] > 0, len(fr.mer), tuple(i for i, g in enumerate(gs) if g["lift"] > 0), tuple(i for i, g in enumerate(gs) if g.get("crec", 0.) != 0), fr.olas > .002, fr.marx > .01)
        if fr.marx > .01: ub.update(s.mar(v, fr, cm, t))
        pt, vt = s.terreno(-1, *base); s.set(pt, **ub); vt.render()
        for i, g in enumerate(gs):
            if g["lift"] <= 1e-4: continue
            s.set(s.pw, noche=fr.noche, org=mueve(g), lift=g["lift"], col=(*g["col"], 1), glow=g["k"], eye=tuple(v.eye), haze=.075 * max(0., math.sin(v.p)) ** 1.5)
            for n in g["who"]:
                a = s.tris(n, simple)
                if hit(a[2]) or g.get("off"): a[1].render()
            pt, vt = s.terreno(i, *base); s.set(pt, **{**ub, "lift": g["lift"], "sesgo": .00035}); r0, r1, sc = s.zona(v, [s.geom(n, simple).bounds for n in g["who"]], g["lift"])
            if g.get("off"): r0, r1, sc = 0, s.gy, (0, 0, *s.res); o_ = mueve(g); c1, c2, k0 = s.extra["_ale"]; T, tb = s.suelo_ale(); T.use(14); A = [c1[i] + (s.org[i] - o_[i] - c2[i]) * k0 for i in (0, 1)]; s.set(pt, aleon=1., alea=((A[0] - tb[0]) / tb[2], (A[1] - tb[1]) / tb[3], k0 / o_[2] / tb[2], -k0 / o_[2] / tb[3]))
            if r1 > r0 and sc: s.fm.scissor = sc; vt.render(vertices=(r1 - r0) * s.gx * 6, first=r0 * s.gx * 6); s.fm.scissor = None
        if fr.vacia > .001: s.foso(v, fr, ub, t)
        c.enable(moderngl.BLEND); s.fm.depth_mask = False; k = s.res[0] / W; al = pad([min(1., g["lift"] * 160) for g in gs], 0.); s.set(s.pl, org=org, res=s.res, m0=6, m1=7, m2=9, mk=mk, al0=tuple(al[:4]), al1=tuple(al[4:8]), al2=tuple(al[8:]))
        def line(key, make, col, a, w, lift=0, dash=None, rng=(-1, 9), cap=0, depth=True, tapa=0.):
            va, n, _ = s.line_vao(key, make); (c.enable if depth else c.disable)(moderngl.DEPTH_TEST); s.set(s.pl, col=(*col, a), wpx=w * k, lift=lift, dash=(0, 0, 0, 0) if not dash else dash, rng=rng, cap=cap, tapa=tapa); va.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=n)
        if fr.borders > 0:
            for n, g in s.paises.items():
                if hit(g[0].bounds) and n != "ATA": line(("b", n, simple), lambda: s.contorno(s.geom(n, simple), simple), BLANCO, fr.borders, 1.5, tapa=.0045)
        for g in gs:
            if g["edge"] <= 0: continue
            s.set(s.pl, org=mueve(g))
            for n in g["who"]:
                if hit(s.geom(n, simple).bounds) or g.get("off"): line(("b", n, simple), lambda: s.contorno(s.geom(n, simple), simple), g.get("ecol", g["col"]), g["edge"], g["wpx"], g["lift"] * 1.004, cap=1, tapa=.0035 if g["lift"] < 1e-3 else 0.)
        s.set(s.pl, org=org)
        import nave; nave.pinta(s, v, [q for q in fr.naves if q.get("bajo")], cm); c.disable(moderngl.DEPTH_TEST)
        for q in fr.lines:
            u_ = v.w
            if q.get("halo", 1) == 2:      # resplandor: máximo en vez de mezcla, así los tramos cortos no se acumulan
                c.blend_equation = moderngl.MAX; [line(q["key"], q["make"], tuple(i * q["a"] * j for j in q["col"]), 1., q["w"] * n, q["lift"], None, q["rng"], 1, False) for n, i in ((4.6, .10), (3.8, .16), (3.1, .23), (2.5, .31), (1.9, .40))]; c.blend_equation = moderngl.FUNC_ADD; continue
            if q.get("halo", 1): line(q["key"], q["make"], (0, .02, .04), q["a"] * .45, q["w"] + 7, q["lift"], q["dash"] and (q["dash"] * u_, q["duty"], q["ph"] * u_, 0), q["rng"], 1, False)
            line(q["key"], q["make"], q["col"], q["a"], q["w"], q["lift"], q["dash"] and (q["dash"] * u_, q["duty"], q["ph"] * u_, 0), q["rng"], 1, False)
        s.aire(v, fr, cm)
        if fr.naves:
            nave.pinta(s, v, [q for q in fr.naves if not q.get("bajo")], cm)
        c.disable(moderngl.DEPTH_TEST); right = (math.cos(v.b), -math.sin(v.b))
        def dibuja(q, op=1.):
            (tx, wh, ex) = q["tex"]; tx.use(8); hgt = q["size"] / ex; sz = (hgt * wh[0] / wh[1], hgt); md = q["mode"]
            if md: sz = (sz[0] * k, sz[1] * k)
            anc = ((q["x"] - v.x) / v.w, -(q["y"] - v.y) / v.w) if md < 2 else (q["x"] * k, (H - q["y"]) * k); s.set(s.ps, tx=8, anc=anc, siz=sz, pivot=q["pivot"], lift=q["lift"], rot=q["rot"], mode=md, res=s.res, right=right, col=(*q["col"], q["a"] * op), wipe=(q["wipe"], 0)); s.vq.render(moderngl.TRIANGLE_STRIP, vertices=4)
        for q in fr.sprites:
            if q["mode"] < 2: dibuja(q)
        s.fm.depth_mask = True; c.copy_framebuffer(s.fr, s.fm); s.rt.build_mipmaps(); s.rt.use(0); s.fo.use(); c.disable(moderngl.BLEND); s.set(s.pp, tx=0, t=(t * 7.13) % 5, fade=fr.fade, vig=.32, mueve=0. if v2 is None else 1.); v2 is not None and s.set(s.pp, mov=v.hacia(v2)); s.vpst.render(moderngl.TRIANGLES, vertices=3)
        c.enable(moderngl.BLEND)      # los textos van encima del desenfoque de movimiento: siempre nítidos
        for q in fr.sprites:
            if q["mode"] == 2: dibuja(q, fr.fade)
        return np.frombuffer(s.fo.read(components=3, alignment=1), np.uint8).reshape(s.sal[1], s.sal[0], 3)[::-1]
    PASO = 2. ** 4.3 / 540      # ancho del halo de la orilla, en fracción de pantalla: el mismo con cualquier zoom
    def tono(s):
        """color del mar de todo el mundo en una sola textura: sale de la profundidad, muy suavizada, y se usa igual de lejos que de cerca"""
        if not hasattr(s, "_tono"):
            p = f"{geo.CACHE}/tono1.npy"
            if not os.path.exists(p):
                h = geo.mosaic("te", 4, 0, 0, 4096, 4096).astype(np.float32); G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); m = (h < -2).astype(np.float32); q = np.zeros_like(h); w = np.zeros_like(h)
                for r, k in ((3, 1.), (12, .02), (50, .0004)): g = G(m, r); q += k * G(np.minimum(h, 0) * m, r); w += k * g
                d = np.where(w > 1e-7, q / np.maximum(w, 1e-7), -60); P = [-7000, -4500, -2500, -900, -200, 0]; C = np.array([(10, 33, 52), (11, 36, 56), (13, 40, 61), (15, 45, 67), (17, 50, 73), (19, 54, 77)], np.float32)
                np.save(p, np.clip(np.dstack([G(np.interp(d, P, C[:, i]).astype(np.float32), 2) for i in range(3)]) * 64, 0, 65535).astype(np.uint16))
            a = np.load(p); s._tono = s.c.texture((4096, 4096), 3, (a.astype(np.float32) / 64 / 255).astype("f2").tobytes(), dtype="f2"); s._tono.filter = (moderngl.LINEAR, moderngl.LINEAR); s._tono.repeat_y = False
        return s._tono
    def mar(s, v, fr, cm, t):
        """datos del agua: dos escalas de oleaje que se relevan con el zoom (ancladas al mapa) y, con la cámara inclinada, el reflejo del relieve"""
        c = s.c; grz = ss(v.p, math.radians(10), math.radians(34)); n = math.log2(95 / v.w); i = math.floor(n); u = n - i; u = u * u * (3 - 2 * u); r = []
        for j, a in ((i, 1 - u), (i + 1, u)): F = 2. ** j; r.append((v.x * F % 2048., v.y * F % 2048., v.w * F, a))
        s.frf.use(); s.frf.clear(0, 0, 0, 0, depth=1)
        if grz > .01: c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); s.set(s.prf, hA=3, hB=4, hC=5, cA=0, cB=1, cC=2, hom=v.hom, dim=fr.dim, **{k: cm[k] for k in ("h0", "uA", "uB", "uC", "wA", "kz", "vp")}); s.vrf.render()
        s.trf.use(10); s.tono().use(16); s.fm.use(); return dict(trf=10, marx=fr.marx, grz=grz, baj=fr.bajos, apag=fr.apag, paso=s.PASO, tono=16, wv0=r[0], wv1=r[1], tam=tuple(map(float, s.res)))
    def pos(s, v, lon, lat, z, h0):
        """lon/lat y altura en grados -> unidades de cuadro"""
        return np.stack(np.broadcast_arrays((geo.mx(lon) - v.x) / v.w, -(geo.my(lat) - v.y) / v.w, z / 360 / v.w - h0 * v.kz), -1).astype("f4")
    def aire(s, v, fr, cm):
        c = s.c; k = s.res[0] / W; h0 = cm["h0"]; vp = tuple(v.vp.T.astype("f4").ravel()); c.enable(moderngl.BLEND)
        def pinta(pr, bufs, fm, n, ix=None, modo=moderngl.TRIANGLES):
            b = [c.buffer(np.ascontiguousarray(q).tobytes()) for q in bufs]; va = c.vertex_array(pr, [(q, f, *a) for q, (f, a) in zip(b, fm)], ix); va.render(modo, vertices=n); va.release(); [q.release() for q in b]
        def nubes(lst, tinte=(.88, .92, .97)):
            q = np.array(lst, "f8"); q = q[q[:, 4] > .004]
            if not len(q): return
            P = s.pos(v, q[:, 0], q[:, 1], q[:, 2], h0); e = np.array([(-.5, -.5), (.5, -.5), (-.5, .5), (.5, -.5), (.5, .5), (-.5, .5)], "f4"); D = np.c_[q[:, 3] / 360 / v.w, q[:, 4], q[:, 5], q[:, 6]].astype("f4"); n = len(q); a = 1 / math.tan(FOV / 2)
            s.set(s.pn, vp=vp, pr=(a * ASP, a), tinte=tinte); c.disable(moderngl.DEPTH_TEST); pinta(s.pn, [np.repeat(P, 6, 0), np.repeat(D, 6, 0), np.tile(e, (n, 1))], [("3f", ("cen",)), ("4f", ("dat",)), ("2f", ("esq",))], n * 6)
        for q in fr.aire:
            if q[0] == "nubes": nubes(*q[1:]); continue
            if q[0] == "volumen":
                if not hasattr(s, "vol"): import volumen; s.vol = volumen.Volumen(s)
                s.vol.pinta(v, h0, q[1], **q[2]); continue
            if q[0] == "tapa":
                _, (x0, y0, x1, y1, z), a = q; P = s.pos(v, np.array([x0, x1, x0, x1]), np.array([y0, y0, y1, y1]), np.full(4, z), h0); s.set(s.ptp, vp=vp, a=a); c.disable(moderngl.DEPTH_TEST); pinta(s.ptp, [P, np.array([(0, 0), (1, 0), (0, 1), (1, 1)], "f4")], [("3f", ("pos",)), ("2f", ("uv",))], 4, modo=moderngl.TRIANGLE_STRIP); continue
            _, (lon, lat, z), C, w, g, sombra = q; N, K = lon.shape; P = s.pos(v, lon, lat, z, h0); T = np.empty_like(P); T[:, 1:] = P[:, :-1] - P[:, 1:]; T[:, 0] = T[:, 1]; S = P + T
            if (N, K) not in s.ix: b = (np.arange(N)[:, None] * K + np.arange(K - 1)).ravel() * 2; s.ix[(N, K)] = c.buffer(np.stack([b, b + 1, b + 2, b + 1, b + 3, b + 2], -1).astype("i4").tobytes())
            r = lambda x: np.repeat(x.reshape(N * K, -1), 2, 0).astype("f4"); s.set(s.pa, vp=vp, res=(float(W), float(H)), w=w); (c.disable if sombra else c.enable)(moderngl.DEPTH_TEST); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA if sombra else moderngl.ONE
            pinta(s.pa, [np.c_[r(P), r(S), r(C), np.tile([1, -1], N * K).astype("f4"), r(np.broadcast_to(g, (N, K)))]], [("3f 3f 4f 2f", ("pos", "sig", "col", "lado"))], N * (K - 1) * 6, s.ix[(N, K)]); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
    def zona(s, v, bs, lift):
        """filas de la malla y recorte de pantalla que ocupa un grupo de países"""
        a, b = v.foot(1.2), np.array(bs); x0, y0, x1, y1 = np.clip((b[:, 0].min() - v.x) / v.w, a[0], a[2]), np.clip((v.y - b[:, 3].max()) / v.w, a[1], a[3]), np.clip((b[:, 2].max() - v.x) / v.w, a[0], a[2]), np.clip((v.y - b[:, 1].min()) / v.w, a[1], a[3])
        if x1 <= x0 or y1 <= y0: return 0, 0, None
        gx, gy = np.meshgrid(np.linspace(x0, x1, 9), np.linspace(y0, y1, 9)); q = lambda z: np.c_[gx.ravel(), gy.ravel(), np.full(81, z), np.ones(81)] @ v.vp.T
        lo, su, hi = (c[:, :2] / np.maximum(c[:, 3:], .05) for c in (q(-7000 * v.kz), q(0.), q(lift + 7000 * v.kz))); r = (su[:, 1] + 1.22) / 2.34 * s.gy; al = np.vstack([lo, su, hi]); X0, Y0, X1, Y1 = ((c * .5 + .5) for c in (*al.min(0), *al.max(0))); w, h = s.res
        k = lambda c, m: int(np.clip(c * m, 0, m)); sc = (k(X0 - .02, w), k(Y0 - .02, h), 0, 0); sc = (*sc[:2], k(X1 + .02, w) - sc[0], k(Y1 + .02, h) - sc[1]); return int(np.clip(r.min() - 3, 0, s.gy)), int(np.clip(r.max() + 4, 0, s.gy)), sc if sc[2] > 0 and sc[3] > 0 else None
    def campo(s, gs, mk, niv=3, alto=.024, lejos=.26):
        """luz que llega a cada punto del mapa desde todos los desiertos encendidos: suma de focos a poca altura, con su dirección"""
        w, h = s.ms[0] >> niv, s.ms[1] >> niv; E = np.zeros((h, w), np.float32); s._m = (-1, None)
        for i, g in enumerate(gs):
            if g.get("luz", 0.) > 0:
                if s._m[0] != i // 4: s._m = (i // 4, np.frombuffer(s.mt[i // 4].read(level=niv, alignment=1), np.uint8).reshape(h, w, 4))
                E += s._m[1][..., i % 4] * (g["luz"] * g.get("pot", 1.) / 255)
        dx, dy = 1 / mk[2] / w, 1 / mk[3] / h; c = (w, h, round(dx, 7), round(dy, 7))
        if s._k[0] != c:     # distancias en anchos de pantalla
            X = (np.fft.fftfreq(2 * w) * 2 * w * dx)[None]; Y = (np.fft.fftfreq(2 * h) * 2 * h * dy)[:, None]; d = X * X + Y * Y; n = np.exp(-d / lejos ** 2) / (d + alto ** 2) ** 1.5 * dx * dy / (2 * np.pi)
            s._k = (c, [np.fft.rfft2(q * n) for q in (-X, -Y, np.full_like(d, alto))])
        F = np.fft.rfft2(E, (2 * h, 2 * w)); V = np.stack([np.fft.irfft2(F * q, (2 * h, 2 * w))[:h, :w] for q in s._k[1]], -1).astype("f4")
        if s.tcam is None or s.tcam.size != (w, h): s.tcam = s.c.texture((w, h), 3, dtype="f4"); s.tcam.filter = (moderngl.LINEAR, moderngl.LINEAR); s.tcam.repeat_x = s.tcam.repeat_y = False
        s.tcam.write(V.tobytes()); s.tcam.use(11)
    _k, _m, tcam = (None, None), (-1, None), None
    def previo(s):
        """texturas fijas del vídeo: el Aral de 1960 y el orden en que se hiela el Báltico"""
        if not hasattr(s, "tx_"):
            import capas; T = lambda a: s.c.texture((a.shape[1], a.shape[0]), 2, np.ascontiguousarray(a.astype("f2")).tobytes(), dtype="f2", alignment=1); s.tx_ = [T(capas.aral()), T(capas.hielo())]; q = lambda b: (lambda x0, y0, x1, y1: (x0, y0, 1 / (x1 - x0), 1 / (y1 - y0)))(*capas._caja(b)); s.pb, s.fb_, s.thr = q(capas.PBOX), q(capas.FBOX), 1.
            for t in s.tx_: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False
        for i, q in enumerate(s.tx_): q.use(12 + i)
    def suelo_ale(s):
        """satélite de México (nivel 6) para cuando viaja fuera de su sitio"""
        if not hasattr(s, "tal"):
            n = 256 << 6; a = [int(float(q) * n) for q in (geo.mx(-118.8), geo.my(33.2), geo.mx(-86.2), geo.my(14.0))]; c = geo._fino(6, *a)[0]; s.tal = s.c.texture((c.shape[1], c.shape[0]), 4, c.tobytes()); s.tal.build_mipmaps(); s.tal.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.tal.anisotropy = 8.; s.tab = (a[0] / n, a[1] / n, (a[2] - a[0]) / n, (a[3] - a[1]) / n)
        return s.tal, s.tab
    def foso(s, v, fr, ub, t):
        """el fondo del Caspio baja sobre una malla fija al terreno (no a la cámara), con la torre dentro y la superficie del agua encima"""
        import capas; c = s.c
        if not hasattr(s, "pf"):
            s.pf, s.pt_ = c.program(vertex_shader=FOSO_V, fragment_shader=FOSO_F), c.program(vertex_shader=TORRE_V, fragment_shader=TORRE_F); n, m = 420, 640; X, Y = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1)); i = np.arange(n) + np.arange(m)[:, None] * (n + 1); ib = np.stack([i, i + 1, i + n + 1, i + 1, i + n + 2, i + n + 1], -1).astype("i4"); s.vf = c.vertex_array(s.pf, [(c.buffer(np.dstack([X, Y]).astype("f4").tobytes()), "2f", "q")], c.buffer(ib.tobytes()))
            import torre; g = torre.malla(); s.vt_ = c.vertex_array(s.pt_, [(c.buffer(g.astype("f4").tobytes()), "3f 3f", "q", "n")]); s.hon = capas.hondo()
        kf = PROF_G / 360 / v.w / s.hon[2]; lo, la, d = s.hon; u = dict(ub, kf=kf, vac=fr.vacia, seg=t); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); s.set(s.pf, modo=0, **u); s.vf.render()
        if fr.torre > .001: s.set(s.pt_, vp=ub["vp"], base=((float(geo.mx(lo)) - v.x) / v.w, -(float(geo.my(la)) - v.y) / v.w, -ub["h0"] * v.kz - d * kf * fr.vacia), kf=kf / 1000, crece=fr.torre); s.vt_.render()
        c.enable(moderngl.BLEND); s.fm.depth_mask = False; s.set(s.pf, modo=1); s.vf.render(); s.fm.depth_mask = True
    def mm_blit(s, i):
        from ctypes import c_int
        s.gl_blit(s.mm.glo, i, s.mf1[i].glo)
    def gl_blit(s, src, i, dst):
        import ctypes
        if not hasattr(s, "_gl"):
            e = ctypes.CDLL("libEGL.so.1"); e.eglGetProcAddress.restype = ctypes.c_void_p; f = lambda n, *a: ctypes.CFUNCTYPE(None, *a)(e.eglGetProcAddress(n)); I = ctypes.c_uint; s._gl = (f(b"glBindFramebuffer", I, I), f(b"glReadBuffer", I), f(b"glBlitFramebuffer", *[ctypes.c_int] * 8, I, I))
        b, r, bl = s._gl; b(0x8CA8, src); r(0x8CE0 + i); b(0x8CA9, dst); bl(0, 0, *s.ms, 0, 0, *s.ms, 0x4000, 0x2600); r(0x8CE0)

class Frame:
    """lo que una escena pide dibujar en un instante"""
    def __init__(s, e, v): s.e, s.v, s.groups, s.lines, s.sprites = e, v, [], [], []; s.marx, s.bajos, s.apag = 0., 1., 0.; s.dim, s.desat, s.borders, s.fade, s.noche = .72, .25, .30, 1., 0.; s.capa, s.aire = [0., 0., 0., 0.], []; s.mer, s.lado, s.amer, s.naves, s.hoja = [], (0., 0., 0.), 0., [], None; s.nivel, s.vacia, s.torre, s.olas, s.seca = 0., 0., 0., 0., 0.
    def grupo(s, who, k=1., lift=0., col=AMBAR, edge=None, w=3.4, on=None): s.groups.append(dict(who=who.split() if isinstance(who, str) else who, k=k, lift=lift, col=col, edge=k if edge is None else edge, wpx=w, on=min(1, k * 1.0) if on is None else on))
    def linea(s, key, pts, col=BLANCO, a=1., w=6, dash=.026, duty=.58, ini=0., fin=1., lift=0., ph=0., halo=1):
        """pts en lon/lat; ini..fin = tramo visible"""
        if a <= .003 or fin <= ini: return
        make = lambda: [np.c_[geo.mx(np.array(pts)[:, 0]), geo.my(np.array(pts)[:, 1])]]; L = s.e.line_vao(("r", key), make)[2]; s.lines.append(dict(key=("r", key), make=make, col=col, a=a, w=w, dash=dash, duty=duty, ph=ph, lift=lift, rng=(ini * L, fin * L), halo=halo))
    def spr(s, tex, lon, lat, size, a=1., mode=0, col=BLANCO, pivot=(.5, .5), lift=0., rot=0., wipe=2., px=None):
        if a <= .003: return
        x, y = (float(geo.mx(lon)), float(geo.my(lat))) if px is None else px; s.sprites.append(dict(tex=tex, x=x, y=y, size=size, a=a, mode=mode, col=col, pivot=pivot, lift=lift, rot=rot, wipe=wipe))
    def pais(s, st, lon, lat, size=.075, a=1., lift=0., wref=None, col=BLANCO, track=.10, rot=0.):
        """rótulo apoyado sobre el mapa; con wref (°) escala en parte con el zoom"""
        k = 1 if not wref else (wref / (s.v.w * 360)) ** .6; s.spr(s.e.text(st, track=track), lon, lat, size * k, a, 0, col, lift=lift + .004, rot=rot)
    def agua(s, st, lon, lat, size=.05, a=1., rot=0., wref=None): k = 1 if not wref else (wref / (s.v.w * 360)) ** .6; s.spr(s.e.text(st, "source-serif-4-latin-500-italic", track=.06, shadow=.3), lon, lat, size * k, a * .92, 0, (.72, .90, 1.), rot=rot)
    def velo(s, y, w, h, a=1.):
        """sombra suave detrás de un título, para que la línea no lo cruce"""
        def mk(): X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 128)); q = np.clip(1 - (np.abs(X) ** 3.2 + np.abs(Y) ** 2.4), 0, 1); q = q * q * (3 - 2 * q); return Image.fromarray((np.dstack([np.full_like(q, .02), np.full_like(q, .045), np.full_like(q, .085), q * .86]) * 255).astype(np.uint8), "RGBA")
        t, wh, ex = s.e.img("velo", mk); s.spr((t, (w, h), 1), 0, 0, h, a, 2, px=(540, y))
    def cifra(s, st, x, y, size=150, a=1., col=BLANCO, font="barlow-condensed-latin-600-normal", track=0., pivot=(.5, .5)): s.spr(s.e.text(st, font, px=220 if size > 100 else 130, track=track, shadow=.5), 0, 0, size, a, 2, col, pivot, px=(x, y))

def _llave(g): return np.round([g["k"], g["lift"] * 20, g["edge"], g["wpx"] / 4, g["on"], g.get("luz", 0.), g.get("pot", 1.), g.get("crec", 0.) * 100, g.get("off", 0.) * 1000, *g["col"], *g.get("ecol", g["col"])], 2).tolist()
def _agrupa(d):
    """junta los países que comparten estado; un espacio al final del nombre repite la misma geometría con otro estado"""
    r = {}
    for c, g in d.items(): r.setdefault(tuple(_llave(g)), []).append(c.strip())
    return [dict(next(g for q, g in d.items() if tuple(_llave(g)) == k), who=c) for k, c in r.items()]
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
def punto():
    k = 4; r = 50 * k; im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([12 * k, 12 * k, 2 * r - 12 * k, 2 * r - 12 * k], fill=(6, 20, 30, 255)); d.ellipse([20 * k, 20 * k, 2 * r - 20 * k, 2 * r - 20 * k], fill=(255, 255, 255, 255)); return im.resize((100, 100), Image.LANCZOS)
# ---------- aire ----------
def azar(n): x = np.sin(np.asarray(n, float) * 127.1 + 311.7) * 43758.5453; return x - np.floor(x)
def liso(a, b, x): k = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def estelas(t, N, K, vel, largo, camino, color, w=5., a=1., sombra=False, fase=0., aura=False):
    """N estelas de K puntos que recorren camino(i, u) = lon, lat, altura en grados; color(u, i) = r, g, b, a. Cabeza brillante y cola que se afina."""
    i = np.arange(N)[:, None]; h = ((t * vel * (.88 + .24 * azar(i * 7.7)) + azar(i * 3.17 + 1) + fase) % 1) * (1 + largo); k = np.arange(K)[None] / (K - 1); u = h - largo * k; v = np.clip(u, 0, 1); B = lambda q: [np.broadcast_to(x, v.shape).astype(float) for x in q]
    C = np.stack(B(color(v, i)), -1); C[..., 3] *= ((u >= 0) & (u <= 1)) * a * (1 - k) ** 1.3 * np.minimum(1, k * 9 + .1); P = B(camino(i, v)); g = np.sqrt(np.clip(1 - k * .92, 0, 1))
    if sombra: P[2] = np.full_like(P[2], .03); C[..., :3] = (.0, .012, .03)
    if aura: C[..., :3] = C[..., :3] * .75
    return "estelas", P, C, w, g, sombra
def hilos(N, K, camino, color, w=1.6, a=1.):
    """el recorrido completo, tenue: dibuja la forma de la corriente"""
    i = np.arange(N)[:, None]; v = np.broadcast_to(np.linspace(0, 1, K)[None], (N, K)); B = lambda q: [np.broadcast_to(x, v.shape).astype(float) for x in q]; C = np.stack(B(color(v, i)), -1); C[..., 3] *= a; return "estelas", B(camino(i, v)), C, w, np.ones((N, K)), False
def corriente(t, N, camino, color, vel=.14, largo=.34, w=4.4, a=1., K=30, pulsos=2, sombra=.42, hilo=.20, aura=.13):
    """corriente de aire o agua: sombra en el suelo + recorrido tenue + aura ancha + pulsos de luz"""
    r = []; F = [j / pulsos for j in range(pulsos)]
    if sombra: r += [estelas(t, N, K, vel, largo, camino, color, w * 2.6, a * sombra, True, f) for f in F]
    if hilo: r.append(hilos(N, 56, camino, color, max(1.5, w * .42), a * hilo))
    if aura: r += [estelas(t, N, K, vel, largo, camino, color, w * 5.5, a * aura, fase=f, aura=True) for f in F]
    return r + [estelas(t, N, K, vel, largo, camino, color, w, a, fase=f) for f in F]
def fila(i, N, d=.55): return (i + .5 + (azar(i * 5.3 + 2) - .5) * d) / N     # reparto regular con un poco de desorden
