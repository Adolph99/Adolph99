// Magnetopausa y onda de choque: cáscaras paraboloides de plasma, integradas a lo largo del rayo. Viento de -x a +x.
uniform vec3 cen;uniform float d,e0,t,kp,kc,ks,Rp,esc,anc,lej;uniform vec3 colP,colC;uniform vec4 gol[4];
void main(){vec3 rd=rayo(),o=(ojo-cen)/esc;vec2 b=esfera(o-vec3(4.,0.,0.),rd,16.);if(b.y<0.||b.x>1e8){sal=vec4(0.);return;}float A=max(b.x,0.),B=b.y;vec2 h=esfera(o,rd,Rp/esc);if(h.x>0.&&h.x<1e8)B=min(B,h.x);const int N=60;vec3 s=vec3(0.);float j=h21(gl_FragCoord.xy+fract(t)*91.);
 // más muestras cerca del plano de la Tierra
 float tm=clamp(-dot(o,rd),A,B),L=B-A;
 for(int i=0;i<N;i++){float u=(float(i)+j)/float(N);float x=A+L*u;float dt=L/float(N);vec3 p=o+rd*x;float X=p.x-e0*e0*.5+d,r=length(p.yz),q=length(vec2(X,r));float eta=sqrt(max(q-X,0.)),xi=sqrt(max(q+X,0.));float ph=atan(p.y,p.z);vec3 nn=normalize(vec3(X/max(q,1e-3)-1.,p.yz/max(q,1e-3)));float bo=1.-abs(dot(nn,rd));bo=.07+1.5*bo*bo*bo;
  float ca=exp(-max(p.x,0.)*.16);float w=anc*(1.+.16*xi);float on=n3(vec3(cos(ph)*2.4+3.,sin(ph)*2.4+3.,xi*2.6-t*1.6));float hi=pow(n3(vec3(ph*5.,xi*1.4-t*2.4,3.)),2.);
  float g=(eta-e0*(1.+.016*(on-.5)))/w;float fil=pow(1.-abs(2.*n3(vec3(ph*9.,xi*1.1-t*1.9,on*4.))-1.),5.);float pa=exp(-g*g)*(.22+.6*on+.9*hi+2.0*fil);float g2=(eta-e0*1.30)/(w*1.3);float ch=exp(-g2*g2)*(.25+.6*on+1.1*fil);
  float va=smoothstep(e0,e0*1.04,eta)*smoothstep(e0*1.32,e0*1.2,eta);float na=exp(-xi*xi*.35);
  for(int k=0;k<4;k++){if(gol[k].w<=0.)continue;float D=length(p-gol[k].xyz);float a=gol[k].w;pa+=exp(-g*g)*exp(-pow((D-a*2.2)*4.,2.))*exp(-a*2.6)*5.+exp(-g*g)*exp(-D*D*5.)*exp(-a*6.)*8.;}
  if(lej>0.)ca*=smoothstep(.1*lej,lej,x); // junto a la cámara se disuelve: se atraviesa sin salto
  s+=dt*ca*bo*(colP*pa*kp*(.55+1.1*na)+colC*ch*kc*(.3+1.4*na)+mix(colC,colP,.5)*va*ks*(.2+on)*(.25+na));}
 sal=vec4(s,1.);}
