// Un planeta: relieve con pendiente y oclusión, sombra de nubes, mar con brillo, atmósfera que dispersa la luz. tipo: 0 Tierra 1 Marte 2 Luna 3 Venus
uniform sampler2D col,rel,noc,nub;uniform vec3 cen,sol,luz,relleno,atm,luP,luC;uniform float R,Ha,Ka,kn,kb,seco,ta,esp;uniform mat3 M;uniform int tipo,corte;
float alt(vec2 q,float l){return textureLod(rel,q,l).r;}
vec3 pendiente(vec3 n,vec2 q,float l,float k,vec2 tm){vec3 e=normalize(vec3(n.z,0.,-n.x)),o=cross(n,e);float s=exp2(l),c=max(length(n.xz),.06);vec2 p=s*1.1/tm;float gx=(alt(q+vec2(p.x,0.),l)-alt(q-vec2(p.x,0.),l))/(s*1.1*c),gy=(alt(q-vec2(0.,p.y),l)-alt(q+vec2(0.,p.y),l))/(s*1.1);return normalize(n-k*(gx*e+gy*o));}
vec3 venus(vec3 n,out float h){float la=n.y;vec3 p=n;float g=ta*.05+abs(la)*1.7;p.xz=mat2(cos(g),-sin(g),sin(g),cos(g))*p.xz;vec3 q=p*vec3(1.6,5.,1.6);float w=fbm(q+vec3(0.,0.,ta*.03),5);float b=fbm(vec3(q.x,q.y*1.5+w*2.4,q.z)+w*1.2,6);h=b;float v=smoothstep(.30,.72,b);vec3 c=mix(vec3(.50,.33,.15),vec3(.93,.80,.56),v);c=mix(c,vec3(.98,.93,.80),smoothstep(.55,1.,abs(la))*.6);return c;}
vec3 suelo(vec3 p,vec3 rd,float t){vec3 nw=normalize(p-cen),n=M*nw;vec2 q=lonlat(n),tm=vec2(textureSize(col,0));float cs=max(-dot(nw,rd),.12),l=max(log2(t*pixel()/sqrt(cs)*tm.x/(2.*PI*R)),0.);vec3 s=M*sol,v=M*rd;
 float nd0=dot(n,s);vec3 c,lz;float ao=1.;vec3 nn=n;float ciudad=0.;
 if(tipo==3){float h,h2;c=venus(n,h);vec3 e=normalize(vec3(n.z,0.,-n.x));float a;venus(normalize(n+e*.012),h2);float gx=(h2-h)/.012;venus(normalize(n+cross(n,e)*.012),h2);float gy=(h2-h)/.012;nn=normalize(n-kb*.05*(gx*e+gy*cross(n,e)));ao=.72+.28*smoothstep(.25,.6,h);}
 else{vec4 k=textureLod(col,q,l);c=pow(k.rgb,vec3(2.2))*(tipo==0?1.35:1.);vec2 t2=vec2(textureSize(rel,0));float lr=max(log2(t*pixel()/sqrt(cs)*t2.x/(2.*PI*R)),0.);nn=pendiente(n,q,lr,kb,t2);
  if(tipo==0){float mar=k.a;ao=textureLod(rel,q,lr).g;ao=ao*ao;nn=normalize(mix(nn,n,mar));vec3 r=reflect(v,n);
    float ru=.5+.5*n3(n*90.);float es=pow(max(dot(r,s),0.),mix(60.,160.,ru))*1.5+pow(max(dot(r,s),0.),12.)*.10;
    if(seco>0.){float g=dot(c,vec3(.3,.6,.1));float f=fbm(n*9.,5);vec3 a=mix(vec3(.20,.085,.040),vec3(.46,.23,.11),smoothstep(.3,.7,f+g*.5));a=mix(a,vec3(.34,.20,.13),mar*.75);c=mix(c,a,seco);es*=1.-seco;}
    float nb=textureLod(nub,q+vec2(ta*.0006,0.),max(l-1.,0.)).r;vec3 e=normalize(vec3(n.z,0.,-n.x));vec2 ds=vec2(dot(s,e)/max(length(n.xz),.2)/(2.*PI),-dot(s,cross(n,e))/PI)*.008;float so=textureLod(nub,q+vec2(ta*.0006,0.)+ds,max(l-.5,0.)).r;
    float nv=1.-seco;nb*=nv;so*=nv;ao*=1.-.45*textureLod(nub,q+vec2(ta*.0006,0.),4.).r*nv;
    c+=mar*es*vec3(1.,.93,.8)*.55*(1.-so);c*=1.-.72*so;
    float na=textureLod(nub,q+vec2(ta*.0006,0.)-ds*.6,max(l-1.,0.)).r*nv;float cl=smoothstep(.04,.85,nb);c=mix(c,vec3(.86)*(.72+.28*clamp(1.+(nb-na)*1.8,0.,1.6)),cl*.94);nn=normalize(mix(nn,n,cl*.8));ao=mix(ao,1.,cl*.6);
    vec3 cn=textureLod(noc,q,max(l,0.)).rgb;ciudad=kn*(1.-cl*.75)*(1.-seco);lz=cn*cn*vec3(1.25,.80,.42)*ciudad*smoothstep(.10,-.16,nd0);}
  else{ao=k.a*k.a;float d=fbm(n*70.,4)*.5+fbm(n*190.,3)*.5;c*=.80+.42*d;
   // mares antiguos de Marte: las llanuras bajas del norte y la cuenca de Hellas
   if(tipo==1&&seco>0.){float f=fbm(n*5.,5);vec3 he=vec3(sin(1.22+PI)*.74,-.67,cos(1.22+PI)*.74);float w=max(smoothstep(.12,.20,n.y+.55*(f-.5)),smoothstep(.36,.28,length(n-he)+.2*(f-.5)));w*=seco;vec3 r=reflect(v,n);c=mix(c,vec3(.010,.060,.17)+pow(max(dot(r,s),0.),60.)*.7,w);nn=normalize(mix(nn,n,w));ao=mix(ao,1.,w);c=mix(c,vec3(.8),seco*.8*smoothstep(.55,.75,fbm(n*vec3(4.,9.,4.)+3.,5)));}}}
 float nd=dot(nn,s);float dir=max(nd,0.)*smoothstep(-.02,.10,nd0);vec3 ba=mix(vec3(1.),vec3(1.,.50,.22),(1.-smoothstep(.0,.30,nd0))*min(Ka*1.2,1.));
 vec3 I=luz*dir*ba*mix(1.,ao,.55)+relleno*ao*(.45+.55*smoothstep(-.8,.9,nd0));
 if(luC.r+luC.g+luC.b>0.){vec3 w=luP-p;float dd=dot(w,w);I+=luC*max(dot(normalize(M*w),nn)+.15,0.)*ao/(dd+.02);}
 return c*I+(tipo==0?lz:vec3(0.));}
// dispersión de la luz del Sol en el aire, integrada a lo largo del rayo
vec4 aire(vec3 ro,vec3 rd,float t0,float t1){vec3 o=ro-cen;float E=R+Ha*7.;vec2 a=esfera(o,rd,E);if(a.y<0.||a.x>1e8)return vec4(0.,0.,0.,1.);float A=max(a.x,t0),B=min(a.y,t1);if(B<=A)return vec4(0.,0.,0.,1.);const int N=14;float dt=(B-A)/float(N);vec3 s=vec3(0.),od=vec3(0.);float mu=dot(rd,sol),fr=.0597*(1.+mu*mu),fm=.08*(1.-.64)/pow(1.64-1.6*mu,1.5);
 for(int i=0;i<N;i++){vec3 p=o+rd*(A+(float(i)+.5)*dt);float r=length(p),h=max(r-R,0.);float d=exp(-h/Ha)*dt/Ha;vec3 b=atm*Ka*.10;od+=b*d;float m=dot(p,sol)/r;float c=1./(max(m,0.)+.10);float baj=r*sqrt(max(1.-m*m,0.));float so=m>0.?1.:smoothstep(R*.955,R,baj);vec3 T=exp(-atm*Ka*.12*exp(-h/Ha)*c);s+=d*b*exp(-od)*T*so*(fr*5.+fm*.6);}
 return vec4(s*luz*2.2,exp(-(od.r+od.g+od.b)/3.));}
void main(){vec3 rd=rayo();vec3 o=ojo-cen;vec2 h=esfera(o,rd,R);float px=pixel();float b=dot(o,rd),dm=sqrt(max(dot(o,o)-b*b,0.)),ta_=-b;float cob=b<0.?clamp((R-dm)/(ta_*px)+.5,0.,1.):0.;if(h.x<0.&&h.y>0.)cob=1.;vec3 c=vec3(0.);float T=1.;
 if(corte==1){
  // cuarto de planeta quitado: x>0 y z>0 (en ejes del planeta, girados por esp)
  mat3 K=mat3(cos(esp),0.,-sin(esp),0.,1.,0.,sin(esp),0.,cos(esp));vec3 O=K*o/R,D=K*rd;float t=1e9;int m=0;vec2 e=esfera(O,D,1.);
  if(e.y>0.&&e.x<1e8){vec3 p=O+D*e.x;if(!(p.x>0.&&p.z>0.)){t=e.x;m=1;}
   float tx=-O.x/D.x;p=O+D*tx;if(tx>0.&&tx<t&&p.z>0.&&dot(p,p)<1.){t=tx;m=2;}float tz=-O.z/D.z;p=O+D*tz;if(tz>0.&&tz<t&&p.x>0.&&dot(p,p)<1.){t=tz;m=3;}
   vec2 i=esfera(O,D,.215);if(i.x>0.&&i.x<t){t=i.x;m=4;}}
  if(m==0){sal=vec4(0.,0.,0.,1.);return;}
  vec3 p=O+D*t;float r=length(p);
  if(m==1){vec3 P=ojo+rd*t*R;c=suelo(P,rd,t*R);vec4 a=aire(ojo,rd,0.,t*R);c=c*mix(1.,a.a,.6)+a.rgb*.5;float bo=min(max(p.x,-p.z),max(p.z,-p.x));float cerca=exp(-max(max(-min(p.x,p.z),0.),0.)*30.);c+=vec3(1.,.35,.08)*cerca*.05;}
  else if(m==4){vec3 n=p/r;float f=fbm(n*7.+vec3(0.,ta*.25,0.),4);float bo=pow(1.-max(-dot(n,D),0.),2.);c=mix(vec3(4.6,3.3,1.7),vec3(5.5,2.2,.6),bo)*(.75+.5*f);}
  else{vec3 n=m==2?vec3(1.,0.,0.):vec3(0.,0.,1.);float s=m==2?p.z:p.x;vec2 q=vec2(s,p.y);float an=atan(q.y,q.x);
   float ao=mix(.30,1.,smoothstep(0.,.42,s))*mix(.62,1.,smoothstep(1.,.86,r));
   if(r<.546){float g=(r-.2)/.346;float tw=ta*.9;vec2 w=vec2(an*2.2+2.5*sin(r*21.-tw*1.3)*.25,r*13.);float a1=fbm(vec3(w.x*1.4+tw*.7,w.y*.8,1.+tw*.2),4);float v=fbm(vec3(q*8.+a1*2.6,tw*.45),5);float hi=pow(smoothstep(.40,.78,v),2.);vec3 k=mix(vec3(2.1,.52,.07),vec3(6.5,3.6,1.15),hi);k=mix(k*1.7,k*.8,smoothstep(0.,1.,g));k*=.45+.8*smoothstep(.25,.6,a1);c=k*mix(1.,ao,.35);c*=1.-.5*smoothstep(.93,1.,g);}
   else if(r<.985){float g=(r-.546)/.44;float tw=ta*.10;float v=fbm(vec3(q*5.+vec2(0.,0.),tw),5);float w=fbm(vec3(q*4.+v*2.2,tw+4.),5);float cal=smoothstep(.42,.80,w)*(1.-g*.75);vec3 k=mix(vec3(.46,.10,.030),vec3(.17,.052,.026),g);float gr=fbm(vec3(q*42.,2.),4);k*=.65+.7*gr;
     float E=pow(.546/r,3.);vec3 lu=vec3(3.4,1.25,.32)*E*(.35+.65*ao)+vec3(.20,.24,.34)*ao*.8;c=k*lu*ao+vec3(1.5,.32,.04)*cal*cal*.85*ao+vec3(1.4,.36,.05)*exp(-(r-.546)*22.)*1.2;}
   else{c=vec3(.10,.062,.040)*ao;}}
  sal=vec4(c,0.);return;}
 float t1=1e9;if(cob>0.){float t=h.x<1e8?h.x:ta_;t1=t;c=suelo(ojo+rd*t,rd,t);}
 vec4 a=vec4(0.,0.,0.,1.);if(Ka>0.){a=aire(ojo,rd,0.,t1);vec4 f=cob<1.&&cob>0.?aire(ojo,rd,0.,1e9):a;a=mix(f,vec4(a.rgb*.50,mix(1.,a.a,.6)),cob);}
 sal=vec4(c*cob*a.a+a.rgb,(1.-cob)*a.a);}
