// Mapa del lago visto desde arriba (x hacia los lados, profundidad en escala logarítmica): altura con bordes redondeados, luz propia, temperatura, grano.
uniform float ta;const float DN=.35,DF=70.;
float vor(vec2 x,out vec2 id){vec2 i=floor(x),f=fract(x);vec2 mg=vec2(0.),mr=vec2(0.);float md=8.;for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec2 g=vec2(z,y);vec3 h=h33(vec3(i+g,1.));vec2 o=.5+.38*sin(ta*.22+6.28*h.xy);vec2 r=g+o-f;float d=dot(r,r);if(d<md){md=d;mr=r;mg=g;id=h.xy;}}md=8.;for(int y=-2;y<=2;y++)for(int z=-2;z<=2;z++){vec2 g=mg+vec2(z,y);vec3 h=h33(vec3(i+g,1.));vec2 o=.5+.38*sin(ta*.22+6.28*h.xy);vec2 r=g+o-f;if(dot(mr-r,mr-r)>1e-5)md=min(md,dot(.5*(mr+r),normalize(r-mr)));}return md;}
void main(){float d_=DN*exp(uv.y*log(DF/DN));vec2 p=vec2(ojo.x+(uv.x-.5)*2.*(d_*.62+.25),ojo.z-d_);
 vec2 c=vec2(ta*.10,-ta*.34);vec2 pc=p+c;vec2 w=vec2(fbm(vec3(p*.9+c,1.),4),fbm(vec3(p*.9+c,8.),4))-.5;vec2 id,i2;float d=vor(pc*.55+w*.75,id),d2=vor(pc*1.9+w*1.4,i2);
 float ru=fbm(vec3(pc*vec2(9.,5.)+w*7.,2.),5),fi=fbm(vec3(pc*38.+w*20.,5.),3);
 float an=.030+.045*fbm(vec3(p*.6+c*.5,ta*.15),3);float bo=d+.05*(ru-.5)-an*.9;
 float gr=smoothstep(an*.75,-an*.70,bo);float me=step(.45,id.x),g2=smoothstep(.030,.0,d2+.05*(ru-.5))*me;gr=max(gr,g2*.5);
 // bisel: canto redondo, reborde levantado y cuerdas de lava (pahoehoe)
 float b=clamp(bo/.15,0.,1.);float bis=b*(2.-b);float reb=exp(-pow((bo-.115)/.055,2.));float b2=clamp((d2-.02)/.10,0.,1.);float bi2=mix(1.,b2*(2.-b2),me*.55);
 float a=6.28*id.y;vec2 di=vec2(cos(a),sin(a));float fa=dot(pc,di)*17.+fbm(vec3(pc*1.6,id.x*9.),3)*15.;float cu=pow(.5+.5*sin(fa),.7)*smoothstep(.42,.62,fbm(vec3(pc*.9,id.y*7.),2));
 float h=bis*bi2*(.60+.16*id.y)+reb*.10+(cu*.13+(ru-.5)*.34+(fi-.5)*.07)*bis;h=mix(h,.05+.05*ru,smoothstep(.3,.9,gr)*(1.-.6*g2*step(gr,.51)));
 float ha=fbm(vec3(p*.8,ta*.2),3),ha2=fbm(vec3(p*5.+ta*.3,ta*.3),4);float T=(.42+.55*ha+.55*ha2);
 sal=vec4(clamp(h,0.,1.15),gr,gr*T,ru);}
