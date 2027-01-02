// Lago de lava a ras: placas con relieve real y cantos biselados, basalto vidrioso (GGX), sombras suaves y luz que sale de las grietas. metal 0..1 lo convierte en hierro líquido.
uniform float ta,metal,humo,cae;uniform sampler2D cos_;uniform mat3 fue;uniform vec3 fuk;
const float DN=.35,DF=70.;
#define AM (.095*(1.-.92*smoothstep(.45,.95,metal)))
vec3 cuerpo(float T){return vec3(.55,.035,.002)*smoothstep(.0,.35,T)+vec3(1.9,.34,.018)*smoothstep(.25,.75,T)+vec3(2.6,1.35,.16)*smoothstep(.68,1.12,T);}
vec2 aT(vec2 p){float d=max(ojo.z-p.y,DN);return vec2(.5+.5*(p.x-ojo.x)/(d*.62+.25),log(d/DN)/log(DF/DN));}
vec4 M(vec2 p){return textureLod(cos_,aT(p),0.);}
vec4 Mv(vec2 p,float t){float d=max(ojo.z-p.y,DN);float e=d*d/max(ojo.y,.3)*pixel()*.5;return .25*(M(p+vec2(0.,e*.75))+M(p+vec2(0.,e*.25))+M(p-vec2(0.,e*.25))+M(p-vec2(0.,e*.75)));}
vec3 ent(vec3 r,float ru){float y=max(r.y,0.);vec3 c=mix(vec3(1.5,.36,.055),vec3(.030,.034,.050),smoothstep(-.05,.42+.4*ru,y));return c+vec3(.30,.38,.55)*pow(max(dot(r,normalize(vec3(-.45,.75,-.25))),0.),mix(40.,5.,ru))*.55;}
float ggx(vec3 n,vec3 v,vec3 l,float a,float f0,out float F){vec3 h=normalize(v+l);float nh=max(dot(n,h),0.),nl=max(dot(n,l),0.),nv=max(dot(n,v),.02);a*=a;float a2=a*a,d=nh*nh*(a2-1.)+1.;F=f0+(1.-f0)*pow(1.-clamp(dot(h,v),0.,1.),5.);float k=a*.5;return a2/(PI*d*d)*F*nl/(4.*mix(nv,1.,k)*mix(nl,1.,k)+1e-4);}
void main(){vec3 rd=rayo();vec3 cie=mix(vec3(.026,.018,.022),vec3(.35,.075,.018),exp(-max(rd.y,0.)*5.));vec3 c;float t=-ojo.y/rd.y;pro=vec4(60.,0.,0.,0.);
 if(rd.y<-.002&&t<60.){float ta0=(ojo.y-AM*1.15)/-rd.y;
  if(t<16.){float a=ta0,b=t,q=0.;const int N=26;for(int i=1;i<=N;i++){float x=mix(ta0,t,float(i)/float(N));vec3 p=ojo+rd*x;if(p.y<M(p.xz).r*AM){b=x;a=mix(ta0,t,float(i-1)/float(N));break;}}for(int i=0;i<5;i++){float x=.5*(a+b);vec3 p=ojo+rd*x;if(p.y<M(p.xz).r*AM)b=x;else a=x;}t=b;}
  vec3 P=ojo+rd*t;vec2 p=P.xz;vec4 m0=Mv(p,t);float h=m0.r,gr=m0.g,ru=m0.a;float e=.006+t*pixel()*1.6;float hx=M(p+vec2(e,0.)).r-M(p-vec2(e,0.)).r,hz=M(p+vec2(0.,e)).r-M(p-vec2(0.,e)).r;float fl=exp(-t*.10);vec3 n=normalize(vec3(-hx/(2.*e)*AM*fl,1.,-hz/(2.*e)*AM*fl));
  // sombras suaves: se marcha por el relieve hacia la luz baja del horizonte
  vec3 L=normalize(vec3(-.42,.36,-.80));float so=1.;for(int i=1;i<11;i++){float x=.012*float(i)*(1.+.10*float(i));vec3 q=P+L*x;so=min(so,1.-smoothstep(-.10,.55,(M(q.xz).r*AM-q.y)/(x*.30+.004)));}
  float ao=clamp(1.-(textureLod(cos_,aT(p),4.).r-h)*1.5,.25,1.);
  float rg=mix(.34,.62,ru)+.10*smoothstep(3.,14.,t);float F,F2;vec3 v=-rd;vec3 al=mix(vec3(.016,.015,.017),vec3(.062,.054,.052),ru);
  c=al*(max(dot(n,L),0.)*so*vec3(1.9,.98,.55)*1.5+ao*(vec3(.10,.12,.17)*(.5+.5*n.y)*1.6+vec3(.55,.16,.05)*(1.-n.y)*1.2));c+=ggx(n,v,L,rg,.05,F)*so*vec3(3.4,1.9,1.15);
  vec3 r=reflect(rd,n);float fr=.045+.955*pow(1.-clamp(dot(n,v),0.,1.),5.)*(1.-rg*.75);c+=ent(r,rg)*fr*ao;
  // luz emitida por las grietas sobre los cantos (el mapa difuminado hace de luz de área)
  vec2 q=aT(p);float g1=textureLod(cos_,q,3.).b,g2=textureLod(cos_,q,5.).b,g3=textureLod(cos_,q,6.6).b;float lad=.30+2.3*(1.-n.y)+.9*(1.-smoothstep(.05,.6,h));
  c+=(al+.012)*vec3(9.,1.55,.13)*(g1*.9+g2*1.6+g3*1.3)*lad*(1.-gr);
  // las fuentes de lava alumbran lo que tienen cerca
  for(int i=0;i<3;i++){vec3 l=fue[i]+vec3(0.,.55,0.)-P;float d2=dot(l,l);l/=sqrt(d2);float I=(i==0?fuk.x:i==1?fuk.y:fuk.z)/(1.+d2*1.4);c+=(al*max(dot(n,l),0.)*2.2+ggx(n,v,l,rg,.05,F2)*.9)*vec3(7.,2.2,.34)*I;}
  float T=m0.b/max(gr,.02);float gl=smoothstep(0.,.35,gr);vec3 em=cuerpo(gr*T);
  em*=mix(.72,1.08,smoothstep(.02,.12,h+ru*.06));c=mix(c,em+ent(r,.2)*fr*.5,gl);c+=vec3(.55,.06,.004)*pow(smoothstep(.60,.90,ru),2.)*smoothstep(.35,.75,T-.3)*(1.-gr)*.8;
  if(metal>0.){vec2 c2=vec2(ta*.12,-ta*.3);vec2 q=p*1.1+c2;vec2 w=vec2(fbm(vec3(q,ta*.25),4),fbm(vec3(q+7.,ta*.25),4));vec2 b=q+w*2.6;float a=fbm(vec3(b,ta*.2),5);float ee=.018+t*pixel()*2.;vec2 g=vec2(fbm(vec3(b+vec2(ee,0.),ta*.2),4)-a,fbm(vec3(b+vec2(0.,ee),ta*.2),4)-a)/ee;vec3 mm=normalize(vec3(-g.x*.42,1.,-g.y*.42));vec3 r=reflect(rd,mm);r.y=abs(r.y);
   // hierro líquido: metal (reflejo teñido, sin difusa) con piel más fría y surcos que brillan
   vec3 F0=vec3(.62,.58,.54);float nv=clamp(dot(mm,v),0.,1.);vec3 Fm=F0+(1.-F0)*pow(1.-nv,5.);vec3 en=mix(vec3(.62,.150,.020),vec3(.040,.038,.046),smoothstep(.0,.30,r.y))+vec3(.10,.10,.12)*smoothstep(.35,.95,r.y);
   en+=vec3(3.8,3.0,2.2)*pow(smoothstep(.965,.997,dot(r,normalize(vec3(.28,.46,-.84)))),1.8)+vec3(.62,.74,.98)*pow(smoothstep(.925,.995,dot(r,normalize(vec3(-.62,.66,-.42)))),1.5)+vec3(1.6,.62,.18)*pow(max(dot(r,normalize(vec3(.1,.18,-.98))),0.),40.)*.45;
   float su=smoothstep(.50,.80,a);vec3 me=en*Fm+vec3(1.25,.25,.020)*su*su*.95+vec3(.11,.014,.001);float fre=metal*1.5-fbm(vec3(p*.7,3.),4)-.10*length(p-vec2(0.,ojo.z-5.))*.2;c=mix(c,me,smoothstep(0.,.10,fre));c+=vec3(5.,2.2,.45)*exp(-pow((fre-.03)/.035,2.))*(1.-step(1.,metal));}
  c=mix(cie,c,exp(-max(t-4.,0.)*.075));pro.r=t*dot(rd,cF);}
 else c=cie;
 vec3 hp=vec3(uv.x*2.2,uv.y*3.-ta*.32,ta*.07);float hu=fbm(hp+fbm(hp*1.7,3)*1.4,5);float dh=smoothstep(.42,.85,hu+(uv.y-.45)*.35);c=mix(c,mix(vec3(.05,.030,.028),vec3(.75,.20,.045),smoothstep(.95,.3,uv.y))*(.5+.8*hu),dh*.75);
 if(humo>0.){float z=smoothstep(1.-humo*1.35,1.25-humo*1.35,hu*.75+.12);c=mix(c,vec3(.62,.34,.20)*(.35+1.1*hu)*mix(1.3,.75,uv.y),z);}
 sal=vec4(c,0.);}
