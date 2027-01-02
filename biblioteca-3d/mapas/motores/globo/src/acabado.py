"""Acabado del cuadro en luz real (HDR): enfoque de cámara, objetos de cristal, metal y césped, partículas, resplandor y color.
Orden: mapa -> enfoque + rastro de movimiento -> objetos (el cristal refracta el mapa ya enfocado) -> partículas -> resplandor -> color."""
import math, numpy as np, moderngl
W, H = 1080, 1920
VERT = "#version 330\nout vec2 u; void main(){u=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.; gl_Position=vec4(u*2.-1.,0.,1.);}"
FOCO = """
#version 330
in vec2 u; out vec4 o; uniform sampler2D tx,prof; uniform mat3 mov; uniform float mueve,abre,zf,esc,t;
float h(vec2 p){p=fract(p*vec2(.1031,.1030)+t*.137); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
float lz(vec2 q){float d=textureLod(prof,q,0.).r*2.-1.; return 3./(30.05-d*29.95);}     // distancia a la cámara
float coc(float z){return clamp(1.-zf/z,-.85,1.)*abre*esc;}     // círculo de confusión en píxeles: negativo delante del foco
void main(){vec3 k=textureLod(tx,u,0.).rgb; vec2 px=vec2(textureSize(tx,0)),d=vec2(0.); if(mueve>0.){vec3 q=mov*vec3(u*2.-1.,1.); d=q.xy/q.z*.5+.5-u;} vec2 dp=d*px; float lm=length(dp),q0=smoothstep(.25,1.3,lm); d*=q0;
 float z=lz(u),c=abre>0.?coc(z):0.,r=abs(c); if(abre>0.) for(int i=0;i<6;i++){float a=float(i)*1.0472; vec2 q=u+vec2(cos(a),sin(a))*abre*esc*.6/px; r=max(r,-coc(lz(q))*.8);}     // lo desenfocado de delante también tapa lo nítido
 float T=r+lm*q0; if(T>.12){vec3 s=k; float w=1.,gm=smoothstep(2.5,9.,lm),j=h(gl_FragCoord.xy)*gm; const int N=26; for(int i=0;i<N;i++){float f=(float(i)+.5)/float(N),a=float(i)*2.39996+j*6.28,R=sqrt(f)*r; vec2 q=u+vec2(cos(a),sin(a))*R/px+d*(fract(float(i)*.618034+j)-.5); vec3 g=textureLod(tx,q,clamp(log2(max(r,1.)/3.),0.,2.)).rgb; float v=1.;      // un solo cálculo continuo: sin fronteras que se muevan por la imagen
   if(abre>0.){float zq=lz(q),cq=abs(coc(zq)); v=mix(smoothstep(R-1.,R+.5,cq),1.,smoothstep(z*.90,z*.98,zq)); v=max(v,.35*q0);} v*=1.+.6*smoothstep(.8,1.6,max(g.r,g.g)); s+=g*v; w+=v;} k=mix(k,s/w,smoothstep(.12,.6,T));}
 if(!(k.r+k.g+k.b<200.)) k=vec3(.02,.03,.05); o=vec4(k,1.);}
"""
CAJA_V = "#version 330\nuniform vec4 rec; out vec2 X; void main(){vec2 c=vec2(gl_VertexID&1,(gl_VertexID>>1)&1); X=mix(rec.xy,rec.zw,c); gl_Position=vec4(X.x/540.-1.,1.-X.y/960.,0.,1.);}"
COMUN = """
#version 330
in vec2 X; out vec4 o; uniform sampler2D fon; uniform float t,e,a;     // X: píxeles de 1080x1920; e: escala de salida; a: opacidad
float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return n2(p)*.5+n2(p*2.03+7.)*.27+n2(p*4.1+3.)*.15+n2(p*8.3+5.)*.08;}
float cel(vec2 p){vec2 i=floor(p),f=fract(p); float a_=9.,b_=9.; for(int y=-1;y<2;y++) for(int x=-1;x<2;x++){vec2 g=vec2(x,y),c=g+vec2(h2(i+g),h2(i+g+19.7))-f; float d=dot(c,c); if(d<a_){b_=a_;a_=d;} else if(d<b_) b_=d;} return sqrt(b_)-sqrt(a_);}
// estudio de luz que se refleja en el cristal y en el metal: cielo, suelo, una ventana de luz grande y otra de relleno
float panel(vec3 d,vec3 c,vec3 r,vec3 u_,vec2 s,float b){float z=dot(d,c); vec2 q=abs(vec2(dot(d,r),dot(d,u_))/max(z,.05))-s; return z>0.?smoothstep(b,-b,max(q.x,q.y)):0.;}
vec3 env(vec3 d,float b){vec3 k=mix(vec3(.10,.12,.13),mix(vec3(.62,.70,.78),vec3(.12,.27,.58),smoothstep(0.,.8,d.y)),smoothstep(-.25-b,.12+b,d.y));
 vec3 c=normalize(vec3(-.62,.62,.62)),r=normalize(cross(vec3(0,1,0),c)),v=cross(c,r); k+=vec3(5.,4.7,4.2)*panel(d,c,r,v,vec2(.30,.42),.03+b)/(1.+6.*b); c=normalize(vec3(.85,-.15,.45)); r=normalize(cross(vec3(0,1,0),c)); v=cross(c,r); return k+vec3(.9,1.15,1.5)*panel(d,c,r,v,vec2(.12,.55),.10+b);}
float ggx(float nh,float r){float q=r*r*r*r,d=nh*nh*(q-1.)+1.; return q/(3.14159*d*d);}
"""
BURBUJA = COMUN + """
uniform vec3 cen,tem; uniform float frio; uniform vec3 mol[26];
void main(){vec2 q=(X-cen.xy)/cen.z*vec2(1.,-1.); float an=atan(q.y,q.x); q/=1.+.010*sin(3.*an+t*1.7)+.007*sin(5.*an-t*1.2); float d=length(q),m=clamp((1.-d)*cen.z*e+.5,0.,1.); vec4 s=vec4(0.);
 {vec2 w=(X-cen.xy-vec2(.20,.26)*cen.z)/cen.z; float l=length(w); s.a=.40*smoothstep(1.28,.62,l); s.rgb+=tem*vec3(1.,.93,.8)*.50*exp(-pow(length(w-vec2(.34,.36))/.26,2.))*(1.-.6*frio);}      // sombra suave y luz concentrada que deja pasar el cristal
 if(m>0.){float z=sqrt(max(1.-d*d,0.)); vec3 N=vec3(q,z),I=vec3(0,0,-1),c; float L=0.;
  for(int i=0;i<3;i++){float n=1.150+.012*float(i); vec3 R=refract(I,N,1./n); float l=-2.*dot(N,R); vec3 P=N+R*l,S=refract(R,-P,n); if(dot(S,S)<.1) S=reflect(R,-P); vec2 g=P.xy+S.xy/max(-S.z,.25)*(1.9+P.z); L=l; vec2 y=(cen.xy+g*vec2(1.,-1.)*cen.z)/vec2(1080.,1920.); c[i]=textureLod(fon,vec2(y.x,1.-y.y),1.2+1.6*frio)[i];}
  c=c*exp(-L*(1.-tem)*.62)*1.04+tem*(.07+.16*pow(d,5.));      // el color entra por absorción: más cristal atravesado, más tinte
  for(int i=0;i<26;i++){vec3 p=mol[i]; float r=.040*(1.+.42*p.z),l=length(q-p.xy*(1.+.10*p.z)); float k=clamp((r-l)*cen.z*e+.5,0.,1.),br=.62+.38*p.z; vec3 w=mix(tem,vec3(1.),.45)*mix(vec3(1.),vec3(.66,.88,1.12),frio); c+=tem*exp(-max(l-r,0.)/.042)*.62*br*(1.-.35*frio); c=mix(c,w*(2.7-1.3*frio)*br*(.72+.5*sqrt(max(0.,1.-l*l/(r*r)))),k);}
  float cr=cel(q*7.+3.),fh=fb(q*9.); float es=frio*smoothstep(.52,1.02,d+.42*(fh-.5)); c=mix(c,vec3(.80,.91,1.)*(.50+.55*smoothstep(.02,.16,cr)+.25*fh),es*.62); c+=vec3(.9,1.,1.1)*es*smoothstep(.05,.0,cr)*.40;      // escarcha que crece desde el borde
  float F=.04+.96*pow(1.-z,5.); vec3 r=env(reflect(I,normalize(N+vec3(fh-.5,fh-.5,0.)*.10*es)),.02+.25*es); c=mix(c,r,min(F*.92+.02,1.)); c+=env(reflect(I,normalize(vec3(-N.xy*.92,N.z))),.10)*.045*(1.-d*d);
  s=vec4(c,1.)*m+s*(1.-m);}
 o=s*a;}
"""
LUPA = COMUN + """
uniform vec3 cen;
void main(){vec2 q=X-cen.xy; float d=length(q),R=cen.z,w=13.; vec2 n=q/max(d,1.); vec4 s=vec4(0.); s.a=.62*smoothstep(R+58.,R-8.,length(q-vec2(12.,18.)));
 float den=clamp((R-d)*e+.5,0.,1.);
 if(den>0.){float ab=1.-.10*pow(d/R,4.); vec2 p=q*ab; vec3 c=mix(vec3(.030,.052,.095),vec3(.075,.12,.19),smoothstep(220.,-240.,q.y+q.x*.4));
  float hw=70.,hx=-62.,x=p.x-hx+7.*sin((p.y+585.)/90.); c*=1.-.72*smoothstep(1.55,.35,abs(x-34.)/hw);      // sombra suave del cabello en el fondo
  float g=abs(p.x-96.); c+=vec3(1.,.66,.22)*(.30*exp(-g/16.)+.16*exp(-g/58.));      // la luz del rayo baña el fondo
  float S=x/hw,k=clamp((hw-abs(x))*e+.5,0.,1.);
  if(k>0.){float z=sqrt(max(1.-S*S,0.)),fi=asin(clamp(S,-1.,1.)),y=p.y; float v=(y+26.*z+15.*(n2(vec2(fi*2.6,y*.02))-.5)+9.*(n2(vec2(fi*7.,y*.05+4.))-.5))/27.,f=fract(v),id=floor(v); float bo=smoothstep(.0,.10,f)*smoothstep(1.,.93,f),ran=h2(vec2(id,3.));      // escamas de la cutícula, montadas unas sobre otras
   vec3 N=normalize(vec3(S,(.30-.55*f)*.55+.10*(n2(vec2(fi*24.,y*.5))-.5),z)),V=vec3(0,0,1),L1=normalize(vec3(-.55,.55,.62)),L2=normalize(vec3(.95,.05,.10)); vec3 al=mix(vec3(.20,.085,.035),vec3(.46,.225,.10),.45+.35*n2(vec2(fi*16.,y*.035))+.20*ran);
   float di=max(dot(N,L1),0.); vec3 h=normalize(L1+V); c=mix(c,al*(.16+1.25*di)*mix(.52,1.,bo)+vec3(1.,.93,.84)*ggx(max(dot(N,h),0.),.44)*.20*di+al*env(reflect(-V,N),.35)*.30,k);
   c+=k*vec3(1.,.60,.20)*(pow(max(dot(N,L2),0.),1.6)*.62*al.r*2.2+.10*pow(1.-z,3.)); }      // contraluz cálido del rayo
  float l=clamp((3.8-g)*e+.5,0.,1.); c=mix(c,vec3(3.4,2.35,.92),l);
  vec3 N=normalize(vec3(q.x,-q.y,0.)/R*.80+vec3(0,0,1.)*sqrt(max(1.-.64*d*d/(R*R),0.))); float F=.04+.96*pow(1.-N.z,5.); vec3 r=env(reflect(vec3(0,0,-1),N),.015); c=c*(1.-F)*(1.-.35*smoothstep(R*.80,R,d))+r*min(F*1.1+.012,1.);
  s=vec4(c,1.)*den+s*(1.-den);}
 float b=(d-R)/w,mk=clamp((w-abs(d-R))*e+.5,0.,1.);
 if(mk>0.){float ab=clamp(abs(b),0.,1.),pr=sign(b)*pow(ab,3.4); vec3 N=normalize(vec3(n.x*pr,-n.y*pr,sqrt(max(1.-pr*pr,.02)))); float an=atan(q.y,q.x); N=normalize(N+vec3(n.x,-n.y,0.)*.05*(n2(vec2(an*260.,b*3.))-.5)); vec3 f0=vec3(.93,.87,.76),r=env(reflect(vec3(0,0,-1),N),.07); vec3 F=f0+(1.-f0)*pow(1.-max(N.z,0.),5.); vec3 c=F*r*.95+f0*.05; c*=.55+.45*smoothstep(1.,.72,ab)+.35*smoothstep(.55,.0,abs(b+.55));      // aro de metal con canto biselado
  s=vec4(c,1.)*mk+s*(1.-mk);}
 o=s*a;}
"""
SOL = COMUN + """
uniform vec4 sol; uniform vec3 lin;     // centro, radio y brillo; línea: inicio, fin, opacidad
void main(){vec2 q=(X-sol.xy)/sol.z; float d=length(q),m=clamp((1.-d)*sol.z*e+.5,0.,1.); vec3 c=vec3(0.); float an=atan(q.y,q.x);
 float ra=fb(vec2(an*3.2,t*.12))*.6+fb(vec2(an*8.+4.,t*.18-d*.5))*.4,f=max(d-1.,0.); vec3 co=vec3(1.,.55,.18)*(exp(-f/.16)*.95+exp(-f/(.42+.55*ra))*.42*(.45+1.1*ra)+exp(-f/1.5)*.10)*smoothstep(5.4,3.2,d); co*=smoothstep(4.6,3.,d);
 if(m>0.){float z=sqrt(max(1.-d*d,0.)); vec3 N=vec3(q,z); vec2 p=vec2(atan(N.x,N.z)+t*.035,asin(clamp(N.y,-1.,1.)))*5.; p+=.6*vec2(fb(p*1.4+t*.10),fb(p*1.4+9.-t*.08)); float g=fb(p*2.2)*.62+(1.-smoothstep(.0,.5,cel(p*3.2)))*.10+fb(p*7.)*.28; c=mix(vec3(2.1,.72,.12),vec3(3.6,2.75,1.55),smoothstep(.28,.68,g)); c*=mix(vec3(.62,.42,.26),vec3(1.),pow(z,.55)); }
 vec3 k=mix(co,c,m)*sol.w; float al=m*sol.w;
 if(lin.z>0.){float s=clamp((1.7-max(abs(X.x-sol.x),max(lin.x-X.y,X.y-lin.y)))*e+.5,0.,1.)*lin.z; k=mix(k,vec3(2.0,1.75,1.25),s); al=max(al,s);}
 o=vec4(k,al)*a;}
"""
CANCHA = COMUN + """
uniform vec4 caja;     // centro x, centro y, medio ancho, medio alto en pantalla
mat3 G; const vec3 B=vec3(1.,1.,1.);
float cap(vec3 p,vec3 a_,vec3 b_,float r){vec3 q=p-a_,b=b_-a_; return length(q-b*clamp(dot(q,b)/dot(b,b),0.,1.))-r;}
float losa(vec3 p){vec3 q=abs(p)-vec3(caja.z,caja.w,9.)+5.; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-5.;}      // bloque con los cantos redondeados
float porte(vec3 p){p.x=abs(p.x); p.y=abs(p.y); float y=caja.w-9.; return min(cap(p,vec3(15.,y,8.),vec3(15.,y,24.),1.5),cap(p,vec3(0.,y,24.),vec3(15.,y,24.),1.5));}
float mapa(vec3 p){return min(losa(p),porte(p));}
vec3 nor(vec3 p){vec2 k=vec2(.6,-.6); return normalize(k.xyy*mapa(p+k.xyy)+k.yyx*mapa(p+k.yyx)+k.yxy*mapa(p+k.yxy)+k.xxx*mapa(p+k.xxx));}
vec4 uno(vec2 q){vec3 ro=G*vec3(q*(1.-0.),260.),rd=G*normalize(vec3(q/2600.,-1.)); float x=0.,d=9.; int i=0; for(;i<46;i++){d=mapa(ro+rd*x); if(d<.15||x>520.) break; x+=d*.95;} if(d>.6) return vec4(0.);
 vec3 p=ro+rd*x,N=nor(p),L=normalize(vec3(-60.,330.,210.)-p),V=-rd; bool po=porte(p)<losa(p); vec3 al; float ru=.72;
 if(po){al=vec3(.92);ru=.3;} else if(p.z>5.&&N.z>.55){float ym=p.y/caja.w,f=step(.5,fract((p.y+caja.w)/(caja.w*2.)*4.)); float gr=n2(p.xy*vec2(1.7,.55))*.5+n2(p.xy*vec2(3.1,1.2)+7.)*.5; al=mix(vec3(.055,.20,.045),vec3(.10,.31,.07),f)*(.62+.75*gr); N=normalize(N+vec3(gr-.5,n2(p.xy*2.3+3.)-.5,0.)*.45);
  vec2 A=abs(p.xy); float w=caja.z-9.,hh=caja.w-9.,l=min(abs(max(A.x-w,A.y-hh)),max(A.x-w,A.y-hh)<0.?min(abs(p.y),abs(length(p.xy)-22.)):9.); vec2 c=vec2(A.x,hh-A.y); if(A.y<hh){l=min(l,abs(max(c.x-42.,c.y-34.))); l=min(l,abs(max(c.x-20.,c.y-12.)));} al=mix(al,vec3(.88,.91,.86),smoothstep(1.9,.9,l)*(.80+.2*gr));}
 else {float v=n2(vec2(atan(p.y,p.x)*22.,p.z*.6)); al=mix(vec3(.17,.10,.055),vec3(.32,.20,.11),v)*(p.z>2.5?.6:1.); if(p.z>4.5) al=vec3(.06,.19,.04);}
 float s=1.,y=2.5; for(int j=0;j<14;j++){float g=mapa(p+N*.8+L*y); s=min(s,7.*g/y); y+=clamp(g,2.,16.); if(s<.01) break;} s=smoothstep(0.,1.,clamp(s,0.,1.)); float ao=clamp(.45+.55*mapa(p+N*7.)/7.,0.,1.);
 vec3 h=normalize(L+V); vec3 k=al*(vec3(1.9,1.55,1.10)*max(dot(N,L),0.)*s*1.25+vec3(.20,.27,.40)*ao*(.6+.4*N.z))+vec3(1.,.85,.6)*ggx(max(dot(N,h),0.),ru)*.045*s*max(dot(N,L),0.)+env(reflect(rd,N),ru)*.03*ao; return vec4(k,1.);}
void main(){float y=.30*sin(t*.75-.6)-.34,x=-.34; mat3 Y=mat3(cos(y),0,sin(y),0,1,0,-sin(y),0,cos(y)),Z=mat3(1,0,0,0,cos(x),-sin(x),0,sin(x),cos(x)); G=transpose(Z*Y); vec2 q=(X-caja.xy)*vec2(1.,-1.); vec4 s=vec4(0.); float p=.25/e; for(int i=0;i<4;i++) s+=uno(q+vec2(i&1,i>>1)*2.*p-p)*.25; o=s*a;}
"""
PUN_V = "#version 330\nin vec4 dat; in vec4 col; out vec2 u; out vec4 c; out vec2 g; uniform float e; void main(){vec2 k=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.; float r=dat.z+dat.w+1.5/e; u=k*r; c=col; g=dat.zw; vec2 X=dat.xy+u; gl_Position=vec4(X.x/540.-1.,1.-X.y/960.,0.,1.);}"
PUN_F = "#version 330\nin vec2 u; in vec4 c; in vec2 g; out vec4 o; uniform float e; void main(){float d=length(u),r=g.x; float k=g.y>r*1.2?exp(-pow(d/(r+g.y)*2.1,2.)):clamp((r+g.y*.5-d)/max(g.y,1./e)+0.,0.,1.); k*=1.+.35*smoothstep(.55,.95,d/(r+.01))*step(7.,r); o=vec4(c.rgb*c.a*k,c.a*k*.55);}"      # copos: disco con el borde algo más vivo si está desenfocado
BAJA = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform float um; void main(){vec2 p=1./vec2(textureSize(tx,0)); vec3 k=texture(tx,u).rgb*4.; k+=texture(tx,u+p).rgb+texture(tx,u-p).rgb+texture(tx,u+vec2(p.x,-p.y)).rgb+texture(tx,u+vec2(-p.x,p.y)).rgb; k*=.125; if(um>0.){k=min(k,vec3(6.)); float l=max(k.r,max(k.g,k.b)),s=clamp(l-um+.22,0.,.44); s=s*s/.88; k*=max(s,l-um)/max(l,1e-4);} o=vec4(k,1.);}"
SUBE = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform float g; void main(){vec2 p=1.2/vec2(textureSize(tx,0)); vec3 k=texture(tx,u).rgb*4.; k+=(texture(tx,u+vec2(p.x,0.)).rgb+texture(tx,u-vec2(p.x,0.)).rgb+texture(tx,u+vec2(0.,p.y)).rgb+texture(tx,u-vec2(0.,p.y)).rgb)*2.; k+=texture(tx,u+p).rgb+texture(tx,u-p).rgb+texture(tx,u+vec2(p.x,-p.y)).rgb+texture(tx,u+vec2(-p.x,p.y)).rgb; o=vec4(k/16.*g,1.);}"
COLOR = """
#version 330
in vec2 u; out vec4 o; uniform sampler2D tx,res; uniform float t,fade,vig; float h(vec2 p){p=fract(p*vec2(.1031,.1030)+t*.137); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
void main(){vec3 k=max(texture(tx,u).rgb,0.); k+=texture(res,u).rgb*vec3(.170,.158,.152); k=pow(k,vec3(.90))*1.18; vec3 m=min(k,1.); k=mix(k,m*m*(3.-2.*m)+max(k-1.,0.),.40); vec3 x=max(k-.70,0.); k=min(k,.70)+.30*(1.-exp(-x/.30));      // curva de película: las luces se doblan sin quemarse
 float l=dot(k,vec3(.3,.55,.15)),s=max(k.r,max(k.g,k.b))-min(k.r,min(k.g,k.b)); k=mix(vec3(l),k,1.05+.16*(1.-smoothstep(.0,.45,s))); k*=mix(vec3(.90,.99,1.09),mix(vec3(1.065,1.005,.925),vec3(1.0,.995,1.03),smoothstep(-.02,.22,k.b-k.r)),smoothstep(.06,.66,l)); k=max(k+vec3(-.006,.000,.008)*(1.-smoothstep(0.,.3,l)),0.);      // sombras frías, luces cálidas
 vec2 q=(u-.5)*vec2(1.,1.15); k*=1.-vig*smoothstep(.28,.80,length(q)); k+=(h(gl_FragCoord.xy)-.5)*.016; o=vec4(k*fade,1.);}
"""
class Acabado:
    def __init__(s, e):
        c = s.c = e.c; s.e = e; w, h = e.sal; P = lambda f, v=VERT: c.program(vertex_shader=v, fragment_shader=f); s.k = w / W
        s.foco, s.baja, s.sube, s.col = P(FOCO), P(BAJA), P(SUBE), P(COLOR); s.ob = {n: P(f, CAJA_V) for n, f in (("burbuja", BURBUJA), ("lupa", LUPA), ("sol", SOL), ("cancha", CANCHA))}; s.pun = P(PUN_F, PUN_V); s.va = {id(q): c.vertex_array(q, []) for q in (s.foco, s.baja, s.sube, s.col, *s.ob.values())}
        def T(a, b): q = c.texture((max(2, a), max(2, b)), 4, dtype="f2"); q.repeat_x = q.repeat_y = False; q.filter = moderngl.LINEAR, moderngl.LINEAR; return q
        s.A, s.B = T(w, h), T(w, h); s.A.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; s.A.build_mipmaps(); s.fA, s.fB = c.framebuffer([s.A]), c.framebuffer([s.B]); b = 540 / 2; s.niv = [T(int(b / 2 ** i), int(b * 16 / 9 / 2 ** i)) for i in range(6)]; s.fn = [c.framebuffer([q]) for q in s.niv]      # el resplandor se calcula al mismo tamaño en la ligera y en la final
        s.pre = P("#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; void main(){o=vec4(textureLod(tx,u,0.).rgb,1.);}"); s.va[id(s.pre)] = c.vertex_array(s.pre, [])
    def pasa(s, p, fb, tx, **k): fb.use(); tx.use(0); s.e.set(p, tx=0, **k); s.va[id(p)].render(moderngl.TRIANGLES, vertices=3)
    def pinta(s, v, fr, t, v2):
        c, e = s.c, s.e; c.disable(moderngl.DEPTH_TEST | moderngl.BLEND | moderngl.CULL_FACE); e.dp.use(1); s.foco["prof"].value = 1; z, ab = fr.foco
        s.pasa(s.foco, s.fA, e.rt, mueve=0. if v2 is None else 1., mov=v.hacia(v2) if v2 is not None else np.eye(3), abre=ab, zf=z, esc=s.k, t=(t * 7.13) % 5); s.pasa(s.pre, s.fB, s.A); ob = [q for q in fr.objetos if q[1]["a"] > .003]
        if any(q[0] == "burbuja" for q in ob): s.A.build_mipmaps()
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.fB.use()
        for n, u in ob: p = s.ob[n]; s.A.use(0); s.e.set(p, fon=0, t=t, e=s.k, **u); s.va[id(p)].render(moderngl.TRIANGLE_STRIP, vertices=4)
        if fr.puntos:
            d = np.concatenate(fr.puntos).astype("f4"); d = d[(d[:, 7] > .004) & (d[:, 0] > -120) & (d[:, 0] < W + 120) & (d[:, 1] > -120) & (d[:, 1] < H + 120)]
            if len(d): b = c.buffer(d.tobytes()); a = c.vertex_array(s.pun, [(b, "4f 4f/i", "dat", "col")]); s.pun["e"].value = s.k; a.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=len(d)); a.release(); b.release()
        c.disable(moderngl.BLEND); s.B.build_mipmaps() if s.k > .75 else None; s.B.filter = (moderngl.LINEAR_MIPMAP_LINEAR if s.k > .75 else moderngl.LINEAR), moderngl.LINEAR
        for i, f in enumerate(s.fn): s.pasa(s.baja, f, s.B if i == 0 else s.niv[i - 1], um=.92 if i == 0 else 0.)
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE
        for i in range(len(s.fn) - 1, 0, -1): s.pasa(s.sube, s.fn[i - 1], s.niv[i], g=.86)
        c.disable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.niv[0].use(2); s.pasa(s.col, e.fo, s.B, res=2, t=(t * 7.13) % 5, fade=fr.fade, vig=.32);
        return np.frombuffer(e.fo.read(components=3, alignment=1), np.uint8).reshape(e.sal[1], e.sal[0], 3)[::-1]
