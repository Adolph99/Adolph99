"""Motor: Tierra y Luna trazadas por píxel, países como láminas con grosor que se despegan, vuelan y se ajustan a la Luna."""
import os,pickle,numpy as np,cv2,moderngl
from geometria import C,RT,RL,base,base_v,v3,DIEZ,CAM,F,fib
D=70.                                                      # distancia de la cámara (miles de km)
PAL=dict(CAN='D9402F',USA='3C79E6',BRA='2EAA55',ARG='74C4F5',MEX='F28A22',PER='E2477F',COL='F6C71C',BOL='8D52D6',VEN='1FB9AE',PRY='B9DB4A',CHL='E0503A',GTM='4FB0F0',BLZ='F6C71C',HND='2EAA55',SLV='F28A22',NIC='8D52D6',CRI='E2477F',PAN='D9402F',ECU='F2A03D',GRL='CFE3F2',CUB='E2477F',URY='F28A22',GUY='D9402F',SUR='8D52D6',DOM='3C79E6',HTI='1FB9AE',ESP='E2352B')
OTR=['1FB9AE','F6C71C','E2477F','B9DB4A']
def rgb(k,i=0): h=PAL.get(k,OTR[i%4]);return [(int(h[j:j+2],16)/255) for j in(0,2,4)]
COMUN="""#version 330
uniform vec2 res; uniform vec3 cam; uniform float zoom,DD; uniform vec3 Lz;
vec4 proy(vec3 p){vec3 q=p-vec3(cam.xy,0.); float w=(DD-q.z); vec2 s=q.xy*zoom*DD/w; return vec4((s+vec2(cam.z,0.))/(res*.5)*w, (-q.z/60.)*w*.9, w);}
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return .5*ns(p)+.27*ns(p*2.1+3.)+.15*ns(p*4.3+7.)+.08*ns(p*9.1);}
vec2 eq(vec3 d){return vec2(atan(d.x,d.z)/6.2831853+.5,.5-asin(clamp(d.y,-1.,1.))/3.14159265);}
"""
LUNA="""
uniform sampler2D tL,tN,tE; uniform mat3 Qm; uniform vec4 S[11]; uniform vec3 col[11]; uniform float lleno[11]; uniform float rojo,esp,espm; uniform vec3 fb[75]; uniform float gris;
const float RL=1.7374;
vec3 luna(vec3 d,vec3 n,vec3 V,vec3 lg){ // d en el marco de la Luna, n normal en el mundo
  vec2 u=eq(d); float px=max(length(dFdx(d)),length(dFdy(d))); vec3 a=textureLod(tL,u,log2(max(px*4096./6.28,1.))).rgb; vec3 t=textureLod(tN,u,log2(max(px*2048./6.28,1.))).rgb*2.-1.;
  vec3 e=normalize(cross(vec3(0,1,0),d)),no=cross(d,e); vec3 nn=normalize(n+(lg==vec3(0)?Qm*(e*t.x+no*t.y)*4.6:lg*0.+(e*t.x+no*t.y)*4.6));
  float g=dot(a,vec3(.33)); g=pow(clamp((g-.10)*3.1,0.,1.),1.05); vec3 c=vec3(.90,.91,.94)*(.20+.78*g);
  float b1=-9.,b2=-9.;int j=0; for(int i=0;i<11;i++){float q=dot(d,S[i].xyz)+S[i].w; if(q>b1){b2=b1;b1=q;j=i;}else if(q>b2)b2=q;}
  float f=lleno[j]; float dif=max(dot(nn,Lz),0.); vec3 o=c*(.10+1.05*dif*dif*.55+.55*dif);
  if(f>0.){vec3 k=col[j]*(.76+.10*g); float d2=.30+.92*max(dot(n,Lz),0.); vec3 q=k*d2; o=mix(o,q,f);}
  if(esp>0.){ int b=0;float m1=-9.,m2=-9.; for(int i=0;i<75;i++){float q=dot(d,fb[i]); if(q>m1){m2=m1;m1=q;b=i;}else if(q>m2)m2=q;}
    float ap=clamp(esp*75.*1.0-float(b),0.,1.); ap=ap<=0.?0.:1.-pow(1.-ap,3.); if(ap>0.){
    vec3 s=fb[b]; vec3 E=normalize(cross(vec3(0,1,0),s)),N=cross(s,E); float k=sqrt(2./(1.+dot(d,s))); vec2 xy=vec2(dot(d,E),dot(d,N))*k*RL;
    float dc=-(m1-m2)*RL*2.2+.012; float ds=texture(tE,(xy/ap/.75)*.5+.5).r; float w=mix(ds,dc,espm); float aa=max(px*RL*1.2,.004);
    float in_=1.-smoothstep(-aa,aa,w); float bd=1.-smoothstep(.006,.006+aa*1.5,abs(w)); vec3 k1=abs(xy.y)<.215?vec3(.98,.76,.12):vec3(.87,.18,.15); k1*=(.85+.2*h1(vec2(float(b),3.)))*(.82+.22*g);
    vec3 q=k1*(.32+.85*max(dot(n,Lz),0.)); q=mix(q,vec3(1.,.95,.85),bd*.75); o=mix(o,q,max(in_,bd*.75));}}
  return o;}
"""
VS_P="#version 330\nin vec2 p;out vec2 uv;void main(){uv=p;gl_Position=vec4(p,0.,1.);}"
FONDO=COMUN+LUNA+"""in vec2 uv;out vec4 o; uniform sampler2D tT; uniform sampler2D tI; uniform mat3 Qe; uniform vec3 Mp; uniform vec3 cp[64]; uniform float ca[64]; uniform float verL,polvo,polvoS,oscE;
float esfera(vec3 ro,vec3 rd,vec3 c,float r,out float mn){vec3 q=ro-c;float b=dot(q,rd),h=b*b-dot(q,q)+r*r;mn=length(q-rd*b)-r;return h<0.?-1.:-b-sqrt(h);}
void main(){ vec2 s=(uv*res*.5-vec2(cam.z,0.))/zoom; vec3 ro=vec3(cam.xy,DD),rd=normalize(vec3(s,-DD));
  vec2 sp=uv*res/res.x; vec3 c=vec3(.004,.009,.026)+vec3(.010,.020,.052)*pow(fbm(sp*1.6+3.),2.)*1.6;
  for(int k=0;k<2;k++){vec2 g=sp*(k==0?46.:24.)+cam.xy*(k==0?.02:.05); vec2 i=floor(g),f=fract(g)-.5; float r=h1(i+float(k)*17.); if(r>.86){vec2 of=(vec2(h1(i+2.),h1(i+5.))-.5)*.7; float d=length(f-of); c+=vec3(.75,.85,1.)*smoothstep(k==0?.085:.05,0.,d)*(.25+.75*h1(i+9.));}}
  float z=1.,mE,mL; float tE_=esfera(ro,rd,vec3(0),6.371,mE); float tM=esfera(ro,rd,Mp,RL,mL);
  float ae=smoothstep(1.35,0.,max(mE,0.)); c+=vec3(.05,.20,.72)*ae*ae*.55+vec3(.30,.62,1.)*exp(-max(mE,0.)*7.)*.62;
  if(tE_>0.){vec3 p=ro+rd*tE_,n=normalize(p),d=transpose(Qe)*n; vec2 u=eq(d); float px=max(length(dFdx(n)),length(dFdy(n)))/max(dot(n,-rd),.25); px=min(px,.05); vec4 t=textureLod(tT,u,log2(max(px*8192./6.28*.7,1.)));
    vec3 b=t.rgb*t.a*2.; float df=max(dot(n,Lz),0.);
    vec2 q=u*vec2(8192.,4096.)-.5; ivec2 i=ivec2(floor(q)); vec2 f=fract(q); vec4 ov=vec4(0.);
    for(int k=0;k<4;k++){ivec2 e=ivec2(k&1,k>>1); int id=int(texelFetch(tI,ivec2((i.x+e.x+8192)%8192,clamp(i.y+e.y,0,4095)),0).r*255.+.5); float w=(e.x==1?f.x:1.-f.x)*(e.y==1?f.y:1.-f.y); if(id>0){float a=ca[id-1]; if(a>=0.){vec3 k2=cp[id-1]*(.50+.62*clamp(dot(t.rgb,vec3(.4,.45,.15))*1.5,0.,1.2))*(.35+.65*t.a*2.); ov+=w*vec4(k2,1.)*vec4(a,a,a,a);} else ov+=w*(-a)*vec4(vec3(.012,.085,.115)*(.7+.5*t.a),1.);}}
    b=b*(1.-ov.a)+ov.rgb; float fr=pow(clamp(1.-dot(n,-rd),0.,1.),3.); vec3 q2=b*(.10+1.12*df)+vec3(.10,.34,.85)*fr*.75; c=mix(q2,c,smoothstep(-.012,0.,mE)); c*=1.-.0*oscE; z=1.; gl_FragDepth=.5+.45*(-p.z/60.);} else gl_FragDepth=.9999;
  if(verL>0.){ float ag=max(mL,0.); vec3 gl=mix(vec3(.55,.68,1.),vec3(1.,.13,.07),rojo); if(!(tE_>0.&&tE_<length(ro-Mp)-RL)) c+=gl*(exp(-ag*7.)*(.40+.9*rojo)+exp(-ag*1.9)*(.10+.32*rojo))*verL;
    if(polvo>0.&&polvo<1.){vec2 q=(ro+rd*dot(Mp-ro,rd)-Mp).xy; float r=length(q)/RL,a=atan(q.y,q.x); float R=1.+polvoS*(1.-pow(1.-polvo,2.6)); float nz=fbm(q*2.3+vec2(polvo*1.2,7.)); float an=ns(vec2(cos(a),sin(a))*3.1+11.); R*=.93+.22*an; float m=smoothstep(R,R-.24-.18*polvo,r)*smoothstep(.72,1.02,r); c=mix(c,vec3(.66,.67,.70)*(.35+.9*nz),m*smoothstep(.22,.72,nz+.22*(1.-polvo))*pow(1.-polvo,1.3)*.92);}
    if(tM>0.&&(tE_<0.||tM<tE_)){vec3 p=ro+rd*tM,n=(p-Mp)/RL; vec3 k=luna(transpose(Qm)*n,n,-rd,vec3(0)); float fr=pow(clamp(1.-dot(n,-rd),0.,1.),2.6); k+=mix(vec3(.36,.45,.66),vec3(1.,.15,.08),rojo)*fr*(.55+.9*rojo); k=mix(k,k*vec3(1.35,.45,.4),rojo*.28); c=mix(c,k,smoothstep(0.,-.010,mL)*verL); gl_FragDepth=.5+.45*(-p.z/60.);}}
  o=vec4(c,1.);}"""
LAM=COMUN+"""uniform mat3 Fm,Qe,Qm,Qb; uniform vec3 P,Mp; uniform float k0,k1,frente,rmax,se,mc,alt,gro,ond;
vec3 pos(vec2 xy,vec3 ll,vec3 lu,float lev,out vec3 n){ float r=length(xy); float q=smoothstep(0.,1.,clamp(frente*1.7-.7*r/rmax,0.,1.)); float k=mix(k0,k1,q); float s=clamp(r*k*.5,-1.,1.),co=sqrt(1.-s*s); vec3 c=vec3(xy*co,-r*s); vec3 nl=vec3(xy*co*k,1.-2.*s*s);
  float h=alt-lev*gro+ond*sin(r*2.2-frente*9.)*.09*(r/rmax); vec3 a=P+Fm*(c+nl*h); vec3 na=Fm*nl; vec3 b=Qe*ll; float g=smoothstep(0.,1.,se); vec3 p=mix(b*(6.371+h),a,g); n=normalize(mix(b,na,g));
  if(mc>0.){vec3 d=normalize(mix(na,Qm*lu,mc)); p=Mp+d*(1.7374+h); n=d;} return p;}
"""
VS_L=LAM+"""in vec2 xy;in vec3 ll;in vec3 lu;in float pa; out vec3 vn,vl;out vec2 vx;flat out int id;out float vz; void main(){vec3 n;vec3 p=pos(xy,ll,lu,0.,n);vn=n;vl=ll;vx=xy;id=int(pa+.5);gl_Position=proy(p);}"""
FS_L=COMUN+"""in vec3 vn,vl;in vec2 vx;flat in int id;out vec4 o;uniform sampler2D tT;uniform vec3 cc[64];uniform float dis,brillo,ban,alfa,ro;
void main(){vec3 d=normalize(vl),n=normalize(vn); if(dis>0.&&fbm(vx*3.5+5.)*1.25<dis*1.05)discard; vec4 t=texture(tT,eq(d),-.6); if(length(dFdx(eq(d)))>.2)t=textureLod(tT,eq(d),0.); vec3 k=cc[id]; if(ban>0.)k=abs(vx.y+.02)<.225?vec3(.99,.77,.10):vec3(.87,.17,.14);
  float l=clamp(dot(t.rgb,vec3(.4,.45,.15))*1.5,0.,1.3); float s=t.a*2.; vec3 c=k*(.60+.46*l)*(.30+.70*s); float df=max(dot(n,Lz),0.); c=c*(.30+.92*df)+vec3(1.)*pow(max(dot(reflect(-Lz,n),vec3(0,0,1)),0.),30.)*.05; c+=k*pow(clamp(1.-n.z,0.,1.),3.)*.35; c*=1.+brillo; c=mix(c,c*vec3(1.35,.45,.4),ro*.28); c+=mix(vec3(.36,.45,.66)*.0,vec3(1.,.15,.08),ro)*pow(clamp(1.-n.z,0.,1.),2.6)*1.45*ro; o=vec4(c,alfa);}"""
VS_B=LAM+"""in vec4 b;in vec3 l0,l1,u0,u1; out VS_{vec2 a,b;vec3 l0,l1,u0,u1;}v; void main(){v.a=b.xy;v.b=b.zw;v.l0=l0;v.l1=l1;v.u0=u0;v.u1=u1;gl_Position=vec4(0);}"""
GS_M="#version 330\nlayout(points) in;layout(triangle_strip,max_vertices=4) out;"+LAM.replace('#version 330','')+"""in VS_{vec2 a,b;vec3 l0,l1,u0,u1;}v[];out float lv;out vec3 gn;
void main(){vec3 n,m;vec3 p0=pos(v[0].a,v[0].l0,v[0].u0,0.,n),p1=pos(v[0].b,v[0].l1,v[0].u1,0.,m),q0=pos(v[0].a,v[0].l0,v[0].u0,1.,n),q1=pos(v[0].b,v[0].l1,v[0].u1,1.,m);gn=normalize(cross(p1-p0,n));lv=0.;gl_Position=proy(p0);EmitVertex();gl_Position=proy(p1);EmitVertex();lv=1.;gl_Position=proy(q0);EmitVertex();gl_Position=proy(q1);EmitVertex();EndPrimitive();}"""
FS_M=COMUN+"""in float lv;in vec3 gn;out vec4 o;uniform float dis;void main(){if(dis>.35)discard;vec3 c=mix(vec3(.46,.30,.19),vec3(.13,.075,.05),lv); o=vec4(c*(.45+.75*abs(dot(gn,Lz))),1.);}"""
GS_R="#version 330\nlayout(points) in;layout(triangle_strip,max_vertices=4) out;"+LAM.replace('#version 330','')+"""in VS_{vec2 a,b;vec3 l0,l1,u0,u1;}v[];out float e;out float fz;uniform float ancho,suelo;
void main(){vec3 n,m;vec3 p0,p1; if(suelo>0.){n=Qe*v[0].l0;p0=n*6.385;p1=Qe*v[0].l1*6.385;m=n;}else{p0=pos(v[0].a,v[0].l0,v[0].u0,-.02,n);p1=pos(v[0].b,v[0].l1,v[0].u1,-.02,m);} fz=smoothstep(.02,.22,n.z); vec4 a=proy(p0),b=proy(p1);a.z-=.0006*a.w;b.z-=.0006*b.w; vec2 s=(b.xy/b.w-a.xy/a.w)*res; float L=length(s); vec2 t=L>1e-4?s/L:vec2(1,0); vec2 w=vec2(-t.y,t.x)*ancho/res; vec2 x=t*ancho*.35/res;
 e=-1.;gl_Position=a+vec4((-w-x)*a.w,0,0);EmitVertex();e=1.;gl_Position=a+vec4((w-x)*a.w,0,0);EmitVertex();e=-1.;gl_Position=b+vec4((-w+x)*b.w,0,0);EmitVertex();e=1.;gl_Position=b+vec4((w+x)*b.w,0,0);EmitVertex();EndPrimitive();}"""
FS_R="#version 330\nin float e;in float fz;out vec4 o;uniform vec4 tinta;uniform float suave;void main(){float a=suave>0.?exp(-e*e*5.)-.0067:smoothstep(1.,.55,abs(e));o=vec4(tinta.rgb,1.)*(tinta.a*a*fz);}"
VS_U=COMUN+"in vec3 d;in vec2 m;uniform vec3 Mp;uniform mat3 Qm;uniform float abre;out vec3 vd,vn;void main(){vd=d;vec3 a=Qm*d*1.7374,b=vec3(m,0.);float t=smoothstep(0.,1.,abre);vec3 p=mix(a,b,t);p.z+=sin(t*3.1416)*.8*(1.-abs(d.y));vn=normalize(mix(Qm*d,vec3(0,0,1),t));gl_Position=proy(Mp+p);}"
FS_U=COMUN+LUNA+"in vec3 vd,vn;out vec4 o;void main(){vec3 d=normalize(vd);o=vec4(luna(d,normalize(vn),vec3(0,0,1),vec3(1.)),1.);}"
VS_G=COMUN+"in vec4 g;out vec2 q;out float al;void main(){vec4 p=proy(g.xyz);vec2 c[4]=vec2[4](vec2(-1,-1),vec2(1,-1),vec2(-1,1),vec2(1,1));q=c[gl_VertexID];al=fract(g.w)*1.02;gl_Position=p+vec4(q*floor(g.w)/res*p.w,0,0);}"
FS_G="#version 330\nin vec2 q;in float al;out vec4 o;void main(){float r=dot(q,q);if(r>1.)discard;o=vec4(vec3(.62,.40,.25),1.)*al*(1.-r*r);}"
class Motor:
    def __init__(s,W,H,ss=2):
        s.W,s.H,s.ss=W,H,ss;s.w,s.h=int(W*ss),int(H*ss);s.e=s.w/1080
        c=s.c=moderngl.create_standalone_context(backend='egl');d=pickle.load(open(C+'geo.pkl','rb'));s.G=d['G'];s.d=d
        cb=c.texture((s.w,s.h),4,dtype='f2');s.fb=c.framebuffer([cb],c.depth_texture((s.w,s.h)));s.cb=cb
        def tex(a,n,mm=True,dt='f1'):
            t=c.texture(a.shape[1::-1],n,a.tobytes(),dtype=dt);
            if mm: t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
            t.repeat_y=False;return t
        t=np.load(C+'tierra.npy');s.tT=tex(t,4);s.tL=tex(cv2.imread(C+'ce_hi.jpg')[...,::-1].copy(),3);s.tN=tex(cv2.imread(C+'st_moon_normals.png')[...,::-1].copy(),3);s.tE=tex(d['esp'],1,False,'f4');s.tE.repeat_x=False
        s.ids=(d['AM']+['ESP'])[:64];p=C+'ids.npy'
        if not os.path.exists(p):
            m=np.zeros((4096,8192),np.uint8)
            for i,k in enumerate(s.ids):
                g=F[k]['geometry']
                for q in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
                    if k=='FRA': continue
                    cv2.fillPoly(m,[np.round((np.array(r)[:,:2]*[1,-1]+[180,90])*8192/360*16).astype(np.int32) for r in q],i+1,cv2.LINE_8,4)
            np.save(p,m)
        s.tI=tex(np.load(p),1,False);s.tI.filter=(moderngl.NEAREST,)*2
        P=lambda v,f,g=None:c.program(vertex_shader=v,fragment_shader=f,geometry_shader=g)
        s.pF=P(VS_P,FONDO);s.pL=P(VS_L,FS_L);s.pM=P(VS_B,FS_M,GS_M);s.pR=P(VS_B,FS_R,GS_R);s.pU=P(VS_U,FS_U);s.pG=P(VS_G,FS_G)
        s.vF=c.vertex_array(s.pF,[(c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()),'2f','p')]);s.va={}
        def vao(pr,L,idx=None): return c.vertex_array(pr,[(c.buffer(np.ascontiguousarray(a,'f4').tobytes()),f,n) for a,f,n in L if n in pr],idx)
        for k,g in s.G.items():
            lu=g.get('luna',np.zeros_like(g['ll']));bu=g.get('bluna',np.zeros_like(g['bl']))
            s.va[k]=(vao(s.pL,[(g['xy'],'2f','xy'),(g['ll'],'3f','ll'),(lu,'3f','lu'),(g['pais'],'1f','pa')],c.buffer(g['tri'].astype('i4').tobytes())),)+tuple(vao(q,[(g['b'],'4f','b'),(g['bl'][:,:3],'3f','l0'),(g['bl'][:,3:],'3f','l1'),(bu[:,:3],'3f','u0'),(bu[:,3:],'3f','u1')]) for q in(s.pM,s.pR));g['rmax']=float(np.linalg.norm(g['xy'],axis=1).max())
        n,m=160,80;lo,la=np.meshgrid(np.linspace(-180,180,n+1),np.linspace(-90,90,m+1));dd=v3(lo*.99999,la);th=np.radians(la)
        for _ in range(60): th=th-(2*th+np.sin(2*th)-np.pi*np.sin(np.radians(la)))/(2+2*np.cos(2*th)+1e-6)*.7
        mo=np.stack([2*2**.5/np.pi*np.radians(lo)*np.cos(th),2**.5*np.sin(th)],-1)*RL;mo=np.stack([-mo[...,1],mo[...,0]],-1);i=np.arange(n*m).reshape(m,n)+np.arange(m)[:,None];I=np.stack([i,i+1,i+n+1,i+1,i+n+2,i+n+1],-1).reshape(-1)
        s.vU=vao(s.pU,[(dd.reshape(-1,3),'3f','d'),(mo.reshape(-1,2),'2f','m')],c.buffer(I.astype('i4').tobytes()));s.gb=c.buffer(reserve=16*6000);s.vG=c.vertex_array(s.pG,[(s.gb,'4f/i','g')])
        f_=fib(75);s.fib=f_[np.argsort(-(f_@f_[37]))];s.set(s.pF,fb=s.fib,S=np.c_[d['S'],d['w']],col=np.array([rgb(k) for k in DIEZ]+[(0,0,0)]));s.set(s.pU,fb=s.fib,S=np.c_[d['S'],d['w']],col=np.array([rgb(k) for k in DIEZ]+[(0,0,0)]))
    def set(s,p,**k):
        for n,v in k.items():
            if n in p:
                if isinstance(v,np.ndarray): p[n].write((v.T if v.shape==(3,3) and p[n].dimension==9 else v).astype('f4').tobytes())
                else: p[n].value=v
    def proy(s,p,e):
        q=np.asarray(p,float)-[e['cx'],e['cy'],0];w=D-q[2];x=q[:2]*e['z']*D/w;return np.array([540+e.get('ox',-38)+x[0],960-x[1]])
    def pinta(s,e):
        c=s.c;s.fb.use();c.viewport=(0,0,s.w,s.h);c.clear(0,0,0,1);L=np.array([-.36,.42,.83]);L/=np.linalg.norm(L);z=e['z']*s.e
        com=dict(res=(s.w,s.h),cam=(e['cx'],e['cy'],e.get('ox',-38)*s.e),zoom=z,DD=D,Lz=tuple(L));Mp=tuple(e['Mp']);Qe,Qm=e['Qe'],e['Qm']
        for i,t in enumerate((s.tT,s.tL,s.tN,s.tE,s.tI)): t.use(i)
        lu=dict(tL=1,tN=2,tE=3,Qm=Qm,lleno=np.array(e['lleno'],'f4'),rojo=e['rojo'],esp=e['esp'],espm=e['espm'])
        cp=np.zeros((64,3));ca=np.zeros(64)
        for i,k in enumerate(s.ids): cp[i]=rgb(k,i);ca[i]=e['tinte'].get(k,e['tinte'].get('*',0))
        s.set(s.pF,tT=0,tI=4,Qe=Qe,Mp=Mp,cp=cp,ca=ca,verL=e['verL'],polvo=e['polvo'],polvoS=e.get('polvoS',.42),**com,**lu)
        c.enable_only(moderngl.DEPTH_TEST);c.depth_func='1';s.vF.render();c.depth_func='<'
        c.enable_only(moderngl.BLEND);c.blend_func=(moderngl.ONE,moderngl.ONE)
        def lam(p,l): s.set(p,Fm=l['F'],Qe=Qe,Qm=Qm,P=tuple(l['P']),Mp=Mp,k0=l.get('k0',0.),k1=l.get('k1',0.),frente=l.get('frente',0.),rmax=s.G[l['g']]['rmax'],se=l.get('se',1.),mc=l.get('mc',0.),alt=l.get('alt',.02),gro=l.get('gro',.12),ond=l.get('ond',0.),**com)
        for g,a in e['huella']:
            if a>.01:
                lam(s.pR,dict(g=g,F=np.eye(3),P=(0,0,0)));
                for an,al in((13,.22),(3.,.8)): s.set(s.pR,suelo=1.,ancho=an*s.e,suave=1.,tinta=(1.,.62,.24,a*al));s.va[g][2].render(moderngl.POINTS)
        if e['abre']>0:
            c.enable_only(moderngl.DEPTH_TEST);s.set(s.pU,Mp=Mp,abre=e['abre'],**com,**lu);s.vU.render(moderngl.TRIANGLES)
        for l in e['lam']:
            g=l['g'];c.enable_only(moderngl.DEPTH_TEST);lam(s.pM,l);s.set(s.pM,dis=l.get('dis',0.));l.get('mc',0)<.9 and s.va[g][1].render(moderngl.POINTS)
            lam(s.pL,l);cc=np.zeros((64,3))
            for i,k in enumerate(s.G[g]['claves'][:64]): cc[i]=rgb(k,i)
            s.set(s.pL,tT=0,cc=cc,dis=l.get('dis',0.),brillo=l.get('brillo',0.),ban=1. if g=='ESP' else 0.,alfa=1.,ro=e['rojo'] if l.get('mc',0)>.5 else 0.);s.va[g][0].render(moderngl.TRIANGLES)
            if l.get('dis',0)<.3:
                c.enable_only(moderngl.DEPTH_TEST|moderngl.BLEND);c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA);s.fb.depth_mask=False;lam(s.pR,l);s.set(s.pR,suelo=0.,ancho=l.get('borde',2.2)*s.e,suave=0.,tinta=(1.,.95,.86,l.get('ba',.75)));s.va[g][2].render(moderngl.POINTS);s.fb.depth_mask=True
        g=e['granos']
        if len(g):
            g=np.asarray(g,'f4')[:6000];g[:,3]=np.maximum(np.round(g[:,3]*s.e*1.),1)+np.clip(g[:,4],.01,.97);s.gb.write(g[:,:4].copy().tobytes());c.enable_only(moderngl.DEPTH_TEST|moderngl.BLEND);c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA);s.fb.depth_mask=False;s.set(s.pG,**com);s.vG.render(moderngl.TRIANGLE_STRIP,vertices=4,instances=len(g));s.fb.depth_mask=True
        a=np.frombuffer(s.fb.read(components=3,dtype='f2'),np.float16).reshape(s.h,s.w,3)[::-1].astype(np.float32);a=cv2.resize(a,(s.W,s.H),interpolation=cv2.INTER_AREA)
        b=cv2.resize(np.maximum(a-.72,0),(s.W//4,s.H//4),interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.GaussianBlur(b,(0,0),s.W/110),(s.W,s.H));a=a+b*.35
        a=np.clip(a,0,None);a=np.where(a>.8,.8+.2*(1-np.exp(-(a-.8)/.2)),a);return np.clip(a,0,1)**(1/1.12)
