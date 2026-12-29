uniform sampler2D a,b0,b1,b2,b3,b4,b5,b6,tx;uniform float expo,gan,vin,ca,sat,con,semi,grano,negro,kdest,kana,tono;uniform vec2 dest;
vec3 aces(vec3 v){v=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*v;vec3 x=v*(v+.0245786)-.000090537,y=v*(.983729*v+.4329510)+.238081;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(x/y),0.,1.);}
// resplandor por niveles: el cercano es neutro; el ancho, algo más cálido (halo de película)
vec3 B(vec2 p){return texture(b0,p).rgb*.20+texture(b1,p).rgb*.20+texture(b2,p).rgb*.18+texture(b3,p).rgb*vec3(1.06,.99,.94)*.15+texture(b4,p).rgb*vec3(1.12,.97,.88)*.12+texture(b5,p).rgb*vec3(1.16,.95,.84)*.09+texture(b6,p).rgb*vec3(1.16,.95,.84)*.06;}
void main(){vec2 d=uv-.5;vec3 c=vec3(texture(a,uv+d*ca).r,texture(a,uv).g,texture(a,uv-d*ca).b);
 // el resplandor sustituye parte de la luz, no la duplica (como en una lente real)
 vec3 b=B(uv);c=mix(c,b,gan)+b*gan*.55;
 if(kana>0.){vec3 s=vec3(0.);for(int i=-10;i<=10;i++){float x=float(i)/10.;s+=max(texture(b3,uv+vec2(x*.42,0.)).rgb-.25,0.)*exp(-x*x*5.);}c+=s*.05*kana*vec3(.55,.75,1.);}
 if(kdest>0.){vec2 v=.5-dest;for(int i=0;i<5;i++){float k=.45+float(i)*.42;vec2 q=dest+v*k*1.6;float R=.035+.055*h11(float(i)+3.);float l=length((uv-q)*vec2(1.,res.y/res.x));float m=smoothstep(R,R*.82,l)*(.45+.55*smoothstep(R*.4,R,l));c+=kdest*m*.010*mix(vec3(1.,.55,.25),vec3(.35,.6,1.),h11(float(i)));}}
 c*=expo;c*=1.-vin*smoothstep(.30,1.05,length(d*vec2(1.1,1.))*1.45);
 c=aces(c);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.2126,.7152,.0722));c=clamp(mix(vec3(l),c,sat),0.,1.);c=mix(c,c*c*(3.-2.*c),con);
 // color: sombras hacia el azul petróleo, luces hacia el ámbar, sin mover los medios
 l=dot(c,vec3(.2126,.7152,.0722));c+=tono*(vec3(-.010,.002,.014)*(1.-smoothstep(.0,.45,l))*smoothstep(.0,.06,l)+vec3(.022,.006,-.020)*smoothstep(.45,.95,l));c=clamp(c,0.,1.);
 c*=1.-negro;float g=h21(uv*res+semi*17.)+h21(uv*res+semi*31.+5.)-1.;c+=g*grano*(1.-.6*l)*(1.-negro);
 vec4 w=texture(tx,uv);c=c*(1.-w.a)+w.rgb;c+=(h21(uv*res+semi)-.5)/255.;sal=vec4(c,1.);}
