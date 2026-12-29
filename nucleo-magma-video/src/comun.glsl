#define PI 3.14159265
uniform vec3 ojo,cF,cR,cU;uniform vec2 des,res;uniform float tn,asp;uniform sampler2D ruido;
vec3 rayo(){vec2 n=uv*2.-1.-des;return normalize(cF+n.x*tn*cR+n.y*asp*tn*cU);}
float pixel(){return 2.*tn/res.x;}
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return textureLod(ruido,(i+f+.5)/256.,0.).r;}
// ruido 3D con una textura: dos capas de un mapa 2D desplazado
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);vec2 a=i.xy+vec2(37.,17.)*i.z+f.xy;return mix(textureLod(ruido,(a+.5)/256.,0.).r,textureLod(ruido,(a+vec2(37.,17.)+.5)/256.,0.).r,f.z);}
float fbm(vec3 p,int o){float s=0.,a=.5,n=0.;for(int i=0;i<o;i++){s+=a*n3(p);n+=a;a*=.5;p=p*2.03+vec3(3.1,1.7,5.3);}return s/n;}
vec2 esfera(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;if(h<0.)return vec2(1e9,-1e9);h=sqrt(h);return vec2(-b-h,-b+h);}
vec2 lonlat(vec3 n){return vec2(atan(n.x,n.z)/(2.*PI)+.5,acos(clamp(n.y,-1.,1.))/PI);}
vec3 estrellas(vec3 d,float dens){vec3 c=vec3(0.);for(int k=0;k<2;k++){float e=k==0?130.:260.;vec3 p=d*e,i=floor(p);vec3 h=h33(i+float(k)*31.);if(h.x<dens){vec3 q=normalize(i+.25+.5*h33(i+7.7));float a=length(q-d)/max(pixel()*.62,.00010);float m=pow(h.y,14.)*7.+.035;c+=m*exp(-a*a)*mix(vec3(1.,.72,.5),vec3(.62,.78,1.),h.z);}}return c;}
