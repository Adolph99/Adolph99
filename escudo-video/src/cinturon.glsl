// Cinturones de Van Allen: partículas atrapadas entre capas del dipolo (L = r / cos² latitud)
uniform float t,k;
void main(){vec3 rd=rayo();vec2 b=esfera(ojo,rd,6.2);if(b.x>1e8){sal=vec4(0.);return;}vec2 g=esfera(ojo,rd,1.);float A=max(b.x,0.),B=b.y;if(g.x>0.&&g.x<1e8)B=g.x;const int N=80;float dt=(B-A)/float(N),j=h21(gl_FragCoord.xy+fract(t)*53.);vec3 s=vec3(0.);
 for(int i=0;i<N;i++){vec3 p=ojo+rd*(A+(float(i)+j)*dt);float r=length(p);if(r<1.05)continue;float c2=max(1.-p.y*p.y/(r*r),1e-3),L=r/c2,la=1.-c2;float an=atan(p.z,p.x);float n=n3(vec3(cos(an)*3.+4.,sin(an)*3.+4.,L*5.-t*.4))*.7+.3*n3(vec3(cos(an+t*.5)*11.+14.,sin(an+t*.5)*11.+14.,L*13.));float fi=pow(1.-abs(2.*n3(vec3(cos(an)*2.+4.,sin(an)*2.+4.,L*16.))-1.),4.);
  float g1=(L-1.75)/.26,g2=(L-4.1)/.62;s+=dt*(vec3(1.,.34,.06)*exp(-g1*g1)*exp(-la*4.)*(.35+n)*.95+vec3(.40,.24,1.)*exp(-g2*g2)*exp(-la*2.2)*(.10+.65*n+.7*fi)*.26);}
 sal=vec4(s*k,1.);}
