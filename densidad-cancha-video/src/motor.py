"""Motor: césped, estadio y ciudad de noche, paredes de luz, gente y acabado HDR. Metros; origen en el centro de la portería, +y hacia dentro del campo."""
import math, os, numpy as np, moderngl
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W, H = 1080, 1920; FOV = math.radians(36); ASP = H / W
class Vista:
    def __init__(s, ojo, mira):
        s.ojo = np.array(ojo, float); z = s.ojo - np.array(mira, float); s.dist = np.linalg.norm(z); z /= s.dist; r = np.cross([0, 0, 1.], z); r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-6 else np.array([1., 0, 0]); u = np.cross(z, r); V = np.eye(4); V[:3, :3] = r, u, z; V[:3, 3] = -V[:3, :3] @ s.ojo
        c = 1 / math.tan(FOV / 2); n, q = max(.5, s.dist * .05), s.dist * 12 + 6000; s.P = np.array([[c * ASP, 0, 0, 0], [0, c, 0, 0], [0, 0, -(q + n) / (q - n), -2 * q * n / (q - n)], [0, 0, -1, 0]]); s.vp = s.P @ V; s.pix = 2 * math.tan(FOV / 2) / H
    def punto(s, p): q = np.c_[np.atleast_2d(p), np.ones(len(np.atleast_2d(p)))] @ s.vp.T; return np.c_[(q[:, 0] / q[:, 3] * .5 + .5) * W, (.5 - q[:, 1] / q[:, 3] * .5) * H]
RUI = "float h1(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);}\n"
# luz de los focos del estadio: cuatro torres; foco = encendido
LUZ = """uniform vec3 ojo; uniform float foco,tie,lejos; const vec3 F[4]=vec3[4](vec3(-52.,-22.,38.),vec3(56.,-22.,38.),vec3(-54.,128.,38.),vec3(58.,128.,38.));
vec3 focos(vec3 P,vec3 N,float lam){float e=0.; for(int i=0;i<4;i++){vec3 L=F[i]-P; float d2=dot(L,L); L/=sqrt(d2); e+=max(mix(1.,dot(N,L),lam),0.)*4200./(d2+2600.);} return vec3(.93,.98,1.08)*e*foco;}
uniform sampler2D dentro; uniform float marca,Rm; float pais(vec2 p){return mix(1.,mix(.22,1.35,texture(dentro,p/(2.*Rm)+.5).r),marca);}
vec3 bruma(vec3 k,vec3 P){float d=length(P-ojo); return mix(k,vec3(.020,.032,.066),1.-exp(-max(d-lejos*1.05,0.)/5200.));}
"""
SUE_V = "#version 330\nin vec3 p; uniform mat4 vp; out vec3 P; void main(){P=p; gl_Position=vp*vec4(p,1.);}"
SUE_F = "#version 330\nin vec3 P; out vec4 o;" + RUI + LUZ + """
uniform sampler2D sat,hoja,manchas,pista; uniform float pix; uniform vec4 celda; uniform vec3 colTu,colRed; uniform vec2 calor;   // celda: lado, tuyo, red, —
float raya(float d,float a,float w){return clamp((a-abs(d))/w+.5,0.,1.);}
float seg(vec2 p,vec2 a,vec2 b){vec2 q=abs(p-(a+b)*.5)-abs(b-a)*.5; return length(max(q,0.))+min(max(q.x,q.y),0.);}
float marco(vec2 p,vec2 c,vec2 m){vec2 q=abs(p-c)-m; return abs(length(max(q,0.))+min(max(q.x,q.y),0.));}
void main(){vec2 p=P.xy; float d=length(P-ojo),fp=d*pix/max(normalize(ojo-P).z,.25); vec3 k;
 vec2 up=vec2((p.x+110.)/220.,(p.y+70.)/245.); float pd=(up.x>0.&&up.x<1.&&up.y>0.&&up.y<1.)?texture(pista,up).r:50.; float den=smoothstep(.15,-.15,pd);
 if(den>0.){
  vec2 m1=texture(manchas,p/61.).rg,m2=texture(manchas,p.yx/13.7+.31).rg; float ca=smoothstep(.05,-.05,seg(p,vec2(-36.6,-3.),vec2(36.6,108.)));
  // hierba: dos capas de hojas giradas para que no se note la repetición
  float det=smoothstep(.05,.006,fp); vec2 h=mix(vec2(.62,.5),mix(texture(hoja,p/2.).rg,texture(hoja,vec2(p.y,-p.x)/2.63+.37).rg,smoothstep(.35,.65,m2.g)),mix(.35,1.,det));
  float fr=floor(p.y/5.25),fj=mod(fr,2.),bo=smoothstep(.5,.5+max(fp/5.25,.02),abs(fract(p.y/5.25)-.5)+.5)*0.; vec3 V=normalize(ojo-P); float peine=(fj*2.-1.)*(.55+.45*abs(V.y));
  float des=smoothstep(.70,1.15,m1.r*.55+.60*exp(-dot((p-vec2(0.,2.5))*vec2(.22,.42),(p-vec2(0.,2.5))*vec2(.22,.42)))+.45*exp(-dot(p-vec2(0.,11.),p-vec2(0.,11.))/.8)+.12*(m2.r-.5));
  vec3 al=mix(vec3(.046,.088,.030),vec3(.084,.122,.042),h.g)*(.34+1.25*h.r*h.r+.08)*(1.+.15*peine)*(.72+.56*m1.g)*(.86+.28*m2.r)*mix(1.,(.62+.76*texture(manchas,p/2.9+.17).r)*(.80+.40*texture(manchas,p.yx/.83).g),smoothstep(.040,.014,fp)); al=mix(al,vec3(.150,.128,.066)*(.5+.7*h.r),des*.62);
  // líneas de cal, comidas por la hierba
  float L=0.,w=max(fp,.012),a=.06; vec2 q=vec2(abs(p.x),52.5-abs(p.y-52.5)); L=max(L,raya(marco(p,vec2(0.,52.5),vec2(34.,52.5)),a,w)); if(q.y>-.2){L=max(L,raya(marco(q,vec2(0.,8.25),vec2(20.16,8.25)),a,w)); L=max(L,raya(marco(q,vec2(0.,2.75),vec2(9.16,2.75)),a,w)); float r=length(q-vec2(0.,11.)); L=max(L,raya(max(r-.11,0.),.0,w)); if(q.y>16.5) L=max(L,raya(r-9.15,a,w));}
  if(abs(p.x)<34.) L=max(L,raya(p.y-52.5,a,w)); float rc=length(p-vec2(0.,52.5)); L=max(L,raya(rc-9.15,a,w)); L*=min(1.,.12/w+.25); al=mix(al,vec3(.72,.74,.70)*(.72+.35*h.r),L*(.80+.20*smoothstep(.2,.6,h.r))*mix(1.,.80,des)*ca);
  // pista de atletismo y suelo alrededor
  vec2 t=vec2(p.x,p.y-52.5); t.y=max(abs(t.y)-42.2,0.)*sign(t.y); float rt=length(t)-38.; vec3 tr=vec3(.165,.040,.026)*(.75+.35*m2.r+.12*h.r); float ca2=fract(rt/1.22); tr=mix(tr,vec3(.55),raya((ca2-.5)*1.22-.61+step(ca2,.5)*1.22,.025,w)*step(-.1,rt)*step(rt,9.8)*min(1.,.05/w+.12)); vec3 ext=mix(tr,al*.72,smoothstep(.06,-.06,rt)); ext=mix(ext,vec3(.055,.06,.07)*(.8+.4*m2.r),smoothstep(9.75,9.85,rt)); al=mix(ext,al,ca);
  k=al*(focos(P,vec3(0.,0.,1.),.55)*.86+vec3(.05,.075,.13)); k+=al*vec3(.9,1.,.8)*pow(max(1.-V.z,0.),3.)*.35*foco; k*=mix(.42,1.,smoothstep(0.,-9.,pd)*.45+.55);
  // luz de las paredes sobre la hierba
  float s=celda.x; vec2 c=vec2(p.x+s*.5,p.y); float en=(abs(p.x)<s*.5&&p.y>0.&&p.y<s)?1.:0.; float bt=marco(p,vec2(0.,s*.5),vec2(s*.5)); vec2 g=abs(fract(c/s+.5)-.5)*s; float bg=min(g.x,g.y); float cam=smoothstep(.02,-.02,seg(p,vec2(-34.,0.),vec2(34.,105.)));
  float al_=clamp(s*.055,.35,1.6); k+=al*colRed*celda.z*cam*(exp(-bg/(al_*.40))*1.6)+colRed*celda.z*cam*(exp(-pow(bg/max(fp*.9,.030),2.))*.55*min(1.,.05/max(fp*.9,.030)+.25)); vec3 ag=mix(al,vec3(dot(al,vec3(.4,.5,.1))*1.25),.65); k+=ag*colTu*celda.y*(exp(-bt/(al_*1.3))*5.+en*(1.1+1.1*exp(-bt/(s*.22))))+colTu*celda.y*exp(-pow(bt/max(fp*1.1,.045),2.))*2.2; k+=al*vec3(1.,.8,.5)*calor.x*exp(-dot(p-vec2(0.,s*.5),p-vec2(0.,s*.5))/14.);
 } else k=vec3(0.);
 if(den<1.){vec3 a=pow(texture(sat,p/(2.*Rm)+.5).rgb,vec3(2.2)); float mar=smoothstep(.0,.05,a.b-1.25*a.r)*smoothstep(3.,-1.,P.z); vec3 c=a*vec3(.55,.75,1.25)*.62+vec3(.0015,.003,.007); float f=texture(manchas,p/210.).r; c+=mix(vec3(1.,.55,.20),vec3(1.,.75,.45),f)*.085*smoothstep(.02,.16,a.r)*(1.-mar)*(.4+f); c*=mix(1.,pais(p),1.-mar); c=mix(c,vec3(.004,.013,.030)+a*.10,mar); if(celda.x>40.||celda.w>0.){float s=celda.x,bt=marco(p,vec2(0.,s*.5),vec2(s*.5)); c+=colTu*celda.y*(exp(-pow(bt/max(fp,.10),2.))*2.2+exp(-bt/6.)*.08);} k=mix(c,k,den);}
 o=vec4(bruma(k,P),1.);}"""
MAL_V = "#version 330\nin vec3 p,n; in vec4 q; uniform mat4 vp; out vec3 P,N; flat out float tipo,s; out vec2 u; void main(){P=p;N=n;tipo=q.x;u=q.yz;s=q.w; gl_Position=vp*vec4(p,1.);}"
MAL_F = "#version 330\nin vec3 P,N; flat in float tipo,s; in vec2 u; out vec4 o;" + RUI + LUZ + """
float caja(float x,float a,float w){return clamp((a-abs(x))/w+.5,0.,1.);}
void main(){vec3 n=normalize(N),k; vec3 cie=vec3(.018,.028,.058)*(.55+.45*n.z)+vec3(.030,.042,.075)*max(dot(n,normalize(vec3(-.5,-.3,.6))),0.);
 if(tipo<1.5){vec3 pi=mix(vec3(.42,.36,.30),vec3(.55,.50,.44),s); k=pi*cie*1.5+pi*vec3(1.,.56,.24)*.13*exp(-max(u.y-7.,0.)/6.); vec2 g=vec2(u.x/2.9,u.y/3.15),fw=max(fwidth(g),1e-4),i=floor(g),f=fract(g)-.5; float an=smoothstep(1.1,.35,max(fw.x,fw.y)),r=h1(i+s*91.); float v=caja(f.x,.23,fw.x)*caja(f.y,.27,fw.y)*step(.60,r)*(.35+.9*fract(r*7.3)); k+=mix(vec3(1.,.60,.25),vec3(.95,.86,.70),step(.93,r))*mix(.10+.10*step(.55,h1(vec2(s*77.,3.))),v,an)*.80;}
 else if(tipo<2.5) k=mix(vec3(.26,.20,.17),vec3(.34,.33,.33),s)*cie*1.8;
 else if(tipo<4.5){ // gradas: filas de asientos, casi vacías de luz
  float f=h1(floor(vec2(P.x+P.y,P.x-P.y)*1.4)); vec3 as=mix(vec3(.40,.33,.16),vec3(.36,.10,.07),step(.72,fract(s*3.1+.1))); as*=.6+.5*f; if(tipo>3.5) as=vec3(.16); k=as*(focos(P,n,.7)*.36*exp(-s*1.3)+cie*1.2);}
 else if(tipo<5.5) k=vec3(.42,.36,.30)*(cie*1.4+vec3(1.,.6,.3)*.05*exp(-max(u.y-8.,0.)/4.)); else k=vec3(.30,.31,.33)*cie*1.6;
 k*=pais(P.xy); o=vec4(bruma(k,P),1.);}"""
# paredes de luz: a→b en el suelo, altura, color
PAR_V = "#version 330\nin vec2 e; in vec4 ab; in vec2 hi; in vec3 c; uniform mat4 vp; out vec2 u; out vec3 K; out float L,hh; void main(){vec2 p=mix(ab.xy,ab.zw,e.x); u=vec2(e.x*distance(ab.xy,ab.zw),e.y); L=distance(ab.xy,ab.zw); hh=hi.x; K=c*hi.y; gl_Position=vp*vec4(p,e.y*hi.x,1.);}"
PAR_F = "#version 330\nin vec2 u; in vec3 K; in float L,hh; out vec4 o; uniform float tie;" + RUI + "float ru(float x){float i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(h1(vec2(i,3.)),h1(vec2(i+1.,3.)),f);} void main(){float w=min(fwidth(u.y),4.),z=clamp(u.y,0.,1.); if(!(w>=0.)) w=4.; float v=.65+.35*ru(u.x*1.7/max(hh,.4)+tie*.9)*1.3; float a=exp(-z*2.6)*.30*(1.-z)+.030*(1.-z*.5); a+=.42*exp(-pow(max(1.-z,0.)/max(w*1.1,.012),2.))*min(1.,.02/max(w,.0001)+.30); vec3 k=K*a*v; if(!(k.r+k.g+k.b<900.)) k=vec3(0.); o=vec4(k,1.);}"
GEN_V = "#version 330\nin vec3 p,n; in float pt,pierna,brazo; in vec4 d; in vec4 co; uniform mat4 vp; out vec3 P,N,Q; flat out float t; flat out vec4 C; out float al; vec3 gx(vec3 v,vec3 c,float a){v-=c; float s=sin(a),k=cos(a); return vec3(v.x,k*v.y-s*v.z,s*v.y+k*v.z)+c;} void main(){vec3 q=p,m=n; float f=d.w,am=co.w; float a=sin(f)*am; if(pierna!=0.){float g=a*pierna*.75; q=gx(q,vec3(0.,0.,.92),g); m=gx(m,vec3(0.),g); if(p.z<.5&&am>0.) q.y-=max(-a*pierna,0.)*(.5-p.z)*.6;} if(brazo!=0.){float g=-a*brazo*.8; q=gx(q,vec3(0.,0.,1.38),g); m=gx(m,vec3(0.),g);} q.y+=(p.z-.9)*.10*am*sign(p.z-.9); q.z+=abs(cos(f))*.05*am; q.x+=.012*sin(d.w*.0+co.x*40.)*p.z; float s=sin(d.z),k=cos(d.z); mat2 R=mat2(k,s,-s,k); q.xy=R*q.xy; m.xy=R*m.xy; Q=p; P=q+vec3(d.xy,0.); N=m; t=pt; C=co; al=p.z; gl_Position=vp*vec4(P,1.);}"
GEN_F = "#version 330\nin vec3 P,N,Q; flat in float t; flat in vec4 C; in float al; out vec4 o;" + RUI + LUZ + """uniform vec3 colTu,colRed; uniform vec4 celda;
vec3 tono(float h){return clamp(abs(fract(h+vec3(0.,.6667,.3333))*6.-3.)-1.,0.,1.);}
void main(){vec3 n=normalize(N),V=normalize(ojo-P); float tu=step(1.5,C.x),h=fract(C.x); int i=int(t+.5); vec3 a; float r=C.y,r2=C.z;
 vec3 piel=mix(vec3(.62,.40,.27),vec3(.16,.085,.05),r2*r2); vec3 cam=mix(mix(vec3(.75),mix(vec3(.34),tono(r),.42)*.46+.03,step(.28,h)),vec3(.05,.06,.09),step(.86,h)); vec3 pan=mix(vec3(.05,.055,.08),vec3(.45),step(.6,fract(r*5.7)));
 if(tu>0.){cam=vec3(.95,.52,.06); pan=vec3(.05,.05,.06); piel=vec3(.52,.32,.21);} a=i==0?piel:i==1?cam:i==2?pan:i==3?mix(cam,vec3(.6),.3):i==4?vec3(.05):mix(vec3(.035,.02,.014),vec3(.16,.09,.04),step(.7,fract(r2*3.3)));
 vec3 k=a*(focos(P,n,1.)*1.25+vec3(.05,.07,.12)*(.6+.4*n.z)+vec3(.05,.10,.03)*max(-n.z,0.)*foco); float b=pow(1.-max(dot(n,V),0.),3.); k+=(vec3(.10,.13,.17)*foco+mix(colRed*celda.z*.25,colTu*celda.y*.55,tu))*b; k+=a*mix(colRed*celda.z*.35,colTu*celda.y*.8,tu)*(.5-.5*n.z*.6); k*=mix(.55,1.,smoothstep(0.,.35,al)); o=vec4(k,C.w<-.5?0.:1.);}"""
SOM_V = "#version 330\nin vec2 e; in vec4 d; uniform mat4 vp; uniform vec3 foc; out vec2 u; out float a; void main(){vec3 L=foc-vec3(d.xy,0.); float l=length(L.xy); vec2 v=-L.xy/l,w=vec2(-v.y,v.x); float lar=1.9*l/(L.z-1.); u=vec2(e.x*.5+.5,e.y); vec2 p=d.xy+v*(e.y*lar-.05)+w*e.x*.5; a=1./(1.+dot(L,L)/2600.); gl_Position=vp*vec4(p,.012,1.);}"
SOM_F = "#version 330\nin vec2 u; in float a; out vec4 o; uniform sampler2D tx; uniform float f; void main(){float s=texture(tx,vec2(u.x,1.-u.y)).r*(1.-.65*u.y); o=vec4(vec3(1.-s*.62*a*f),1.);}"
CAL_V = "#version 330\nin vec2 e; uniform mat4 vp; uniform vec4 r; uniform float z; out vec2 u; void main(){u=e; gl_Position=vp*vec4(mix(r.xy,r.zw,e),z,1.);}"
CAL_F = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx,sd; uniform float a,bri; uniform vec3 col; void main(){float d=texture(sd,u).r,w=max(fwidth(d),1e-4); float m=smoothstep(-w,w,d); vec3 c=pow(texture(tx,u).rgb,vec3(2.0)); float som=smoothstep(-.05,.0,d)*.55; vec3 k=c*bri*m+col*(exp(-pow(d/max(w*1.1,.0035),2.))*1.7+exp(-abs(d)/.012)*.35)*smoothstep(-.06,-.03,d); o=vec4(k*a,max(m,som*(1.-m))*a);}"
ROT_F = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform float a; uniform vec3 col; void main(){float t=texture(tx,u).r; o=vec4(col*t*a*1.35,t*a*.9);}"
TUB_V = "#version 330\nin vec3 p,n; uniform mat4 vp; out vec3 P,N; void main(){P=p;N=n;gl_Position=vp*vec4(p,1.);}"
TUB_F = "#version 330\nin vec3 P,N; out vec4 o;" + LUZ + "void main(){vec3 n=normalize(N); vec3 k=vec3(.80)*(focos(P,n,1.)*1.1+vec3(.06,.08,.13)); k+=vec3(1.)*pow(max(dot(n,normalize(ojo-P)),0.),8.)*.12*foco; o=vec4(k,1.);}"
RED_F = "#version 330\nin vec3 P,N; out vec4 o;" + LUZ + "void main(){vec2 g=abs(N.z)>.5?P.xy:abs(N.y)>.5?P.xz:P.yz; g=vec2(g.x+g.y,g.x-g.y)*.7071/.095; vec2 w=max(fwidth(g),1e-4),d=abs(fract(g)-.5); vec2 l=clamp((.075-(.5-d))/w+.5,0.,1.)*min(vec2(1.),.15/w+.12); float a=max(l.x,l.y); o=vec4(vec3(.62)*(focos(P,vec3(0.,0.,1.),.2)*.8+.05)*a,a*.8);}"
PUN_V = "#version 330\nin vec3 p; in vec4 k; uniform mat4 vp; uniform float tam; out vec3 c; void main(){gl_Position=vp*vec4(p,1.); gl_PointSize=clamp(tam*k.w/gl_Position.w,1.,260.); c=k.rgb;}"
PUN_F = "#version 330\nin vec3 c; out vec4 o; void main(){vec2 d=gl_PointCoord*2.-1.; float r=dot(d,d); if(r>1.) discard; o=vec4(c*exp(-r*2.8)*(1.-r),1.);}"
LLENO = "#version 330\nout vec2 u; void main(){u=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.; gl_Position=vec4(u*2.-1.,0.,1.);}"
CIELO = "#version 330\nin vec2 u; out vec4 o; void main(){o=vec4(mix(vec3(.030,.042,.080),vec3(.006,.010,.024),smoothstep(.55,1.,u.y)),1.);}"
BAJA = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform vec2 px; uniform float um; void main(){vec3 s=vec3(0.); for(int y=-1;y<3;y++) for(int x=-1;x<3;x++){float w=((x==0||x==1)?3.:1.)*((y==0||y==1)?3.:1.); vec3 k=textureLod(tx,u+(vec2(x,y)-.5)*px,0.).rgb; if(um>0.){float l=max(k.r,max(k.g,k.b)); k*=smoothstep(um,um*3.,l); k=k/(1.+l*.12);} s+=k*w;} o=vec4(s/64.,1.);}"
SUBE = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D tx; uniform vec2 px; uniform float g; void main(){vec3 s=textureLod(tx,u,0.).rgb*4.; for(int i=0;i<4;i++){vec2 d=vec2(i%2,i/2)*2.-1.; s+=textureLod(tx,u+d*px,0.).rgb*2.; vec2 e=i<2?vec2(d.x,0.)*1.5:vec2(0.,d.x)*1.5; s+=textureLod(tx,u+e*px,0.).rgb*2.;} o=vec4(s/20.*g,1.);}"
FINAL = """#version 330
in vec2 u; out vec4 o; uniform sampler2D tx,bl; uniform float tie,expo,velo; uniform vec2 tem;
vec3 aces(vec3 x){x*=.78; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);} float h(vec2 p){p=fract(p*vec2(.1031,.1030)+fract(tie*7.31)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*43.7);}
void main(){vec2 v=u+tem; vec3 k=textureLod(tx,v,0.).rgb+textureLod(bl,v,0.).rgb*.26; k*=expo; vec2 c=(u-vec2(.5,.56))*vec2(.80,1.); k*=1.-.66*smoothstep(.20,.76,length(c)); k*=1.-.72*velo*smoothstep(.475,.40,u.y)*(.55+.45*smoothstep(.20,.30,u.y)); k=aces(k); float l=dot(k,vec3(.3,.55,.15)); k=mix(vec3(l),k,1.08); k=pow(k,vec3(1./2.2)); k+=(h(gl_FragCoord.xy)-.5)*.018; o=vec4(k,1.);}"""
def tubo(a, b, r, n=14):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(d, x); t = np.linspace(0, 2 * np.pi, n + 1); N = np.cos(t)[:, None] * x + np.sin(t)[:, None] * y; o = []
    for i in range(n): o += [np.r_[p + m * r, m] for p, m in ((a, N[i]), (a, N[i + 1]), (b, N[i + 1]), (a, N[i]), (b, N[i + 1]), (b, N[i]))]
    return np.array(o)
def porteria(y0=0., s=-1):
    g, h, r = 3.72, 2.50, .06; T = [tubo((-g, y0, 0), (-g, y0, h), r), tubo((g, y0, 0), (g, y0, h), r), tubo((-g - r, y0, h), (g + r, y0, h), r)]; q = y0 + s * 2.0; q2 = y0 + s * .9; f = .022; T += [tubo((x, q2, h), (x, q, .0), f, 8) for x in (-g, g)] + [tubo((x, y0, h), (x, q2, h), f, 8) for x in (-g, g)] + [tubo((-g, q, .03), (g, q, .03), f, 8), tubo((-g, q2, h), (g, q2, h), .012, 6)]
    def quad(a, b, c, d, n): return np.array([np.r_[p, n] for p in (a, b, c, a, c, d)])
    N = [quad((-g, y0, h), (g, y0, h), (g, q2, h), (-g, q2, h), (0, 0, 1)), quad((-g, q2, h), (g, q2, h), (g, q, 0), (-g, q, 0), (0, 1, 0))]
    for x in (-g, g): N += [np.array([np.r_[p, (1, 0, 0)] for p in ((x, y0, 0), (x, y0, h), (x, q2, h), (x, y0, 0), (x, q2, h), (x, q, 0))])]
    return np.concatenate(T).astype("f4"), np.concatenate(N).astype("f4")
class Motor:
    def __init__(s, esc):
        s.esc = esc; s.res = (int(W * esc), int(H * esc)); c = s.c = moderngl.create_context(standalone=True, backend="egl", require=330); E = np.load(f"{A}/cache/escena.npz"); G = np.load(f"{A}/cache/gente.npz"); s.Rm = float(E["Rm"])
        s.pr = {n: c.program(vertex_shader=v, fragment_shader=f) for n, v, f in (("sue", SUE_V, SUE_F), ("mal", MAL_V, MAL_F), ("par", PAR_V, PAR_F), ("gen", GEN_V, GEN_F), ("som", SOM_V, SOM_F), ("cal", CAL_V, CAL_F), ("rot", CAL_V, ROT_F), ("tub", TUB_V, TUB_F), ("red", TUB_V, RED_F), ("pun", PUN_V, PUN_F), ("cie", LLENO, CIELO), ("baja", LLENO, BAJA), ("sube", LLENO, SUBE), ("final", LLENO, FINAL))}
        s.va = {n: c.vertex_array(s.pr[n], []) for n in ("cie", "baja", "sube", "final")}; s.tx = {}
        for k, n, dt, rep in (("sat", 4, "f1", 0), ("hoja", 2, "f1", 1), ("manchas", 2, "f1", 1), ("pista", 1, "f4", 0), ("dentro", 1, "f1", 0)): s.tx[k] = s.tex(E[k], n, dt, rep)
        s.tx["sombra"] = s.tex(G["sombra"], 1); s.pais = {k[2:]: (s.tex(E[k][::-1].copy(), 3), s.tex(E["d_" + k[2:]][::-1].copy(), 1, "f4")) for k in E.files if k.startswith("p_")}
        # terreno: rejilla real + un cuadrado fino para el estadio
        z = E["alt"]; m = z.shape[0]; g = np.linspace(-s.Rm, s.Rm, m, dtype="f4"); x, y = np.meshgrid(g, g); v = np.dstack([x, y, z]).reshape(-1, 3).astype("f4"); i = (np.arange(m - 1)[:, None] * m + np.arange(m - 1)).ravel(); s.sue = c.vertex_array(s.pr["sue"], [(c.buffer(v.tobytes()), "3f", "p")], c.buffer(np.stack([i, i + 1, i + m, i + 1, i + m + 1, i + m], 1).astype("i4").tobytes()))
        s.mal = c.vertex_array(s.pr["mal"], [(c.buffer(E["malla"].tobytes()), "3f 3f 4f", "p", "n", "q")]); cu = c.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], "f4").tobytes()); s.cua = cu
        s.bi = {"par": c.buffer(reserve=4000 * 36), "gen": c.buffer(reserve=600 * 32)}; s.par = c.vertex_array(s.pr["par"], [(cu, "2f", "e"), (s.bi["par"], "4f 2f 3f/i", "ab", "hi", "c")]); s.som = c.vertex_array(s.pr["som"], [(c.buffer(np.array([-1, 0, 1, 0, -1, 1, 1, 1], "f4").tobytes()), "2f", "e"), (s.bi["gen"], "4f 16x/i", "d")])
        s.gen = {k: c.vertex_array(s.pr["gen"], [(c.buffer(G[k].tobytes()), "3f 3f 1f 1f 1f", "p", "n", "pt", "pierna", "brazo"), (s.bi["gen"], "4f 4f/i", "d", "co")]) for k in ("fina", "media")}
        s.cal = c.vertex_array(s.pr["cal"], [(cu, "2f", "e")]); s.rot = c.vertex_array(s.pr["rot"], [(cu, "2f", "e")]); T, N = zip(porteria(0., -1), porteria(105., 1)); s.tub = c.vertex_array(s.pr["tub"], [(c.buffer(np.concatenate(T).tobytes()), "3f 3f", "p", "n")]); s.red = c.vertex_array(s.pr["red"], [(c.buffer(np.concatenate(N).tobytes()), "3f 3f", "p", "n")])
        s.bri = {k[2:]: float(np.clip(.27 / ((E[k][E['d_' + k[2:]] > 0] / 255.) ** 2).mean(), .55, 3.2)) for k in E.files if k.startswith('p_')}; s.fro = E["frontera"]; s.fm = c.framebuffer([c.renderbuffer(s.res, 4, samples=4, dtype="f2")], c.depth_renderbuffer(s.res, samples=4))
        def Tt(r): t = c.texture(r, 4, dtype="f2"); t.filter = (moderngl.LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; return t
        s.t0 = Tt(s.res); s.f0 = c.framebuffer([s.t0]); s.bl = []; r = s.res
        for i in range(7): r = (max(2, r[0] // 2), max(2, r[1] // 2)); a, b = Tt(r), Tt(r); s.bl.append((a, c.framebuffer([a]), b, c.framebuffer([b])))
        s.sal = c.framebuffer([c.texture(s.res, 3)])
    def tex(s, a, n, dt="f1", rep=0):
        t = s.c.texture((a.shape[1], a.shape[0]), n, a.tobytes(), dtype=dt, alignment=1); t.repeat_x = t.repeat_y = bool(rep); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8.; return t
    def pon(s, n, **k):
        p = s.pr[n]
        for a, v in k.items():
            if a in p: p[a].value = tuple(np.asarray(v).T.astype("f4").ravel()) if isinstance(v, np.ndarray) and v.ndim == 2 else (tuple(float(q) for q in v) if isinstance(v, (np.ndarray, tuple, list)) else v)
    def cuadro(s, v, f):
        """v: Vista. f: t, foco, celda (lado, tuyo, red, forzar), colTu, colRed, paredes [n×9], gente [n×8], pais [(código, cx, cy, lado, alfa)], rotulo (textura, x0,y0,x1,y1, alfa, color), polvo, velo, expo, temblor"""
        c = s.c; M = moderngl; com = dict(dentro=4, marca=f.get('marca', 0.), lejos=max(v.dist, 420.), vp=v.vp, ojo=v.ojo, pix=v.pix, tie=f["t"], foco=f["foco"], celda=f["celda"], colTu=f["colTu"], colRed=f["colRed"], calor=(f.get("calor", 0.), 0.), Rm=s.Rm); s.fm.use(); s.fm.clear(0, 0, 0, 1, depth=1); c.disable(M.BLEND); c.disable(M.DEPTH_TEST); s.va["cie"].render(M.TRIANGLES, vertices=3); c.enable(M.DEPTH_TEST)
        for i, k in enumerate(("sat", "hoja", "manchas", "pista", "dentro")): s.tx[k].use(i)
        s.pon("mal", **com); s.mal.render(); s.pon("sue", sat=0, hoja=1, manchas=2, pista=3, **com); s.sue.render(M.TRIANGLES)
        c.enable(M.BLEND); s.fm.depth_mask = False; c.blend_func = M.ONE, M.ONE_MINUS_SRC_ALPHA
        for k, x, y, l, a in f.get("pais", ()):
            if a > .003: s.pais[k][0].use(0); s.pais[k][1].use(1); s.pon("cal", tx=0, sd=1, a=a, bri=s.bri[k], col=f["colTu"], r=(x - l / 2, y - l / 2, x + l / 2, y + l / 2), z=.006, **com); s.cal.render(M.TRIANGLE_STRIP)
        for r in f.get("rotulo", ()):
            if r[5] > .003: r[0].use(0); s.pon("rot", tx=0, a=r[5], col=r[6], r=r[1:5], z=.01, **com); s.rot.render(M.TRIANGLE_STRIP)
        ge = f["gente"]; ng = len(ge)
        if ng:
            s.bi["gen"].write(ge.astype("f4").tobytes()); c.blend_func = M.ZERO, M.SRC_COLOR; s.tx["sombra"].use(0)
            if f["foco"] > .02:
                for q in ((-52., -22., 38.), (56., -22., 38.), (-54., 128., 38.), (58., 128., 38.)): s.pon("som", tx=0, vp=v.vp, foc=q, f=f["foco"]); s.som.render(M.TRIANGLE_STRIP, instances=ng)
            c.disable(M.BLEND); s.fm.depth_mask = True; s.pon("gen", **com); s.gen["fina" if v.dist < 75 and ng < 60 else "media"].render(instances=ng)
        c.disable(M.BLEND); s.fm.depth_mask = True; s.pon("tub", **com); s.tub.render(); c.enable(M.BLEND); s.fm.depth_mask = False; c.blend_func = M.ONE, M.ONE_MINUS_SRC_ALPHA; s.pon("red", **com); s.red.render()
        c.blend_func = M.ONE, M.ONE; pa = f["paredes"]
        if len(pa): s.bi["par"].write(pa[:4000].astype("f4").tobytes()); s.pon("par", **com); s.par.render(M.TRIANGLE_STRIP, instances=min(len(pa), 4000))
        if f.get("polvo") is not None and len(f["polvo"]): c.enable(M.PROGRAM_POINT_SIZE); b = c.buffer(f["polvo"].astype("f4").tobytes()); s.pon("pun", vp=v.vp, tam=s.res[1] / (2 * math.tan(FOV / 2))); c.vertex_array(s.pr["pun"], [(b, "3f 4f", "p", "k")]).render(M.POINTS); b.release()
        s.fm.depth_mask = True; c.disable(M.BLEND); c.disable(M.DEPTH_TEST); c.copy_framebuffer(s.f0, s.fm); t = s.t0
        for i, (a, fa, *_) in enumerate(s.bl): t.use(0); s.pon("baja", tx=0, px=(1 / t.width, 1 / t.height), um=.7 if i == 0 else 0.); fa.use(); s.va["baja"].render(M.TRIANGLES, vertices=3); t = a
        g = (.62, .72, .80, .90, .95, 1., 1.); u = s.bl[-1][0]
        for i in range(len(s.bl) - 2, -1, -1): a, fa, b, fb = s.bl[i]; c.copy_framebuffer(fb, fa); fb.use(); c.enable(M.BLEND); c.blend_func = M.ONE, M.ONE; u.use(0); s.pon("sube", tx=0, px=(1 / u.width, 1 / u.height), g=g[i]); s.va["sube"].render(M.TRIANGLES, vertices=3); c.disable(M.BLEND); u = b
        s.t0.use(0); u.use(1); s.pon("final", tx=0, bl=1, tie=f["t"], expo=f.get("expo", 1.), velo=f.get("velo", 1.), tem=f.get("temblor", (0., 0.))); s.sal.use(); s.va["final"].render(M.TRIANGLES, vertices=3)
        return np.frombuffer(s.sal.read(components=3, alignment=1), np.uint8).reshape(s.res[1], s.res[0], 3)[::-1].copy()
