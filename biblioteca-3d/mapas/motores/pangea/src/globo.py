"""Globo con placas móviles (OpenGL por software)."""
import os, numpy as np, moderngl, cv2, math
import placas as P
N = len(P.PL)
FS = """
#version 330
#define N %d
uniform sampler2D color,relleno,tierra; uniform sampler2DArray dist; uniform mat3 R[N]; uniform vec3 om[N],cen[N]; uniform mat3 cam;
uniform vec2 res,cg; uniform float rad,hielo,joven,hoy,rift,lod,seco,unido; uniform int modo; out vec4 o;
const float PI=3.14159265;
vec2 ll(vec3 p){return vec2(atan(p.y,p.x)/(2.*PI)+.5,.5-asin(clamp(p.z,-1.,1.))/PI);}
float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return .5*ns(p)+.27*ns(p*2.1+3.)+.15*ns(p*4.3+7.)+.08*ns(p*8.9+1.);}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 mundo(vec3 p){
 float d[N]; vec3 q[N]; float d1=-1e5,d2=-1e5; int a=0,b=0;
 float w0=(fb(p*9.)-.5)*(1.-hoy);
 for(int i=0;i<N;i++){q[i]=p*R[i]; float v=textureLod(dist,vec3(ll(q[i]),float(i)),0.).r; d[i]=v; if(v>d1){d2=d1;b=a;d1=v;a=i;}else if(v>d2){d2=v;b=i;}}
 int A=min(a,b),B=max(a,b); float par=(B>=12||(A<=1&&(B==9||B==10)))?0.:1.;     // solo se suelda lo que de verdad estuvo unido
 float un=unido*par, sello=max(75.*smoothstep(-150.,-25.,d2)*seco*(1.-.6*rift),(400.+160.*w0)*smoothstep(-460.,-170.,d2)*un);
 // cuánto se separan los dos campos de distancia: si van casi paralelos no hay una línea clara y la dorsal se apaga
 vec3 t1=normalize(cross(p,abs(p.z)<.9?vec3(0,0,1):vec3(1,0,0))),t2=cross(p,t1); vec2 gr; for(int j=0;j<2;j++){vec3 r=normalize(p+(j==0?t1:t2)*.0125),l=normalize(p-(j==0?t1:t2)*.0125);
  gr[j]=(textureLod(dist,vec3(ll(r*R[a]),float(a)),0.).r-textureLod(dist,vec3(ll(r*R[b]),float(b)),0.).r)-(textureLod(dist,vec3(ll(l*R[a]),float(a)),0.).r-textureLod(dist,vec3(ll(l*R[b]),float(b)),0.).r);}
 float gs=length(gr)/(.025*6371.),nit=smoothstep(.35,1.05,gs),kg=1.75/clamp(gs,.5,2.);
 if(min(a,b)==0&&max(a,b)==3) nit*=smoothstep(60.,420.,d2-d[2]);     // entre África e India está Madagascar: ahí no hay dorsal propia
 // continentes: se mezclan los que se solapan, con la tierra firme por delante de la plataforma
 vec3 s=vec3(0.),sf=vec3(0.); float W=0.,la=0.; vec2 e=vec2(0.);
 for(int i=0;i<N;i++) if(d[i]+sello>-60.&&d[i]>d1-1100.){
  vec2 u=ll(q[i]); float t=textureLod(tierra,u,0.).r; float m=smoothstep(-22.,22.,d[i]+sello); if(m<=0.) continue; float w=m*exp(5.*(t-1.)+clamp(d[i]/45.,0.,22.)*.55*mix(.35,1.,t));
  float L=lod-.35*log2(max(.06,cos((.5-u.y)*PI))); vec3 c=lin(textureLod(color,u,max(0.,L)).rgb),f=lin(textureLod(relleno,u,0.).rgb);
  if(i==6||i==8||i==7||i==9){float lu=dot(c,vec3(.3,.55,.15)),mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)); float bl=smoothstep(.50,.72,mn/max(mx,.01))*smoothstep(.05,.13,lu); float ic=i==6?max(smoothstep(.0,.25,t),bl):bl; float pol=i==6?1.:smoothstep(.29,.21,u.y); vec3 g=mix(vec3(.034,.048,.016),vec3(.125,.088,.042),smoothstep(.36,.62,fb(q[i]*9.)))*(.35+1.05*min(lu,.95)); c=mix(c,g,ic*pol*(1.-hielo));}
  if((i==3||i==14)&&u.y<.362) c=mix(c,f*(.6+.5*fb(q[i]*60.)),smoothstep(330.,70.,d[i])*joven*smoothstep(.362,.345,u.y));     // aún no hay Himalaya
  s+=w*c; sf+=w*f; la+=w*t; W+=w;}
 vec3 col=vec3(0.); float ct=smoothstep(-22.,22.,d1+sello);
 if(W>0.){s/=W; sf/=W; la/=W;
  float costura=max(max(smoothstep(-190.,-10.,d2+90.*w0)*seco,smoothstep(-520.,-300.,d2+90.*w0)*un),smoothstep(130.,330.,d1+160.*w0)*unido)*(1.-la); s=mix(s,sf*(.62+.45*fb(q[a]*40.)+.32*fb(q[a]*130.)),costura); col=s;}
 // océano: cada margen arrastra su propio fondo; donde se encuentran dos fondos que se separan nace la dorsal
 if(ct<1.){
  float sep=d1-d2+ (1.-hoy)*70.*(ns(p*26.)-.5); float mz=.5+.5*smoothstep(0.,160.,sep);
  vec2 ua=ll(q[a]),ub=ll(q[b]); vec3 ca=lin(textureLod(color,ua,max(0.,lod)).rgb),cb=lin(textureLod(color,ub,max(0.,lod)).rgb);
  float ta=textureLod(tierra,ua,1.).r,tb=textureLod(tierra,ub,1.).r;
  float ab=clamp(-d1/1000.,0.,6.); vec3 gen=mix(vec3(.0052,.0225,.058),vec3(.0014,.0072,.0235),smoothstep(.1,1.7,ab))*(.72+.56*fb(p*7.));
  float viejo=1.-hoy; float cerca=smoothstep(2600.,900.,-d1);
  ca=mix(ca,gen,viejo*max(1.-.72*cerca,ta)); cb=mix(cb,gen,viejo*max(1.-.72*cerca,tb)); vec3 oc=mix(cb,ca,mz);
  vec3 v=cross(om[a]-om[b],p); vec3 n=cen[b]-cen[a]; n-=p*dot(n,p); n=normalize(n+1e-5); float ab_=dot(-v,n); float div=smoothstep(.0012,.006,ab_), con=smoothstep(.0012,.006,-ab_);
  float an=-d1; float ancho=mix(26.,150.,smoothstep(40.,900.,an)); float sn=max(sep,0.)*kg; float cr=nit*exp(-pow(sn/ancho,1.25)); float br=.75+.5*fb(p*38.);
  oc+=viejo*div*cr*mix(vec3(.030,.090,.150),vec3(.012,.042,.078),smoothstep(100.,1600.,an))*br*smoothstep(4200.,2200.,an);
  float fuego=nit*viejo*rift*div*exp(-pow(sn/mix(16.,34.,smoothstep(0.,300.,an)),1.5))*smoothstep(1150.,60.,an); oc+=vec3(1.25,.36,.045)*fuego*br;
  oc*=1.-.45*viejo*con*exp(-pow(max(sep,0.)/70.,2.))*smoothstep(900.,100.,an);
  oc+=viejo*vec3(.010,.040,.066)*smoothstep(-260.,-10.,d1);            // talud
  col=mix(oc,col,ct);}
 // al romperse, la grieta arde también sobre la tierra
 {vec3 v=cross(om[a]-om[b],p); vec3 n=cen[b]-cen[a]; n-=p*dot(n,p); n=normalize(n+1e-5); float div=smoothstep(.0012,.005,dot(-v,n)); float g=exp(-pow(abs(d1-d2+60.*w0)/20.,1.4))*smoothstep(-160.,-20.,d2)*smoothstep(160.,20.,d1); col+=vec3(1.35,.40,.05)*g*nit*div*rift*(1.-hoy); col=mix(col,col*vec3(1.35,.95,.7),div*rift*(1.-hoy)*exp(-abs(d1-d2)/130.)*smoothstep(-200.,0.,d2)*.6);}
 return col;}
float estrella(vec2 p,float k){vec2 i=floor(p),f=fract(p)-.5; float r=h1(vec3(i,k)); vec2 c=(vec2(h1(vec3(i,k+1.)),h1(vec3(i,k+2.)))-.5)*.7; return step(.986,r)*smoothstep(.10,.0,length(f-c))*(.25+.75*h1(vec3(i,k+4.)));}
void main(){
 vec2 px=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y);
 if(modo==1){vec2 u=px/res; float lo=(u.x-.5)*2.*PI,la=(.5-u.y)*PI; vec3 c=mundo(vec3(cos(la)*cos(lo),cos(la)*sin(lo),sin(la))); vec2 g=abs(fract(u*vec2(12.,6.)+.5)-.5); c+=.06*step(min(g.x*2.,g.y),.004); o=vec4(pow(c*1.25,vec3(1./2.2)),1.); return;}
 vec2 p=(px-cg)/rad; p.y=-p.y; float r2=dot(p,p),r=sqrt(r2); vec3 L=normalize(vec3(-.38,.36,.92));
 float k=res.x/1080.; vec3 c=mix(vec3(.0030,.0056,.0125),vec3(.0008,.0014,.0036),smoothstep(.6,2.1,r)); c+=vec3(.55,.68,1.)*(estrella(px/k/9.,3.)*.24+estrella(px/k/19.+40.,9.)*.42);
 float az=dot(normalize(p+1e-6),normalize(L.xy))*.5+.5;
 float ha=max(r-1.,0.); c+=vec3(.055,.17,.40)*exp(-ha*17.)*(.16+.95*az*az)*.85; c+=vec3(.12,.32,.62)*exp(-ha*75.)*(.10+.9*az*az)*.8;
 float aa=clamp((1.-r)*rad+.5,0.,1.);
 if(aa>0.){vec3 n=vec3(p,sqrt(max(0.,1.-min(r2,.9999)))); vec3 g=mundo(cam*n); float l=max(dot(n,L),0.); float dif=.30+.88*smoothstep(-.15,.90,dot(n,L)); g*=dif;
  float f=pow(1.-n.z,2.6); g=mix(g,vec3(.045,.135,.30)*(.25+1.*l),min(.80,f*.92)); c=mix(c,g,aa);}
 c*=1.32; c=c/(1.+.16*max(c-.4,0.)); c=pow(clamp(c,0.,1.),vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.22); o=vec4(c,1.);}
""" % N
class Globo:
    def __init__(s, S, W, H, escala=2):
        s.W, s.H, s.e = W, H, escala; s.c = c = moderngl.create_standalone_context(backend="egl"); s.p = c.program(vertex_shader="#version 330\nin vec2 v;void main(){gl_Position=vec4(v,0.,1.);}", fragment_shader=FS)
        s.va = c.vertex_array(c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), [(None, "2f", "v")]) if False else c.simple_vertex_array(s.p, c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()), "v")
        def tex(f, k, u, mip=True):
            i = cv2.imread(f, 0 if k == 1 else 1); i = i if k == 1 else i[..., ::-1]; t = c.texture((i.shape[1], i.shape[0]), k, i.copy().tobytes()); t.repeat_x, t.repeat_y = True, False; t.build_mipmaps() if mip else None; t.filter = (moderngl.LINEAR_MIPMAP_LINEAR if mip else moderngl.LINEAR, moderngl.LINEAR); t.use(u); return t
        s.t = [tex(f"{S}/w/color.png", 3, 0), tex(f"{S}/w/relleno.png", 3, 1), tex(f"{S}/w/tierra.png", 1, 2)]; D = np.load(f"{S}/w/dist.npy"); n, h, w = D.shape
        t = c.texture_array((w, h, n), 1, D.astype("f2").tobytes(), dtype="f2"); t.repeat_x, t.repeat_y = True, False; t.filter = (moderngl.LINEAR, moderngl.LINEAR); t.use(3); s.t.append(t)
        for k, u in (("color", 0), ("relleno", 1), ("tierra", 2), ("dist", 3)): s.p[k] = u
        s.f = c.simple_framebuffer((W * escala, H * escala), 3); s.f.use(); s.cen = np.array([P.v3(*q) for q in __import__("futuro").C.values()]); s.cen = np.array([P.v3(*__import__("futuro").C[p]) for p in P.PL])
    def u(s, k, v):
        if k in s.p: s.p[k].value = v
    def pinta(s, t, lon, lat, rad, cg, q=None, modo=0, rift=0., giro=0., om=None, **kw):
        q = P.todas(t) if q is None else q; R = np.array([P.mat(a) for a in q]); d = 1.5
        if om is None:
            a, b = P.todas(max(-250, t - d)), P.todas(min(250, t + d)); om = []
            for x, y in zip(a, b): z = P.mul(y, P.inv(x)); z = z if z[0] > 0 else -z; om.append(2 * z[1:] / (2 * d) * 1.)
        s.p["R"].write(R.transpose(0, 2, 1).astype("f4").tobytes()); s.p["om"].write(np.array(om, "f4").tobytes()); s.p["cen"].write(np.einsum("nij,nj->ni", R, s.cen).astype("f4").tobytes())
        f = P.v3(lon, lat); e = np.array([-math.sin(math.radians(lon)), math.cos(math.radians(lon)), 0]); n = np.cross(f, e); g = math.radians(giro); e, n = e * math.cos(g) + n * math.sin(g), n * math.cos(g) - e * math.sin(g); s.p["cam"].write(np.stack([e, n, f]).astype("f4").tobytes())
        E = s.e; at = abs(t); sm = lambda x, a, b: (lambda z: z * z * (3 - 2 * z))(min(1, max(0, (x - a) / (b - a))))
        s.u("res", (s.W * E, s.H * E)); s.u("cg", (cg[0] * E, cg[1] * E)); s.u("rad", rad * E); s.u("modo", modo); s.u("rift", rift); s.u("lod", math.log2(8192 / (2 * math.pi) / (rad * E)) + .15 if modo == 0 else math.log2(8192 / (s.W * E)))
        s.u("hielo", 1 - sm(at, 6, 34)); s.u("hoy", 1 - sm(at, .5, 22)); s.u("joven", sm(-t, 12, 50)); s.u("seco", sm(at, 8, 40)); s.u("unido", sm(-t, 128, 190) + .85 * sm(t, 150, 235))
        for k, v in kw.items(): s.u(k, v)
        s.va.render(); a = np.frombuffer(s.f.read(components=3), np.uint8).reshape(s.H * E, s.W * E, 3)[::-1]; return cv2.resize(a, (s.W, s.H), interpolation=cv2.INTER_AREA) if E > 1 else a
if __name__ == "__main__":
    import sys, time
    S = sys.argv[1]; g = Globo(S, 1000, 500, 1); L = []
    for t in map(float, sys.argv[3:]): a = time.time(); i = g.pinta(t, 0, 0, 500 / math.pi, (0, 0), modo=1, rift=1.).copy(); cv2.putText(i, f"{t:.0f}", (8, 30), 0, 1, (255, 255, 0), 2); L.append(i); print(t, round(time.time() - a, 2))
    L += [L[-1] * 0] * (len(L) % 2); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(L[i:i + 2]) for i in range(0, len(L), 2)])[..., ::-1])
