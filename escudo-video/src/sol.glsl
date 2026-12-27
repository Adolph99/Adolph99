// El Sol: granos que hierven, manchas, playas brillantes y corona con penachos
uniform vec3 cen;uniform float R,t,br,cor,det;
float gran(vec3 n,float e){vec3 p=n*e;vec3 w=vec3(n3(p*.5+t*.25),n3(p*.5+7.3-t*.2),n3(p*.5+13.1));return fbm(p+w*1.9+vec3(0.,t*.35,0.),4);}
void main(){vec3 rd=rayo(),o=ojo-cen;float b=dot(o,rd),dm=sqrt(max(dot(o,o)-b*b,0.));vec2 h=esfera(o,rd,R);float px=pixel()*(-b);float cob=b<0.?clamp((R-dm)/px+.5,0.,1.):0.;vec3 c=vec3(0.);float T=1.;
 if(cob>0.){vec3 n=normalize(o+rd*(h.x<1e8?h.x:-b));float mu=max(-dot(n,rd),0.);float g=gran(n,det),g2=fbm(n*det*.33+vec3(t*.12),4),lo=fbm(n*3.1+vec3(4.,1.,2.),4);
  float g3=gran(n,det*2.3);float k=smoothstep(.26,.74,g*.40+g2*.16+g3*.44);
  float act=smoothstep(.56,.72,lo);float la=fbm(n*det*.8+vec3(g*2.,g2*3.,t*.5),4);
  float man=0.;vec3 S[4]=vec3[4](normalize(vec3(.55,.22,.80)),normalize(vec3(.72,.16,.67)),normalize(vec3(.42,-.27,.86)),normalize(vec3(.86,-.18,.46)));float Q[4]=float[4](.060,.035,.042,.030);
  for(int i=0;i<4;i++){float d=length(n-S[i])/Q[i]*(1.+.55*(fbm(n*26.,3)-.5)*2.);man=max(man,1.-smoothstep(.45,1.35,d));act=max(act,exp(-d*d*.10)*.9);}
  float I=.16+.95*pow(k,1.7);I+=act*pow(la,2.4)*2.3;I*=1.-.93*man;float ld=.38+.62*pow(mu,.55);I*=ld;
  c=mix(vec3(.75,.085,.010),vec3(1.,.36,.055),smoothstep(.05,.55,I));c=mix(c,vec3(1.,.74,.30),smoothstep(.45,1.5,I));c*=I*br*1.35+.10*br*(1.-man);c+=vec3(1.,.26,.04)*pow(1.-mu,3.)*.9*br;T=1.-cob;c*=cob;}
 if(b<0.){vec3 q=normalize(o+rd*(-b));float x=max(dm/R-1.,0.);float ry=fbm(q*4.+vec3(0.,0.,t*.05),4),r2=fbm(q*13.+vec3(t*.08),3);float pen=.45+1.5*pow(ry,2.)+.6*(r2-.4);
  vec3 k=vec3(1.,.40,.10)*exp(-x*16.)*1.7+vec3(1.,.46,.17)*exp(-x*4.2)*.55*pen+vec3(1.,.58,.32)*.075*pen/(x*x*1.6+x*.9+.22);c+=k*cor*br*(1.-cob);}
 sal=vec4(c,T);}
