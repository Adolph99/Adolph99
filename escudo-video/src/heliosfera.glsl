// La burbuja del Sol: viento solar por dentro, borde donde choca con el gas de la galaxia (que llega desde +x)
uniform float t,k,ab,kg,cara;uniform vec4 gol[8];
float borde(vec3 p){vec3 q=p/ab;float r=length(q);float c=q.x/max(r,1e-4);float col=pow(.5-.5*c,2.2);float R=1.+1.25*col+.05*(n3(q*2.2+vec3(t*.05))-.5)*2.;return r/R;}
void main(){vec3 rd=rayo();vec2 b=esfera(ojo+vec3(.55*ab,0.,0.),rd,2.35*ab+.6);if(b.y<0.||b.x>1e8){sal=vec4(0.);return;}float A=max(b.x,0.),B=b.y;const int N=72;float dt=(B-A)/float(N),j=h21(gl_FragCoord.xy+fract(t)*71.);vec3 s=vec3(0.);
 for(int i=0;i<N;i++){vec3 p=ojo+rd*(A+(float(i)+j)*dt);float e=borde(p),r=length(p)/ab;vec3 n=p/max(length(p),1e-4);
  float on=n3(n*5.+vec3(t*.12,0.,0.)),fi=pow(n3(n*vec3(15.,15.,15.)+on*3.+vec3(0.,t*.2,0.)),2.);float w=.032;float g=(e-1.)/w;float bo=1.-abs(dot(n,rd));bo=.10+.16*cara+1.45*bo*bo;float ca=1./(1.+pow(max(-p.x/ab,0.),2.)*.5);
  float sh=exp(-g*g)*(.20+.55*on+1.0*fi+1.5*pow(1.-abs(2.*n3(n*8.+on*2.-vec3(t*.25,0.,0.))-1.),6.));float g2=(e-.70)/.035;float ts=exp(-g2*g2)*(.4+.6*on);
  float ola=pow(.5+.5*sin((r*9.-t*2.6)*2.),6.)*exp(-r*1.4)*smoothstep(1.,.75,e);
  float g3=(e-1.25)/.12;float arco=exp(-g3*g3)*smoothstep(-.2,.9,n.x)*(.5+on);
  s+=dt*(vec3(.18,.50,1.)*sh*ca*bo*2.2+vec3(1.,.55,.22)*ts*bo*.22*(1.-.85*cara)+vec3(1.,.62,.28)*(.009/(r*r+.02)+ola*.075)*smoothstep(1.02,.9,e)+vec3(.55,.25,.95)*arco*.11*kg);
  for(int m=0;m<8;m++){if(gol[m].w<=0.)continue;float D=length(p-gol[m].xyz)/ab,a=gol[m].w;s+=dt*vec3(.62,.72,1.)*exp(-g*g*.8)*(exp(-D*D*260.)*exp(-a*7.)*6.+exp(-pow((D-a*.75)*13.,2.))*exp(-a*4.5)*2.6);}}
 sal=vec4(s*k/ab,1.);}
