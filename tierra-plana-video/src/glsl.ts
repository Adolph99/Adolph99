// GLSL común: ruido, grietas y la FORMA del planeta (esfera ↔ disco ↔ colapso ↔ bola).
export const RUIDO = `
float h3(vec3 p){p=fract(p*.3183099+vec3(.1,.17,.13)); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float s=0.,a=.5; for(int i=0;i<5;i++){s+=a*n3(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=.5;} return s;}
vec3 h33(vec3 p){return fract(sin(vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6))))*43758.5453);}
float grieta(vec3 x){vec3 i=floor(x),f=fract(x); float a=8.,b=8.; for(int z=-1;z<=1;z++)for(int y=-1;y<=1;y++)for(int w=-1;w<=1;w++){vec3 g=vec3(w,y,z),r=g+h33(i+g)-f; float d=dot(r,r); if(d<a){b=a;a=d;}else if(d<b)b=d;} return sqrt(b)-sqrt(a);}
vec3 lava(float k){return k<.5?mix(vec3(.05,.008,.004),vec3(1.5,.22,.03),k*2.):mix(vec3(1.5,.22,.03),vec3(3.6,1.7,.55),k*2.-1.);}
`;
/** c = distancia al Polo Norte en radianes (0 a π) · l = longitud · lado = 1 cara de arriba, −1 de abajo.
 *  uK: 1 esfera, 0 disco (el mapa se desenrolla sin estirar los meridianos) · uQ: 0 disco, 1 hundido en una bola · uAp: aplastón elástico. */
export const FORMA = `
#define PI 3.14159265
uniform float uK,uQ,uAp,uT; const float TH=.135;
vec3 forma(float c,float l,float lado){
  float k=max(uK,1e-3),a=k*c,cl=cos(l),sl=sin(l),q2=sin(a*.5); vec3 p=vec3(sin(a)/k*cl,-2.*q2*q2/k+(sin(k*PI*.5)*sin(k*PI*.5))/k,-sin(a)/k*sl),n=vec3(sin(a)*cl,cos(a),-sin(a)*sl);
  if(lado<0.)p-=n*TH;
  if(uQ>0.){float s=c/PI; float e=clamp(uQ*(1.+.75*s*(1.-uQ)),0.,1.); e=e*e*(3.-2.*e); float b=s*PI*.5; vec3 m=vec3(sin(b)*cl,lado*cos(b),-sin(b)*sl); p.y+=TH*.5; float u=4.*uQ*(1.-uQ); vec3 d0=vec3(s*cl,lado*.4*(1.-s),-s*sl);
    float w=n3(d0*5.+3.)-.5,w2=n3(d0*13.+vec3(uT*.6))-.5; p=mix(p,m,e)+normalize(m+vec3(0.,lado*.3,0.)*(1.-s))*u*(w*.55+w2*.22)*(1.-s*.5);}
  p.y*=1.-uAp; p.xz*=1.+uAp*.62; return p;}
void base(float c,float l,float lado,out vec3 p,out vec3 n){float e=.008,c1=max(c-e,2e-3),c2=min(c+e,PI-2e-3); p=forma(c,l,lado); vec3 dc=forma(c2,l,lado)-forma(c1,l,lado),cc=forma(clamp(c,2e-3,PI-2e-3),l+e,lado)-forma(clamp(c,2e-3,PI-2e-3),l-e,lado); n=cross(dc,cc)*lado; n=length(n)>1e-9?normalize(n):vec3(0.,lado,0.);}
`;
