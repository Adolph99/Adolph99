"""Motor: el mapa de Mercator es una malla que se enrolla en globo; cada país es una lámina con grosor que gira sobre la esfera y se vuelve a proyectar."""
import os,pickle,numpy as np,cv2,moderngl
from geometria import C,base,giro,v3,merc
F_=3000.;CX,CY=502.,745.                                   # focal y centro del encuadre (px de 1080x1920)
COL={**dict.fromkeys('GRL SWE ALA ISL EUR3 NOF RUS'.split(),(1.,.66,.16)),**dict.fromkeys('ARG CHL MEX CUB PER COL SUR'.split(),(.36,.74,1.))}
COMUN="""#version 330
uniform vec2 res; uniform float e,zoom,k,ca,sa,ct,st,clon,mcam,luzg; uniform vec3 p0;
const float PI=3.14159265;
// u: direccion, c: longitud de referencia, off: referencia respecto a la camara
vec3 mapa(vec3 u,float c,float off,float h,out vec3 n){
  float y=clamp(u.y,-.9999996,.9999996); float l=mod(atan(u.x,u.z)-c+PI,2.*PI)-PI+off; float cf=sqrt(1.-y*y); float ym=.5*log((1.+y)/(1.-y)); float li=mix(8.,3.05,smoothstep(0.,.2,k)); ym=clamp(ym,-li,li); vec3 p;
  if(k<.0005){p=vec3(l,ym,h); n=vec3(0,0,1);} else {float r=1.+k*k*(cf-1.),a=l*k; vec3 g=vec3(mix(1.,cf,k)*sin(a),mix(0.,y,k),mix(1.,cf,k)*cos(a)); n=normalize(g); p=vec3(r*sin(a)/k,mix(ym,y,k*k*(3.-2.*k)),(r*cos(a)-1.)/k)+n*h;}
  p-=p0; p=vec3(p.x,p.y*ca-p.z*sa,p.y*sa+p.z*ca); n=vec3(n.x,n.y*ca-n.z*sa,n.y*sa+n.z*ca);
  p=vec3(p.x,p.y*ct+p.z*st,-p.y*st+p.z*ct); return p; }
uniform vec2 tem;
vec4 proy(vec3 p){ float w=max(1.-p.z*zoom/3000.,.05); vec2 s=p.xy*zoom/w+vec2(502.-540.,960.-745.)+tem; return vec4(s/vec2(540.,960.)*w,(-p.z*zoom/9000.)*w,w); }
vec2 eq(vec3 d){return vec2(atan(d.x,d.z)/6.2831853+.5,.5-asin(clamp(d.y,-1.,1.))/3.14159265);}
float luz(vec3 n){vec3 L=normalize(vec3(-.42,.45,.79));return mix(1.,.16+1.08*max(dot(normalize(n),L),0.),luzg);}
"""
TX="""vec4 tx(sampler2D t,vec3 d,float b){vec2 u=eq(d);vec2 a=dFdx(u),c=dFdy(u);if(abs(a.x)>.4)a.x=0.;if(abs(c.x)>.4)c.x=0.;return textureGrad(t,u,a*b,c*b);}
"""
VS_M=COMUN+"in vec2 g;out vec3 d,vn;void main(){float X=g.x*mix(1.3,1.,smoothstep(0.,.06,k)),l=X+clon,y=tanh(g.y),c=1./cosh(g.y);d=vec3(c*sin(l),y,c*cos(l));vec3 u=vec3(c*sin(X),y,c*cos(X));gl_Position=proy(mapa(u,X,X,0.,vn));}"
FS_M=COMUN+TX+"""in vec3 d,vn;out vec4 o;uniform sampler2D tT;uniform float osc,tis,tisl,st_,sm,om;
void main(){vec3 u=normalize(d);vec4 t=tx(tT,u,.8);vec3 b=t.rgb*t.a*2.;float lum=dot(b,vec3(.3,.5,.2));
  float tierra=smoothstep(-.02,.05,t.r+t.g*.35-t.b*.72); b=mix(mix(vec3(lum),b,sm)*om*mix(vec3(.95,.76,.84),vec3(1.12,1.07,1.08),smoothstep(.09,.25,lum)),mix(vec3(lum),b,st_)*osc,tierra); b=mix(b,b*.22+vec3(.012,.045,.095),smoothstep(-.80,-.90,u.y));float pol=(1.-luzg)*max(smoothstep(.9925,.9945,u.y),smoothstep(-.960,-.990,u.y));b=mix(b,u.y>0.?vec3(.045,.135,.235):vec3(.014,.050,.105),pol); b=b/(1.+max(lum*osc-.55,0.)*.9*tierra*(1.-pol));
  b*=luz(vn);
  if(tis>0.){float la=asin(u.y),lo=atan(u.x,u.z);float al=0.;for(int i=-1;i<=2;i++){float a=float(i)*.524;if(i==0)a=0.;float s=.698,l=round(lo/s)*s;vec3 q=vec3(cos(a)*sin(l),sin(a),cos(a)*cos(l));float w=acos(clamp(dot(q,u),-1.,1.))/.105;float aa=fwidth(w)*1.2;float f=clamp(tis*1.8-abs(float(i))*.3,0.,1.);
      al=max(al,f*((1.-smoothstep(1.-aa,1.,w))*(.30+.35*w*w)+.5*smoothstep(.86-aa,.86,w)*(1.-smoothstep(1.-aa,1.,w))));} b=mix(b,vec3(1.,.73,.26)*(.55+.45*luz(vn)),al*.9);}
  o=vec4(b,1.);}"""
PZ=COMUN+"uniform mat3 M;uniform float c0,off,hp,gr;\nvec3 pos(vec3 v,float lev,out vec3 n){return mapa(M*v,c0,off,(hp-lev*gr)/zoom,n);}\n"
VS_P=PZ+"in vec3 v;out vec3 d,vn;uniform vec2 som;void main(){vec3 p=pos(v,0.,vn);d=v;gl_Position=proy(p);gl_Position.xy+=som/vec2(540.,-960.)*gl_Position.w;}"
FS_P=COMUN+TX+"""in vec3 d,vn;out vec4 o;uniform sampler2D tT;uniform vec3 col;uniform float alfa,modo,brillo,celn;uniform vec3 S[14];uniform mat3 Bc;
void main(){ if(modo>1.5){if(vn.z<.05&&luzg>.1)discard;o=vec4(0,0,0,alfa);return;}
 vec3 u=normalize(d);vec4 t=tx(tT,u,.7);float l=clamp(dot(t.rgb,vec3(.4,.45,.15))*1.5,0.,1.25);float s=min(t.a*2.,1.6);vec3 c=mix(col,vec3(1.),.10*l)*(.68+.24*l)*(.24+.76*s);
 if(celn>0.){vec3 q=Bc*u;vec2 x=q.xy*sqrt(2./(1.+q.z))*6.371;float b1=-1e9,b2=-1e9;int j=0,j2=0;for(int i=0;i<14;i++){vec2 r=x-S[i].xy;float w=-dot(r,r)+S[i].z;if(w>b1){b2=b1;j2=j;b1=w;j=i;}else if(w>b2){b2=w;j2=i;}}
   float f=clamp(celn-float(j),0.,1.);float db=(b1-b2)/(2.*length(S[j].xy-S[j2].xy));float aa=length(fwidth(x));vec3 k=vec3(1.,.66,.16)*(j%3==0?1.06:j%3==1?.84:.64)*(.50+.52*l)*(.36+.64*s);k+=vec3(1.,.8,.4)*.55*f*(1.-f)*4.*.5;c=mix(c,k,smoothstep(0.,.6,f));c=mix(c,vec3(.10,.05,.02),(1.-smoothstep(.022,.022+aa*1.4,db))*.85*step(.02,celn));}
 c*=luz(vn)*(1.+brillo);o=vec4(c,1.)*alfa;}"""
VS_B=PZ+"in vec3 a,b;out VS_{vec3 a,b;}w;void main(){w.a=a;w.b=b;gl_Position=vec4(0);}"
GS="#version 330\nlayout(points) in;layout(triangle_strip,max_vertices=4) out;"+PZ.replace('#version 330','')+"in VS_{vec3 a,b;}w[];"
GS_W=GS+"out float lv;out vec3 gn;void main(){vec3 n,m;vec3 p=pos(w[0].a,0.,n),q=pos(w[0].b,0.,m),r=pos(w[0].a,1.,n),s=pos(w[0].b,1.,m);gn=normalize(cross(q-p,n));lv=0.;gl_Position=proy(p);EmitVertex();gl_Position=proy(q);EmitVertex();lv=1.;gl_Position=proy(r);EmitVertex();gl_Position=proy(s);EmitVertex();EndPrimitive();}"
FS_W="#version 330\nin float lv;in vec3 gn;out vec4 o;uniform vec3 col;void main(){vec3 c=mix(col*.55+vec3(.06),col*.16,lv);o=vec4(c*(.45+.75*abs(dot(gn,normalize(vec3(-.5,.6,.4))))),1.);}"
GS_L=GS+"""uniform float ancho;out float x;out float fz;void main(){vec3 n,m;vec3 p=pos(w[0].a,-.05,n),q=pos(w[0].b,-.05,m);fz=mix(1.,smoothstep(.02,.2,n.z),step(.1,k));vec4 a=proy(p),b=proy(q);a.z-=.0004*a.w;b.z-=.0004*b.w;vec2 R=vec2(540.,960.);vec2 s=(b.xy/b.w-a.xy/a.w)*R;float L=length(s);if(L>400.)return;vec2 t=L>1e-4?s/L:vec2(1,0);vec2 u=vec2(-t.y,t.x)*ancho/R,v=t*ancho*.35/R;
 x=-1.;gl_Position=a+vec4((-u-v)*a.w,0,0);EmitVertex();x=1.;gl_Position=a+vec4((u-v)*a.w,0,0);EmitVertex();x=-1.;gl_Position=b+vec4((-u+v)*b.w,0,0);EmitVertex();x=1.;gl_Position=b+vec4((u+v)*b.w,0,0);EmitVertex();EndPrimitive();}"""
FS_L="#version 330\nin float x;in float fz;out vec4 o;uniform vec4 tinta;uniform float suave;void main(){float a=suave>0.?exp(-x*x*5.)-.0067:smoothstep(1.,.5,abs(x));o=vec4(tinta.rgb,1.)*(tinta.a*a*fz);}"
VS_G="#version 330\nin vec4 g;out vec2 q;out float al;void main(){vec2 c[4]=vec2[4](vec2(-1,-1),vec2(1,-1),vec2(-1,1),vec2(1,1));q=c[gl_VertexID];al=g.w;gl_Position=vec4(g.xy/vec2(540.,-960.)+vec2(-1.,1.)+q*g.z/vec2(540.,960.),0.,1.);}"
FS_G="#version 330\nin vec2 q;in float al;out vec4 o;void main(){float r=dot(q,q);if(r>1.)discard;o=vec4(vec3(.74,.60,.44),1.)*al*(1.-r)*(1.-r);}"
VS_F="#version 330\nin vec2 p;out vec2 uv;void main(){uv=p;gl_Position=vec4(p,.9999,1.);}"
FS_F="""#version 330
in vec2 uv;out vec4 o;uniform vec3 gl;uniform float k,mx;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){vec2 s=vec2(540.+uv.x*540.,960.-uv.y*960.);vec3 c=mix(vec3(.012,.055,.125),vec3(.005,.010,.026),k);for(int j=0;j<2;j++){vec2 g=s/(j==0?26.:47.)+vec2(mx*(j==0?1.:.5),0.);vec2 i=floor(g),f=fract(g)-.5;float r=h1(i+float(j)*17.);if(r>.86){vec2 w=(vec2(h1(i+2.),h1(i+5.))-.5)*.7;c+=k*vec3(.75,.85,1.)*smoothstep(j==0?.085:.05,0.,length(f-w))*(.2+.7*h1(i+9.));}}
 float a=(length(s-gl.xy)-gl.z)/gl.z;c+=k*k*k*(vec3(.30,.62,1.)*exp(-max(a,0.)*30.)*.42+vec3(.05,.20,.72)*exp(-max(a,0.)*6.)*.26);o=vec4(c,1.);}"""
def wrap(a): return (a+np.pi)%(2*np.pi)-np.pi
def angulos(m): return np.arctan2(m[0],m[2]),np.arctanh(np.clip(m[1],-.99999,.99999))
class Motor:
    def __init__(s,W,H,ss=2):
        s.W,s.H=W,H;s.w,s.h=int(W*ss),int(H*ss);s.e=s.w/1080;c=s.c=moderngl.create_standalone_context(backend='egl')
        s.cb=c.texture((s.w,s.h),4,dtype='f2');s.fb=c.framebuffer([s.cb],c.depth_texture((s.w,s.h)));s.G=pickle.load(open(C+'geo.pkl','rb'))
        t=np.load(C+'tierra.npy',mmap_mode='r');s.tT=c.texture((t.shape[1],t.shape[0]),4);s.tT.write(np.ascontiguousarray(t).tobytes());s.tT.build_mipmaps();s.tT.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);s.tT.repeat_y=False;s.tT.use(0);del t
        P=lambda v,f,g=None:c.program(vertex_shader=v,fragment_shader=f,geometry_shader=g)
        s.pM=P(VS_M,FS_M);s.pP=P(VS_P,FS_P);s.pW=P(VS_B,FS_W,GS_W);s.pL=P(VS_B,FS_L,GS_L);s.pG=P(VS_G,FS_G);s.pF=P(VS_F,FS_F)
        B=lambda a,t='f4':c.buffer(np.ascontiguousarray(a,t).tobytes())
        gx=np.linspace(-np.pi,np.pi,181);gy=np.r_[-7.6,-5.5,-4.2,np.linspace(-3.4,3.4,137),4.2,5.5,7.6];n,m=len(gx),len(gy);X,Y=np.meshgrid(gx,gy);i=(np.arange((m-1)*n).reshape(m-1,n)[:,:-1]).ravel()
        s.vM=c.vertex_array(s.pM,[(B(np.stack([X,Y],-1).reshape(-1,2)),'2f','g')],B(np.stack([i,i+1,i+n,i+1,i+n+1,i+n],-1),'i4'));s.va={}
        for k,g in s.G.items():
            b=B(g['b']);s.va[k]=(c.vertex_array(s.pP,[(B(g['v']),'3f','v')],B(g['tri'],'i4')),c.vertex_array(s.pW,[(b,'3f 3f','a','b')]),c.vertex_array(s.pL,[(b,'3f 3f','a','b')]))
        s.gb=c.buffer(reserve=16*6000);s.vG=c.vertex_array(s.pG,[(s.gb,'4f/i','g')]);s.vF=c.vertex_array(s.pF,[(B([-1,-1,3,-1,-1,3]),'2f','p')])
    def set(s,p,**k):
        for n,v in k.items():
            if n in p:
                if isinstance(v,np.ndarray): p[n].write((v.T if v.shape==(3,3) else v).astype('f4').tobytes())
                else: p[n].value=v
    def cam(s,e):
        """e: lon, y (Mercator), z (px por radián), t (inclinación), k (0 mapa, 1 globo)"""
        k=e['k'];y=np.tanh(e['y']);cf=np.sqrt(1-y*y);q=k*k*(3-2*k);p0=(0.,e['y'],0.) if k<.0005 else (0.,e['y']*(1-q)+y*q,k*(cf-1));a=np.arcsin(y)*q
        return dict(k=float(k),p0=tuple(p0),ca=np.cos(a),sa=np.sin(a),ct=np.cos(e['t']),st=np.sin(e['t']),clon=float(np.radians(e['lon'])),zoom=float(e['z']),luzg=float(q),tem=tuple(e.get('tem',(0.,0.))))
    def punto(s,u,e,h=0.):
        """dirección sobre la esfera -> píxel (1080x1920) y si se ve"""
        c=s.cam(e);k=c['k'];l=wrap(np.arctan2(u[0],u[2])-c['clon']);y=float(np.clip(u[1],-.99999,.99999));cf=np.sqrt(1-y*y);ym=np.arctanh(y)
        if k<.0005: p=np.array([l,ym,h/c['zoom']]);n=np.array([0,0,1.])
        else:
            r=1+k*k*(cf-1);a=l*k;q=k*k*(3-2*k);n=np.array([(1-k+k*cf)*np.sin(a),k*y,(1-k+k*cf)*np.cos(a)]);n/=np.linalg.norm(n);p=np.array([r*np.sin(a)/k,ym*(1-q)+y*q,(r*np.cos(a)-1)/k])+n*h/c['zoom']
        p=p-c['p0'];R=lambda v,co,si:np.array([v[0],v[1]*co-v[2]*si,v[1]*si+v[2]*co]);p=R(R(p,c['ca'],c['sa']),c['ct'],-c['st']);n=R(n,c['ca'],c['sa']);w=max(1-p[2]*c['zoom']/F_,.05);return np.array([CX+p[0]*c['zoom']/w+c['tem'][0],CY-p[1]*c['zoom']/w-c['tem'][1]]),n[2]
    def pinta(s,e):
        c=s.c;s.fb.use();c.viewport=(0,0,s.w,s.h);c.clear(0,0,0,1);C_=s.cam(e);comun=dict(res=(s.w,s.h),e=s.e,tT=0,**C_)
        R=e['z']/max(C_['k'],.3);s.set(s.pF,k=float(C_['luzg']),gl=(CX+C_['tem'][0],CY+e['t']*R*.0-C_['tem'][1],R/(1+R/F_)*1.004),mx=e['lon']*.02)
        c.enable_only(0);s.vF.render();c.enable_only(moderngl.DEPTH_TEST);s.set(s.pM,osc=e['osc'],st_=e.get('st',1.3),sm=e.get('sm',1.1),om=e.get('om',1.05),tis=e['tis'],**comun);s.vM.render()
        ON=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA);BL=moderngl.BLEND
        def pieza(p,l):
            M=l['M'];m=M@v3(*s.G[l['g']]['c']);lo,_=angulos(m);s.set(p,M=M,c0=float(lo),off=float(wrap(lo-C_['clon'])+l.get('vuelta',0)),hp=float(l['h']),gr=float(l['gr']),col=COL[l['g']],**comun)
        for l in e['pz']:
            a=l['a']
            if a<=.004: continue
            v=s.va[l['g']];h=l['h'];l=dict(l);l['gr']=min(h,l.get('gr',13.))
            if l.get('hueco',0)>0:                                 # sitio de donde salió
                q=dict(l,M=np.eye(3),h=.4,gr=0.);c.enable_only(BL|moderngl.DEPTH_TEST);c.blend_func=ON;s.fb.depth_mask=False;pieza(s.pP,q);s.set(s.pP,modo=2.,alfa=.5*l['hueco'],som=(0.,0.),celn=0.);v[0].render();pieza(s.pL,q)
                for an,al,su in((9,.30,1.),(1.35,.85,0.)): c.blend_equation=moderngl.MAX if su else moderngl.FUNC_ADD;s.set(s.pL,ancho=float(an),suave=su,tinta=(*COL[l['g']],al*l['hueco']));v[2].render(moderngl.POINTS)
                s.fb.depth_mask=True;c.blend_equation=moderngl.FUNC_ADD
            if h>1.5 and C_['k']<.5:                               # sombra suave
                c.enable_only(BL);c.blend_func=ON;q=dict(l,h=.5,gr=0.);pieza(s.pP,q);r=2+h*.16
                for j in range(14): an=j*2.4;ra=r*np.sqrt((j+.5)/14);s.set(s.pP,modo=2.,alfa=.075*a*(1-2*C_['k']),som=(h*.34+ra*np.cos(an),h*.42+ra*np.sin(an)),celn=0.);v[0].render()
            if h>1.5: c.enable_only(moderngl.DEPTH_TEST);pieza(s.pW,l);v[1].render(moderngl.POINTS)
            c.enable_only(moderngl.DEPTH_TEST|BL);c.blend_func=ON;pieza(s.pP,dict(l,h=max(h,.6)));s.set(s.pP,modo=0.,alfa=a,som=(0.,0.),brillo=l.get('br',0.),celn=float(l.get('cel',0.)));v[0].render()
            pieza(s.pL,dict(l,h=max(h,.8)));s.fb.depth_mask=False
            for an,al,su in((15,.30+.35*l.get('br',0.),1.),(1.35,.85,0.)): c.blend_equation=moderngl.MAX if su else moderngl.FUNC_ADD;s.set(s.pL,ancho=float(an),suave=su,tinta=(*((np.array(COL[l['g']])*.45+.55) if su==0 else COL[l['g']]),al*a));v[2].render(moderngl.POINTS)
            s.fb.depth_mask=True;c.blend_equation=moderngl.FUNC_ADD
        g=e['granos']
        if len(g): g=np.asarray(g,'f4')[:6000];s.gb.write(g.tobytes());c.enable_only(BL);c.blend_func=ON;s.vG.render(moderngl.TRIANGLE_STRIP,vertices=4,instances=len(g))
        a=np.frombuffer(s.fb.read(components=3,dtype='f2'),np.float16).reshape(s.h,s.w,3)[::-1].astype(np.float32);a=cv2.resize(a,(s.W,s.H),interpolation=cv2.INTER_AREA)
        b=cv2.resize(np.maximum(a-.70,0),(s.W//4,s.H//4),interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.GaussianBlur(b,(0,0),s.W/110),(s.W,s.H));a=np.clip(a+b*.30,0,None)
        return np.clip(np.where(a>.8,.8+.2*(1-np.exp(-(a-.8)/.2)),a),0,1)**(1/1.10)
