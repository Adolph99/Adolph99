"""Motor: globo con satélite real por niveles, relieve por rayos, países-torre con ventanas encendidas, edificios reales, gente-luz y acabado HDR."""
import math, os, numpy as np, moderngl, cv2
import lugares; from geo import mx, my, CACHE
from camara import *
W, H = 1080, 1920; ESC = float(os.environ.get("ESC", .5))
ESFERA = """
uniform vec4 glo; uniform vec3 ojo; uniform mat4 vp;
float shs(float x){return abs(x)<.12?x*(1.+x*x/6.):sinh(x);}
vec3 N_=vec3(0.,0.,1.);
vec3 esf(vec3 q){float dl=q.x*glo.z,dp=q.y*glo.z,c0=glo.y,s0=glo.x,ch0=1./c0,sh0=s0/c0,sh=sh0*cosh(dp)+ch0*shs(dp),cf=1./sqrt(1.+sh*sh),sf=sh*cf;
 float df=2.*shs(dp*.5)*(ch0*cosh(dp*.5)+sh0*shs(dp*.5))*cf*c0, sl=sin(dl*.5),v=2.*sl*sl, cd=cf*c0+sf*s0, w1=cd>.3?df*df/(1.+sqrt(max(0.,1.-df*df))):1.-cd;
 float e=cf*sin(dl),n=df+cf*s0*v,u1=-(w1+cf*c0*v); N_=vec3(e,n,1.+u1); return vec3(e,n,u1)*glo.w+N_*q.z;}
vec2 plano(vec3 l){float R=glo.w; vec3 c=vec3(l.xy,l.z+R); float m=length(c); l-=c/m*((2.*R*l.z+dot(l,l))/(m+R)); float e=c.x/m,n=c.y/m,u=c.z/m,sf=clamp(n*glo.y+u*glo.x,-.99999,.99999),a=(l.y*glo.y+l.z*glo.x)/R; if(l.z<-.2*R) a=sf-glo.x;
 float x=clamp(a/(1.-sf*glo.x),-.999999,.999999),dp=abs(x)<.05?x*(1.+x*x/3.):.5*log((1.+x)/(1.-x)); return vec2(atan(e,u*glo.y-n*glo.x),dp)/glo.z;}
float ru1(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);}
float ruido(vec2 v){vec2 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);return mix(mix(ru1(i),ru1(i+vec2(1,0)),f.x),mix(ru1(i+vec2(0,1)),ru1(i+vec2(1,1)),f.x),f.y);}
// color de la torre: depende solo de la altura, o sea, de la densidad
vec3 rampa(float d){d=d/1000.; vec3 k=mix(vec3(1.,.62,.16),vec3(1.,.40,.08),smoothstep(.4,2.2,d)); k=mix(k,vec3(1.,.16,.09),smoothstep(2.2,8.,d)); k=mix(k,vec3(1.,.10,.42),smoothstep(8.,13.,d)); return mix(k,vec3(.80,.42,1.),smoothstep(13.,19.5,d));}
"""
TEXS = """
uniform sampler2DArray cA,cB,hA,hB,nA,nB; uniform sampler2D cW,nW,sdA,sdB; uniform vec4 oA,oB; uniform vec2 sA,sB; uniform vec4 gq; uniform float kz;     // o: centro y escala; s: niveles, tamaño de la silueta
// elige el nivel que toca según la distancia al centro del país y el tamaño del píxel en el suelo
vec4 capas(sampler2DArray T,vec2 q,vec4 o,float L,float fp,float N,out float w){vec2 d=q*vec2(1.,-1.)+o.xy; float m=max(max(abs(d.x),abs(d.y))*o.z,1e-6),kp=log2(.485/m),ki=-log2(fp*o.z*N); w=smoothstep(0.,.35,kp); if(kp<=0.) return vec4(0.);
 float k=min(floor(kp),clamp(ceil(ki),0.,L-1.)); vec4 a=textureLod(T,vec3(.5+d*o.z*exp2(k),k),max(0.,k-ki)); if(k>0.){float f=k==floor(kp)?1.-smoothstep(0.,.35,kp-k):0.; if(f>0.) a=mix(a,textureLod(T,vec3(.5+d*o.z*exp2(k-1.),k-1.),max(0.,k-1.-ki)),f);} return a;}
vec2 mundo(vec2 q){return vec2(gq.x+q.x*gq.z,gq.y-q.y*gq.z);}
vec4 suelo(vec2 q,float fp){vec2 m=mundo(q); vec4 c=textureLod(cW,vec2(fract(m.x),m.y),max(0.,log2(fp*gq.z*4096.))); float w; vec4 a=capas(cB,q,oB,sB.x,fp,2048.,w); c=mix(c,a,w); a=capas(cA,q,oA,sA.x,fp,2048.,w); return mix(c,a,w);}
float luces(vec2 q,float fp){vec2 m=mundo(q); float c=textureLod(nW,vec2(fract(m.x),m.y),max(0.,log2(fp*gq.z*8192.))).r,w; float a=capas(nB,q,oB,min(sB.x,4.),fp,2048.,w).r; c=mix(c,a,w); a=capas(nA,q,oA,min(sA.x,4.),fp,2048.,w).r; return mix(c,a,w);}
float alto(vec2 q,float fp){float w,c; c=capas(hB,q,oB,sB.x,fp,1024.,w).r*w; float a=capas(hA,q,oA,sA.x,fp,1024.,w).r; return mix(c,a,w)*kz;}
float silA(vec2 q){vec2 u=(q*vec2(1.,-1.)+oA.xy)*oA.w/sA.y+.5; vec2 e=abs(u-.5); return textureLod(sdA,u,0.).r+max(0.,max(e.x,e.y)-.5)*sA.y;}   // distancia al país, en anchos de su encuadre
float silB(vec2 q){vec2 u=(q*vec2(1.,-1.)+oB.xy)*oB.w/sB.y+.5; vec2 e=abs(u-.5); return textureLod(sdB,u,0.).r+max(0.,max(e.x,e.y)-.5)*sB.y;}
"""
LLENO = "#version 330\nout vec2 u; void main(){u=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.; gl_Position=vec4(u*2.-1.,0.,1.);}"
SUELO = "#version 330\nin vec2 u; layout(location=0) out vec4 o;" + ESFERA + TEXS + """
const vec3 HOR=vec3(.026,.056,.130),TIB=vec3(.034,.016,.004); uniform mat3 rayo; uniform float pix,hmax,dia,nlu,tie,apaga; uniform vec3 sol; uniform vec4 tA,tB,esA; uniform vec3 faro; uniform float faroI;  // t: altura de la torre, brillo del contorno, luz de la torre, resalte
float zz(vec3 l){float R=glo.w; return (2.*R*l.z+dot(l,l))/(length(vec3(l.xy,l.z+R))+R);}
vec3 estrellas(vec3 d){vec3 a=abs(d); vec2 v=a.x>a.y&&a.x>a.z?d.yz/a.x:a.y>a.z?d.xz/a.y+7.:d.xy/a.z+13.; v*=190.; vec2 i=floor(v); float r=ru1(i); vec2 c=vec2(ru1(i+3.1),ru1(i+8.7))*.7+.15; float l=length(fract(v)-c); return vec3(.75,.85,1.)*step(.955,r)*exp(-l*l*160.)*(.25+2.2*pow(ru1(i+21.),5.));}
void main(){ vec3 d=normalize(rayo*vec3(u*2.-1.,1.)); float R=glo.w,b=dot(ojo,d)+R*d.z,c=2.*R*ojo.z+dot(ojo,ojo),D=b*b-c;
 if(b>=0.||D<=0.){ // espacio y atmósfera
  vec3 C=vec3(ojo.xy,ojo.z+R); float t=max(-b,0.); vec3 q=C+d*t; float a=max((length(q)-R)/R,0.); float g=b<0.?exp(-a/.006)*.85+exp(-a/.022)*.32+exp(-a/.07)*.07:0.; float dl=smoothstep(-.5,.7,dot(normalize(q),sol)); vec3 k=vec3(.0022,.0032,.0075)+estrellas(mat3(esA.x,0.,esA.y,0.,1.,0.,-esA.y,0.,esA.x)*d)*(1.-min(g*2.,1.)); k+=mix(vec3(.10,.34,1.),vec3(.04,.14,.75),smoothstep(0.,.03,a))*g*(.18+.75*dl);
  float cer=1.-smoothstep(.004,.05,gq.z); if(cer>0.){ // visto desde cerca del suelo: cielo de anochecer
   float el=max(d.z+sqrt(max(1.-pow(R/(R+ojo.z),2.),0.)),0.); vec3 ce=HOR*(exp(-el*4.5)*.75+exp(-el*16.)*.55)+TIB*exp(-el*14.)+vec3(.0022,.0036,.009)+estrellas(mat3(esA.x,0.,esA.y,0.,1.,0.,-esA.y,0.,esA.x)*d)*smoothstep(.05,.45,el); k=mix(k,ce,cer);}
  o=vec4(k,1.); gl_FragDepth=.99999; return;}
 float t=c/(-b+sqrt(D)); vec3 l=ojo+d*t; vec3 n=normalize(vec3(l.xy,l.z+R)); float inc=max(-dot(n,d),.02),z=0.;
 if(hmax>0.){ // relieve: el rayo avanza hasta tocar el terreno
  float D1=b*b-(c-hmax*(2.*R+hmax)),t0=max(-b-sqrt(max(D1,0.)),.02),dt=(t-t0)/36.,ta=t0,fa=1.; bool ok=false; for(int i=1;i<=36;i++){float tb=t0+dt*float(i); vec3 q=ojo+d*tb; float f=zz(q)-alto(plano(q),tb*pix); if(f<=0.||i==36){float e=tb,fe=min(f,-1e-7); for(int j=0;j<4;j++){float m=mix(ta,e,clamp(fa/(fa-fe),.1,.9)); q=ojo+d*m; float fm=zz(q)-alto(plano(q),m*pix); if(fm>0.){ta=m;fa=fm;}else{e=m;fe=fm;}} t=mix(ta,e,clamp(fa/(fa-fe),0.,1.)); break;} ta=tb; fa=f;}
  l=ojo+d*t; z=zz(l); }
 vec2 q=plano(l); float fp=t*pix/pow(max(inc,.12),.55); vec4 s=suelo(q,fp); vec3 alb=pow(s.rgb,vec3(2.1)); float sh=s.a*2.; float agua=smoothstep(.0,.07,s.b-1.12*s.r);
 float luna=.5+.5*dot(n,sol); luna=mix(luna*luna,1.,.25); float relieve=mix(1.,sh*sh,.85);
 vec3 k=alb*relieve*(vec3(.40,.60,1.05)*(1.-dia)*.62+vec3(1.12,1.02,.90)*dia*1.35)*luna; k+=alb*vec3(.10,.17,.30)*.35;
 // brillo de la luna en el mar
 vec3 V=-d,ng=n; float cerca=1.-smoothstep(.02,.08,gq.z); vec2 olas=vec2(0.);
 if(agua>.01&&cerca>0.){vec2 w=(q*vec2(1.,-1.)+oA.xy)*oA.w*130.; float vv=smoothstep(.020,.004,fp); vec2 w2=w*2.3; olas=vec2(ruido(w+tie*.35)+.6*ruido(w2-tie*.5)-.8,ruido(w+vec2(31.,-tie*.32))+.6*ruido(w2+vec2(tie*.45,17.))-.8)*vv*cerca; ng=normalize(n+vec3(olas*.075,0.));}
 vec3 hv=normalize(V+sol); float esp=pow(max(dot(ng,hv),0.),mix(60.,150.,cerca))*agua; k+=vec3(.20,.30,.46)*esp*mix(.20,1.5,cerca)*(1.-dia*.5); k+=vec3(.05,.11,.24)*pow(1.-max(dot(ng,V),0.),4.)*agua*cerca*1.1;
 float lu=luces(q,fp); vec3 amb=vec3(1.,.60,.24);
 float da=silA(q)/oA.w,db=silB(q)/oB.w; // distancia al país en anchos de cuadro
 float en=smoothstep(fp,-fp,da); k+=mix(amb,vec3(1.,.82,.55),lu)*pow(lu,1.6)*nlu*mix(1.,apaga,1.-en*step(.5,esA.z));
 float tapa=1.;
 for(int i=0;i<2;i++){vec4 T=i==0?tA:tB; if(T.x+T.y+T.z+T.w<=0.) continue; float dd=i==0?da:db; float alt_=T.x; vec3 col=i==0?rampa(max(T.x/oA.w*gq.w,250.)):rampa(max(T.x/oB.w*gq.w,250.));
  // sombra de la torre
  if(T.x>1e-4&&dd>0.){float so=1.,tg=sol.z/length(sol.xy); vec2 L=normalize(sol.xy); for(int j=1;j<=22;j++){float e=T.x/tg*pow(float(j)/22.,1.5); vec2 p=q+L*e; float x=(i==0?silA(p):silB(p))/(i==0?oA.w:oB.w); so=min(so,smoothstep(-.02,.02,x/(.4+e*4.)+0.));} k*=mix(1.,.30,(1.-so)*min(1.,T.x*30.));}
  if(i==0&&T.x>1e-3&&dd>0.&&agua>.05){ // la torre reflejada en el agua, movida por las olas
   vec3 rf=reflect(d,normalize(n+vec3(olas*.09,0.))); float lh=max(length(rf.xy),1e-3),tn=max(rf.z,.02)/lh; vec2 L=rf.xy/lh; float e=0.,hit=0.; for(int j=0;j<18;j++){float x=silA(q+L*e)/oA.w; if(x<.0006){hit=1.; break;} e+=max(x*.92,.0012); if(e*tn>T.x) break;} float hh=e*tn; if(hit>0.&&hh<T.x){float dn=hh/oA.w*gq.w; float fl=.55+.45*step(.4,fract(hh/oA.w/.0105)); k+=rampa(dn)*(.34*fl+.5*exp(-hh/.01))*(1.-smoothstep(.35,1.,hh/T.x))*agua*(.10+.9*pow(1.-max(dot(n,V),0.),2.5))*1.25*smoothstep(0.,.02,T.x);}}
  // la torre alumbra el suelo que la rodea
  float g=exp(-max(dd,0.)/(.018+.10*sqrt(T.x)))*.75+exp(-max(dd,0.)/(.10+.55*T.x))*.20; k+=(alb*relieve*2.2+.010+vec3(.02)*agua)*col*g*T.z;
  float li=exp(-pow(dd/max(fp*1.1,.0011),2.)); k+=col*T.y*(li*2.4+exp(-abs(dd)/.010)*.35+exp(-abs(dd)/.035)*.10); k+=(alb*relieve*1.6+.02*col)*smoothstep(fp,-fp,dd)*T.w; }
 if(faroI>0.) k+=(alb*2.+.01)*faro*faroI;
 // aire: la distancia y el borde del globo se vuelven azules
 float glb=smoothstep(.02,.2,gq.z),fr=pow(1.-min(inc,1.),mix(5.,3.,glb)); float ld=smoothstep(-.6,.8,dot(n,sol)); float cer=1.-smoothstep(.004,.05,gq.z); k=mix(k,mix(vec3(.05,.16,.46)*(.25+.9*ld),HOR*1.30+TIB*smoothstep(.7,1.,fr),cer),min(mix(.85,1.,cer),fr*mix(.9,1.15,cer))); float le=max(length(l-ojo)-length(ojo-vec3(0.,0.,ojo.z*0.))*1.,0.); k=mix(k,mix(HOR*.85,HOR*1.30+TIB,smoothstep(3.,16.,le)),(1.-exp(-le*.35))*(1.-glb)*mix(.85,1.,smoothstep(3.,12.,le)));
 o=vec4(k,1.); vec4 v=vp*vec4(l,1.); gl_FragDepth=clamp(v.z/v.w*.5+.5,0.,.99998); }"""
MURO_V = "#version 330\nin vec2 q; in float s; in vec2 n; in float z; uniform vec3 loc; uniform float alt_; out float S; out float Z; out vec3 P; out vec3 Nn;" + ESFERA + "void main(){vec2 p=q*loc.z+loc.xy; float h=mix(-.03*loc.z,alt_,z); P=esf(vec3(p,h)); vec3 u=N_; S=s; Z=h/loc.z; vec3 e=normalize(vec3(1.,0.,-u.x/max(u.z,.1))),no=normalize(cross(u,e)); Nn=normalize(e*n.x+no*n.y); gl_Position=vp*vec4(P,1.);}"
MURO_F = "#version 330\nin float S,Z; in vec3 P,Nn; out vec4 o;" + ESFERA + """
uniform float hz,porH,tie,pulso,fin; uniform vec3 sol; uniform vec2 celda;     // hz: altura total en anchos del encuadre; porH: hab/km² por unidad de altura
float caja(float x,float a,float w){return clamp((a-abs(x))/w+.5,0.,1.);}
void main(){ if(Z<-.0005&&hz<=0.) discard; vec2 g=vec2(S,Z)/celda,fw=max(fwidth(g),1e-4); vec2 i=floor(g),f=fract(g)-.5; float dens=Z*porH; vec3 col=rampa(dens);
 float an=smoothstep(.95,.35,max(fw.x,fw.y)); float ran=ru1(i+.5),r2=ru1(i+17.3); float enc=step(.36,ran)*(.30+1.3*pow(r2,1.6))*(.86+.14*sin(tie*(1.+3.*r2)+r2*40.)); float v=caja(f.x,.30,fw.x)*caja(f.y,.31,fw.y); float ven=mix(.215,v*enc,an);
 vec3 V=normalize(ojo-P); float F=pow(1.-max(abs(dot(V,Nn)),0.),3.); float ll=.55+.45*max(dot(Nn,sol),0.);
 vec3 k=col*vec3(.050,.042,.045)*ll+vec3(.008,.012,.022)+vec3(.05,.09,.18)*F*.8;       // cristal oscuro
 vec3 lv=mix(col,vec3(1.,.86,.62),.34*r2*an); k+=lv*ven*2.35;
 float pi=fract(dens/500.); float fz=max(fwidth(dens/500.),1e-4); float raya=caja(min(pi,1.-pi),.012,fz)*min(1.,.03/fz); k+=col*raya*1.6*step(60.,dens);     // una línea cada 500 hab/km²
 float base=exp(-max(Z,0.)/.012); k+=col*base*1.2; float bo=exp(-(hz-Z)/.0045); k+=mix(col,vec3(1.,.9,.7),.45)*bo*(2.6+5.*pulso); float on=exp(-pow((Z-hz*fract(tie*.42))/(.02+.03*hz),2.)); k+=col*on*.35*ven*4.;
 o=vec4(k*fin,1.);}"""
TAPA_V = "#version 330\nin vec2 q; uniform vec3 loc; uniform float alt_; out vec2 p; out vec3 P;" + ESFERA + "void main(){p=q*loc.z+loc.xy; P=esf(vec3(p,alt_)); gl_Position=vp*vec4(P,1.);}"
TAPA_F = "#version 330\nin vec2 p; in vec3 P; out vec4 o;" + ESFERA + TEXS + """
uniform float hz,porH,pulso,pix,fin; uniform int cual; uniform vec3 sol;
void main(){float fp=length(P-ojo)*pix*1.25; vec4 s=suelo(p,fp); vec3 alb=pow(s.rgb,vec3(1.75)); alb/=1.+2.6*dot(alb,vec3(.3,.55,.15)); alb*=1.28; float sh=s.a*2.; vec3 k=alb*mix(1.,sh*sh,.9)*vec3(1.30,1.18,1.00)*1.75; vec3 col=rampa(hz*porH); float d=-(cual==0?silA(p):silB(p)); k+=col*(exp(-max(d,0.)/.0035)*(1.7+4.*pulso)+exp(-max(d,0.)/.022)*.35); o=vec4(k*fin,1.);}"""
EDI_V = "#version 330\nin vec2 q; in float z; in vec3 n; in float s; in vec2 c; in vec3 e; uniform vec3 loc; uniform float alt_,mzk,quien; out vec3 P,Nn; out vec4 D; out float de,sub; out vec2 qq;" + ESFERA + TEXS + """
void main(){vec2 p=q*loc.z+loc.xy,pc=c*loc.z+loc.xy; float te=alto(pc,.0012); float su=smoothstep(0.,.05*loc.z,alt_); sub=su; float h=e.y>.5?te*(1.-su)+alt_:te; float zz=e.x*loc.z*mzk; h+=z>.5?zz:(e.y>.5&&su>0.?0.:-.03*loc.z); P=esf(vec3(p,h)); Nn=n; D=vec4(s,z*e.x,e.z,e.x); de=e.y; qq=p; if((quien>0.&&e.y<.5&&quien<2.)) {} gl_Position=vp*vec4(P,1.);}"""
EDI_F = "#version 330\nin vec3 P,Nn; in vec4 D; in float de,sub; in vec2 qq; out vec4 o;" + ESFERA + TEXS + """
uniform float hz,porH,pix,luzT,tie,mk,fin; uniform vec3 sol;
float caja(float x,float a,float w){return clamp((a-abs(x))/w+.5,0.,1.);}
void main(){float fp=length(P-ojo)*pix; vec3 alb=pow(suelo(qq,fp*3.).rgb,vec3(1.8)); vec3 N=normalize(Nn); float dl=max(dot(N,sol),0.); float te=step(.5,N.z); vec3 pie=mix(vec3(.20,.18,.16),alb*1.3+.05,.45); vec3 col=rampa(max(hz*porH,250.)); vec3 k;
 float dd=max(silA(qq),0.)/oA.w; { k=pie*(vec3(.34,.50,.92)*dl*.72+vec3(.06,.09,.16)); k+=pie*col*luzT*(exp(-dd/.05)*1.1+exp(-dd/.25)*.35)*(te>.5?.45:1.); } if(de>.5) k=mix(k,pie*(vec3(1.35,1.18,.95)*dl*1.5+vec3(.30,.38,.55)*.6),sub);
 if(te<.5){k*=.45+.55*smoothstep(0.,.35,D.y/max(D.w,1e-5)); vec2 g=vec2(D.x/mk/.0011,D.y/mk/.00105),fw=max(fwidth(g),1e-4),i=floor(g),f=fract(g)-.5; float an=smoothstep(.95,.35,max(fw.x,fw.y)),r=ru1(i+D.z*91.); float v=caja(f.x,.24,fw.x)*caja(f.y,.28,fw.y)*step(.66,r)*(.4+r); k+=vec3(1.,.66,.30)*mix(.045,v,an)*(de>.5?.9:.85);}
 float le=length(P-ojo); k=mix(k,vec3(.026,.056,.130),1.-exp(-max(le-2.9,0.)*.45)); o=vec4(k*fin,1.);}"""
HAZ_V = "#version 330\nin vec3 pos; in vec3 nor; in float z; in float al; uniform mat4 vp; out vec3 P,N; out float Z,A; void main(){P=pos;N=nor;Z=z;A=al; gl_Position=vp*vec4(pos,1.);}"
HAZ_F = "#version 330\nin vec3 P,N; in float Z,A; out vec4 o;" + ESFERA.replace("uniform mat4 vp;", "") + "uniform float tie; void main(){vec3 V=normalize(ojo-P); float f=max(dot(V,normalize(N)),0.); vec3 c=rampa(Z); float y=fract(Z/500.),w=max(fwidth(Z/500.),1e-4); float r=clamp((.10-min(y,1.-y))/w+.5,0.,1.)*min(1.,.25/w); float bo=exp(-(A-Z)/260.); float on=exp(-pow(fract(Z/5200.-tie*.35)-.5,2.)*60.); o=vec4(c*(.42+1.15*pow(f,1.6)+.45*r+.6*on)+mix(c,vec3(1.,.9,.75),.6)*bo*3.,1.);}"
GEN_V = "#version 330\nin vec3 a,b; in vec3 e; uniform mat3 M; uniform mat4 vp; uniform vec3 ojo; uniform float R,t,dur,tam; out vec4 c; void main(){float u=clamp((t-e.x)/(dur*(.75+.5*e.y)),0.,1.); float v=u*u*(3.-2.*u); float an=acos(clamp(dot(a,b),-1.,1.)); vec3 d=an<1e-3?b:(sin((1.-v)*an)*a+sin(v*an)*b)/sin(an); float h=sin(3.14159*v)*(.03+.16*an)*(.7+.6*e.z); vec3 q=M*d,P=q*R*(1.+h)-vec3(0.,0.,R); gl_Position=vp*vec4(P,1.); float vis=dot(q,normalize(ojo-P))>-.0||h>.05?1.:0.; float on=smoothstep(0.,.06,u)*(1.-smoothstep(.90,1.,u)); c=vec4(mix(vec3(1.,.66,.30),vec3(1.,.84,.58),e.y)*on*vis*(.45+.9*e.z),1.); gl_PointSize=tam*(.8+.7*e.z)*(1.+2.*h); if(on*vis<=0.) gl_Position=vec4(9.);}"
GEN_F = "#version 330\nin vec4 c; out vec4 o; void main(){vec2 d=gl_PointCoord*2.-1.; float r=dot(d,d); if(r>1.) discard; o=vec4(c.rgb*exp(-r*3.2),1.);}"
POL_V = "#version 330\nin vec3 p; in vec4 k; uniform mat4 vp; uniform float tam; out vec4 c; void main(){gl_Position=vp*vec4(p,1.); gl_PointSize=tam*k.w; c=k;}"
POL_F = "#version 330\nin vec4 c; out vec4 o; void main(){vec2 d=gl_PointCoord*2.-1.; float r=dot(d,d); if(r>1.) discard; o=vec4(c.rgb*exp(-r*2.6),1.);}"
MOV = """#version 330
in vec2 u; out vec4 o; uniform sampler2D tx; uniform mat3 mov; uniform float mueve; float h(vec2 p){p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
void main(){vec3 k=textureLod(tx,u,0.).rgb; if(mueve>0.){vec3 q=mov*vec3(u*2.-1.,1.); vec2 d=(q.xy/q.z*.5+.5-u)*mueve; float l=length(d*vec2(textureSize(tx,0))); if(l>.6){float j=h(gl_FragCoord.xy); vec3 s=vec3(0.); const int N=20; for(int i=0;i<N;i++) s+=textureLod(tx,clamp(u+d*((float(i)+j)/float(N)-.5),vec2(.001),vec2(.999)),0.).rgb; k=mix(k,s/float(N),smoothstep(.6,2.,l));}} if(!(k.r+k.g+k.b<900.)) k=vec3(0.); o=vec4(k,1.);}"""
BAJA = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform vec2 px; uniform float um; void main(){vec3 s=vec3(0.); for(int y=-1;y<3;y++) for(int x=-1;x<3;x++){float w=((x==0||x==1)?3.:1.)*((y==0||y==1)?3.:1.); vec3 k=textureLod(tx,u+(vec2(x,y)-.5)*px,0.).rgb; if(um>0.){float l=max(k.r,max(k.g,k.b)); k*=smoothstep(um,um*3.,l); k=k/(1.+l*.12);} s+=k*w;} o=vec4(s/64.,1.);}"
SUBE = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform vec2 px; uniform float g; void main(){vec3 s=textureLod(tx,u,0.).rgb*4.; for(int i=0;i<4;i++){vec2 d=vec2(i%2,i/2)*2.-1.; s+=textureLod(tx,u+d*px,0.).rgb*2.; vec2 e=i<2?vec2(d.x,0.)*1.5:vec2(0.,d.x)*1.5; s+=textureLod(tx,u+e*px,0.).rgb*2.;} o=vec4(s/20.*g,1.);}"
FINAL = """#version 330
in vec2 u; out vec4 o; uniform sampler2D tx,bl; uniform float tie,expo,resp,sube_,ref; uniform vec2 tem;
vec3 aces(vec3 x){x*=.72; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);} float h(vec2 p){p=fract(p*vec2(.1031,.1030)+fract(tie*7.31)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
void main(){vec2 v=u+tem; vec3 k=textureLod(tx,v,0.).rgb+textureLod(bl,v,0.).rgb*resp; k*=expo; vec2 c=(u-vec2(.5,.54))*vec2(.82,1.); k*=1.-.62*smoothstep(.22,.78,length(c)); k*=1.-.50*min(sube_,1.)*smoothstep(.50,.36,u.y)*smoothstep(.16,.30,u.y+.06); k*=1.-.84*max(sube_-1.,0.)*smoothstep(.62,.41,u.y); k=aces(k); float l=dot(k,vec3(.3,.55,.15)); k=mix(vec3(l),k,1.10); k=pow(k,vec3(1./2.2)); k+=(h(gl_FragCoord.xy)-.5)*.018; o=vec4(k,1.);}"""
class Motor:
    def __init__(s, esc=ESC):
        s.esc = esc; s.res = (int(W * esc), int(H * esc)); c = s.c = moderngl.create_context(standalone=True, backend="egl", require=330); P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); s.lug = {}
        s.pr = {n: P(v, f) for n, v, f in (("suelo", LLENO, SUELO), ("muro", MURO_V, MURO_F), ("tapa", TAPA_V, TAPA_F), ("edi", EDI_V, EDI_F), ("haz", HAZ_V, HAZ_F), ("gen", GEN_V, GEN_F), ("pol", POL_V, POL_F), ("mov", LLENO, MOV), ("baja", LLENO, BAJA), ("sube", LLENO, SUBE), ("final", LLENO, FINAL))}; s.va = {n: c.vertex_array(s.pr[n], []) for n in ("suelo", "mov", "baja", "sube", "final")}
        d = np.load(f"{CACHE}/lug/mundo.npz"); s.cW, s.nW = s.tex(d["c"], 4), s.tex(d["n"], 1); s.cW.repeat_x = s.nW.repeat_x = True
        s.fm = c.framebuffer([c.renderbuffer(s.res, 4, samples=4, dtype="f2")], c.depth_renderbuffer(s.res, samples=4)); T = lambda r: (lambda t: (setattr(t, "filter", (moderngl.LINEAR, moderngl.LINEAR)), setattr(t, "repeat_x", False), setattr(t, "repeat_y", False), t)[-1])(c.texture(r, 4, dtype="f2")); s.t0, s.t1 = T(s.res), T(s.res); s.f0, s.f1 = c.framebuffer([s.t0]), c.framebuffer([s.t1])
        s.bl = []; r = s.res
        for i in range(7):
            r = (max(2, r[0] // 2), max(2, r[1] // 2)); a, b = T(r), T(r); s.bl.append((a, c.framebuffer([a]), b, c.framebuffer([b])))
        s.sal = c.framebuffer([c.texture(s.res, 3)])
    def tex(s, a, n, dt="f1", mip=True):
        t = s.c.texture((a.shape[1], a.shape[0]), n, a.tobytes(), dtype=dt, alignment=1); t.repeat_x = t.repeat_y = False; mip and t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR if mip else moderngl.LINEAR, moderngl.LINEAR); return t
    def pila(s, L, n, dt="f1"):
        t = s.c.texture_array((L[0].shape[1], L[0].shape[0], len(L)), n, np.stack(L).tobytes(), dtype=dt, alignment=1); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); return t
    def lugar(s, k):
        if k in s.lug: s.lug[k] = s.lug.pop(k); return s.lug[k]
        while len(s.lug) > 2:
            v = s.lug.pop(next(iter(s.lug)))
            for q in v["rel"]: q.release()
        lo, la, w, *_ = lugares.casa(k); D = [np.load(f"{CACHE}/lug/{k}_{z}.npz") for z in range(5, lugares.P[k][6] + 1)]; f = np.load(f"{CACHE}/lug/{k}_forma.npz"); c = s.pila([d["c"] for d in D], 4); h = s.pila([d["h"] for d in D], 1, "f2"); n = s.pila([d["n"] for d in D[:4]], 1); sd = s.tex(f["sdf"], 1, "f4", False); b1, b2 = s.c.buffer(f["muros"].tobytes()), s.c.buffer(f["tapa"].tobytes())
        v = dict(x=float(mx(lo)), y=float(my(la)), w=w, L=len(D), c=c, h=h, n=n, sd=sd, ex=float(f["ex"]), muro=s.c.vertex_array(s.pr["muro"], [(b1, "2f 1f 2f 1f", "q", "s", "n", "z")]), tapa=s.c.vertex_array(s.pr["tapa"], [(b2, "2f", "q")]), rel=[c, h, n, sd, b1, b2]); p = f"{CACHE}/lug/{k}_edif.npy"; v["edi"] = None
        if os.path.exists(p): b = s.c.buffer(np.load(p).tobytes()); v["rel"].append(b); v["edi"] = s.c.vertex_array(s.pr["edi"], [(b, "2f 1f 3f 1f 2f 3f", "q", "z", "n", "s", "c", "e")])
        s.lug[k] = v; return v
    def pon(s, n, **k):
        p = s.pr[n]
        for a, v in k.items():
            if a in p: p[a].value = tuple(np.asarray(v).T.astype("f4").ravel()) if isinstance(v, np.ndarray) else v
    def cuadro(s, v, f, v2=None):
        """v: Vista; f: dict con lo que se ve (ver video.py)"""
        c = s.c; A, B = s.lugar(f["A"][0]), s.lugar(f["B"][0]); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND)
        for i, t in enumerate((A["c"], B["c"], A["h"], B["h"], A["n"], B["n"], s.cW, s.nW, A["sd"], B["sd"])): t.use(i)
        lat = v.lat; kz = f.get("exag", 1.7) / (40075016.7 * math.cos(lat)) / v.w; kz *= 1 - ss(math.log(v.w), math.log(.004), math.log(.03)); hm = f.get("hmax", 0) * kz * 1.02; hm = hm if hm > .003 else 0.
        def o(L, k): dx = v.x - L["x"]; dx -= round(dx); return (dx / v.w, (v.y - L["y"]) / v.w, v.w * (256 << 5) / 2048, v.w / L["w"])
        sol = f.get("sol", (-.55, .45, .70)); r = np.array([sol[0] * math.cos(v.b) + sol[1] * math.sin(v.b), -sol[0] * math.sin(v.b) + sol[1] * math.cos(v.b), sol[2]]); sol = tuple(r / np.linalg.norm(r))      # la luz viene siempre del mismo lado de la pantalla
        com = dict(glo=v.glo, ojo=tuple(v.eye), vp=v.vp, cA=0, cB=1, hA=2, hB=3, nA=4, nB=5, cW=6, nW=7, sdA=8, sdB=9, oA=o(A, 0), oB=o(B, 1), sA=(float(A["L"]), A["ex"]), sB=(float(B["L"]), B["ex"]), gq=(v.x, v.y, v.w, f["porH"]), kz=kz, sol=sol, tie=f["t"], rayo=v.ray, pix=2 * math.tan(FOV / 2) / s.res[1], hmax=hm)
        tor = lambda q, L: (q[1] * L["w"] / v.w, q[3], q[4], q[5]); esp = f.get("t", 0) * .004
        s.pon("suelo", **com, dia=f.get("dia", .1), nlu=f.get("nlu", 1.), apaga=f.get("apaga", 1.), tA=tor(f["A"], A), tB=tor(f["B"], B), esA=(math.cos(esp), math.sin(esp), float(f.get("solo", 0)), 0.), faroI=0.); s.fm.use(); s.fm.clear(0, 0, 0, 1, depth=1); s.va["suelo"].render(moderngl.TRIANGLES, vertices=3)
        for j, (L, q) in enumerate(((A, f["A"]), (B, f["B"]))):     # q: código, altura (anchos del encuadre), densidad que marca, contorno, luz, resalte, pulso
            k = L["w"] / v.w; dx = L["x"] - v.x; dx -= round(dx); loc = (dx / v.w, (v.y - L["y"]) / v.w, k)
            if L["edi"] is not None and v.w < 6 * L["w"]: m = k; ba = 1 - ss(v.w / L["w"], 1.9, 5.); s.pon("edi", **com, loc=loc, alt_=q[1] * k, mzk={"MCO": 1.7, "VAT": 1.05}.get((f["A"], f["B"])[j][0], 1.4) * (1.15 * ba - .15), hz=q[1], porH=f["porH"], luzT=q[4], mk=1.5e-0 * 7.6 / lugares.P[(f["A"], f["B"])[j][0]][3] / 1.5, fin=1., quien=0.); L["edi"].render()
            if q[1] <= 1e-5: continue
            b = dict(loc=loc, alt_=q[1] * k, hz=q[1], porH=f["porH"], pulso=q[6], fin=1.); s.pon("muro", **com, **b, celda=f.get("celda", (.0085, .0105))); L["muro"].render(); s.pon("tapa", **com, **b, cual=j); L["tapa"].render()
        if f.get("haces"): s.haces(v, f["haces"], com)
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; c.enable(moderngl.PROGRAM_POINT_SIZE); s.fm.depth_mask = False
        if f.get("gente") is not None: g = f["gente"]; s.pon("gen", M=v.M, vp=v.vp, ojo=tuple(v.eye), R=v.R, t=g[1], dur=g[2], tam=5.2 * s.esc * g[3]); s.vgen(g[0]).render(moderngl.POINTS)
        if f.get("polvo") is not None and len(f["polvo"]): b = c.buffer(f["polvo"].astype("f4").tobytes()); s.pon("pol", vp=v.vp, tam=s.esc); c.vertex_array(s.pr["pol"], [(b, "3f 4f", "p", "k")]).render(moderngl.POINTS); b.release()
        s.fm.depth_mask = True; c.disable(moderngl.BLEND); c.disable(moderngl.DEPTH_TEST); c.copy_framebuffer(s.f0, s.fm)
        mv = v.hacia(v2) if v2 else np.eye(3); s.t0.use(0); s.pon("mov", tx=0, mov=mv, mueve=1. if v2 else 0.); s.f1.use(); s.va["mov"].render(moderngl.TRIANGLES, vertices=3)
        t = s.t1
        for i, (a, fa, *_) in enumerate(s.bl): t.use(0); s.pon("baja", tx=0, px=(1 / t.width, 1 / t.height), um=.55 if i == 0 else 0.); fa.use(); s.va["baja"].render(moderngl.TRIANGLES, vertices=3); t = a
        g = (.62, .72, .80, .90, .95, 1., 1.); u = s.bl[-1][0]
        for i in range(len(s.bl) - 2, -1, -1):
            a, _, b, fb = s.bl[i]; c.copy_framebuffer(fb, s.bl[i][1]); fb.use(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; u.use(0); s.pon("sube", tx=0, px=(1 / u.width, 1 / u.height), g=g[i]); s.va["sube"].render(moderngl.TRIANGLES, vertices=3); c.disable(moderngl.BLEND); u = b
        s.t1.use(0); u.use(1); s.pon("final", tx=0, bl=1, tie=f["t"], expo=f.get("expo", 1.), resp=.30, sube_=f.get("velo", 0.), tem=tuple(f.get("temblor", (0., 0.)))); s.sal.use(); s.va["final"].render(moderngl.TRIANGLES, vertices=3)
        return np.frombuffer(s.sal.read(components=3, alignment=1), np.uint8).reshape(s.res[1], s.res[0], 3)[::-1].copy()
    def vgen(s, a):
        if not hasattr(s, "_g"): s._g = s.c.vertex_array(s.pr["gen"], [(s.c.buffer(a.astype("f4").tobytes()), "3f 3f 3f", "a", "b", "e")])
        return s._g
    def haces(s, v, L, com):
        """columnas de luz sobre el globo: (lon, lat, altura en radios, densidad, radio)"""
        V = []; n = 14; an = np.linspace(0, 2 * np.pi, n + 1)
        for lo, la, h, d, r in L:
            a, o = math.radians(la), math.radians(lo); u = v.M @ [math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)]; e = np.cross([0, 1, 0], u); e /= np.linalg.norm(e); w = np.cross(u, e); N = np.cos(an)[:, None] * e + np.sin(an)[:, None] * w; b0 = u * v.R * .999 - [0, 0, v.R]; b1 = u * v.R * (1 + h) - [0, 0, v.R]; r *= v.R; r1 = r * .82
            f = lambda b, i, z, q: np.r_[b + N[i] * q, N[i], z, d]
            for i in range(n): V += [f(b0, i, 0, r), f(b0, i + 1, 0, r), f(b1, i, d, r1), f(b0, i + 1, 0, r), f(b1, i + 1, d, r1), f(b1, i, d, r1), np.r_[b1, u, d, d], np.r_[b1 + N[i] * r1, u, d, d], np.r_[b1 + N[i + 1] * r1, u, d, d]]
        b = s.c.buffer(np.array(V, "f4").tobytes()); s.pon("haz", glo=com["glo"], ojo=com["ojo"], vp=com["vp"], tie=com["tie"]); s.c.vertex_array(s.pr["haz"], [(b, "3f 3f 1f 1f", "pos", "nor", "z", "al")]).render(); b.release()
