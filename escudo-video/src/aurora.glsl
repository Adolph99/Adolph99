// Cortinas de aurora sobre el planeta, con volumen: verde abajo, rojo y violeta arriba
uniform vec3 cen,eje;uniform float R,t,k,la0,an,h0,h1,fr;
void main(){vec3 rd=rayo(),o=(ojo-cen)/R;vec2 a=esfera(o,rd,1.+h1),b=esfera(o,rd,1.+h0);if(a.y<0.||a.x>1e8){sal=vec4(0.);return;}vec2 g=esfera(o,rd,1.);float A=max(a.x,0.),B=a.y;if(g.x>0.&&g.x<1e8)B=min(B,g.x);vec3 e1=normalize(cross(eje,vec3(.31,.2,.9))),e2=cross(eje,e1);const int N=72;float dt=(B-A)/float(N),j=h21(gl_FragCoord.xy+fract(t)*57.);vec3 s=vec3(0.);
 for(int i=0;i<N;i++){vec3 p=o+rd*(A+(float(i)+j)*dt);float r=length(p),h=(r-1.-h0)/(h1-h0);if(h<0.||h>1.)continue;vec3 n=p/r;float z=abs(dot(n,eje));if(z<.6)continue;float lo=atan(dot(n,e1),dot(n,e2)),la=acos(z);vec2 cl=vec2(cos(lo),sin(lo));
  float w=(n3(vec3(cl*2.2+4.,t*.10))-.5)*.055+(n3(vec3(cl*7.+9.,t*.22))-.5)*.030+(n3(vec3(cl*22.+9.,t*.5))-.5)*.012;float m=0.;
  for(int c=0;c<3;c++){float q=(la-la0-w*(1.+.4*float(c))-float(c)*an*1.5+an*1.4)/an;m+=exp(-q*q*9.)*(c==1?1.:.55);}
  float ra=.25+1.5*pow(n3(vec3(cl*fr,t*.9)),2.)+.5*pow(n3(vec3(cl*fr*3.1,t*1.7)),2.);float zo=smoothstep(.25,.7,n3(vec3(cl*1.6+2.,t*.07)));
  float v=smoothstep(0.,.05,h)*exp(-h*4.6);vec3 co=mix(vec3(.08,1.,.42),vec3(.55,.10,.85),smoothstep(.22,.75,h));co=mix(co,vec3(.95,.12,.40),smoothstep(.02,.0,h)*.4);
  s+=co*m*ra*(.45+.8*zo)*(v+.10*exp(-h*1.6)*smoothstep(0.,.1,h));}
 sal=vec4(s*dt*k/max(h1-h0,.001),1.);}
