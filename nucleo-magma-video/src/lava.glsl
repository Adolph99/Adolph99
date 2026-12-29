// Lago de lava visto a ras: placas de costra que se separan, grietas al rojo, humo. metal 0..1 lo convierte en hierro líquido.
uniform float ta,metal,humo,cae;
float vor(vec2 x,out vec2 id){vec2 i=floor(x),f=fract(x);vec2 mg=vec2(0.),mr=vec2(0.);float md=8.;for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec2 g=vec2(z,y);vec3 h=h33(vec3(i+g,1.));vec2 o=.5+.38*sin(ta*.22+6.28*h.xy);vec2 r=g+o-f;float d=dot(r,r);if(d<md){md=d;mr=r;mg=g;id=h.xy;}}md=8.;for(int y=-2;y<=2;y++)for(int z=-2;z<=2;z++){vec2 g=mg+vec2(z,y);vec3 h=h33(vec3(i+g,1.));vec2 o=.5+.38*sin(ta*.22+6.28*h.xy);vec2 r=g+o-f;if(dot(mr-r,mr-r)>1e-5)md=min(md,dot(.5*(mr+r),normalize(r-mr)));}return md;}
vec3 cuerpo(float T){return vec3(.55,.035,.002)*smoothstep(.0,.35,T)+vec3(1.9,.34,.018)*smoothstep(.25,.75,T)+vec3(2.6,1.35,.16)*smoothstep(.68,1.12,T);}
float campo(vec2 p,out float gr,out float ru){vec2 c=vec2(ta*.10,-ta*.34);vec2 w=vec2(fbm(vec3(p*.9+c,1.),4),fbm(vec3(p*.9+c,8.),4))-.5;vec2 id,i2;float d=vor((p+c)*.55+w*.75,id);float d2=vor((p+c)*1.9+w*1.4,i2);ru=fbm(vec3((p+c)*vec2(9.,5.)+w*7.,2.),4);float an=.030+.045*fbm(vec3(p*.6+c*.5,ta*.15),3);gr=smoothstep(an*1.7,an*.2,d+.05*(ru-.5));gr=max(gr,smoothstep(.030,.0,d2+.05*(ru-.5))*.50*step(.45,id.x));return smoothstep(0.,.12,d)*.5+ru*.35+smoothstep(0.,.08,d2)*.12*step(.45,id.x);}
void main(){vec3 rd=rayo();vec3 cie=mix(vec3(.030,.018,.020),vec3(.35,.075,.018),exp(-max(rd.y,0.)*5.));vec3 c;float t=-ojo.y/rd.y;
 if(rd.y<-.002&&t<60.){vec3 P=ojo+rd*t;vec2 p=P.xz;float gr,ru,g2,r2;float h=campo(p,gr,ru);float e=.012+t*pixel()*1.5;float hx=campo(p+vec2(e,0.),g2,r2),hz=campo(p+vec2(0.,e),g2,r2);vec3 n=normalize(vec3(-(hx-h)/e*.10,1.,-(hz-h)/e*.10));
  vec3 L=normalize(vec3(-.4,.55,-.7));vec3 al=mix(vec3(.020,.018,.019),vec3(.075,.066,.064),ru);vec3 hv=normalize(L-rd);float gl=pow(max(dot(n,hv),0.),30.);
  c=al*(max(dot(n,L),0.)*vec3(1.0,.62,.42)*1.4+.35*vec3(.5,.35,.35))+gl*vec3(.55,.33,.22)*.35;
  float ha=fbm(vec3(p*.8,ta*.2),3);float ha2=fbm(vec3(p*5.+ta*.3,ta*.3),4);float T=gr*(.42+.55*ha+.55*ha2);c=mix(c,cuerpo(T),smoothstep(0.,.35,gr));c+=vec3(.75,.075,.004)*exp(-h*8.)*.55*(1.-gr);c+=vec3(.55,.06,.004)*pow(smoothstep(.55,.85,ru),2.)*smoothstep(.35,.75,ha)*(1.-gr);
  if(metal>0.){vec2 c2=vec2(ta*.12,-ta*.3);vec2 q=p*1.1+c2;vec2 w=vec2(fbm(vec3(q,ta*.25),4),fbm(vec3(q+7.,ta*.25),4));float a=fbm(vec3(q+w*2.6,ta*.2),4);float ee=.02+t*pixel()*2.;vec2 g=vec2(fbm(vec3(q+w*2.6+vec2(ee,0.),ta*.2),4)-a,fbm(vec3(q+w*2.6+vec2(0.,ee),ta*.2),4)-a)/ee;vec3 m=normalize(vec3(-g.x*.34,1.,-g.y*.34));vec3 r=reflect(rd,m);float s1=smoothstep(.12,.62,r.y);
   vec3 en=mix(vec3(1.9,.50,.05),vec3(.09,.075,.08),s1)+vec3(4.2,3.1,1.9)*pow(max(dot(r,normalize(vec3(.25,.42,-.85))),0.),26.)+vec3(1.4,1.5,1.7)*pow(max(dot(r,normalize(vec3(-.6,.7,-.3))),0.),12.);
   vec3 me=en*vec3(.93,.90,.86)+vec3(.75,.17,.015)*(.25+.75*smoothstep(.35,.75,a));float fre=metal*1.5-fbm(vec3(p*.7,3.),4)-.10*length(p-vec2(0.,ojo.z-5.))*.2;c=mix(c,me,smoothstep(0.,.10,fre));c+=vec3(6.,3.,.7)*exp(-pow((fre-.03)/.035,2.))*(1.-step(1.,metal));}
  c=mix(cie,c,exp(-max(t-4.,0.)*.075));}
 else c=cie;
 vec3 hp=vec3(uv.x*2.2,uv.y*3.-ta*.32,ta*.07);float hu=fbm(hp+fbm(hp*1.7,3)*1.4,5);float dh=smoothstep(.42,.85,hu+(uv.y-.45)*.35);c=mix(c,mix(vec3(.05,.030,.028),vec3(.75,.20,.045),smoothstep(.95,.3,uv.y))*(.5+.8*hu),dh*.75);
 if(humo>0.){float z=smoothstep(1.-humo*1.35,1.25-humo*1.35,hu*.75+.12);c=mix(c,vec3(.62,.34,.20)*(.35+1.1*hu)*mix(1.3,.75,uv.y),z);}
 sal=vec4(c,0.);}
