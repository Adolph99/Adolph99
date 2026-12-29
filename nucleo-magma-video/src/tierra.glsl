// La Tierra con una cuña quitada. Ejes: mm (centro de la pared principal), nn (norte del corte), ax=E(110°).
// Pared principal: círculo máximo Hawái (s=0) – dorsal del Pacífico (s=56°) – Andes (s=85°). Alturas y fondo del mar reales, exagerados k veces.
uniform sampler2D col,alt,nub;uniform vec3 mm,nn,ax,sol;uniform float av,th,k,ta,roca,vac,fus,plu,cic,fil,kn,marca,amb,desnuda;
const float RN=.546,RI=.192,LT=.046,SR=.977,ST=1.471,SI=-1.075;
vec3 aM(vec3 p){return vec3(dot(p,mm),-dot(p,nn),dot(p,ax));}
bool hueco(vec3 q){if(th<=0.)return false;float f=atan(q.y,q.x);return f>0.&&f<th;}
float A(vec3 n,float l){return textureLod(alt,lonlat(n),l).r;}
float lod(float t,float tm){return max(log2(t*pixel()*tm/(2.*PI)),0.);}
float cel(vec2 x,out float id){vec2 i=floor(x),f=fract(x);float a=9.,b=9.;id=0.;for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec2 g=vec2(z,y);vec2 o=h33(vec3(i+g,3.)).xy;float d=length(g+o-f);if(d<a){b=a;a=d;id=o.x;}else if(d<b)b=d;}return b-a;}
// --- superficie
vec3 suelo(vec3 p,vec3 rd,float t){vec3 n=normalize(p);vec2 q=lonlat(n);float cs=max(-dot(n,rd),.15),l=lod(t/sqrt(cs),8192.);vec4 c4=textureLod(col,q,l);vec3 c=pow(c4.rgb,vec3(2.2))*1.3;float mar=c4.a;
 vec3 e=normalize(vec3(n.z,0.,-n.x)),o=cross(n,e);float d=max(exp2(l)*2.*PI/8192.,.0011);float ks=max(k,20.)/6371.;
 float gx=(A(normalize(n+e*d),l)-A(normalize(n-e*d),l))/(2.*d),gy=(A(normalize(n+o*d),l)-A(normalize(n-o*d),l))/(2.*d);vec3 nt=normalize(n-ks*(gx*e+gy*o)*mix(1.,.16,mar));
 float ao=textureLod(alt,q,l).g;ao*=ao;float sh=1.;
 if(k>8.&&mar<.6){float h0=length(p)-1.;vec3 r=p+n*.0006;for(int i=1;i<9;i++){r+=sol*.0016*float(i);float h=max(A(normalize(r),l+.5),0.)*k/6371.;sh=min(sh,1.-smoothstep(0.,.0022,h-(length(r)-1.)));}}
 vec3 rf=reflect(rd,normalize(n+(vec3(n3(n*260.+ta*.05),n3(n*260.+9.),n3(n*260.+31.))-.5)*.05*mar*smoothstep(.0022,.0004,t*pixel())));float es=pow(max(dot(rf,sol),0.),70.)*.22+pow(max(dot(rf,sol),0.),9.)*.05;
 float nd0=dot(n,sol),nd=max(dot(nt,sol),0.)*smoothstep(-.03,.12,nd0)*sh;float fr=pow(1.-max(-dot(n,rd),0.),4.);
 float nb=textureLod(nub,q+vec2(ta*.0004,0.),max(l-1.,0.)).r*kn,so=textureLod(nub,q+vec2(ta*.0004-.003,.002),max(l-.5,0.)).r*kn;
 vec3 L=vec3(2.5,2.35,2.15);vec3 r=c*(L*nd*(1.-.65*so)+vec3(.16,.21,.30)*ao*amb)+mar*(es*vec3(1.,.93,.8)*1.5*(1.-so)*sh+fr*vec3(.05,.10,.18)*amb*smoothstep(-.2,.4,nd0));
 float cl=smoothstep(.05,.9,nb);r=mix(r,vec3(.80,.83,.88)*(L*.33*max(nd0,0.)+.07),cl*.92);
 // dorsal: el magma asoma por la grieta del fondo
 return r;}
// --- paredes. s ángulo sobre el corte, r radio, w=0 principal, 1 la otra
vec2 losa(float s,float r,float st,float sg){float y=max(1.-r,0.);float x=.20*(1.-exp(-y/.13))+.10*y;float dx=1.54*exp(-y/.13)+.10;float d=((s-st)*sg*min(r+.12,1.)-x)/sqrt(1.+dx*dx);float la=y*sqrt(1.+dx*dx*.45);return vec2(d,la);}
void pared(float s,float r0,float hag,float w,float px,out vec3 al,out vec3 em,out float ba,out float bri){
 float r=r0<.8?r0:min(r0+hag*smoothstep(.80,.95,r0),1.);vec2 q=vec2(cos(s),sin(s))*r;float T=ta;al=vec3(.1);em=vec3(0.);bri=0.;
 if(r<RN){ // hierro líquido
  float g=(r-RI)/(RN-RI),an=s;vec2 v=q*11.;float a1=fbm(vec3(v*.7+vec2(sin(r*22.-T*.5),cos(an*5.+T*.3))*.55,T*.16),4);float f=fbm(vec3(v*1.5+a1*3.4+vec2(T*.12,0.),T*.2),5);float ve=abs(f-.5)*2.;float hi=pow(1.-ve,7.);float gr=smoothstep(.3,.75,a1);
  em=mix(vec3(.30,.035,.004),vec3(1.55,.42,.045),gr*gr)*(.25+.9*f)+vec3(3.2,1.45,.32)*hi*.55*gr;em*=mix(1.15,.60,g);em*=1.-.75*smoothstep(.965,1.,g);al=vec3(.25,.12,.06);ba=f+hi*.4;return;}
 float g=clamp((r-RN)/(1.-RN),0.,1.);
 // campo de movimiento: sube bajo Hawái y la dorsal, baja con las losas
 float wv=.035*sin(r*17.+T*.12)*smoothstep(1.,.8,r)+.02*sin(r*41.-T*.2)*smoothstep(1.,.85,r);float dp=abs(s-wv)*r;float an_=.026+.035*smoothstep(.70,RN,r)+.05*smoothstep(.93,.985,r);float pl=exp(-dp*dp/(an_*an_))*(1.-w);
 float dr=abs(s-SR);float sub=exp(-dr*dr/.012)*smoothstep(.72,.95,r)*(1.-w);
 vec2 L1=losa(s,r,ST,1.),L2=losa(s,r,SI,-1.);if(w>.5){L1.x=9.;L2.x=9.;}
 float vr=pl*1.6+sub*1.-1.2*exp(-L1.x*L1.x*90.)*step(L1.x,.2)-1.2*exp(-L2.x*L2.x*90.)*step(L2.x,.2);vec2 V=vec2(cos(s),sin(s))*vr*.035*(1.+cic);
 float f0=fract(T*.10),f1=fract(T*.10+.5),m0=1.-abs(2.*f0-1.);vec2 c0=q-V*(f0-.5)*2.,c1=q-V*(f1-.5)*2.+.37;
 float n1=mix(fbm(vec3(c1*7.,1.),5),fbm(vec3(c0*7.,1.),5),m0);float n2_=mix(fbm(vec3(c1*46.,4.),4),fbm(vec3(c0*46.,4.),4),m0);float id;float ce=mix(cel(c1*230.+n1*9.,id),cel(c0*230.+n1*9.,id),m0);float fi=smoothstep(1.4,.25,px*230.);float ve2=abs(mix(fbm(vec3(c1*17.+n2_,9.),4),fbm(vec3(c0*17.+n2_,9.),4),m0)-.5);float gri=smoothstep(.022,.0,ve2);
 ba=n1*1.5+n2_*1.0+smoothstep(0.,.35,ce)*.05*fi-gri*.13;
 float cal=mix(1.,.16,pow(g,.75))+pl*.85+sub*.45;cal*=.62+.8*n1;
 vec3 ro=mix(vec3(.34,.135,.070),vec3(.27,.175,.115),g);ro=mix(ro,vec3(.235,.225,.135),roca*.8*smoothstep(.2,.8,g))*(.62+.75*n2_);ro*=.80+.40*id*fi;ro*=1.-.45*gri;ro=mix(ro,vec3(.115,.120,.060),roca*fi*smoothstep(.70,.95,id)*.55);al=ro*mix(.80,.50,smoothstep(.1,.9,g))*mix(1.,1.5,roca);
 em=vec3(.85,.085,.007)*pow(cal,1.9)*.55*mix(1.,.30,roca)*(1.+.9*gri);em+=vec3(1.5,.33,.03)*pow(max(pl,0.),2.)*(.15+1.3*n1*n1*1.6)*(.18+.82*plu)*smoothstep(1.,.96,r+.02);
 em+=vec3(1.5,.32,.03)*exp(-(r-RN)*30.)*.55;
 // 660 km: cambio de minerales, apenas una línea de tono
 al*=1.+.10*smoothstep(.004,0.,abs(r-.896));
 // placas: frías y rígidas; más gruesas al alejarse de la dorsal
 float y=1.-r;float ed=mix(sqrt(clamp(min(dr,1.6)/1.4,0.,1.)),1.,w);float cont=(1.-w)*max(smoothstep(ST+.005,ST+.05,s),smoothstep(SI-.06,SI-.14,s)*.4);float gl=LT*(.10+.90*ed)+cont*.018;
 float lit=smoothstep(gl+.0022,gl-.0022,y+.004*(n1-.5));
 float vi=s-SR;float via=abs(vi)-av;float ban=smoothstep(.35,.65,n3(vec3(via*60.,2.,sign(vi)*7.)));vec2 cl=vec2(via*r*34.,y*34.);float rg=fbm(vec3(cl*1.6,8.),4);
 vec3 pc=mix(vec3(.115,.105,.105),vec3(.17,.15,.135),rg)*(.80+.35*ban);pc=mix(pc,mix(vec3(.30,.215,.150),vec3(.20,.145,.11),rg),cont);
 float cor=smoothstep(.0085,.0070,y)*(1.-cont);pc=mix(pc,vec3(.040,.045,.052)*(1.+.9*ban),cor);
 float jov=exp(-dr*dr/.0045)*(1.-w);
 al=mix(al,pc,lit);em=mix(em,vec3(1.1,.20,.02)*jov*.8*(.4+rg),lit);ba=mix(ba,rg*1.3+ban*.05,lit);
 // losas que se hunden: la misma placa, doblada hacia abajo
 for(int i=0;i<2;i++){vec2 Q=i==0?L1:L2;float dl=Q.x+.019;float fin=smoothstep(.60,.42,Q.y);float an2=.021*(.55+.45*fin);float m=smoothstep(an2+.003,an2-.003,abs(dl))*smoothstep(.62,.50,Q.y+.10*(n1-.5))*smoothstep(-.002,.004,y);
  float lv=Q.y-av;float b2=smoothstep(.35,.65,n3(vec3(lv*60.,2.,3.)));float r2=fbm(vec3(lv*54.,dl*54.,5.),4);vec3 lc=mix(vec3(.105,.100,.105),vec3(.175,.155,.14),r2)*(.75+.45*b2);float cb=smoothstep(an2-.0085,an2-.0070,dl);lc=mix(lc,vec3(.040,.046,.054)*(1.+.9*b2),cb);
  float hot=smoothstep(.05,.45,Q.y);al=mix(al,lc*1.25,m);em=mix(em,vec3(.42,.045,.004)*hot*(.4+.7*r2)+marca*vec3(.018,.060,.115)*(1.-hot*.8)*(.25+.9*b2),m);ba=mix(ba,r2*1.2+b2*.05,m);
  // agua que suelta la losa y funde la roca de encima (magma de los Andes)
  if(i==0&&w<.5){float up=smoothstep(.0,.012,dl-an2)*smoothstep(.085,.02,dl-an2)*smoothstep(.035,.055,y)*smoothstep(.125,.085,y);float gt=smoothstep(.52,.72,fbm(vec3(s*150.,r*95.-T*1.3,7.),3));em+=vec3(2.,.42,.035)*up*(.15+gt)*fus*.8;
   float ch=exp(-pow((s-1.560-.004*sin(y*160.))/.0032,2.))*smoothstep(.095,.07,y);em+=vec3(3.,.85,.09)*ch*fus*(.35+.65*smoothstep(.35,.7,n3(vec3(y*120.+T*2.2,1.,3.))));}}
 // fusión bajo la dorsal: gotas que se juntan y suben a la grieta
 if(w<.5){float hh=clamp((.105-y)/.105,0.,1.);float tri=smoothstep(1.05,.55,dr/(.008+.115*(1.-hh)))*smoothstep(.108,.075,y)*step(0.,y);float gt=smoothstep(.50,.72,fbm(vec3(s*95.,r*60.-T*1.0,2.),3)),gf=smoothstep(.55,.72,fbm(vec3(s*250.,r*150.-T*2.4,5.),2));
  em+=vec3(2.0,.40,.030)*tri*(.10+.30*hh+gt*1.0+gf*.8*(.3+hh))*fus;float ch=exp(-dr*dr/.0000135)*smoothstep(.05,.02,y);em+=vec3(3.6,1.2,.14)*ch*fus*1.2;
  // bajo Hawái
  float hy=clamp((.085-y)/.085,0.,1.);float th2=smoothstep(1.05,.5,abs(s)/(.006+.070*(1.-hy)))*smoothstep(.088,.060,y);em+=vec3(2.0,.40,.030)*th2*(.08+.3*hy+gt*1.0+gf*.8*(.3+hy))*plu;float c2=exp(-s*s/.0000135)*smoothstep(.045,.02,y);em+=vec3(3.6,1.2,.14)*c2*plu*1.2;}
 // rastros del núcleo: hilos de oro que suben por la pluma
 if(fil>0.&&w<.5){float an3=an_*mix(1.,.10,smoothstep(.90,.985,r));float x=(s-wv*smoothstep(1.,.93,r))*r/an3;float al2=smoothstep(fil+.03,fil-.03,g);float h=0.;for(int i=0;i<3;i++){float c=(float(i)-1.)*.42+.28*sin(r*31.+float(i)*2.1-T*.7);float d=abs(x-c)*an3;h+=exp(-d*d/(.0000011+px*px*.6))*(.12+.88*smoothstep(.3,.7,n3(vec3(r*70.-T*2.2,float(i)*5.,1.))));}bri=h*al2;em+=vec3(4.6,2.7,.55)*bri*.8;}
 // cuenta: la roca que ya salió queda apagada y vacía
 if(vac>0.){float lim=mix(1.02,RN-.02,vac)+.010*(n1-.5);float z=smoothstep(lim-.003,lim+.003,r);float bo=exp(-pow((r-lim)/.006,2.));al=mix(al,al*.10,z);em=mix(em,em*.012+vec3(.004,.006,.010),z)+vec3(4.2,1.3,.17)*bo*step(.001,vac)*(1.-step(.999,vac));}
}
vec3 luzpared(vec3 P,vec3 N,vec3 rd,vec3 q,float hag,float w,float t){float r=length(q);float s=w<.5?atan(dot(P,ax),dot(P,mm))+.34907:atan(q.z,q.y)+3.;float px=t*pixel();vec3 al,em,a2,e2;float b,br,bx,by,z;pared(s,r,hag,w,px,al,em,b,br);
 // relieve de la roca partida: pendiente por diferencias en pantalla
 vec3 gx=dFdx(P),gy=dFdy(P);float bX=dFdx(b),bY=dFdy(b);vec3 R1=cross(gy,N),R2=cross(N,gx);float dt=dot(gx,R1);vec3 G=sign(dt)*(bX*R1+bY*R2)/max(abs(dt),1e-12);G=G/(1.+length(G)*.012);vec3 n=normalize(N-G*.0062*mix(1.,1.35,roca));
 float u=w<.5?q.x:length(q.xy);float ao=mix(.38,1.,smoothstep(0.,.35,u+.08));float nd=max(dot(n,sol),0.);vec3 hv=normalize(sol-rd);float es=pow(max(dot(n,hv),0.),38.)*.10*(1.-smoothstep(RN,RN-.01,r));
 vec3 nuc=vec3(1.9,.45,.06)*pow(RN/max(r,RN),6.)*(.35+.65*max(dot(n,-normalize(P)),0.))*step(RN,r);
 vec3 rl=vec3(.8,.92,1.15)*.26;return al*(vec3(1.75,1.6,1.42)*nd*ao+rl*(.35+.65*max(dot(n,-rd),0.))*ao*amb+nuc*.55*ao)+es*vec3(1.,.9,.75)*ao*nd+em;}
vec4 aire(vec3 o,vec3 rd,float t1){const float Ha=.0075;vec2 a=esfera(o,rd,1.+Ha*7.);if(a.y<0.||a.x>1e8)return vec4(0.,0.,0.,1.);float s0=max(a.x,0.),B=min(a.y,t1);if(B<=s0)return vec4(0.,0.,0.,1.);const int N=12;float dt=(B-s0)/float(N);vec3 s=vec3(0.),od=vec3(0.),be=vec3(.18,.42,1.);float mu=dot(rd,sol),fr=.0597*(1.+mu*mu);
 for(int i=0;i<N;i++){vec3 p=o+rd*(s0+(float(i)+.5)*dt);if(hueco(aM(p))&&length(p)<1.02)continue;float r=length(p),d=exp(-max(r-1.,0.)/Ha)*dt/Ha;od+=be*d*.13;float m=dot(p,sol)/r;s+=d*be*.13*exp(-od)*exp(-be*.15/(max(m,0.)+.1))*smoothstep(-.12,.1,m)*(fr*5.+.02);}
 return vec4(s*5.6,exp(-(od.r+od.g+od.b)/3.));}
void main(){vec3 rd=rayo(),o=ojo;float RM=1.+max(k,1.)*6.2/6371.;vec2 e=esfera(o,rd,RM),u=esfera(o,rd,1.);float px=pixel();float b=dot(o,rd),dm=sqrt(max(dot(o,o)-b*b,0.));float tb=1e9;int m=0;
 // superficie
 if(e.y>0.&&e.x<1e8){float a=max(e.x,0.),z=u.x>0.&&u.x<1e8?u.x:e.y;int N=k>8.?26:10;float dt=(z-a)/float(N),t=a,ta_=a;for(int i=0;i<=N;i++){t=a+dt*float(i);vec3 p=o+rd*t;float l=length(p);if(!hueco(aM(p))&&l-1.<max(A(p/l,lod(t,8192.)+.4),0.)*k/6371.+3e-5){float x=ta_,y=t;for(int j=0;j<5;j++){float c=.5*(x+y);p=o+rd*c;l=length(p);if(l-1.<max(A(p/l,lod(t,8192.)+.4),0.)*k/6371.+3e-5)y=c;else x=c;}if(!hueco(aM(o+rd*y))){tb=y;m=1;}break;}ta_=t;}}
 // paredes
 vec3 O=aM(o),D=aM(rd);if(th>0.){
  float t=-O.y/D.y;vec3 p=O+D*t;if(t>0.&&t<tb&&p.x>0.){float l=length(p);if(l<RM){float H=A(normalize(o+rd*t),lod(t,8192.));if(l<1.+max(H,0.)*k/6371.){tb=t;m=2;}}}
  vec2 cs=vec2(cos(th),sin(th));t=-(O.y*cs.x-O.x*cs.y)/(D.y*cs.x-D.x*cs.y);p=O+D*t;if(t>0.&&t<tb&&dot(p.xy,cs)>0.){float l=length(p);if(l<1.){tb=t;m=3;}}
  vec2 i=esfera(O,D,RI);if(i.x>0.&&i.x<tb&&hueco(O+D*i.x)){tb=i.x;m=4;}}
 vec3 P=o+rd*(tb<1e8?tb:1.);vec3 c=vec3(0.);float cob=m>0?1.:0.;
 // las dos paredes se evalúan con derivadas: fuera de las ramas de la superficie
 if(m==2){float l=length(P);vec3 n=P/l;float H=A(n,lod(tb,8192.));if(l>1.+min(H,0.)*k/6371.&&H<0.){float y=(1.-l)/(-H*k/6371.);c=mix(vec3(.030,.125,.20),vec3(.006,.028,.062),y)*1.15;c+=vec3(.35,.5,.6)*exp(-(1.-l)*1100.)*.35;float dr=abs(atan(dot(P,ax),dot(P,mm))+.34907-SR);c+=vec3(3.,.8,.1)*exp(-dr*dr/.00012)*smoothstep(.55,1.,y)*fus*.5;}else c=luzpared(P,-nn,rd,aM(P),max(-H,0.)*k/6371.,0.,tb);}
 else if(m==3){vec3 N=normalize(mm*sin(th)+nn*cos(th));vec3 q=aM(P);float cx=length(q.xy);c=luzpared(P,N,rd,vec3(q.x,cx,q.z),0.,1.,tb);}
 else if(m==4){vec3 n=P/RI;float id;vec3 v=abs(n);vec2 w=v.x>v.y&&v.x>v.z?n.yz:v.y>v.z?n.xz:n.xy;float ce=cel(w*13.+fbm(n*5.,3)*1.6,id);float f=fbm(n*14.,4);vec3 t1=normalize(h33(vec3(floor(id*97.),2.,5.))-.5);vec3 nn2=normalize(n+t1*.085+(f-.5)*.22);vec3 rf=reflect(rd,nn2);float fr=pow(1.-max(-dot(nn2,rd),0.),3.);
  vec3 en=mix(vec3(.75,.20,.03),vec3(1.9,1.45,1.05),smoothstep(-.5,.8,rf.y+.7*fbm(rf*2.5+ta*.05,3)-.3));c=en*vec3(.92,.88,.82)*(.30+.7*fr)*(.82+.30*id)+vec3(.30,.10,.02)*(.4+.8*f);c+=pow(max(dot(rf,sol),0.),16.)*vec3(1.7,1.65,1.55);c*=mix(.86,1.,smoothstep(0.,.05,ce));}
 else if(m==1){c=suelo(P,rd,tb);}
 vec4 a=aire(o,rd,tb);if(m==1)c=c*mix(1.,a.a,.5)+a.rgb*.55;else c=c*(m==0?1.:mix(1.,a.a,.3))+a.rgb*(m==0?1.:.10);
 sal=vec4(c,m==0?a.a:0.);}
