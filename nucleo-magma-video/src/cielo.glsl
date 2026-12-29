uniform sampler2D via;uniform float kv,ke;uniform vec3 tinte;uniform mat3 M;
void main(){vec3 d=M*rayo();vec3 g=pow(textureLod(via,lonlat(d),0.).rgb*1.6,vec3(1.8))*kv;float h=fbm(d*3.,4);pro=vec4(1e3,0.,0.,0.);sal=vec4(g+estrellas(d,.022)*ke+tinte*.8*h*h,1.);}
