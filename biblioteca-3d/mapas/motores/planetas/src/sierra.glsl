// Noche en la montaña: sierra nevada, lago que refleja y aurora en el cielo que lo alumbra todo
uniform sampler2D montes;uniform float t,k;
float H(vec2 p){float d=p.y;float v=textureLod(montes,p*.034+vec2(.13,.42),0.).r;float valle=smoothstep(5.,15.,d)*.9+smoothstep(2.4,8.,abs(p.x+.4*sin(d*.35)))*.50;return (v*7.6-.9)*valle+.25*valle-.22;}
float curva(vec2 p){p*=.105;vec2 w=vec2(n2(p*1.1+vec2(t*.05,3.)),n2(p*1.1+vec2(7.,-t*.04)))-.5;p+=w*1.7;p=mat2(.80,.60,-.60,.80)*p;p+=.35*(vec2(n2(p*2.3+9.),n2(p*2.3+31.))-.5);float a=n2(p*vec2(1.0,1.5)+vec2(t*.03,0.))*.75+.25*n2(mat2(.6,.8,-.8,.6)*p*2.1+5.);float c=1.-abs(a*2.-1.);c=pow(c,8.);float r=.22+1.7*pow(n2(p*15.+vec2(t*.35,0.)),2.);return c*r*1.25;}
vec3 aurora(vec3 ro,vec3 rd,int N){if(rd.y<.015)return vec3(0.);vec3 s=vec3(0.);float j=h21(gl_FragCoord.xy+fract(t)*31.);float ac=0.;
 for(int i=0;i<N;i++){float f=(float(i)+j)/float(N);float h=5.2+9.*pow(f,1.35);vec2 p=(ro+rd*((h-ro.y)/(rd.y+.10))).xz;float c=curva(p);ac=mix(ac,c,.55);float v=smoothstep(0.,.05,f)*exp(-f*3.1);vec3 co=mix(vec3(.07,1.,.40),vec3(.50,.10,.90),smoothstep(.18,.72,f));s+=co*ac*v;}
 return s*(k*7.5/float(N))*smoothstep(.015,.16,rd.y)*(1.-.85*smoothstep(.55,.85,rd.y));}
float marcha(vec3 ro,vec3 rd,int N,float mx){float x=.25;for(int i=0;i<N;i++){vec3 p=ro+rd*x;float d=p.y-H(p.xz);if(d<.0012*x)return x;x+=max(d*.36,.0025*x);if(x>mx||p.y>7.)break;}return -1.;}
vec3 cielo(vec3 ro,vec3 rd,int N){vec3 a=aurora(ro,rd,N);return a+estrellas(rd,.03)*.6*(1.-min(dot(a,vec3(.4)),.8))+vec3(.006,.012,.024)+vec3(.010,.050,.040)*exp(-max(rd.y,0.)*6.)*k;}
vec3 tierra(vec3 p,vec3 rd,float x){vec2 e=vec2(.006+.0012*x,0.);vec3 n=normalize(vec3(H(p.xz-e.xy)-H(p.xz+e.xy),2.*e.x,H(p.xz-e.yx)-H(p.xz+e.yx)));float ao=textureLod(montes,p.xz*.034+vec2(.13,.42),0.).g;ao*=ao;ao*=.45+.55*smoothstep(-.1,1.2,p.y);
 float ni=smoothstep(.42,.66,n.y+.18*(n2(p.xz*3.)-.5))*smoothstep(.02,.5,p.y);vec3 al=mix(vec3(.030,.034,.042),vec3(.72,.80,.88),ni);float z=max(dot(n,normalize(vec3(.12,.72,.62))),0.);vec3 lu=vec3(.05,.60,.30)*(.25*n.y+.95*z)*k*1.35+vec3(.034,.058,.100)*(.5+.5*n.y);
 vec3 c=al*lu*ao;float ne=1.-exp(-x*x*.0024);return mix(c,vec3(.006,.040,.036)*k+vec3(.004,.007,.013),ne);}
void main(){vec3 rd=rayo(),ro=ojo;float x=marcha(ro,rd,190,34.);float la=rd.y<0.?-ro.y/rd.y:1e9;vec3 c;
 if(la<1e8&&(x<0.||la<x)&&H((ro+rd*la).xz)<0.){vec3 p=ro+rd*la;vec2 q=p.xz*vec2(5.,2.2);float a=.010/(1.+la*.25);vec3 n=normalize(vec3((n2(q*3.+t*.5)-.5+.5*(n2(q*9.-t*.7)-.5))*a*3.,1.,(n2(q*3.+9.-t*.4)-.5+.5*(n2(q*9.+4.+t*.6)-.5))*a*6.));vec3 r=reflect(rd,n);r.y=abs(r.y);float y=marcha(p+vec3(0.,.004,0.),r,120,34.);vec3 z=y>0.?tierra(p+r*y,r,y):cielo(p,r,16);float f=.04+.96*pow(1.-max(dot(-rd,n),0.),5.);c=z*mix(.35,.92,f)+vec3(.001,.003,.005);}
 else if(x>0.)c=tierra(ro+rd*x,rd,x);else c=cielo(ro,rd,34);
 sal=vec4(c,1.);}
