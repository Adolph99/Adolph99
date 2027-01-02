"""Globo terráqueo 3D: relieve y fondo marino reales, mar a cualquier nivel, hielo glacial, atmósfera y desenfoque de movimiento."""
import os, math, numpy as np, moderngl
from baja import ZONAS, CACHE
W, H = 1080, 1920; ESC = float(os.environ.get("ESC", 1)); TX = math.tan(math.radians(9.75)); RT = 6371.
VERT = "#version 330\nout vec2 q; void main(){vec2 c=vec2((gl_VertexID<<1)&2,gl_VertexID&2); q=c*2.-1.; gl_Position=vec4(q,0.,1.);}"
GLOBO = """
#version 330
in vec2 q; layout(location=0) out vec4 col; layout(location=1) out vec2 vel;
uniform sampler2D c0,d0,a0,i0,c1,d1,a1,i1; uniform vec4 z1; uniform float w1;
uniform mat3 cam, cam2; uniform vec3 ojo, ojo2, sol; uniform vec2 tq; uniform float L, g, ex, costaA, derrite, t, cerca;
const float PI=3.14159265;
float hash(vec2 p){p=fract(p*vec2(123.34,345.45)); p+=dot(p,p+34.345); return fract(p.x*p.y);}
float hash3(vec3 p){p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec2 uvm(vec3 p){vec3 n=normalize(p); return vec2(atan(n.y,n.x)/(2.*PI)+.5, .5-asin(clamp(n.z,-1.,1.))/PI);}   // 0 = norte
vec2 uvz(vec2 u){float lo=u.x*360.-180.; if(lo<z1.x) lo+=360.; return vec2((lo-z1.x)/(z1.z-z1.x), (z1.w-(90.-u.y*180.))/(z1.w-z1.y));}
float dentro(vec2 v){vec2 d=min(v,1.-v); return w1*smoothstep(0.,.10,min(d.x,d.y));}
// metros reales -> radios terrestres: las plataformas casi llanas se acentúan más que las montañas
float viz(float h){float k=cerca; float a=clamp(h,-160.,120.); return ex*(a*k + max(h-120.,0.) + min(h+160.,0.)*.55)/6371000.;}
float nivelagua(float h,float F){ if(F<0.) return max(L,F); return h+(L-F)*step(0.,L-F)+(F-h)*smoothstep(0.,9.,L-F)-step(L,F)*50.; }
float hieloalto(vec2 D){float e=D.x-(1.-g)*D.y*1.03; return e>0.? min(sqrt(14.*e*1000.),3000.) : -1.;}
float sup(vec2 u,float lod,out float bed){ vec2 v=uvz(u); float w=dentro(v); vec2 d=textureLod(d0,u,lod).rg; vec2 ic=textureLod(i0,u,max(lod-2.,0.)).rg; if(w>0.){d=mix(d,textureLod(d1,v,lod+2.).rg,w); ic=mix(ic,textureLod(i1,v,lod+1.).rg,w);} bed=d.x;
 float s=max(d.x,nivelagua(d.x,d.y)); float th=hieloalto(ic); if(th>0.) s=max(s,max(d.x,-300.)+th); return viz(s);}
vec3 mar(float d){ // azul marino mate: del turquesa apagado de la orilla al fondo casi negro
 vec3 a=vec3(.128,.360,.470),b=vec3(.075,.255,.375),c=vec3(.038,.140,.245),e=vec3(.020,.078,.158),f=vec3(.008,.034,.082);
 vec3 k=mix(a,b,smoothstep(0.,150.,d)); k=mix(k,c,smoothstep(120.,1500.,d)); k=mix(k,e,smoothstep(1200.,4200.,d)); return mix(k,f,smoothstep(3800.,6800.,d)); }
vec3 cielo(vec3 r){ vec3 a=vec3(0.); for(int k=0;k<2;k++){ vec3 p=r*(k==0?170.:330.); vec3 i=floor(p); float h=hash3(i+float(k)*17.); if(h>.9945){vec3 c=i+.5+.3*(vec3(hash3(i+3.),hash3(i+5.),hash3(i+7.))-.5); float d=length(p-c); float b=pow(hash3(i+9.),5.)*1.5+.10; a+=mix(vec3(.75,.84,1.),vec3(1.,.90,.78),hash3(i+11.))*b*exp(-d*d*(k==0?26.:14.));} }
 float m=vn3(r*3.1+4.)*.6+vn3(r*7.3)*.4; return a+vec3(.010,.013,.022)*smoothstep(.35,.9,m); }
vec2 proy(mat3 c,vec3 o,vec3 p){vec3 r=(p-o)*c; return vec2(r.x,r.y)/(-r.z)/tq;}
void main(){
 vec3 rd=normalize(cam*vec3(q*tq,-1.)); float b=dot(ojo,rd), cc=dot(ojo,ojo); float top=1.+viz(6500.); float dsc=b*b-cc+top*top;
 float imp=sqrt(max(cc-b*b,0.)); // distancia mínima del rayo al centro
 vec3 lej=ojo+rd*30.; float luzcielo;
 vec3 pc=ojo-rd*b; float alt=imp-1.; float sb=dot(normalize(pc),sol);
 float dia=smoothstep(-.35,.55,sb); vec3 halo=vec3(.16,.42,.95)*exp(-max(alt,0.)/.0105)*.95+vec3(.10,.26,.62)*exp(-max(alt,0.)/.034)*.32; halo*=dia; 
 bool toca=false; float s=0.; vec2 u; float bed,hs;
 if(dsc>0.&&b<0.){ float a=-b-sqrt(dsc); float low=1.+viz(-122.)-.0002; float d2=b*b-cc+low*low; float fin=d2>0.? -b-sqrt(d2) : -b+sqrt(dsc)*.6; 
  float px=2.*tq.x/1080.*a; float lod=max(0.,log2(px/(2.*PI/16384.))-.2); int N=int(clamp((fin-a)/px*.30,14.,72.)); float dt=(fin-a)/float(N), prev=a, x=a+dt*.5; float z,al;
  for(int i=0;i<=N;i++){ vec3 p=ojo+rd*x; al=length(p)-1.; if(al<viz(6400.)){ z=sup(uvm(p),lod,bed); if(al<z){toca=true; break;} } prev=x; x+=dt; }
  if(toca){ float lo=prev,hi=x; for(int i=0;i<6;i++){float m=.5*(lo+hi); vec3 p=ojo+rd*m; if(length(p)-1.<sup(uvm(p),lod,bed)) hi=m; else lo=m;} s=hi; } else if(d2>0.){toca=true; s=fin;} }
 vec3 k;
 if(!toca){ k=cielo(rd)*(1.-clamp(dot(halo,vec3(.4)),0.,1.))+halo; vel=(q-proy(cam2,ojo2,lej))*.5; col=vec4(k,1.); return; }
 vec3 P=ojo+rd*s, n=normalize(P); u=uvm(P);
 // coordenadas con derivadas limpias en el meridiano 180
 vec2 dx=dFdx(u),dy=dFdy(u); dx.x-=floor(dx.x+.5); dy.x-=floor(dy.x+.5); vec2 v=uvz(u); float w=dentro(v); vec2 kz=vec2(360./(z1.z-z1.x),180./(z1.w-z1.y));
 float bias=.80; vec4 C=textureGrad(c0,u,dx*bias,dy*bias); vec2 D=textureGrad(d0,u,dx,dy).rg, A=textureGrad(a0,u,dx,dy).rg, I=textureGrad(i0,u,dx,dy).rg;
 if(w>0.){vec2 ex_=dx*kz,ey=dy*kz; C=mix(C,textureGrad(c1,v,ex_*bias,ey*bias),w); D=mix(D,textureGrad(d1,v,ex_,ey).rg,w); A=mix(A,textureGrad(a1,v,ex_,ey).rg,w); I=mix(I,textureGrad(i1,v,ex_,ey).rg,w);}
 float lat=90.-u.y*180.; float pxm=s*2.*tq.x/1080.*6371.; // km por píxel
 float h=D.x,F=D.y,sh=C.a*2.; vec3 alb=pow(C.rgb,vec3(1.)); float Wa=nivelagua(h,F), dep=Wa-h; float hoymar=smoothstep(.45,.55,1.-smoothstep(-.4,.4,F));
 float al=dot(alb,vec3(.3,.55,.15));
 // --- tierra
 float e=max(-dep,0.); float seco=smoothstep(1.,34.,h-max(L,-130.)); vec3 arena=vec3(.420,.385,.285)*(.86+.28*vn3(n*900.))*mix(1.,al/.33,.35);
 vec3 bedc=alb; if(F<0.){ float trop=smoothstep(33.,24.,abs(lat))*smoothstep(-26.,-8.,h); bedc=mix(bedc,vec3(.62,.58,.47)*(.8+.6*al),trop*(.62-.40*seco)); }
 vec3 tierra=mix(alb,mix(arena,bedc,seco),hoymar*step(h,2.)); 
 float blanco=smoothstep(.56,.74,min(alb.r,alb.b))*step(56.,abs(lat)); tierra=mix(tierra,vec3(.27,.245,.17)*(.7+.5*vn3(n*700.)),blanco*derrite);
 vec3 T=tierra*sh; float dul=A.r*(1.-smoothstep(0.,.02,0.)); T=mix(T,vec3(.060,.196,.285),dul*.92*(hoymar>.5?seco:1.));
 // --- mar
 float shm=mix(1.,sh,.62*exp(-dep/2600.)+.10); vec3 M=mar(max(dep,0.))*shm; vec3 clara=bedc*sh*vec3(.62,.92,.98); vec3 abs_=exp(-max(dep,0.)*vec3(.17,.060,.046)); vec3 agua=clara*abs_*.80+M*(1.-abs_*.92);
 vec3 pw=n*2600.; float on=vn3(pw+t*.25)-.5; float zoomo=smoothstep(6.,1.2,pxm); vec3 nw=normalize(n+.012*zoomo*vec3(on,vn3(pw.yzx-t*.2)-.5,vn3(pw.zxy+7.)-.5)); vec3 hv=normalize(sol-rd); float brillo=pow(max(dot(nw,hv),0.),160.)*.07+pow(max(dot(nw,hv),0.),16.)*.008; agua+=vec3(.80,.90,1.)*brillo*smoothstep(4.,60.,dep+20.); float fr=pow(1.-max(dot(n,-rd),0.),4.); agua=mix(agua,vec3(.30,.46,.62),fr*.35);
 float mj=smoothstep(-.35*max(1.,fwidth(dep)),.35*max(1.,fwidth(dep)),dep); k=mix(T,agua,mj);
 float orilla=exp(-abs(dep-.4)/max(1.1,fwidth(dep)*.9)); float mueve=clamp(costaA,0.,1.); k+=vec3(.34,.33,.28)*orilla*.30*step(abs(h),160.)*(1.-dul)*(hoymar>.5||L>1.?1.:.25)*smoothstep(9.,2.,fwidth(dep)*0.+pxm);
 // costa de hoy, como referencia
 float cd=(A.g*255.-128.)/12.; float fc=max(fwidth(cd),.02); float lin=(1.-smoothstep(.55,1.55,abs(cd)/fc))*smoothstep(7.5,2.6,pxm); 
 // --- hielo
 float ei=I.x-(1.-g)*I.y*1.03; float n1=vn3(n*150.),n2=vn3(n*420.),n3=vn3(n*1300.),n4=vn3(n*3800.); float rug=(n1-.5)*26.+(n2-.5)*13.+(n3-.5)*6.; float eh=ei+rug*smoothstep(-30.,10.,ei)*.8; float th=eh>0.? min(sqrt(14.*eh*1000.),3000.) : 0.; float topi=max(h,-300.)+th; float ih=smoothstep(0.,60.,th)*smoothstep(-20.,60.,topi-max(h,Wa));
 if(ih>0.){ float det=th+(n1-.5)*330.+(n2-.5)*80.*smoothstep(9.,4.,pxm)+(n3-.5)*16.*smoothstep(6.,2.5,pxm)+(n4-.5)*6.*smoothstep(3.,1.,pxm)+max(h-200.,0.)*.35*smoothstep(2600.,900.,th);
  vec3 gx=dFdx(P),gy=dFdy(P); float tx=dFdx(det),ty=dFdy(det); vec3 est=normalize(cross(vec3(0.,0.,1.),n)),nor=cross(n,est); mat2 J=mat2(dot(gx,est),dot(gx,nor),dot(gy,est),dot(gy,nor)); vec2 gr=vec2(0.); float dt=J[0][0]*J[1][1]-J[0][1]*J[1][0]; if(abs(dt)>1e-14) gr=vec2(tx*J[1][1]-ty*J[0][1],ty*J[0][0]-tx*J[1][0])/dt/6371000.; gr*=24.; gr/=(1.+length(gr)*.55);
  vec3 ni=normalize(vec3(-gr,1.)); float lz=clamp(dot(ni,normalize(vec3(-.60,.52,.62)))/.62,.25,1.5); vec3 hc=mix(vec3(.38,.55,.69),vec3(.63,.70,.765),smoothstep(60.,1300.,th))*(.90+.12*n3+.08*n4); hc*=mix(vec3(.46,.62,.86),vec3(1.10,1.06,1.0),smoothstep(.45,1.12,lz)); hc*=.80+.20*lz;
  float nun=smoothstep(-350.,150.,h-900.-th*.55); k=mix(k,hc,ih*(1.-.85*nun)); lin*=1.-ih; 
 } else { float som=smoothstep(-34.,0.,ei)*step(.02,g); k*=1.-.22*som*som; }
 k=mix(k,vec3(.98,.92,.78),lin*costaA*.40);
 // --- luz del sol sobre la esfera, bruma y atmósfera
 float nl=dot(n,sol); float d=smoothstep(-.10,.75,nl); vec3 lz=mix(vec3(.030,.045,.080),vec3(1.09,1.03,.95),d); lz*=mix(vec3(1.25,.93,.72),vec3(1.),smoothstep(.0,.45,nl)); k*=lz*1.12;
 float mu=max(dot(n,-rd),.02); float camino=1./(mu+.06); float br=1.-exp(-.052*(camino-.94)); k=mix(k,vec3(.24,.45,.78)*(.10+.95*d),clamp(br*1.25,0.,.92)); k+=halo*smoothstep(.25,0.,mu)*.35;
 float lejos=max(0.,(s-length(ojo)+1.)); k=mix(k,vec3(.30,.46,.68)*(.1+.9*d),1.-exp(-lejos*cerca*.05));
 vel=(q-proy(cam2,ojo2,P))*.5; col=vec4(max(k,0.),1.);
}"""
MEDIO = "#version 330\nin vec2 q; out vec4 o; uniform sampler2D tx; uniform vec2 dir; uniform float corte; void main(){vec2 u=q*.5+.5; vec3 a=vec3(0.); float s=0.; for(int i=-9;i<=9;i++){float w=exp(-float(i*i)/30.); vec3 c=texture(tx,u+dir*float(i)).rgb; if(corte>0.) c=max(c-corte,0.); a+=c*w; s+=w;} o=vec4(a/s,1.);}"
POST = """
#version 330
in vec2 q; out vec4 o; uniform sampler2D tx,vl,b1,b2; uniform vec2 res; uniform float obt,t,fade; float h(vec2 p){p=fract(p*vec2(.1031,.1030)+t*.137); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
vec3 cur(vec3 x){return x*(1.+x*.10)/(1.+x*.32);} 
void main(){ vec2 u=q*.5+.5; vec2 v=texture(vl,u).rg*obt; vec2 p=v*res; vec3 k; float n=length(p);
 if(n>.7){ int N=int(clamp(n*.8,5.,28.)); float j=h(gl_FragCoord.xy)-.5; k=vec3(0.); for(int i=0;i<N;i++) k+=texture(tx,u-v*((float(i)+.5+j*.9)/float(N)-.5)).rgb; k/=float(N);} 
 else { k=texture(tx,u).rgb; vec2 e=1./res; vec3 m=(texture(tx,u+vec2(e.x,0.)).rgb+texture(tx,u-vec2(e.x,0.)).rgb+texture(tx,u+vec2(0.,e.y)).rgb+texture(tx,u-vec2(0.,e.y)).rgb)*.25; k=max(k+(k-m)*.30*(1.-n/.7),0.); }
 k+=texture(b1,u).rgb*.10+texture(b2,u).rgb*.16; k=cur(k*1.16); float l=dot(k,vec3(.3,.55,.15)); k=mix(vec3(l),k,1.08); k=mix(k,k*vec3(.96,1.,1.07),smoothstep(.35,.0,l)); 
 vec2 c=q*vec2(.62,.86); k*=1.-.42*smoothstep(.38,1.25,length(c)); k+=(h(gl_FragCoord.xy)-.5)*.014; o=vec4(k*fade,1.);}
"""
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def marco(lat, lon, rumbo):
    """base local (derecha, arriba-en-el-mapa, cenit) de un punto del globo, girada según el rumbo"""
    la, lo, b = map(math.radians, (lat, lon, rumbo)); n = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]); e = np.array([-math.sin(lo), math.cos(lo), 0]); no = np.cross(n, e)
    return np.stack([e * math.cos(b) - no * math.sin(b), e * math.sin(b) + no * math.cos(b), n], 1)
class Vista:
    """M = marco del punto mirado; ancho = km que caben a lo ancho; incl = inclinación en grados; sube = desplaza el punto en el cuadro"""
    def __init__(s, M, ancho, incl):
        p = math.radians(incl); d = ancho / 2 / TX / RT; r, f, n = M.T; s.ojo = n + d * (math.cos(p) * n - math.sin(p) * f); z = s.ojo - n; z /= np.linalg.norm(z); up = math.cos(p) * f + math.sin(p) * n; s.cam = np.stack([np.cross(up, z), up, z], 1); s.d = d; s.ancho = ancho
    def proy(s, lat, lon, alt=0.):
        p = marco(lat, lon, 0)[:, 2] * (1 + alt); v = (p - s.ojo) @ s.cam; cara = np.dot(p, s.ojo - p) / np.linalg.norm(s.ojo - p); return (v[0] / -v[2] / TX * .5 + .5) * W, (.5 - v[1] / -v[2] / (TX * H / W) * .5) * H, cara
class Globo:
    def __init__(s):
        s.c = c = moderngl.create_context(standalone=True, backend="egl", require=330); s.res = (int(W * ESC), int(H * ESC)); P = lambda f: c.program(vertex_shader=VERT, fragment_shader=f); s.pg, s.pm, s.pp = P(GLOBO), P(MEDIO), P(POST); s.va = {p: c.vertex_array(p, []) for p in (s.pg, s.pm, s.pp)}
        def T(r, n, d="f2"): t = c.texture(r, n, dtype=d); t.repeat_x = t.repeat_y = False; return t
        s.tc, s.tv = T(s.res, 4), T(s.res, 2); s.fg = c.framebuffer([s.tc, s.tv]); s.b = []
        for k in (4, 16): r = (s.res[0] // k, s.res[1] // k); a, b = T(r, 4), T(r, 4); s.b.append((a, c.framebuffer([a]), b, c.framebuffer([b]), r))
        s.to = c.texture((W, H), 3); s.fo = c.framebuffer([s.to]); s.z = {}; s.zona = None; s.carga("mundo")
    def carga(s, n):
        if n in s.z: return
        q = lambda k: np.load(f"{CACHE}/{n}_{k}.npy", mmap_mode="r"); C = s.c; r = []
        def tex(a, comp, dt, an=1.):
            t = C.texture((a.shape[1], a.shape[0]), comp, np.ascontiguousarray(a), dtype=dt, alignment=1); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = n == "mundo"; t.repeat_y = False; t.anisotropy = an; return t
        r.append(tex(q("c"), 4, "f1", 4.)); h, F = q("h2"), q("F"); r.append(tex(np.dstack([h, F]).astype(np.float16), 2, "f2")); r.append(tex(np.dstack([q("agua"), q("costa")]), 2, "f1", 2.)); r.append(tex(q("hielo").astype(np.float16), 2, "f2")); s.z[n] = r
    def suelta(s, n):
        if n in s.z and n != "mundo": [t.release() for t in s.z.pop(n)]
    def pon(s, p, **k):
        for a, v in k.items():
            if a in p: p[a].value = v if not isinstance(v, np.ndarray) else tuple(v.T.ravel() if v.ndim == 2 else v)
    def cuadro(s, v, v2, nivel, hielo, zona="florida", peso=1., costa=0., derrite=0., t=0., fade=1., obt=.5, sol=None):
        s.carga(zona); lo0, la0, lo1, la1 = ZONAS[zona][:4]
        for i, x in enumerate(s.z["mundo"] + s.z[zona]): x.use(i); s.pon(s.pg, **{("c0", "d0", "a0", "i0", "c1", "d1", "a1", "i1")[i]: i})
        r, up, z = v.cam.T; n = v.ojo / np.linalg.norm(v.ojo); u = np.array([0, 0, 1.]); 
        sol = -.46 * r + .40 * up + .80 * z if sol is None else sol; sol = sol / np.linalg.norm(sol)
        lj = min(1., max(0., math.log(v.ancho / 1500) / math.log(8))); ex = 7.5 + 5.5 * lj; cerca = 5.2 - 2.2 * lj
        s.pon(s.pg, z1=(lo0, la0, lo1, la1), w1=peso, cam=v.cam, cam2=v2.cam, ojo=v.ojo, ojo2=v2.ojo, sol=sol, tq=(TX, TX * H / W), L=nivel, g=hielo, ex=ex, cerca=cerca, costaA=costa, derrite=derrite, t=t)
        s.fg.use(); s.va[s.pg].render(moderngl.TRIANGLES, 3); src = s.tc
        src.filter = (moderngl.LINEAR, moderngl.LINEAR)
        for i, (a, fa, b, fb, r_) in enumerate(s.b):
            fb.use(); src.use(0); s.pon(s.pm, tx=0, dir=(1 / r_[0] * .7, 0.), corte=.62 if i == 0 else 0.); s.va[s.pm].render(moderngl.TRIANGLES, 3); fa.use(); b.use(0); s.pon(s.pm, dir=(0., 1 / r_[1] * .7), corte=0.); s.va[s.pm].render(moderngl.TRIANGLES, 3); src = a
        s.fo.use(); s.tc.use(0); s.tv.use(1); s.b[0][0].use(2); s.b[1][0].use(3); s.pon(s.pp, tx=0, vl=1, b1=2, b2=3, res=(float(s.res[0]), float(s.res[1])), obt=obt, t=t % 97, fade=fade); s.va[s.pp].render(moderngl.TRIANGLES, 3)
        return np.frombuffer(s.fo.read(components=3, alignment=1), np.uint8).reshape(H, W, 3)[::-1]
if __name__ == "__main__":
    import sys, time, cv2; G = Globo(); r = []
    for a in sys.argv[2:]:
        lat, lon, an, inc, rum, niv, zo = a.split(","); v = Vista(marco(float(lat), float(lon), float(rum)), float(an), float(inc)); L = float(niv); t0 = time.time()
        f = G.cuadro(v, v, L, max(0., min(1., -L / 118)), zo, 1., min(1, abs(L) / 40), max(0, L / 70)); r.append(f); print(a, round(time.time() - t0, 2), "s", flush=True)
    cv2.imwrite(sys.argv[1], np.hstack(r)[..., ::-1])
