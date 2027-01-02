"""Motor de mapas: plano mercator con relieve real, cámara cenital o inclinada, países que se levantan y rotulación."""
import json, math, os, re, pickle, numpy as np, moderngl, shapely, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import geo
W, H, FPS = 1080, 1920, int(os.environ.get("FPS", 60)); ESC = float(os.environ.get("ESC", 1)); FOV = math.radians(34); ASP = H / W; DIST = ASP / 2 / math.tan(FOV / 2); HERE = os.path.dirname(__file__)
NARANJA, VERDE_, AMARILLO = (1., .47, .10), (.16, .78, .26), (1., .92, .22)
AMBAR, CIAN, ROJO, BLANCO = (1., .62, .14), (.45, .90, 1.), (1., .27, .20), (1., 1., 1.)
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
        w = math.exp(sum(h * math.log(c[2]) for h, c in g) / G); I = sum(h / c[2] for h, c in g); x, y = (sum(h * c[i] / c[2] for h, c in g) / I for i in (0, 1)); p, b = (sum(h * c[i] for h, c in g) / G for i in (3, 4)); v = View(x, y, w, p, b); v.t, v.cam = t, s; return v
    def alt(s, t):
        """altura del terreno que la cámara toma como cero: una sola curva suave para todo el vídeo (si siguiera cada loma, la cámara botaría y el suelo ondularía)"""
        if not hasattr(s, "_a"):
            import hashlib; q = np.arange(s.k[0][0] - .5, s.k[-1][0] + .5, .05); p = f"{geo.CACHE}/alt_{hashlib.md5(repr(s.k).encode()).hexdigest()[:10]}.npy"
            if os.path.exists(p): h = np.load(p)
            else:
                h = []
                for u in q:
                    v = s.at(u); z = int(clamp(round(math.log2(96 / (256 * v.w))), 0, 11)); N = 256 << z; m = max(4, int(.55 * v.w * N)); x, y = v.x * N, v.y * N; x0, y0 = int(x) - m, max(0, int(y) - m); y1 = min(N, int(y) + m + 1)
                    e = np.maximum(geo.mosaic("te", z, x0, y0, x0 + 2 * m + 1, y1).astype(float), 0); X, Y = np.meshgrid(np.arange(x0, x0 + e.shape[1]) + .5 - x, np.arange(y0, y0 + e.shape[0]) + .5 - y); g = np.exp(-(X * X + Y * Y) / (2 * (.20 * v.w * N) ** 2)); h.append(float((e * g).sum() / g.sum()))
                n = np.arange(-60, 61) * .05; g = np.exp(-(n / .8) ** 2 / 2); h = np.convolve(np.pad(np.array(h), 60, mode="edge"), g / g.sum(), "valid"); np.save(p + f".{os.getpid()}.npy", h); os.replace(p + f".{os.getpid()}.npy", p)
            from scipy.interpolate import CubicSpline; s._a = CubicSpline(q, h)
        return float(s._a(clamp(t, s.k[0][0] - .4, s.k[-1][0] + .4)))
class View:
    def __init__(s, x, y, w, p, b):
        s.x, s.y, s.w, s.p, s.b = x, y, w, p, b; f = np.array([math.sin(b), math.cos(b), 0]); eye = DIST * (-math.sin(p) * f + np.array([0, 0, math.cos(p)])); z = eye / DIST; up = math.cos(p) * f + np.array([0, 0, math.sin(p)]); r = np.cross(up, z)
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, up, z; V[:3, 3] = -V[:3, :3] @ eye; n, q = .05, 30; c = 1 / math.tan(FOV / 2)
        P = np.array([[c * ASP, 0, 0, 0], [0, c, 0, 0], [0, 0, -(q + n) / (q - n), -2 * q * n / (q - n)], [0, 0, -1, 0]]); s.vp = P @ V; s.eye = eye; s.hom = np.linalg.inv(s.vp[np.ix_([0, 1, 3], [0, 1, 3])])
        lat = float(geo.inv(0, y)[1]); s.kz = geo.exag(w) / (40075016 * math.cos(math.radians(lat))) / w; s.zc = math.log2(W * ESC / (256 * w)) + .45; q = np.array([-.62, .52, .80]); q /= np.linalg.norm(q); k = clamp((w * 360 - 70) / 160); k = k * k * (3 - 2 * k); q = q * (1 - k) + np.array([-.16, .72, .67]) * k; s.sol = tuple(q / np.linalg.norm(q))      # en la escena del espacio la luz llega desde el sol dibujado arriba
        s.f0 = math.radians(lat); s.R = 1 / (2 * math.pi * w * math.cos(s.f0)); s.glo = (math.sin(s.f0), math.cos(s.f0), 2 * math.pi * w, s.R); s.ray = np.stack([r / (c * ASP), up / c, -z], 1)
    def rayos(s, G):
        """puntos de pantalla (-1…1) → punto de la esfera que se ve, en plano mercator del cuadro; y si el rayo toca la esfera"""
        d = np.c_[G, np.ones(len(G))] @ s.ray.T; d /= np.linalg.norm(d, axis=1)[:, None]; b = d @ s.eye + s.R * d[:, 2]; c = 2 * s.R * s.eye[2] + s.eye @ s.eye; D = b * b - c; ok = (b < 0) & (D > 0); t = np.where(ok, c / (-b + np.sqrt(np.maximum(D, 0))), np.maximum(-b, 0)); l = s.eye + d * t[:, None]; return s.plano(l), ok, t
    def plano(s, l):
        q = l + [0, 0, s.R]; q = q / np.linalg.norm(q, axis=1)[:, None]; s0, c0 = s.glo[:2]; sf = np.clip(q[:, 1] * c0 + q[:, 2] * s0, -.99999, .99999); return np.c_[np.arctan2(q[:, 0], q[:, 2] * c0 - q[:, 1] * s0), np.arctanh(sf) - math.atanh(s0)] / s.glo[2]
    def esf(s, P):
        """plano mercator del cuadro + altura → esfera (lo mismo que hace el sombreador)"""
        P = np.asarray(P, float); s0, c0, g, R = s.glo; dl, ps = P[..., 0] * g, np.arctanh(s0) + P[..., 1] * g; cf, sf = 1 / np.cosh(ps), np.tanh(ps); e = cf * np.sin(dl); n = sf * c0 - cf * s0 * np.cos(dl); u = sf * s0 + cf * c0 * np.cos(dl); N = np.stack([e, n, u], -1); return N * (R + P[..., 2:3]) - [0, 0, R]
    def hacia(s, o):
        """homografía que mejor lleva la pantalla de esta cámara a la siguiente (para el rastro de movimiento)"""
        G = np.stack(np.meshgrid(np.linspace(-.95, .95, 7), np.linspace(-.95, .95, 9)), -1).reshape(-1, 2); p, ok, _ = s.rayos(G)
        if ok.sum() < 12: return np.eye(3)
        G, p = G[ok], p[ok]; q = o.esf(np.c_[(s.x + p[:, 0] * s.w - o.x) / o.w, (o.y - (s.y - p[:, 1] * s.w)) / o.w, np.zeros(len(p))]); Q = np.c_[q, np.ones(len(q))] @ o.vp.T; Q = Q[:, :2] / Q[:, 3:]; Z = np.zeros((len(G), 3)); g = np.c_[G, np.ones(len(G))]
        A = np.r_[np.c_[g, Z, -Q[:, :1] * g], np.c_[Z, g, -Q[:, 1:] * g]]; return np.linalg.svd(A)[2][-1].reshape(3, 3)
    def foot(s, m=1.12, lejos=3.4):
        """rectángulo del mapa que ve la cámara (unidades de cuadro, y al norte), hasta «lejos» veces la distancia al centro"""
        G = np.stack(np.meshgrid(np.linspace(-m, m, 13), np.linspace(-m, m, 21)), -1).reshape(-1, 2); p, ok, t = s.rayos(G); k = t <= lejos * np.linalg.norm(s.eye); p = p[k] if k.any() else p; x0, y0, x1, y1 = p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()
        polo = s.esf([[0, (math.pi * 1.02 - math.atanh(s.glo[0])) / s.glo[2], 0]])[0]; q = s.vp @ np.r_[polo, 1]; n = polo + [0, 0, s.R]
        if lejos > 90 and n @ (s.eye - polo) > 0 and abs(q[0] / q[3]) < m and abs(q[1] / q[3]) < m: x0, x1, y1 = -.5 / s.w, .5 / s.w, s.y / s.w      # si se ve el polo, hacen falta todas las longitudes
        return x0, y0, x1, y1
    def merc(s, m=1.12, lejos=3.4): a, b, c, d = s.foot(m, lejos); return s.x + a * s.w, s.y - d * s.w, s.x + c * s.w, s.y - b * s.w

def plan(cam, t0, t1):
    """qué recorte de cada nivel de zoom necesita la toma"""
    box = {}
    for t in np.arange(t0, t1 + 1e-6, 1 / 15):
        v = cam.at(t); f = v.zc - math.floor(v.zc); z0 = math.floor(v.zc)
        for z, u, b in ((z0, 1 - f, v.merc(1.12, 2.5)), (z0 + 1, f, v.merc(1.12, 1.65))):      # el nivel fino solo hace falta cerca; de lejos basta el siguiente
            if u > .03: o = box.get(z, b); box[z] = (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
    lo = [cam.at(t) for t in np.arange(t0, t1 + 1e-6, 1 / 5)]; F = [v.merc(1.12, 99) for v in lo]; F = (min(q[0] for q in F), max(0., min(q[1] for q in F)), max(q[2] for q in F), min(1., max(q[3] for q in F))); z = min(box)
    if F[2] - F[0] > 1: m = (F[0] + F[2]) / 2; F = (m - .5, F[1], m + .5, F[3])
    c = box[z]; crece = (F[2] - F[0]) * (F[3] - F[1]) / max(1e-12, (c[2] - c[0]) * (c[3] - c[1]))
    if crece > 1.5 or F[2] - F[0] > .9:
        while z > 2 and ((F[2] - F[0]) * (256 << z) > 3000 or (F[3] - F[1]) * (256 << z) > 3400): z -= 1
        box[z] = F if z not in box else tuple(f(a, b) for f, a, b in zip((min, min, max, max), box[z], F))
    r = []
    for z, b in sorted(box.items()):
        z = int(max(2, min(z, 14))); N = 256 << z; g = 512 if z > 8 else 128; q = [math.floor(b[0] * N / g) * g, max(0, math.floor(b[1] * N / g) * g), math.ceil(b[2] * N / g) * g, min(N, math.ceil(b[3] * N / g) * g)]; r.append((z, *q))
    u = {}      # el nivel 15 no existe: si se pide, es otra vez el 14; queda un solo recorte por nivel
    for z, a, b, c, d in r: o = u.get(z, (a, b, c, d)); u[z] = (min(o[0], a), min(o[1], b), max(o[2], c), max(o[3], d))
    return [(z, *q) for z, q in sorted(u.items())]

COMMON = """
#version 330
uniform sampler2D hA,hB,hC; uniform vec4 uA,uB,uC; uniform float wA,kz,h0; uniform mat4 vp; uniform vec4 bul[3]; uniform sampler2D tph,tih; uniform vec4 gqv,rec,ivi,iv2; uniform float pas;
uniform vec4 glo;   // seno y coseno de la latitud del centro, 2π·ancho, radio (en anchos de cuadro)
uniform vec3 ojo;
float shs(float x){return abs(x)<.12?x*(1.+x*x/6.):sinh(x);}
vec3 N_=vec3(0.,0.,1.);
vec3 esf(vec3 q){   // plano mercator del cuadro -> esfera; el origen es el punto que mira la cámara
 float dl=q.x*glo.z,dp=q.y*glo.z,c0=glo.y,s0=glo.x,ch0=1./c0,sh0=s0/c0,sh=sh0*cosh(dp)+ch0*shs(dp),cf=1./sqrt(1.+sh*sh),sf=sh*cf;
 float df=2.*shs(dp*.5)*(ch0*cosh(dp*.5)+sh0*shs(dp*.5))*cf*c0, sl=sin(dl*.5),v=2.*sl*sl, cd=cf*c0+sf*s0, w1=cd>.3?df*df/(1.+sqrt(max(0.,1.-df*df))):1.-cd;
 float e=cf*sin(dl),n=df+cf*s0*v,u1=-(w1+cf*c0*v); N_=vec3(e,n,1.+u1); return vec3(e,n,u1)*glo.w+N_*q.z;}
vec2 plano(vec3 l){ float R=glo.w; vec3 c=vec3(l.xy,l.z+R); float m=length(c); float e=c.x/m,n=c.y/m,u=c.z/m,sf=clamp(n*glo.y+u*glo.x,-.99999,.99999),a=(l.y*glo.y+l.z*glo.x)/R; if(abs(m/R-1.)>1e-4||l.z<-.2*R) a=sf-glo.x;
 float x=clamp(a/(1.-sf*glo.x),-.999999,.999999),dp=abs(x)<.05?x*(1.+x*x/3.):.5*log((1.+x)/(1.-x)); return vec2(atan(e,u*glo.y-n*glo.x),dp)/glo.z;}
float visto(vec3 P){return dot(N_,normalize(ojo-P));}
float ins(vec2 u){vec2 d=min(u,1.-u); return smoothstep(0.,.03,min(d.x,d.y));}
float celda=0.;      // tamaño de la celda de la malla sobre el terreno, en anchos de cuadro
float hn(sampler2D s,vec2 u,float e){return celda>0.?textureLod(s,u,max(0.,log2(celda*e*float(textureSize(s,0).x))+.15)).r:texture(s,u).r;}
float alt(vec2 p){vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy;
 float h=hn(hC,c,uC.z); h=mix(h,hn(hB,b,uB.z),ins(b)); h=mix(h,hn(hA,a,uA.z),ins(a)*wA);
 if(pas>0.||ivi.w>0.){vec2 m=vec2(gqv.x+p.x*gqv.z,gqv.y-p.y*gqv.z); vec4 q=texture(tph,(m-rec.xy)*rec.zw); vec2 e=(m-rec.xy)*rec.zw; float d=e.x<0.||e.y<0.||e.x>1.||e.y>1.?0.:q.g; h=mix(h,q.r,pas*d);
  vec2 v=(m-ivi.xy)*ivi.z; v=vec2(v.x*iv2.z-v.y*iv2.w,v.x*iv2.w+v.y*iv2.z)+iv2.xy; vec2 g=(v-rec.xy)*rec.zw; if(g.x>0.&&g.y>0.&&g.x<1.&&g.y<1.){vec2 w=texture(tih,g).rg; h=mix(h,w.r,w.g*ivi.w);}}
 float z=(h-h0)*kz; for(int i=0;i<3;i++){if(bul[i].w!=0.){vec2 d=(p-bul[i].xy)/bul[i].z; z+=bul[i].w*exp(-dot(d,d));}} return z;}
"""
TER_V = COMMON + """in vec2 g; uniform mat3 rayo; uniform float lift,sesgo; uniform vec2 paso; out vec2 p0; out float z; out vec3 P; void main(){vec3 d=normalize(rayo*vec3(g,1.)); float R=glo.w,b=dot(ojo,d)+R*d.z,c=2.*R*ojo.z+dot(ojo,ojo),D=b*b-c; float t=b<0.&&D>0.?c/(-b+sqrt(D)):max(-b,0.);
 vec3 l=ojo+d*t; p0=plano(l); {vec3 n=normalize(vec3(l.xy,l.z+R)); celda=t*max(paso.x,paso.y/max(-dot(n,d),.12))*.8;} z=alt(p0)+lift; P=esf(vec3(p0,z)); gl_Position=vp*vec4(P,1.); gl_Position.z-=sesgo*gl_Position.w;}"""
TER_F = """
#version 330
//DEFS
in vec2 p0; in float z; in vec3 P; vec2 p; out vec4 o; uniform sampler2D hB; uniform float kz,h0; uniform float nube,losa,somb,redondo; uniform sampler2D tnub; uniform vec3 solL;
uniform vec4 glo;   // seno y coseno de la latitud del centro, 2π·ancho, radio (en anchos de cuadro)
uniform vec3 ojo;
float shs(float x){return abs(x)<.12?x*(1.+x*x/6.):sinh(x);}
vec3 N_=vec3(0.,0.,1.);
vec3 esf(vec3 q){   // plano mercator del cuadro -> esfera; el origen es el punto que mira la cámara
 float dl=q.x*glo.z,dp=q.y*glo.z,c0=glo.y,s0=glo.x,ch0=1./c0,sh0=s0/c0,sh=sh0*cosh(dp)+ch0*shs(dp),cf=1./sqrt(1.+sh*sh),sf=sh*cf;
 float df=2.*shs(dp*.5)*(ch0*cosh(dp*.5)+sh0*shs(dp*.5))*cf*c0, sl=sin(dl*.5),v=2.*sl*sl, cd=cf*c0+sf*s0, w1=cd>.3?df*df/(1.+sqrt(max(0.,1.-df*df))):1.-cd;
 float e=cf*sin(dl),n=df+cf*s0*v,u1=-(w1+cf*c0*v); N_=vec3(e,n,1.+u1); return vec3(e,n,u1)*glo.w+N_*q.z;}
vec2 plano(vec3 l){ float R=glo.w; vec3 c=vec3(l.xy,l.z+R); float m=length(c); float e=c.x/m,n=c.y/m,u=c.z/m,sf=clamp(n*glo.y+u*glo.x,-.99999,.99999),a=(l.y*glo.y+l.z*glo.x)/R; if(abs(m/R-1.)>1e-4||l.z<-.2*R) a=sf-glo.x;
 float x=clamp(a/(1.-sf*glo.x),-.999999,.999999),dp=abs(x)<.05?x*(1.+x*x/3.):.5*log((1.+x)/(1.-x)); return vec2(atan(e,u*glo.y-n*glo.x),dp)/glo.z;}
float visto(vec3 P){return dot(N_,normalize(ojo-P));}
 uniform sampler2D cA,cB,cC,m0,m1,m2; uniform vec4 uA,uB,uC,mk; uniform float wA,dim,desat,nite; uniform int G,ng; uniform vec4 tint[12]; uniform float lifts[12], glow[12], luz[12], noche; uniform sampler2D campo; uniform vec2 kfoc; uniform vec3 eye; uniform float haze; uniform vec4 gq,capa;
uniform float solido,tie,hielo,mar0,exo,klst,kalt,t0,brisa; uniform float lnoc,nev,cota; uniform sampler2D tlst; uniform vec4 blst;
vec3 rampa(float c){vec3 r=mix(vec3(.10,.16,.52),vec3(.14,.42,.86),smoothstep(-40.,-16.,c)); r=mix(r,vec3(.46,.76,.97),smoothstep(-16.,2.,c)); r=mix(r,vec3(.80,.90,.93),smoothstep(2.,14.,c)); r=mix(r,vec3(.95,.88,.68),smoothstep(14.,28.,c)); r=mix(r,vec3(.98,.62,.22),smoothstep(26.,36.,c)); r=mix(r,vec3(.92,.33,.10),smoothstep(35.,44.,c)); return mix(r,vec3(.56,.06,.06),smoothstep(44.,56.,c));} uniform sampler2D trui,tpc,tic,tph,tih; uniform vec4 rec,ivi,iv2,corte; uniform float pas; uniform vec4 bul[3],btin[3]; uniform vec3 aireC;
vec2 mundo(vec2 q){return vec2(gq.x+q.x*gq.z,gq.y-q.y*gq.z);}
float hh(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);} float ru(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}
float viejo=0.;
vec4 antigua(vec4 t,vec2 q,float l){vec2 m=mundo(q),e=(m-rec.xy)*rec.zw; if(e.x>0.&&e.y>0.&&e.x<1.&&e.y<1.){float w=pas*texture(tph,e).g; t=mix(t,l<0.?texture(tpc,e):textureLod(tpc,e,l),w); viejo=max(viejo,w);}
 vec2 v=(m-ivi.xy)*ivi.z; v=vec2(v.x*iv2.z-v.y*iv2.w,v.x*iv2.w+v.y*iv2.z)+iv2.xy; vec2 g=(v-rec.xy)*rec.zw; if(g.x>0.&&g.y>0.&&g.x<1.&&g.y<1.){float w=texture(tih,g).g*ivi.w; t=mix(t,l<0.?texture(tic,g):textureLod(tic,g,l),w); viejo=max(viejo,w);} return t;}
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
float marca(vec2 q){vec2 v=(mundo(q)-ivi.xy)*ivi.z; v=vec2(v.x*iv2.z-v.y*iv2.w,v.x*iv2.w+v.y*iv2.z)+iv2.xy; vec2 g=(v-rec.xy)*rec.zw; return g.x>0.&&g.y>0.&&g.x<1.&&g.y<1.?texture(tih,g).b:0.;}
float nubes(vec2 q){vec2 m=mundo(q); float y=3.14159265*(1.-2.*m.y); vec2 e=vec2(m.x+tie*.00022,.5-asin(tanh(y))/3.14159265); float c=texture(tnub,e).r; vec2 n=m*vec2(900.,900.); c+=(ru(n+tie*.05)*.6+ru(n*2.7)*.4-.5)*.34*smoothstep(.05,.4,c); vec2 de=(m-vec2(.2264,.4447))/vec2(.040,.040); return smoothstep(.14,.95,c)*(1.-.92*exp(-dot(de,de)));}
void main(){ p=redondo>.5?plano(P-normalize(vec3(P.xy,P.z+glo.w))*z):p0;
 if(losa>0.&&marca(p)<.5) discard;
 vec2 u=p*mk.zw+mk.xy; if(corte.w>0.&&dot(p-corte.xy,vec2(cos(corte.z),-sin(corte.z)))>0.) discard;
#if GP>=0
 if(mval(GP,u,0.)<.5) discard;
#endif

 vec2 a=p*vec2(uA.z,-uA.w)+uA.xy,b=p*vec2(uB.z,-uB.w)+uB.xy,c=p*vec2(uC.z,-uC.w)+uC.xy; float ib=ins(b); vec4 t=vec4(0.); if(ib<1.) t=texture(cC,c); t=mix(t,texture(cB,b),ib); t=mix(t,texture(cA,a),ins(a)*wA); vec4 t_=t; if(pas>0.||ivi.w>0.) t=antigua(t,p,-1.); if(losa>0.){vec2 v=(mundo(p)-ivi.xy)*ivi.z; v=vec2(v.x*iv2.z-v.y*iv2.w,v.x*iv2.w+v.y*iv2.z)+iv2.xy; t=texture(tic,(v-rec.xy)*rec.zw); viejo=1.;}
 float any=0.;
 vec3 k=t.rgb; {vec3 g=textureLod(cC,c,3.2).rgb; if(ib>=1.) g=mix(textureLod(cB,b,4.2).rgb,textureLod(cA,a,5.2).rgb,ins(a)*wA); if(pas>0.||ivi.w>0.) g=antigua(vec4(g,.5),p,4.).rgb; float ar=smoothstep(.36,.62,k.r)*smoothstep(1.08,1.25,k.r/max(k.b,.01)); k=max(k+(k-g)*(.35+.30*ar),0.); k=mix(k,vec3(dot(k,vec3(.3,.55,.15))),.14*ar)*(1.-.17*ar);} float s=t.a*2.; float sh=1.; vec3 ad=vec3(0.); vec3 tn=vec3(1.); float tk=0.,bajo=0.,lz=0.;
//GRUPOS
 {{float gx=clamp((k.g-max(k.r,k.b))*3.2,0.,1.); k=mix(k,vec3(dot(k,vec3(.34,.5,.16)))*vec3(1.02,1.04,.86),.42*gx);} float som=0.,z_=z; for(int i=0;i<3;i++){vec2 d=(p-bul[i].xy)/bul[i].z; z_-=bul[i].w*exp(-dot(d,d));} vec2 D=normalize(vec2(-.72,.69)); float ji=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*.5; for(int j=1;j<13;j++){float e=.0014*pow(float(j)+ji,1.62); vec2 pp=p+D*e,uu=pp*vec2(uB.z,-uB.w)+uB.xy; som=max(som,smoothstep(-.10-e*1.2,.30+e*2.2,((texture(hB,uu).r-h0)*kz-z_-e*.52)/e)*smoothstep(0.,.0022,(texture(hB,uu).r-h0)*kz-z_));} sh*=1.-.64*max(0.,1.-5.*viejo)*som*smoothstep(62.,57.,abs(degrees(atan(sinh(3.14159265*(1.-2.*(gq.y-p.y*gq.z)))))));}
 if(tn.r>tn.b) tk*=1.-.8*smoothstep(.05,.13,t.b-1.3*t.r); float l=dot(k,vec3(.3,.55,.15)); float off=1.-any; k=mix(k,vec3(l),desat*off); k*=mix(1.,dim,off); k=mix(k,k*(.60+tn*.40)*1.02,min(1.,tk*1.15)); {float lk=dot(k,vec3(.3,.55,.15)); k=mix(k,tn*(.12+1.02*pow(lk,.68)),min(1.,tk*1.7)*solido);} vec3 alb=k*mix(1.,s,.35); float lu=s*sh; k*=lu*mix(vec3(.84,.97,1.18),vec3(1.06,1.01,.92),smoothstep(.30,1.15,lu));   // sombra fría, luz cálida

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
 if(exo<.5){
 float bd=capa.x*exp(-pow((la-23.44)/.55,2.))*.9+capa.y*banda(la,-28.,7.5); float lb=1.-.80*smoothstep(.12,.50,dot(k,vec3(.3,.55,.15))); k=k*(1.+.40*bd*lb)+vec3(.27,.140,.032)*bd*lb;
 k=k*(1.+capa.z*exp(-la*la/70.)*.35)+vec3(.46,.15,.025)*capa.z*exp(-la*la/55.)*.62;
 float cst=mix(-71.3,-81.,smoothstep(-20.,-4.,la)); cst=mix(cst,-75.,smoothstep(-30.,-46.,la)); k+=vec3(.01,.10,.17)*capa.w*agua*smoothstep(8.,0.,abs(lo-cst+3.))*smoothstep(-52.,-38.,la)*smoothstep(-2.,-10.,la);
 k=mix(vec3(.30,.36,.42),k,smoothstep(83.,75.,la)*smoothstep(-83.,-72.,la)*1.);}

 for(int i=0;i<3;i++){if(btin[i].w<=0.) continue; vec2 q=(p-bul[i].xy)/(bul[i].z*1.15); float g=exp(-dot(q,q)),lq=dot(k,vec3(.3,.55,.15)); k=mix(k,btin[i].rgb*(lq*1.15+.05),min(.85,g*btin[i].w*.62))+btin[i].rgb*g*btin[i].w*(.05+.16*lq);}
 if(mar0>0.){float lq=dot(k,vec3(.3,.55,.15)); vec2 m=mundo(p)*2600.; float on=ru(m+vec2(tie*.5,tie*.3))*.6+ru(m*2.3-vec2(tie*.6,0.))*.4; k=mix(k,vec3(.05,.27,.40)*(.35+1.5*lq)+vec3(.10,.28,.33)*smoothstep(.55,.9,on)*.45,mar0);}
 if(nev>0.){float hm=texture(hB,b).r; vec2 m=mundo(p)*40000.; float r=ru(m)*.5+ru(m*2.7)*.3+ru(m*7.1)*.2; float q=dot(k,vec3(.3,.55,.15)); k=mix(k,vec3(.90,.95,1.)*min(1.12,.24+.92*lu)*(.86+.28*q),nev*.94*smoothstep(cota-60.,cota+330.,hm+(r-.5)*520.));}      // nieve recién caída por encima de una cota
 if(klst>0.||kalt>0.){float q=dot(k,vec3(.3,.55,.15)),lz=min(1.35,.20+.92*lu); vec2 m=(mundo(p)-blst.xy)*blst.zw; vec4 w4=texture(tlst,m); vec2 w=mix(w4.rg,vec2(w4.b*1.6+3.6,w4.a),lnoc); float en=m.x>0.&&m.y>0.&&m.x<1.&&m.y<1.?w.g:0.;
  float h_=mix(texture(hB,b).r,0.,0.); if(klst>0.) k=mix(k,rampa(w.r)*lz*(.72+.5*q)*(1.-.30*lnoc),klst*en*.86); if(kalt>0.) k=mix(k,rampa(t0-6.5*h_/1000.)*lz*(.70+.55*q),kalt*.80*(1.-agua));}
#if GP<0
 if(gq.z<.05){float cer=(1.-smoothstep(.0012,.010,gq.z))*(1.-.85*max(klst,kalt)), fin_=1.-smoothstep(.25,1.1,exp2(lB)/(uB.z*float(textureSize(cB,0).x))*gq.z*220000.*1.4); vec3 Lz=normalize(vec3(-.55,.53,.62)),Vv=normalize(ojo-P),Hz=normalize(Lz+Vv); float ee=.0016; vec2 gr=vec2(alto(p+vec2(ee,0.))-alto(p-vec2(ee,0.)),alto(p+vec2(0.,ee))-alto(p-vec2(0.,ee)))*kz/(2.*ee);
  float hm=texture(hB,b).r,nq=nev>0.?nev*smoothstep(cota-60.,cota+330.,hm+(texture(trui,mundo(p)*625.).a-.5)*400.):0.; vec2 md=mundo(p)*220000.; vec4 dt=texture(trui,md/64.); float d1=dt.r; d1=mix(.5,d1,fin_); vec2 mi=(dt.gb-.5)*2.*fin_*cer*(1.-agua);
  vec3 Nz=normalize(vec3(-gr*.95+mi*mix(.55,.22,nq),1.)); float nl=max(dot(Nz,Lz),0.),nh=max(dot(Nz,Hz),0.),vh=max(dot(Vv,Hz),0.),F=pow(1.-vh,5.),so_=mix(1.,sh,.9);
  k*=1.+(d1-.5)*.34*cer*(1.-agua)*(1.-nq)+dot(mi,vec2(-.7,.7))*.55*cer*(1.-nq);
  float ro=mix(.62,.42,nq); float q4=ro*ro*ro*ro,D_=q4/(3.14159*pow(nh*nh*(q4-1.)+1.,2.)); k+=vec3(1.05,1.,.90)*D_*(mix(.03,.05,nq)+F*.5)*nl*so_*cer*(1.-agua)*(1.-klst)*.55;
  if(nq>.01){float wr=clamp((dot(Nz,Lz)+.35)/1.35,0.,1.); vec3 ni=vec3(1.10,1.06,.99)*wr*mix(.42,1.,sh)+vec3(.22,.33,.50)*(1.-.55*wr)*.62; k=mix(k,ni*(.94+.12*d1),nq*.62*cer); vec2 ce=mundo(p)*1.5e6,ci=floor(ce); float gl=step(.972,hh(ci))*smoothstep(.5,.12,length(fract(ce)-.5))*pow(max(0.,sin(hh(ci+7.)*40.+tie*(1.2+2.*hh(ci+3.))+dot(Vv.xy,vec2(60.,40.)))),6.); k+=vec3(1.7,1.9,2.2)*gl*nq*nl*so_*cer;}
  if(agua>.01){vec2 w=mundo(p)*470.; vec2 on=(texture(trui,w+tie*.0009).gb+texture(trui,w*1.7-tie*.0008).gb-1.)*.10; vec3 Na=normalize(vec3(on,1.)); float nw=max(dot(Na,Hz),0.),q5=.0081,Dw=q5/(3.14159*pow(nw*nw*(q5-1.)+1.,2.)),Fw=.02+.98*pow(1.-max(dot(Na,Vv),0.),5.); float cg=smoothstep(.05,.006,gq.z)*agua; k+=(vec3(1.,.93,.80)*min(Dw,1.5)*.07+vec3(.30,.48,.70)*Fw*.55)*cg*smoothstep(.80,.40,Vv.z);}}
#endif
 if(hielo>0.){float lm=dot(t_.rgb,vec3(.333)); float nv=smoothstep(.42,.62,lm)*smoothstep(1.35,1.12,t_.r/max(t_.b,.01)); vec2 m=mundo(p)*9000.; float r=ru(m*vec2(1.,.8)+vec2(0.,-tie*1.3))*.55+ru(m*2.6+vec2(0.,-tie*2.4))*.45; k+=vec3(.10,.42,.62)*nv*hielo*(.10+.75*smoothstep(.45,.80,r));}
 if(somb>0.&&losa<=0.){float q=0.; for(int i=0;i<9;i++) q+=marca(p+vec2(-solL.x,-solL.y)*somb*(.25+.95*float(i)/8.)+vec2(sin(float(i)*2.4),cos(float(i)*2.4))*somb*.16); k*=1.-.62*smoothstep(0.,.8,q/9.);}
 vec3 Nn=normalize(vec3(P.xy,P.z+glo.w)),V=normalize(ojo-P); float nv=max(dot(Nn,V),0.); float glb=smoothstep(.02,.16,glo.z/6.2832);
 if(agua>0.&&exo<.5){vec3 h=normalize(V+solL); k+=vec3(.20,.27,.34)*pow(max(dot(Nn,h),0.),42.)*agua*.40*glb;}
 if(nube>.003&&losa<=0.){float so=nubes(p-solL.xy*.010/max(glo.z*2.,.6)*1.6); k*=1.-.50*so*nube; vec2 pr=(V.xy/max(V.z,.35))*.0035/max(glo.z*.5,.3); float c=nubes(p-pr); k=mix(k,vec3(.88,.92,.97)*(.72+.38*max(dot(Nn,solL),0.)),c*nube*1.1);}
 float luzd=smoothstep(-.22,.62,dot(Nn,solL)),l0=smoothstep(-.22,.62,solL.z); k*=mix(1.,.035+.965*luzd/l0,.25+.75*glb);
 float d=length(P-eye)-length(eye); k=mix(k,aireC*(.25+.75*luzd),1.-exp(-max(d,0.)*haze*(1.+.9*max(d,0.))/(1.+2.5*glb))); float fr=pow(1.-nv,mix(5.,3.2,glb)); k=mix(k,(exo>.5?vec3(.72,.44,.26):mix(vec3(.33,.55,.86),vec3(.52,.78,.98),smoothstep(.55,.97,fr)))*(.10+.95*luzd),min(.92,fr*mix(.95,.90,glb))); if(!(k.r+k.g+k.b<60.)) k=clamp(textureLod(cC,c,1.).rgb,0.,1.)*.7; o=vec4(max(k,0.),1.);}
"""
TER_G = """{

#if GP>=0 && I_!=GP
{float o_=mval(I_,u,0.); 
 tn=mix(tn,tint[I_].rgb,o_*glow[I_]*.62/(glow[I_]*.62+tk+1e-5)); tk=max(tk,o_*glow[I_]*.62);}
#else
 
#if GP>=0
 float m=1.;
#else
 float m=mval(I_,u,0.);
#endif
 float b3=mval(I_,u,3.5),b5=mval(I_,u,5.); 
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
WALL_V = COMMON + "in vec3 q; uniform vec3 org; uniform float lift; out float s; out vec2 p; out vec3 P; out vec2 gd; void main(){p=(q.xy+org.xy)*org.z*vec2(1.,-1.); s=q.z; gd=q.xy*360.; P=vec3(p,alt(p)+lift*(q.z*1.03-.03)); gl_Position=vp*vec4(esf(P),1.);}"
WALL_F = """
#version 330
uniform vec3 aireC; uniform float noche; in float s; in vec2 p,gd; in vec3 P; out vec4 o; uniform vec4 col; uniform float glow,lift,haze; uniform vec3 eye;
void main(){vec2 e=normalize(abs(dFdx(p))+abs(dFdy(p))+1e-9); vec3 k=mix(vec3(.050,.040,.032),vec3(.30,.225,.155),pow(s,1.3))*(.66+.34*e.x); k+=col.rgb*glow*.10*pow(s,8.); k*=1.-.6*noche;
 float d=length(P-eye)-length(eye); k=mix(k,aireC,1.-exp(-max(d,0.)*haze*(1.+.9*max(d,0.)))); o=vec4(k,1.);}
"""
LINE_V = COMMON + """in vec4 q; in vec2 d; uniform vec3 org; uniform float lift,wpx; uniform vec2 res; out vec2 e; out float dd; out float len; out vec2 pp; uniform float cap;
void main(){int i=gl_VertexID; float en=float(i&1), sd=float((i>>1)&1)*2.-1.; vec2 a=(q.xy+org.xy)*org.z*vec2(1.,-1.),b=(q.zw+org.xy)*org.z*vec2(1.,-1.); vec3 Pa=esf(vec3(a,alt(a)+lift)); float va=visto(Pa); vec4 A=vp*vec4(Pa,1.),B=vp*vec4(esf(vec3(b,alt(b)+lift)),1.);
 if(A.w<.02||B.w<.02){gl_Position=vec4(9.);return;} vec2 sa=A.xy/A.w*res*.5,sb=B.xy/B.w*res*.5; vec2 v=sb-sa; float L=max(length(v),1e-4); v/=L; vec2 n=vec2(-v.y,v.x); float h=wpx*.5+1.; vec2 s=mix(sa,sb,en)+n*sd*h+v*(en*2.-1.)*h*cap; vec4 P=mix(A,B,en);
 e=vec2((en*2.-1.)*h*cap+en*L, sd*h); len=L; dd=mix(d.x,d.y,en); pp=mix(a,b,en); gl_Position=vec4(s/(res*.5)*P.w,P.z-.0005*P.w,P.w);}"""
LINE_F = """
#version 330
in vec2 e; in float dd; in float len; in vec2 pp; out vec4 o; uniform sampler2D m0,m1,m2; uniform vec4 al0,al1,al2,mk; uniform float tapa; uniform vec4 col; uniform float wpx,cap; uniform vec4 dash; uniform vec2 rng;
void main(){float x=cap>0.?max(max(-e.x,e.x-len),0.):0.; float r=length(vec2(x,e.y)); float a=clamp(wpx*.5+.5-r,0.,1.); if(dd<rng.x||dd>rng.y) discard; if(dash.x>0.){float f=mod(dd-dash.z,dash.x)/dash.x; float w=fwidth(dd)/dash.x; a*=smoothstep(0.,w*1.5+1e-4,f)*smoothstep(dash.y+w*1.5,dash.y,f);} if(tapa>0.){vec2 u=pp*mk.zw+mk.xy; float h=0.; for(int i=-1;i<2;i++) for(int j=-1;j<2;j++){vec2 q=u+vec2(i,j)*tapa*mk.zw; h=max(h,dot(textureLod(m0,q,1.),al0)+dot(textureLod(m1,q,1.),al1)+dot(textureLod(m2,q,1.),al2));} a*=1.-smoothstep(.02,.30,h);} if(a<.004) discard; o=vec4(col.rgb,col.a*a);}
"""
SPR_V = COMMON + """uniform vec2 anc,siz,pivot; uniform float lift,rot; uniform int mode; uniform vec2 res,right; out vec2 u;
void main(){vec2 c=vec2(gl_VertexID&1,(gl_VertexID>>1)&1); u=vec2(c.x,1.-c.y); vec2 d=(c-pivot)*siz; float cs=cos(rot),sn=sin(rot); d=vec2(d.x*cs-d.y*sn,d.x*sn+d.y*cs);
 if(mode==0){vec2 p=anc+right*d.x+vec2(-right.y,right.x)*d.y; gl_Position=vp*vec4(esf(vec3(p,alt(anc)+lift)),1.);} else if(mode==1){vec4 P=vp*vec4(esf(vec3(anc,alt(anc)+lift)),1.); gl_Position=vec4(P.xy/P.w+d/(res*.5),0.,1.);} else gl_Position=vec4(anc/(res*.5)-1.+d/(res*.5),0.,1.);}"""
SPR_F = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform vec4 col; uniform vec2 wipe; void main(){vec4 t=texture(tx,u,-.4); o=vec4(t.rgb*col.rgb,t.a*col.a*smoothstep(wipe.x+.04,wipe.x-.0001,u.x));}"
MASK_V = "#version 330\nin vec2 q; uniform vec3 org; uniform vec4 mk; void main(){vec2 p=(q+org.xy)*org.z*vec2(1.,-1.); gl_Position=vec4((p*mk.zw+mk.xy)*2.-1.,0.,1.);}"
MASK_F = "#version 330\nlayout(location=0) out vec4 a; layout(location=1) out vec4 b; layout(location=2) out vec4 c; uniform vec4 ca,cb,cc; void main(){a=ca;b=cb;c=cc;}"
AIR_V = "#version 330\nin vec3 pos,sig; in vec4 col; in vec2 lado; uniform mat4 vp; uniform vec2 res; uniform float w; out vec4 c; out float l; void main(){vec4 A=vp*vec4(pos,1.),B=vp*vec4(sig,1.); vec2 d=(B.xy/B.w-A.xy/A.w)*res; d=length(d)>1e-4?normalize(d):vec2(1.,0.); A.xy+=vec2(-d.y,d.x)*lado.x*lado.y*w/res*A.w; gl_Position=A; c=col; l=lado.x;}"
AIR_F = "#version 330\nin vec4 c; in float l; out vec4 o; uniform float em; void main(){float q=max(1.-l*l,0.); o=vec4(clamp(c.rgb,0.,1.)*em*(.75+.9*pow(q,5.)),clamp(c.a*pow(q,2.),0.,1.));}"
NUB_V = "#version 330\nin vec3 cen; in vec4 dat; in vec2 esq; uniform mat4 vp; uniform vec2 pr; out vec2 u; out vec3 t; void main(){u=esq; gl_Position=vp*vec4(cen,1.); gl_Position.xy+=esq*pr*dat.x*vec2(1.,.62); t=dat.yzw;}"
NUB_F = """
#version 330
in vec2 u; in vec3 t; out vec4 o; float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
uniform vec3 tinte; float fb(vec2 p){return n(p)*.44+n(p*2.03+7.)*.26+n(p*4.1+3.)*.16+n(p*8.3)*.09+n(p*16.7)*.05;}
void main(){float r=length(u)*2.; vec2 p=(u+.5)*3.2+t.z*37.; p+=.55*vec2(n(p*1.3+11.),n(p*1.3+29.)); float f=fb(p); float d=smoothstep(.22,.92,f*1.35+.40-r*.98)*smoothstep(1.,.72,r); vec2 q=p+vec2(-.22,.30); float lz=f-fb(q); o=vec4(tinte*t.y*clamp(.74+.30*u.y+1.7*lz,.42,1.08),d*t.x);}
"""
TAP_V = "#version 330\nin vec3 pos; in vec2 uv; uniform mat4 vp; out vec2 u; void main(){u=uv; gl_Position=vp*vec4(pos,1.);}"
TAP_F = "#version 330\nin vec2 u; out vec4 o; uniform float a; void main(){vec2 d=u*2.-1.; float q=dot(d*d,vec2(1.)); o=vec4(1.,.80,.50,a*.34*exp(-2.6*q)*smoothstep(1.,.55,max(abs(d.x),abs(d.y))));}"
CIELO_F = """
#version 330
in vec2 u; out vec4 o; uniform mat3 rayo; uniform vec3 ojo,solL; uniform vec4 glo; uniform float exo,baja; float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void main(){vec3 d=normalize(rayo*vec3(u*2.-1.,1.)); float R=glo.w; vec3 c=vec3(ojo.xy,ojo.z+R); float t=max(-dot(c,d),0.); vec3 q=c+d*t; float R0=R-baja; float a=max((length(q)-R0)/R,0.); vec3 n=normalize(q); float dia=smoothstep(-.35,.55,dot(n,solL));
 float g=exp(-a/.0055)*.95+exp(-a/.019)*.42+exp(-a/.060)*.10; vec3 az=exo>.5?mix(vec3(.62,.34,.19),vec3(.30,.16,.12),smoothstep(0.,.03,a))*.55:mix(vec3(.42,.70,1.),vec3(.07,.24,.72),smoothstep(0.,.022,a)); float b=dot(c,d); if(b<0.) g*=smoothstep(R0*.990,R0*.996,length(q)); o=vec4(vec3(.0045,.0065,.014)+az*g*dia,1.);}
"""
BLOQ_V = COMMON + "in vec4 q; in vec2 nn; uniform float alto_; out vec3 P; out vec4 w; void main(){float z=mix(-h0*kz,alto_+max(alt(q.xy),-h0*kz)*0.-h0*kz*1.,q.z); P=esf(vec3(q.xy,z)); w=vec4(q.w,q.z,nn); gl_Position=vp*vec4(P,1.);}"
BLOQ_F = """
#version 330
in vec3 P; in vec4 w; out vec4 o; uniform vec3 solL,ojo; uniform vec4 glo; float h(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);} float n(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){float x=w.x*900.,y=w.y; float e=n(vec2(x*.25,y*7.+n(vec2(x*.12,3.))*2.))*.6+n(vec2(x*1.3,y*15.))*.4; vec3 k=mix(vec3(.115,.078,.058),vec3(.40,.285,.20),e); k*=.75+.5*n(vec2(x*3.,y*3.)); k=mix(k,vec3(.52,.42,.29),smoothstep(.90,.97,y)*.7); float l=max(dot(normalize(vec3(w.zw,.25)),solL),0.); k*=(.30+1.05*l)*mix(.45,1.,smoothstep(0.,.45,y)); o=vec4(k,1.);}
"""
def trocea(q):
    """triángulos de un polígono; si un vértice degenerado lo impide, se limpia y se reintenta"""
    for f in (lambda q: q, lambda q: q.buffer(2e-7).buffer(-2e-7), lambda q: q.simplify(1e-6).buffer(1e-6), lambda q: q.simplify(5e-6).buffer(2e-6)):
        try: return [t for y in getattr(f(q), "geoms", [f(q)]) if y.geom_type == "Polygon" for t in shapely.constrained_delaunay_triangles(y).geoms]
        except shapely.errors.GEOSException: pass
    return []
Z4 = "vec4(0.,0.,1.,0.)"
def fija(src, ap):
    """apaga de raíz los efectos que no se usan: el compilador quita su cálculo y la imagen no cambia"""
    for a, b in [("uniform float solido,tie,hielo,mar0,exo,klst,kalt,t0,brisa;", "uniform float solido,tie,t0; " + "".join(f"uniform float {q}; " if q not in ap else f"const float {q}=0.; " for q in ("hielo", "klst", "kalt", "nev")) + "const float mar0=0.,exo=0.,brisa=0.;"), ("uniform float lnoc,nev,cota;", "uniform float lnoc,cota;"),
                 ("uniform vec4 rec,ivi,iv2,corte; uniform float pas; uniform vec4 bul[3],btin[3];", f"uniform vec4 rec; const vec4 ivi={Z4},iv2={Z4},corte=vec4(0.); const float pas=0.;"), ("uniform float nube,losa,somb,redondo;", ("const float nube=0.; " if "nube" in ap else "uniform float nube; ") + "const float losa=0.,somb=0.; uniform float redondo;"),
                 ("uniform vec4 gqv,rec,ivi,iv2; uniform float pas;", f"uniform vec4 gqv,rec; const vec4 ivi={Z4},iv2={Z4}; const float pas=0.;"), ("uniform vec4 bul[3];", "")]: src = src.replace(a, b)
    return re.sub(r"for\(int i=0;i<3;i\+\+\)\{(?:if\((?:bul|btin)\[i\][^{}]*?\)(?:\{[^{}]*\}| continue;[^{}]*)|vec2 d=\(p-bul[^{}]*)\}", "", src)
def liso_alt(h):
    """quita los escalones de las alturas guardadas en 16 bits (1 a 4 m): cada punto se suaviza solo dentro de su propio error de redondeo"""
    q = np.where(np.abs(h) < 1, .001, np.spacing(np.abs(h).astype(np.float16)).astype(np.float32)) * .5; o = h.astype(np.float32); g = o
    for k in (5., 2.5, 1.2): g = np.clip(cv2.GaussianBlur(g, (0, 0), k), o - q, o + q)
    return g
GEO_F = TER_F[:TER_F.index(" uniform sampler2D cA,cB,cC")].replace("//DEFS", "") + "void main(){ o=vec4(redondo>.5?plano(P-normalize(vec3(P.xy,P.z+glo.w))*z):p0,z,1.);}"
# relieve de cerca, sin malla: cada píxel sigue su rayo hasta tocar el terreno. El punto hallado solo depende del mapa, así que las laderas no pueden ondular al mover la cámara
RAYO_F = COMMON + """in vec2 u; out vec4 o; uniform mat3 rayo; uniform float zmax,zmin,pix; uniform sampler2D gru; const float margen=MARGEN;
float zz(vec3 l){float R=glo.w; return (2.*R*l.z+dot(l,l))/(length(vec3(l.xy,l.z+R))+R);}
float F(vec3 d,float t){vec3 l=ojo+d*t; celda=t*pix; return zz(l)-alt(plano(l));}
void main(){ vec3 d=normalize(rayo*vec3(u*2.-1.,1.)); float R=glo.w,b=dot(ojo,d)+R*d.z,c=2.*R*ojo.z+dot(ojo,ojo),D=b*b-(c-zmax*(2.*R+zmax)); if(D<=0.){ if(margen>0.){o=vec4(0.); return;} discard; }
 float q=sqrt(D),t0=max(-b-q,.02),t1=-b+q,Di=b*b-(c-zmin*(2.*R+zmin)); if(t1<=t0){ if(margen>0.){o=vec4(0.); return;} discard; } if(Di>0.&&-b-sqrt(Di)>0.) t1=min(t1,-b-sqrt(Di)+1e-3);
 if(margen<=0.){ivec2 I=ivec2(gl_FragCoord.xy)/8,M=textureSize(gru,0)-1; float m=1e9; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++) m=min(m,texelFetch(gru,clamp(I+ivec2(x,y),ivec2(0),M),0).r); t0=max(t0,m); if(t0>=t1) discard;}
 float t=t0,f=F(d,t)-margen*t*pix,a=t,fa=f; bool ok=f<=0.; vec3 n=vec3(0.);
 for(int i=0;i<PASOS&&!ok;i++){ a=t; fa=f; n=normalize(vec3(ojo.xy+d.xy*t,ojo.z+d.z*t+R)); t+=max(f/(max(-dot(n,d),0.)+1.15),t*pix*.75); if(t>t1){t=t1; f=F(d,t)-margen*t*pix; ok=f<=0.; break;} f=F(d,t)-margen*t*pix; ok=f<=0.; }
 if(margen>0.){o=vec4(ok?a:t); return;}
 if(!ok) discard;
 float e=t,fe=f; for(int i=0;i<5;i++){ float m=mix(a,e,clamp(fa/max(fa-fe,1e-9),.08,.92)),fm=F(d,m); if(fm>0.){a=m;fa=fm;}else{e=m;fe=fm;} } t=mix(a,e,clamp(fa/max(fa-fe,1e-9),0.,1.));
 vec3 l=ojo+d*t; o=vec4(plano(l),zz(l),1.); vec4 k=vp*vec4(l,1.); gl_FragDepth=k.z/k.w*.5+.5; }""".replace("PASOS", "400")
CERCA = .03      # ancho de cuadro (en vueltas al mundo) por debajo del cual se usa el rayo
LLENO = "#version 330\nout vec2 u; void main(){u=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.; gl_Position=vec4(u*2.-1.,0.,1.);}"
JUNTA = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx,pr; void main(){vec2 n=vec2(textureSize(tx,0)),e=n/vec2(textureSize(tx,0).xy); vec2 c=u*n; float R=ESC_*.5; vec4 s=vec4(0.); float w=0.,d=1.; ivec2 a=ivec2(floor(c-R-.5)); for(int y=0;y<4;y++) for(int x=0;x<4;x++){ivec2 q=a+ivec2(x,y); vec2 v=max(1.-abs(vec2(q)+.5-c)/(R+.35),0.); float g=v.x*v.y; if(g<=0.) continue; q=clamp(q,ivec2(0),ivec2(n)-1); vec4 t=texelFetch(tx,q,0); s+=vec4(t.rgb,1.)*t.a*g; w+=g; if(t.a>.5) d=min(d,texelFetch(pr,q,0).r);} if(s.a<=0.) discard; o=vec4(s.rgb/s.a,s.a/w); gl_FragDepth=d;}"
SOBRE = 1.5      # muestras por lado de cada píxel del mapa
class Engine:
    def __init__(s, ss_=1.0):
        s.c = c = moderngl.create_context(standalone=True, backend="egl", require=330); s.res = (int(W * ss_), int(H * ss_)); s.paises = {}; s.tri = {}; s.lin = {}; s.txt = {}; s.lev = []; s.org = (0., 0.)
        P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); s.pt, s.pw, s.pl, s.ps, s.pm = None, P(WALL_V, WALL_F), P(LINE_V, LINE_F), P(SPR_V, SPR_F), P(MASK_V, MASK_F); s.pa, s.pn, s.ptp = P(AIR_V, AIR_F), P(NUB_V, NUB_F), P(TAP_V, TAP_F); s.ix = {}; s.pcielo, s.pblo = P("#version 330\nout vec2 u; void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; u=q; gl_Position=vec4(q*2.-1.,0.,1.);}", CIELO_F), P(BLOQ_V, BLOQ_F); s.vcielo = c.vertex_array(s.pcielo, []);
        k = clamp(ss_, .5, 1.); gx, gy = int(720 * k), int(2900 * k); X, Y = np.meshgrid(np.linspace(-1.12, 1.12, gx + 1), np.linspace(-1.22, 1.12, gy + 1)); s.gy = gy; s.gx = gx; vb = c.buffer(np.dstack([X, Y]).astype("f4").tobytes())
        i = np.arange(gx) + np.arange(gy)[:, None] * (gx + 1); ib = np.stack([i, i + 1, i + gx + 1, i + 1, i + gx + 2, i + gx + 1], -1).astype("i4"); s.mb = (vb, c.buffer(ib.tobytes())); s.var = {}
        s.rg = (int(s.res[0] * SOBRE), int(s.res[1] * SOBRE)); s.tg, s.tk, s.dg = c.texture(s.rg, 4, dtype="f4"), c.texture(s.rg, 4, dtype="f2"), c.depth_texture(s.rg); s.dg.compare_func = ""
        for q in (s.tg, s.tk, s.dg): q.filter = moderngl.NEAREST, moderngl.NEAREST; q.repeat_x = q.repeat_y = False
        s.fg, s.fk = c.framebuffer([s.tg], s.dg), c.framebuffer([s.tk]); s.pju = c.program(vertex_shader=LLENO, fragment_shader=JUNTA.replace("ESC_", str(SOBRE))); s.vju = c.vertex_array(s.pju, []); s.msc = c.renderbuffer(s.res, 4, samples=4, dtype="f2"); s.fm = c.framebuffer([s.msc], c.depth_renderbuffer(s.res, samples=4)); s.rt = c.texture(s.res, 4, dtype="f2"); s.dp = c.depth_texture(s.res); s.dp.compare_func = ""; s.dp.filter = moderngl.NEAREST, moderngl.NEAREST; s.rt.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.rt.repeat_x = s.rt.repeat_y = False; s.fr = c.framebuffer([s.rt], s.dp)
        s.sal = (int(W * ss_), int(H * ss_)); s.ot = c.texture(s.sal, 3); s.fo = c.framebuffer([s.ot]); s.ms = (1300, 2100); s.mm = c.framebuffer([c.renderbuffer(s.ms, 4, samples=4) for _ in range(3)]); s.mt = [c.texture(s.ms, 4) for _ in range(3)]; s.mf = c.framebuffer(s.mt); s.mf1 = [c.framebuffer([q]) for q in s.mt]
        for q in s.mt: q.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); q.repeat_x = q.repeat_y = False
        s.vq = c.vertex_array(s.ps, [])
    def terreno(s, G, n, noche, lifts, ap=()):
        """variante del sombreador del mapa con solo lo que pide el fotograma: misma imagen, sin calcular lo que está apagado"""
        k = (G, n, noche, () if G >= 0 else lifts, ap)
        if k not in s.var:
            d = f"#define GP {G}\n#define NM {max(1, -(-n // 4))}\n#define NOCHE {int(noche)}"; q = "".join(f"\n#define I_ {i}\n#define LIFT_ {int(i in lifts)}\n{TER_G}\n#undef I_\n#undef LIFT_\n" for i in range(n))
            f = fija(TER_F, ap).replace("//DEFS", d).replace("//GRUPOS", q); a = "in vec2 p0; in float z; in vec3 P;"; assert a in f; f = f.replace(a, "uniform sampler2D gbu; vec2 p0; float z; vec3 P;"); a = "void main(){ p=redondo>.5?plano(P-normalize(vec3(P.xy,P.z+glo.w))*z):p0;"; assert a in f
            f = f.replace(a, "void main(){ vec4 g_=texelFetch(gbu,ivec2(gl_FragCoord.xy),0); if(g_.w<.5) discard; p0=g_.xy; z=g_.z; P=esf(vec3(p0,z)); p=p0; "
                "ivec2 I0=ivec2(gl_FragCoord.xy),M0=textureSize(gbu,0)-1; vec2 gx_=vec2(1e3),gy_=vec2(1e3); for(int i=-1;i<2;i+=2){vec4 q=texelFetch(gbu,clamp(I0+ivec2(i,0),ivec2(0),M0),0); vec2 e=q.xy-p0; if(q.w>.5&&dot(e,e)>0.&&dot(e,e)<dot(gx_,gx_)) gx_=e; q=texelFetch(gbu,clamp(I0+ivec2(0,i),ivec2(0),M0),0); e=q.xy-p0; if(q.w>.5&&dot(e,e)>0.&&dot(e,e)<dot(gy_,gy_)) gy_=e;} "
                "{float l1=length(gx_),l2=length(gy_); if(l1>1e2) l1=l2; if(l2>1e2) l2=l1; float m=min(max(l1,l2),min(l1,l2)*6.); if(m>1e2) m=1e-3; lA=log2(m*uA.z*float(textureSize(cA,0).x)); lB=log2(m*uB.z*float(textureSize(cB,0).x)); lC=log2(m*uC.z*float(textureSize(cC,0).x));}")      # detalle de textura medido solo dentro de la misma ladera: sin puntos oscuros en los bordes
            n0 = f.count("texture(hB,"); f = f.replace("textureLod(cA,", "tA_(").replace("textureLod(cB,", "tB_(").replace("textureLod(cC,", "tC_(").replace("texture(cA,", "tA_(").replace("texture(cB,", "tB_(").replace("texture(cC,", "tC_(").replace("texture(hB,", "tH_("); a = "vec2 mundo(vec2 q)"; assert a in f and n0
            f = f.replace("uniform sampler2D gbu;", "uniform sampler2D gbu,hA,hC; float lA=0.,lB=0.,lC=0.;").replace(a, "uniform vec3 eA0,eA1,eB0,eB1,eC0,eC1; vec4 em(vec4 q,vec3 g,vec3 o){return vec4(mix(clamp(q.rgb*g+o,0.,1.),q.rgb,smoothstep(.03,.10,q.b-q.r)),q.a);}   // empalme de color entre recortes, solo en tierra\nvec4 tA_(vec2 q){return em(textureLod(cA,q,lA),eA0,eA1);} vec4 tB_(vec2 q){return em(textureLod(cB,q,lB),eB0,eB1);} vec4 tC_(vec2 q){return em(textureLod(cC,q,lC),eC0,eC1);} vec4 tA_(vec2 q,float l){return em(textureLod(cA,q,l),eA0,eA1);} vec4 tB_(vec2 q,float l){return em(textureLod(cB,q,l),eB0,eB1);} vec4 tC_(vec2 q,float l){return em(textureLod(cC,q,l),eC0,eC1);} vec4 tH_(vec2 q){vec4 h=textureLod(hB,q,lB); vec2 k=min(q,1.-q); float m=smoothstep(0.,.03,min(k.x,k.y)); if(m<1.) h=mix(textureLod(hC,(q-uB.xy)/uB.zw*uC.zw+uC.xy,lC),h,m); if(wA<=0.) return h; vec2 e=(q-uB.xy)/uB.zw*uA.zw+uA.xy; k=min(e,1.-e); return mix(h,textureLod(hA,e,lA),smoothstep(0.,.03,min(k.x,k.y))*wA);}\n" + a, 1); p = s.c.program(vertex_shader=LLENO, fragment_shader=f); s.var[k] = p, s.c.vertex_array(p, [])
            if not hasattr(s, "pge"): s.pge = s.c.program(vertex_shader=fija(TER_V, ap), fragment_shader=fija(GEO_F, ap)); s.vge = s.c.vertex_array(s.pge, [(s.mb[0], "2f", "g")], s.mb[1])
        return s.var[k]
    def set(s, p, **k):
        for a, v in k.items():
            if a in p and isinstance(v, list): v = v[:p[a].array_length]; v = v[0] if p[a].array_length == 1 else v
            if a in p: p[a].value = v if not isinstance(v, np.ndarray) else tuple(v.T.astype("f4").ravel())
    # ---------- toma ----------
    def load(s, cam, t0, t1, fuente=None):
        fuente = fuente or geo.level
        for l in s.lev: l["c"].release(); l["h"].release()
        s.lev = []; pl = plan(cam, t0, t1); p = f"{geo.CACHE}/empalme_{ESC}.json"; s.emp = (json.load(open(p)) if os.path.exists(p) else {}).get(f"{t0:.3f}", {}); s.seg = (t0, t1)
        for z, x0, y0, x1, y1 in pl:
            c, h = fuente(z, x0, y0, x1, y1); h = liso_alt(h); N = 256 << z; a = s.c.texture((c.shape[1], c.shape[0]), 4, c.tobytes()); a.build_mipmaps(); a.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); b = s.c.texture((h.shape[1], h.shape[0]), 1, h.tobytes(), dtype="f4", alignment=1); b.build_mipmaps(); b.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            for q in (a, b): q.repeat_x = q.repeat_y = False
            hb = cv2.GaussianBlur(cv2.resize(h.astype(np.float32), (max(8, h.shape[1] // 32), max(8, h.shape[0] // 32)), interpolation=cv2.INTER_AREA), (0, 0), 5); s.lev.append(dict(hf=h, hb=hb, z=z, c=a, h=b, b=(x0 / N, y0 / N, x1 / N, y1 / N)))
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
                v = np.concatenate([np.array(t.exterior.coords)[:3, :2] for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" for t in trocea(q)])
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
    def text(s, st, font="barlow-condensed-latin-600-normal", px=150, track=.0, shadow=.75, pill=None):
        k = (st, font, px, track, pill)
        if k not in s.txt:
            f = ImageFont.truetype(f"{HERE}/../public/fonts/{font}.ttf", px); m = int(px * .35); wd = [f.getlength(c) + track * px for c in st]; asc, desc = f.getmetrics(); w = int(sum(wd) - track * px) + 2 * m; h = asc + desc + 2 * m; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
            if track: 
                x = m
                for c, q in zip(st, wd): d.text((x, m), c, 255, f); x += q
            else: d.text((m, m), st, 255, f)
            a = np.asarray(im, np.float32) / 255; b = cv2.GaussianBlur(a, (0, 0), px * .085) * 1.5 + cv2.GaussianBlur(a, (0, 0), px * .02) * .6; b = np.clip(b, 0, 1) * shadow; al = a + b * (1 - a)
            if pill:     # píldora oscura con filo de color, para que el rótulo se lea sobre la nieve
                q = 3; R = Image.new("L", (w * q, h * q), 0); g = Image.new("L", (w * q, h * q), 0); u = int(px * .10) * q; cap = asc * .5 + m + desc * .42; e = px * .56; x0, y0, x1, y1 = u, int((cap - e) * q), w * q - u, int((cap + e) * q); rr = (y1 - y0) // 2; ImageDraw.Draw(R).rounded_rectangle((x0, y0, x1, y1), rr, fill=255); ImageDraw.Draw(g).rounded_rectangle((x0, y0, x1, y1), rr, outline=255, width=max(3, int(px * .030 * q)))
                R, g = (np.asarray(i.resize((w, h), Image.LANCZOS), np.float32) / 255 for i in (R, g)); so = cv2.GaussianBlur(R, (0, 0), px * .07) * .45; f0 = np.array([.022, .034, .060], np.float32); c_ = np.ones((h, w, 3), np.float32) * f0; c_ = c_ * (1 - g[..., None] * .8) + g[..., None] * .8 * np.array([1., .80, .42], np.float32); c_ = c_ * (1 - a[..., None]) + a[..., None]; al = np.maximum(np.maximum(R * .90, a), np.maximum(g * .9, so)); s.txt[k] = s.tex(np.dstack([c_, al]), (w, h), (h - 2 * m) / h); return s.txt[k]
            s.txt[k] = s.tex(np.dstack([np.repeat((a / np.maximum(al, 1e-4))[..., None], 3, 2), al]), (w, h), (h - 2 * m) / h)
        return s.txt[k]
    def tex(s, a, wh, extra=1):
        a = (np.clip(a, 0, 1) * 255).astype("u1"); t = s.c.texture((a.shape[1], a.shape[0]), 4, a.tobytes()); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; return t, wh, extra
    def img(s, key, make):
        if key not in s.txt: im = make(); s.txt[key] = s.tex(np.asarray(im.convert("RGBA"), np.float32) / 255, im.size)
        return s.txt[key]
    # ---------- fotograma ----------
    def suelo(s, v):
        """altura media del terreno en el centro de la cámara: el cero vertical del fotograma"""
        return v.cam.alt(v.t)
    def altura(s, x, y):
        """altura en metros de un punto mercator, del nivel más fino que lo contiene"""
        for l in reversed(s.lev):
            b, q = l["b"], l["hf"]
            if b[0] < x < b[2] and b[1] < y < b[3]: return float(q[int((y - b[1]) / (b[3] - b[1]) * q.shape[0]), int((x - b[0]) / (b[2] - b[0]) * q.shape[1])])
        return 0.
    def frame(s, v, fr, t, v2=None):
        """v2 = cámara al cerrar el obturador: el mapa deja el rastro real de su movimiento"""
        c = s.c; z = v.zc; L = {l["z"]: l for l in s.lev}; f0 = math.floor(z); far = s.lev[0]; B = L.get(f0) or (far if f0 < far["z"] else s.lev[-1]); A = L.get(f0 + 1) or B; wa = z - f0
        def u(l): b = l["b"]; return ((v.x - b[0]) / (b[2] - b[0]), (v.y - b[1]) / (b[3] - b[1]), v.w / (b[2] - b[0]), v.w / (b[3] - b[1]))
        for i, (l, n) in enumerate(((A, "A"), (B, "B"), (far, "C"))): l["c"].use(i); l["h"].use(3 + i)
        cm = dict(h0=s.suelo(v), uA=u(A), uB=u(B), uC=u(far), wA=wa, kz=v.kz, vp=v.vp, glo=v.glo, ojo=tuple(v.eye)); sL = v.sol; B3 = (fr.bultos + [None] * 3)[:3]; cen = lambda b: ((float(geo.mx(b[0])) - v.x) / v.w, -(float(geo.my(b[1])) - v.y) / v.w)
        cm.update(bul=[(*cen(b), b[2] / 360 / v.w, b[3] * v.kz) if b else (0., 0., 1., 0.) for b in B3], tph=12, tih=13, gqv=(v.x, v.y, v.w, 0.), pas=fr.pas, aireC=(.42, .27, .17) if s.exo else (.17, .27, .39)); s.previo(); cm.update(s.india(fr)); btin = [(*b[4], b[5]) if b else (0., 0., 0., 0.) for b in B3]
        co = (*cen((fr.corte["lon"], fr.corte["lat"])), 0., fr.corte["a"]) if fr.corte else (0., 0., 0., 0.); org = (s.org[0] - v.x, s.org[1] - v.y, 1 / v.w)
        for p in (s.pw, s.pl, s.ps): s.set(p, hA=3, hB=4, hC=5, **cm)
        ub = dict(hA=3, hB=4, hC=5, tpc=14, tic=15, btin=btin, rayo=v.ray, solL=sL, nube=fr.nube, tnub=10, redondo=float(v.w > .03), losa=0., somb=fr.losa * .9 if fr.losa > 0 else 0., **cm); s.nubes_tex().use(10)
        fb = v.foot(1.14); box = v.merc(1.14); mk = (-fb[0] / (fb[2] - fb[0]), -fb[1] / (fb[3] - fb[1]), 1 / (fb[2] - fb[0]), 1 / (fb[3] - fb[1])); simple = geo.nivel(v.w * 360); hit = lambda b: b[0] < box[2] and b[2] > box[0] and b[1] < box[3] and b[3] > box[1]
        gs = [g for g in fr.groups if g["k"] > .002 or g["lift"] > 1e-4]; assert len(gs) <= 12, (t, len(gs))
        if gs or not getattr(s, 'mm_', 0):      # sin países marcados, las máscaras vacías solo se preparan una vez
            s.mm.use(); s.mm.clear(0, 0, 0, 0); c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.set(s.pm, org=org, mk=mk)
            for i, g in enumerate(gs):
                e = [0.] * 12; e[i] = 1.; s.set(s.pm, ca=tuple(e[:4]), cb=tuple(e[4:8]), cc=tuple(e[8:]))
                for n in g["who"]:
                    a = s.tris(n, simple)
                    if hit(a[2]): a[0].render()
            for i in range(max(1, -(-len(gs) // 4))):
                s.mm_blit(i); s.mt[i].build_mipmaps(); s.mt[i].use((6, 7, 9)[i])
            s.mm_ = not gs
        for i in range(max(1, -(-len(gs) // 4))): s.mt[i].use((6, 7, 9)[i])
        if fr.noche > 0: s.campo(gs, mk)
        c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.fm.use(); s.fm.clear(.02, .05, .08, 1, depth=1); c.disable(moderngl.DEPTH_TEST | moderngl.BLEND); s.set(s.pcielo, rayo=v.ray, ojo=tuple(v.eye), solL=sL, glo=v.glo, baja=float(cm["h0"] * v.kz), exo=float(s.exo)); s.vcielo.render(moderngl.TRIANGLES, vertices=3); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); pad = lambda q, d: q + [d] * (12 - len(q))
        ub.update(cA=0, cB=1, cC=2, m0=6, m1=7, m2=9, mk=mk, sesgo=0., dim=fr.dim, desat=fr.desat, ng=len(gs), tint=pad([(*g["col"], g["on"]) for g in gs], (0, 0, 0, 0)), lifts=pad([g["lift"] for g in gs], 0.), glow=pad([g["k"] for g in gs], 0.), luz=pad([g.get("luz", 0.) for g in gs], 0.), noche=fr.noche, campo=11, kfoc=(6.5, .84), eye=tuple(v.eye), haze=.075 * math.sin(v.p) ** 1.5, gq=(v.x, v.y, v.w, 0.), capa=tuple(fr.capa), lift=0.)
        w = clamp((t - s.seg[0]) / (s.seg[1] - s.seg[0])); w = 1 - w * w * (3 - 2 * w)
        for l, n in ((A, "A"), (B, "B"), (far, "C")): g, o = s.emp.get(str(l["z"]), ((1,) * 3, (0,) * 3)); ub[f"e{n}0"], ub[f"e{n}1"] = tuple(1 + (q - 1) * w for q in g), tuple(q * w for q in o)
        ub.update(paso=(1.12 / s.gx / DIST, 1.17 * ASP / s.gy / DIST), trui=17, tlst=16, blst=s.blst, klst=fr.klst, kalt=fr.kalt, t0=fr.t0, lnoc=fr.lnoc, nev=fr.nev, cota=fr.cota); ub.update(solido=.62, tie=t, hielo=fr.hielo, mar0=fr.mar0, exo=float(s.exo), corte=co)
        base = (len(gs), fr.noche > 0, tuple(i for i, g in enumerate(gs) if g["lift"] > 0)); assert not (fr.bultos or fr.corte or fr.losa or fr.pas or fr.mar0 or s.exo), 'efecto quitado de este motor'; pt, vt = s.terreno(-1, *base, tuple(q for q, x in (('nube', fr.nube), ('hielo', fr.hielo), ('klst', fr.klst), ('kalt', fr.kalt), ('nev', fr.nev)) if x <= .003))
        if fr.losa > 0: ub["ivi"] = (*ub["ivi"][:3], 0.)
        s.fg.use(); s.fg.clear(0, 0, 0, 0, depth=1.); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND)
        if v.w < CERCA:
            if not hasattr(s, "pra"): s.pra, s.prg = (c.program(vertex_shader=LLENO, fragment_shader=fija(RAYO_F, ()).replace("MARGEN", m)) for m in ("0.", "16.")); s.vra, s.vrg = c.vertex_array(s.pra, []), c.vertex_array(s.prg, []); s.tgr = c.texture((-(-s.rg[0] // 8), -(-s.rg[1] // 8)), 1, dtype="f4"); s.tgr.filter = moderngl.NEAREST, moderngl.NEAREST; s.fgr = c.framebuffer([s.tgr])
            if "hz" not in s.lev[0]:
                for l in s.lev: l["hz"] = (float(l["hf"].min()), float(l["hf"].max()))
            rr = dict(zmin=(min(l["hz"][0] for l in s.lev) - cm["h0"]) * v.kz - 1e-4, zmax=(max(l["hz"][1] for l in s.lev) - cm["h0"]) * v.kz + 1e-4, pix=2 * float(np.linalg.norm(v.ray[:, 0])) / 810)      # detalle del relieve: el mismo en la versión ligera y en la final
            s.fgr.use(); c.disable(moderngl.DEPTH_TEST); s.set(s.prg, **ub, **rr); s.vrg.render(moderngl.TRIANGLES, vertices=3); s.tgr.use(21)      # pasada gruesa: hasta dónde puede avanzar cada rayo sin tocar nada
            s.fg.use(); c.enable(moderngl.DEPTH_TEST); s.set(s.pra, **ub, **rr, gru=21); s.vra.render(moderngl.TRIANGLES, vertices=3)
        else: s.set(s.pge, **ub); s.vge.render()
        s.fk.use(); s.fk.clear(0, 0, 0, 0); c.disable(moderngl.DEPTH_TEST); s.tg.use(18); s.set(pt, **{**ub, "gbu": 18}); vt.render(moderngl.TRIANGLES, vertices=3)
        s.fm.use(); c.enable(moderngl.DEPTH_TEST | moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.tk.use(19); s.dg.use(20); s.set(s.pju, tx=19, pr=20); s.vju.render(moderngl.TRIANGLES, vertices=3); c.disable(moderngl.BLEND)
        if fr.losa > 0:     # la placa como bloque: tapa levantada y paredes de roca
            s.set(pt, **{**ub, "losa": 1., "lift": fr.losa, "ivi": (*ub["ivi"][:3], 1.), "somb": 0., "nube": 0.}); vt.render(); s.bloque(v, fr, cm, sL)
        for i, g in enumerate(gs):
            if g["lift"] <= 1e-4: continue
            s.set(s.pw, noche=fr.noche, org=org, lift=g["lift"], col=(*g["col"], 1), glow=g["k"], eye=tuple(v.eye), haze=.075 * math.sin(v.p) ** 1.5)
            for n in g["who"]:
                a = s.tris(n, simple)
                if hit(a[2]): a[1].render()
            pt, vt = s.terreno(i, *base); s.set(pt, **{**ub, "lift": g["lift"], "sesgo": .00035}); r0, r1, sc = s.zona(v, [s.geom(n, simple).bounds for n in g["who"]], g["lift"])
            if r1 > r0 and sc: s.fm.scissor = sc; vt.render(vertices=(r1 - r0) * s.gx * 6, first=r0 * s.gx * 6); s.fm.scissor = None
        if fr.corte: import corte; corte.pinta(s, v, fr.corte, cm, co, t)
        c.enable(moderngl.BLEND); s.fm.depth_mask = False; k = s.res[0] / W; al = pad([min(1., g["lift"] * 160) for g in gs], 0.); s.set(s.pl, org=org, res=s.res, m0=6, m1=7, m2=9, mk=mk, al0=tuple(al[:4]), al1=tuple(al[4:8]), al2=tuple(al[8:]))
        def line(key, make, col, a, w, lift=0, dash=None, rng=(-1, 9), cap=0, depth=True, tapa=0.):
            va, n, _ = s.line_vao(key, make); (c.enable if depth else c.disable)(moderngl.DEPTH_TEST); s.set(s.pl, col=(*col, a), wpx=w * k, lift=lift, dash=(0, 0, 0, 0) if not dash else dash, rng=rng, cap=cap, tapa=tapa); va.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=n)
        if fr.borders > 0:
            for n, g in s.paises.items():
                if hit(g[0].bounds) and n != "ATA": line(("b", n, simple), lambda: s.contorno(s.geom(n, simple), simple), BLANCO, fr.borders, 1.5, tapa=.0045)
        for g in gs:
            if g["edge"] <= 0: continue
            for n in g["who"]:
                if hit(s.geom(n, simple).bounds): line(("b", n, simple), lambda: s.contorno(s.geom(n, simple), simple), g.get("ecol", g["col"]), g["edge"], g["wpx"], g["lift"] * 1.004, cap=1, tapa=.0035 if g["lift"] < 1e-3 else 0.)
        for q in fr.lines:
            u_ = v.w
            if q.get("halo", 1): line(q["key"], q["make"], (0, .02, .04), q["a"] * .45, q["w"] + 7, q["lift"], q["dash"] and (q["dash"] * u_, q["duty"], q["ph"] * u_, 0), q["rng"], 1, False)
            line(q["key"], q["make"], q["col"], q["a"], q["w"], q["lift"], q["dash"] and (q["dash"] * u_, q["duty"], q["ph"] * u_, 0), q["rng"], 1, False)
        s.aire(v, fr, cm)
        if fr.naves:
            import nave; nave.pinta(s, v, fr.naves, cm, k)
        c.disable(moderngl.DEPTH_TEST); right = (math.cos(v.b), -math.sin(v.b))
        for q in fr.sprites:
            (tx, wh, ex) = q["tex"]; tx.use(8); hgt = q["size"] / ex; sz = (hgt * wh[0] / wh[1], hgt); md = q["mode"]
            if md: sz = (sz[0] * k, sz[1] * k)
            anc = ((q["x"] - v.x) / v.w, -(q["y"] - v.y) / v.w) if md < 2 else (q["x"] * k, (H - q["y"]) * k); s.set(s.ps, tx=8, anc=anc, siz=sz, pivot=q["pivot"], lift=q["lift"], rot=q["rot"], mode=md, res=s.res, right=right, col=(*q["col"], q["a"]), wipe=(q["wipe"], 0)); s.vq.render(moderngl.TRIANGLE_STRIP, vertices=4)
        s.fm.depth_mask = True; c.copy_framebuffer(s.fr, s.fm); s.rt.build_mipmaps()
        if not hasattr(s, "ac"): from acabado import Acabado; s.ac = Acabado(s)
        return s.ac.pinta(v, fr, t, v2)
    def pos(s, v, lon, lat, z, h0):
        """lon/lat y altura en grados -> unidades de cuadro"""
        return v.esf(np.stack(np.broadcast_arrays((geo.mx(lon) - v.x) / v.w, -(geo.my(lat) - v.y) / v.w, z / 360 / v.w - h0 * v.kz), -1)).astype("f4")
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
            r = lambda x: np.repeat(x.reshape(N * K, -1), 2, 0).astype("f4"); s.set(s.pa, vp=vp, res=(float(W), float(H)), w=w, em=1. if sombra else 1.2); (c.disable if sombra else c.enable)(moderngl.DEPTH_TEST); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA if sombra else moderngl.ONE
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
    exo = False
    def nubes_tex(s):
        """nubes del globo (origen en public/CREDITOS.md)"""
        if not hasattr(s, "tnu"):
            p = f"{geo.CACHE}/nubes/nubes8.png"; assert os.path.exists(p), "falta " + p
            a = cv2.imread(p, 0); s.tnu = s.c.texture((a.shape[1], a.shape[0]), 1, np.ascontiguousarray(a).tobytes(), alignment=1); s.tnu.build_mipmaps(); s.tnu.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.tnu.repeat_y = False
        return s.tnu
    def previo(s):
        """temperatura del suelo medida por satélite; las demás capas quedan vacías"""
        if not hasattr(s, "tx_"):
            T = lambda n, dt, v: s.c.texture((1, 1), n, np.array(v, dt).tobytes(), dtype={"f2": "f2", "u1": "f1"}[dt], alignment=1); s.tx_ = [T(2, "f2", [0, 0]), T(3, "f2", [0, 0, 0]), T(4, "u1", [0] * 4), T(4, "u1", [0] * 4)]
            d = np.load(geo.CACHE + "/lst.npz"); a = d["t"].astype("f2"); q = s.c.texture((a.shape[1], a.shape[0]), 4, a.tobytes(), dtype="f2", alignment=1); q.build_mipmaps(); q.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); q.repeat_x = q.repeat_y = False; s.tx_.append(q); b = d["b"]; s.blst = (b[0], b[1], 1 / (b[2] - b[0]), 1 / (b[3] - b[1])); s.rec = (0., 0., 1., 1.)
            g = np.random.default_rng(6); o = lambda ks: sum(w_ * cv2.resize(np.pad(g.random((n, n)).astype(np.float32), 2, mode="wrap"), None, fx=512 // n, fy=512 // n, interpolation=cv2.INTER_CUBIC)[1024 // n:1024 // n + 512, 1024 // n:1024 // n + 512] for n, w_ in ks); a = o(((64, .5), (128, .32), (256, .18))); e = o(((32, .6), (64, .4))); nz = lambda x: np.clip(.5 + (x - x.mean()) / x.std() * .19, 0, 1); a, e = nz(a), nz(e)
            q = np.stack([a, .5 + (a - np.roll(a, -5, 1)) * .5, .5 + (a - np.roll(a, -5, 0)) * .5, e], -1); q = s.c.texture((512, 512), 4, (np.clip(q, 0, 1) * 255).astype("u1").tobytes()); q.build_mipmaps(); q.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.trui = q
        s.trui.use(17)
        for i, q in enumerate(s.tx_): q.use(12 + i)
    def india(s, fr): return dict(rec=s.rec, ivi=(0., 0., 1., 0.), iv2=(0., 0., 1., 0.))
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
    def __init__(s, e, v): s.e, s.v, s.groups, s.lines, s.sprites = e, v, [], [], []; s.dim, s.desat, s.borders, s.fade, s.noche = .72, .25, .30, 1., 0.; s.capa, s.aire = [0., 0., 0., 0.], []; s.bultos, s.pas, s.india, s.corte, s.hielo, s.mar0, s.naves, s.nube, s.losa = [], 0., None, None, 0., 0., [], 0., 0.; s.klst, s.kalt, s.t0 = 0., 0., 28.; s.lnoc, s.nev, s.cota = 0., 0., 4200.; s.objetos, s.puntos, s.foco = [], [], (3., 0.)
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
        def mk(): X, Y = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(-1, 1, 128)); q = np.exp(-(X * 1.55) ** 2 - (Y * 1.75) ** 2) * (1 - X ** 2) * (1 - Y ** 2); return Image.fromarray((np.dstack([np.full_like(q, .02), np.full_like(q, .045), np.full_like(q, .085), q * .86]) * 255).astype(np.uint8), "RGBA")
        t, wh, ex = s.e.img("velo", mk); s.spr((t, (w, h), 1), 0, 0, h, a, 2, px=(540, y))
    def cifra(s, st, x, y, size=150, a=1., col=BLANCO, font="barlow-condensed-latin-600-normal", track=0., pivot=(.5, .5), pill=None): s.spr(s.e.text(st, font, px=220 if size > 100 else 130, track=track, shadow=.5, pill=pill), 0, 0, size, a, 2, col, pivot, px=(x, y))

def _agrupa(d):
    r = {}
    for c, g in d.items(): r.setdefault(tuple(np.round([g["k"], g["lift"] * 20, g["edge"], g["wpx"] / 4, g["on"], g.get("luz", 0.), g.get("pot", 1.), *g["col"], *g.get("ecol", g["col"])], 2)), []).append(c)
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
