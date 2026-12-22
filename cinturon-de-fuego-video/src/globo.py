"""Motor: un único globo trazado rayo a rayo (relieve real, corte de la Tierra, ceniza, azufre, luces) + columnas eruptivas con volumen."""
import os, sys, math, numpy as np, moderngl; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
B = datos.B
def ruido(n=80):
    p = f"{datos.geo.CACHE}/ruido3d_{n}.npy"
    if os.path.exists(p): return np.load(p)
    from scipy.spatial import cKDTree
    r = np.random.default_rng(8); g = np.stack(np.meshgrid(*[(np.arange(n) + .5) / n] * 3, indexing="ij"), -1).reshape(-1, 3)
    def cel(f): c = np.stack(np.meshgrid(*[np.arange(f)] * 3, indexing="ij"), -1).reshape(-1, 3); d = cKDTree((c + r.random(c.shape)) / f % 1, boxsize=1).query(g)[0].reshape(n, n, n); return np.clip(1 - d * f * 1.05, 0, 1)
    k = np.sqrt(sum(q ** 2 for q in np.meshgrid(*[np.fft.fftfreq(n) * n] * 3, indexing="ij"))); on = np.fft.ifftn(np.fft.fftn(r.standard_normal((n, n, n))) * np.where((k > 0) & (k < 22), 1 / np.maximum(k, 1) ** 2.1, 0)).real; on = (on - on.min()) / np.ptp(on)
    c = [cel(f) for f in (4, 8, 15, 22)]; R = .42 * on + .34 * c[0] + .16 * c[1] + .08 * c[2]; G = .5 * c[1] + .3 * c[2] + .2 * c[3]; nor = lambda x: np.clip((x - np.percentile(x, 1)) / (np.percentile(x, 99) - np.percentile(x, 1)), 0, 1)
    v = (np.stack([nor(R), nor(G)], -1) * 255).astype("u1"); np.save(p, v); return v
def humo(n=128):
    """textura 3D repetible para el humo: R = volutas grandes (ondas abiertas por celdas), G = rizos finos"""
    p = f"{datos.geo.CACHE}/humo3d_{n}.npy"
    if os.path.exists(p): return np.load(p)
    from scipy.spatial import cKDTree
    r = np.random.default_rng(21); g = np.stack(np.meshgrid(*[(np.arange(n, dtype="f4") + .5) / n] * 3, indexing="ij"), -1).reshape(-1, 3)
    def cel(f): c = np.stack(np.meshgrid(*[np.arange(f)] * 3, indexing="ij"), -1).reshape(-1, 3); return np.clip(1 - cKDTree((c + r.random(c.shape)) / f % 1, boxsize=1).query(g, workers=4)[0].reshape(n, n, n) * f * 1.05, 0, 1)
    k = np.sqrt(sum(q ** 2 for q in np.meshgrid(*[np.fft.fftfreq(n) * n] * 3, indexing="ij"))); on = np.fft.ifftn(np.fft.fftn(r.standard_normal((n, n, n))) * np.where((k >= 2) & (k < 30), 1 / np.maximum(k, 1) ** 2.3, 0)).real; nor = lambda x: np.clip((x - np.percentile(x, .5)) / (np.percentile(x, 99.5) - np.percentile(x, .5)), 0, 1)
    c = [cel(f) for f in (4, 8, 16, 32)]; R = nor(on) * .45 + (.62 * c[0] + .27 * c[1] + .11 * c[2]) * .75; G = .60 * c[1] + .27 * c[2] + .13 * c[3]; v = (np.stack([nor(R), nor(G)], -1) * 255).astype("u1"); np.save(p, v); return v
VERT = "#version 330\nin vec2 q; out vec2 u; void main(){u=q; gl_Position=vec4(q,0.,1.);}"
COM = """
uniform vec3 ro,cr,cu,cf,sol; uniform vec2 tf; uniform float T;
uniform sampler3D rui,hum; uniform float viento;
float hg(float m,float g){return (1.-g*g)/pow(1.+g*g-2.*g*m,1.5);}
float N3(vec3 p){return texture(rui,p).r;} float N3g(vec3 p){return texture(rui,p).g;}
float hash(vec3 p){p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
"""
FRAG = "#version 330\nin vec2 u; out vec4 o;\n" + COM + """
uniform sampler2D tc,th,tm,tx,tk,dc,dh; uniform vec4 drec; uniform float dn,dw,pix;
uniform vec3 ac; uniform float A;                 // deformación: abre el globo para ver todo el anillo
uniform float ex,seco; uniform vec4 lift; uniform float liftny; uniform int NM; uniform float hmax;
uniform float sunI,amb,atm,bruma; uniform vec3 suncol,atmc;
uniform float cult,seca,helada,nieve,nieveO;
uniform float frente,falla0,fallaW,temblor;
uniform float brasa,brasaR,brasaF;
uniform float noct,quedan;
uniform float cen,cenH,cenO,cenD; uniform float sul,sulO; uniform vec3 colH; uniform vec4 pen; uniform float penO; uniform vec3 rayo,ry0,ry1,ry2; uniform int NS; uniform float lch;
uniform float cd; uniform vec3 cn,ce,cc; uniform float traba,magma,sube,burb,agita,calor,cono; uniform float solV; uniform vec3 solC; uniform float bord;
const float PI=3.14159265;
vec3 geo(vec3 s){ if(A<1.001) return s; float c=clamp(dot(s,ac),-1.,1.),t=min(acos(c)*A,3.1); vec3 k=s-ac*c; float l=length(k); return l<1e-5?s:ac*cos(t)+k/l*sin(t);}
vec2 uv(vec3 g){return vec2(atan(g.y,g.x)/(2.*PI)+.5,.5-asin(clamp(g.z,-1.,1.))/PI);}
vec2 det(vec2 k){return (k-drec.xy)/(drec.zw-drec.xy);}
float enD(vec2 q){vec2 e=min(q,1.-q); return dn*smoothstep(0.,.05,min(e.x,e.y));}
float alt(vec2 k,float lod){float h=textureLod(th,k,lod).r; if(dn>0.){vec2 q=det(k); float w=enD(q); if(w>0.) h=mix(h,textureLod(dh,q,max(0.,lod+log2(dw))).r,w);} return h;}
float H(vec3 s,float lod,out float raw){vec3 g=geo(s); vec2 k=uv(g); raw=alt(k,lod); float h=raw>0.?raw*ex:raw*ex*seco;
 if(lift.x+lift.y+lift.z+lift.w>1e-5) h+=dot(textureLod(tm,k,max(0.,lod-.5)),lift); if(liftny>1e-5){float m=textureLod(tx,k,0.).r; if(dn>0.) m=mix(m,smoothstep(.2,.8,m),enD(det(k))); h+=liftny*m;}
 if(cono>0.){float d=length(s-cc); h=max(h,cono*(pow(max(0.,1.-d/(cono*2.1)),1.35)*1.12-.16*smoothstep(cono*.26,0.,d))+raw*ex*.35*step(0.,raw)*step(d,cono*2.));}
 if(temblor>0.){vec3 f=textureLod(tk,k,0.).rgb; float q=frente-f.g; h+=temblor*sin(f.r*2.6-T*13.)*exp(-f.r*.22)*step(0.,q)*exp(-q*5.);}
 return h;}
float lodA(float t,float ci){return log2(max(1e-6,t*pix*A/sqrt(max(ci,.08))*8192./(2.*PI)));}
// ---- interior de la Tierra: x = arco hacia el este, d = profundidad ----
const float XT=-.0289,XV=.0289;
float losa(float x){float q=max(0.,x-XT); return .95*q*q/(q+.016);}
vec3 corte(vec3 p,float sup,out float em){
 float x=atan(dot(p,ce),dot(p,cross(ce,cn))); float d=1.-length(p); em=0.; float sx=x+agita*sin(T*47.)*.0009;
 vec3 q=vec3(x*9.,d*9.,.3); float n=N3(q*.7)*.5+N3(q*1.9+.2)*.3+N3g(q*2.3)*.2, fino=N3(q*5.3)*.5+N3g(q*4.1+.3)*.3+.2*hash(floor(vec3(x*2600.,d*2600.,1.)));
 float ls=losa(x), dd=(d-ls)/sqrt(1.+pow(.95*min(1.,max(0.,x-XT)/.03),2.)); vec3 c;
 // manto
 float prof=smoothstep(.02,.40,d); c=mix(vec3(.060,.030,.024),vec3(.20,.050,.018),prof)*(.45+.95*n)*(.75+.5*fino); c+=vec3(1.,.24,.045)*pow(prof,1.8)*(.04+.55*pow(n,3.))*calor; 
 // placa oceánica que se hunde
 float g=.0155; float en=smoothstep(-.0003,.0003,dd)*smoothstep(g+.0004,g-.0004,dd); if(en>0.){float s=x*1.; float bandas=N3(vec3(x*2.-T*.012,dd*42.,.7)); vec3 b=mix(vec3(.115,.135,.155),vec3(.060,.072,.088),smoothstep(0.,g,dd))*(.62+.55*bandas)*(.70+.6*fino); b=mix(b,vec3(.23,.26,.28)*(.7+.5*fino),smoothstep(.0021,.0014,dd)); c=mix(c,b,en*(1.-.75*smoothstep(.055,.13,d))); }
 // placa continental
 float cont=smoothstep(.0003,-.0003,dd)*step(XT,x); if(cont>0.){float base=.0205+.0035*N3(vec3(x*8.,.1,.4)); float w=smoothstep(base+.0012,base-.0012,d); float e=N3(vec3(x*7.,d*95.+N3(vec3(x*14.,d*20.,.2))*1.1,.5)); vec3 a=mix(vec3(.235,.185,.140),vec3(.125,.092,.075),smoothstep(.001,.017,d))*(.42+.85*e)*(.60+.80*fino); c=mix(c,a,cont*w);}
 // contacto trabado
 float zona=smoothstep(.001,.004,d)*smoothstep(.030,.018,d)*smoothstep(XT-.004,XT+.010,x); float ln=exp(-pow(dd/.0011,2.)),ha=exp(-abs(dd)/.0048); vec3 rojo=vec3(1.,.16,.05); float pul=.75+.25*N3(vec3(x*22.-T*.25,T*.12,.4)); c+=(rojo*ha*.50+vec3(1.,.45,.16)*ln*1.2)*zona*traba*pul;
 // magma: gotas que suben desde la losa, cámara y conducto
 if(magma>0.){ float m=0.; float xx=sx-XV; float cx=xx/.0125,cy=(d-.0128)/.0056; float r=length(vec2(cx,cy)+.55*(vec2(N3(vec3(x*12.,d*15.,T*.02)),N3(vec3(x*12.,d*15.,T*.02+.5)))-.5)+.16*(vec2(N3(vec3(x*37.,d*37.,.2)),N3(vec3(x*37.,d*37.,.7)))-.5)); m=smoothstep(1.03,.90,r);
  for(int i=0;i<5;i++){float f=fract(T*.10+float(i)*.2); float yy=mix(.044,.018,f); float fi=float(i); vec2 e=vec2(xx-.0042*sin(fi*2.4+f*3.)*(1.1-f),d-yy)/vec2(.0011+.0009*sin(f*PI),.0052); e+=1.5*(vec2(N3(vec3(x*30.,d*26.,fi*.2)),N3(vec3(x*30.,d*26.,fi*.2+.5)))-.5); m=max(m,smoothstep(1.1,.35,length(e))*sin(f*PI)*.75);}
  float tope=-.02; float niv=mix(.0085,-cono*.86,sube); float wc=.0011*(1.+.5*sube)+.0004*N3(vec3(d*40.,T*.4,0.)); float con=smoothstep(wc+.00025,wc-.00025,abs(xx+.0006*sin(d*420.)))*step(d,.0100); float lleno=con*smoothstep(niv-.0004,niv+.0004,d); m=max(m,lleno); c=mix(c,vec3(.035,.02,.018),con*(1.-lleno)*.8);
  float w=N3(vec3(x*13.+.1*sin(T*.7),d*22.+T*.09,T*.05))*.6+N3(vec3(x*31.,d*40.+T*.16,.3))*.4; vec3 lava=mix(vec3(.75,.085,.01),vec3(1.,.50,.11),smoothstep(.30,.72,w+.22*sube)); lava=mix(lava,vec3(1.,.80,.42),smoothstep(.70,1.,w+.30*sube+.12*burb));
  if(burb>0.){ for(int j=0;j<2;j++){float es=j==0?520.:900.; vec2 b=vec2(sx*es,d*es+T*(3.2+1.4*float(j))*(1.+1.8*sube)); vec2 id=floor(b),f=fract(b)-.5; float h=hash(vec3(id,float(j)+2.)); vec2 o2=vec2(hash(vec3(id,5.))-.5,hash(vec3(id,9.))-.5)*.5; float rr=.10+.24*h; float l=length(f-o2+vec2(.06*sin(T*9.+h*20.),0.)); float bu=smoothstep(rr,rr-.10,l)*step(1.-.75*burb,hash(vec3(id,3.))); lava=mix(lava,vec3(1.,.86,.55)*(.75+.7*smoothstep(rr*.5,rr,l)),bu*.75);} }
  float halo=exp(-max(0.,r-1.)*2.2)*.55+exp(-abs(xx)/.0022)*step(d,.010)*sube*.5; c+=vec3(1.,.20,.035)*halo*magma*(.22+.42*sube); c=mix(c,lava*(.72+.62*sube),m*magma); em=m*magma; }
 // sombra de contacto bajo la superficie
 c*=mix(.72,1.,smoothstep(0.,.0035,d+sup)); float bu=(N3(q*5.3+vec3(.010,.014,0.))-N3(q*5.3))*.7+(N3(q*1.9+vec3(.02,.03,.2))-N3(q*1.9+.2))*.35; c*=clamp(1.+bu,.75,1.3); c*=1.-.55*exp(-max(0.,dd-g)/.012)*step(g,dd)*smoothstep(XT-.03,XT+.02,x); c*=1.+.35*exp(-d/.010); return c*1.12;}
// ---- mantos de la atmósfera ----
vec3 gira(vec3 g){float z=T*.010; return vec3(g.x*cos(z)+g.y*sin(z),g.y*cos(z)-g.x*sin(z),g.z);}
float dman(vec3 P,float y,float cv,float lod,bool fina){ vec2 a=textureLod(hum,P*1.05+vec3(0.,0.,T*.004),lod).rg; float b=textureLod(hum,P*2.7+vec3(T*.007,0.,.3),lod+1.36).r; float n=a.r*.62+b*.38; float ce=smoothstep(1.,-1.5,lod); if(lod<1.) n+=(textureLod(hum,P*8.+vec3(0.,T*.010,.7),lod+3.).r-.5)*.34*ce; n=(n-.5)*1.9+.5; float d=(n+.95*(1.-y)-(1.95-1.20*cv))/.26-2.4*smoothstep(.55,1.,y)*smoothstep(.55,1.,y); if(d<=0.) return 0.; if(fina&&d<1.4){float e=textureLod(hum,P*7.3+vec3(0.,T*.016,.1),lod+2.8).g*.6+textureLod(hum,P*17.+vec3(T*.03,0.,.6),lod+4.).g*.4; if(lod<-1.) e=mix(e,textureLod(hum,P*46.+vec3(0.,T*.05,.2),lod+5.4).g,.35*smoothstep(-1.,-2.5,lod)); d-=(1.-e)*.80*(1.4-d)/1.4;} return clamp(d,0.,1.)*smoothstep(0.,.05,y);}
float cub(vec3 gi,vec3 f){float n=textureLod(hum,gi*.42+.2,1.).r; return smoothstep(0.,13.,cen-f.b*(1.15-.4*n)+15.*(n-.55))*smoothstep(cenD*1.3-.3,cenD*1.3,n);}
vec4 ceniza(vec3 a,vec3 rd,float t0,float t1,float ci){ float al=0.; vec3 L=vec3(0.); const int K=22; float ds=(t1-t0)/float(K), x=t0+ds*ign(gl_FragCoord.xy); vec3 so=gira(sol); float mu=dot(rd,sol),fase=.62+.30*hg(mu,.55)+.10*hg(mu,-.25);
 for(int i=0;i<K;i++,x+=ds){vec3 p=a+rd*x; float r=length(p); vec3 s=p/r,g=geo(s); vec3 f=textureLod(tk,uv(g),0.).rgb; float y=(r-1.)/cenH; if(y<0.||y>1.) continue; vec3 gi=gira(g); float cv=cub(gi,f); if(cv<=.01) continue;
  float lod=log2(max(.06,x*pix*A*134.)); vec3 P=gi*r; float d=dman(P,y,cv,lod,true)*min(1.,cv*2.2); if(d<=.006) continue;
  float od=0.,l=cenH*.16; vec3 q=P; float ndl=dot(s,sol); for(int j=0;j<4;j++){q+=so*l; float yy=(length(q)-1.)/cenH; if(yy>1.) break; if(yy>0.) od+=dman(q,yy,cv,lod+.5,j<1)*l; l*=1.7;} od*=1./cenH;
  float dir=exp(-od*6.5)*.95+exp(-od*1.5)*.14, pol=1.-.55*exp(-d*3.5-od*1.2); float dia=smoothstep(-.16,.34,ndl);
  vec3 alb=mix(vec3(.075,.062,.054),vec3(.200,.176,.160),smoothstep(.15,.95,y)); vec3 c=alb*(suncol*sunI*dia*dir*fase*pol*.92+vec3(.60,.72,1.)*amb*(.25+.95*y*y)+sunI*dia*suncol*.045*(.3+y));
  float bajo=pow(1.-y,1.6); c+=(vec3(1.,.22,.04)*exp(-f.b/(brasaR*2.0+.22))*bajo*1.25+vec3(1.,.50,.16)*exp(-f.b/(brasaR*.8+.05))*bajo*.8)*brasaF*step(f.g,brasa)*(.55+.45*(1.-d)); c+=vec3(.62,.72,1.)*(rayo.x*exp(-pow(distance(g,ry0)/.055,2.))+rayo.y*exp(-pow(distance(g,ry1)/.045,2.))+rayo.z*exp(-pow(distance(g,ry2)/.06,2.)))*(.35+.65*exp(-od*2.));
  float ab=1.-exp(-d*ds/cenH*11.*cenO); L+=(1.-al)*ab*c; al+=(1.-al)*ab; if(al>.985) break;}
 return vec4(L,al);}
// sombra que el humo echa sobre el suelo: columnas (varias alturas hacia el sol), penacho grande y manto
float sombra(vec3 s,float ndl){ float k=1./max(ndl,.16),o=0.; vec3 tg=(sol-s*ndl)*k;
 if(colH.x>0.) for(int i=0;i<4;i++){float h=colH.x*(.25+.25*float(i)); vec3 f=textureLod(tk,uv(geo(normalize(s+tg*h))),0.).rgb; float rr=colH.y*(i<2?.40:.95)*57.3*A; o=max(o,(1.-smoothstep(rr*.35,rr*1.25,f.b))*step(f.g,colH.z)*(i<2?.55:.85));}
 if(pen.w>0.){vec3 w=pen.xyz-s; float t=dot(w,sol); if(t>0.){float d=length(w-sol*t); o=max(o,(1.-smoothstep(pen.w*.45,pen.w*1.15,d))*.88*penO);} for(int i=1;i<4;i++){vec3 w2=mix(normalize(pen.xyz),pen.xyz,float(i)*.25)-s; float t2=dot(w2,sol); if(t2>0.) o=max(o,(1.-smoothstep(pen.w*.14,pen.w*.42,length(w2-sol*t2)))*.6*penO);}}
 if(cen>0.){vec3 q=normalize(s+tg*cenH*.6),g=geo(q); vec3 f=textureLod(tk,uv(g),0.).rgb; vec3 gi=gira(g); float cv=cub(gi,f); if(cv>.01) o=max(o,smoothstep(0.,.8,dman(gi*(1.+cenH*.30),.30,cv,2.,false))*.88*min(1.,cenO*1.2));}
 return o;}
void main(){
 vec3 rd=normalize(cf+cr*u.x*tf.x+cu*u.y*tf.y); float b=dot(ro,rd),R1=1.+hmax,disc=b*b-dot(ro,ro)+R1*R1; vec3 col=vec3(0.); float tt=50.; float hz2=dot(ro,ro)-b*b, hb=sqrt(max(0.,hz2));
 bool hit=false,pared=false; float raw=0.,h=0.; vec3 p;
 bool hayCorte=cd>-.999; float tp=0.; bool sur=false; if(hayCorte){float a=dot(ro,cn)-cd,v=dot(rd,cn); sur=a<0.; tp=sur?(v>1e-6?-a/v:1e9):(v<-1e-6?a/-v:1e9);}
 if(disc>0.){ float s=sqrt(disc),t0=max(0.,-b-s),t1=-b+s; float Ri=1.-11000.*ex*seco-.0004; float di=b*b-dot(ro,ro)+Ri*Ri; if(di>0.) t1=-b-sqrt(di); if(hayCorte){ if(sur) t0=max(t0,tp); else t1=min(t1,tp);} 
  if(hayCorte&&sur&&tp<1e8){vec3 q=ro+rd*tp; float rq=length(q); if(rq<1.+hmax){h=H(q/rq,lodA(tp,.5),raw); if(rq<1.+h){hit=pared=true; tt=tp; p=q;}}}
  if(!hit&&t1>t0){ float dt=(t1-t0)/float(NM),ta=t0,tb=t0; for(int i=1;i<=NM;i++){tb=t0+dt*float(i); p=ro+rd*tb; float r=length(p); h=H(p/r,lodA(tb,.6),raw); if(r<1.+h||(i==NM&&di>0.)){hit=true; break;} ta=tb;}
   if(hit){for(int j=0;j<7;j++){float tm_=.5*(ta+tb); p=ro+rd*tm_; float r=length(p); h=H(p/r,lodA(tm_,.6),raw); if(r<1.+h) tb=tm_; else ta=tm_;} tt=tb; p=ro+rd*tt;}}}
 // cielo
 float lim=max(0.,hb-1.); vec3 cerca=normalize(ro-rd*b); float dl=smoothstep(-.35,.55,dot(cerca,sol)); float hal=b<0.?(exp(-lim/.014)*.62+exp(-lim/.055)*.17)*atm*smoothstep(.985,1.,hb):0.; vec3 cielo=atmc*hal*(.10+sunI*dl)*suncol;
 {vec3 q=floor(rd*230.); float e=hash(q); vec3 f=fract(rd*230.)-.5; cielo+=vec3(.75,.82,1.)*smoothstep(.9965,1.,e)*exp(-dot(f,f)*26.)*.55*(1.-clamp(hal*2.,0.,1.));}
 if(solV>0.){float m=max(0.,dot(rd,sol)),an=acos(min(1.,m)); cielo+=solC*solV*(smoothstep(.034,.029,an)*7.+exp(-an/.045)*1.5+exp(-an/.16)*.34);}
 col=cielo;
 if(hit&&pared){float em; float sp=h; col=corte(p,sp,em);}
 else if(hit){ vec3 s=normalize(p),g=geo(s); vec2 k=uv(g); float ci=max(.05,dot(s,-rd)),lod=lodA(tt,ci); vec4 t=textureLod(tc,k,max(0.,lod)); float w=0.; vec2 q=vec2(0.); if(dn>0.){q=det(k); w=enD(q); if(w>0.) t=mix(t,textureLod(dc,q,max(0.,lod+log2(dw))),w);}
  float polo=smoothstep(.9925,.9955,abs(g.z)); t=mix(t,vec4(g.z>0.?vec3(.05,.12,.18):vec3(.86,.88,.90),.5),polo); vec3 c=pow(t.rgb,vec3(2.2)); float sh=t.a*2.; bool mar=raw<=0.;
  vec3 fg=textureLod(tk,k,0.).rgb; vec4 X=textureLod(tx,k,max(0.,lod));
  float l=dot(c,vec3(.3,.55,.15)); if(!mar){c=mix(vec3(l),c,.90)*1.18; } else {vec3 suelo=mix(vec3(.105,.120,.130),vec3(.030,.040,.052),smoothstep(-1500.,-7500.,raw)); c=mix(c*1.05,suelo*1.25,seco); sh=mix(sh,pow(sh,1.5),seco);}
  float ndl=dot(s,sol),dia=smoothstep(-.10,.42,ndl);
  // cultivos
  float cu_=clamp((X.b-.17)/.6,0.,1.)*(mar?0.:1.); if(cult>0.&&cu_>0.){float nn=N3(g*3.)*.6+N3(g*11.)*.4; float se=smoothstep(0.,.35,seca*1.35-nn); vec3 v=mix(vec3(.115,.158,.036),vec3(.115,.082,.052),se); c=mix(c,v*(.75+.5*X.b),cu_*cult*.80);}
  // hielo y nieve
  float hn=0.; if(helada>0.&&!mar){float nn=N3(g*2.4)*.5+N3(g*8.)*.3+N3g(g*19.)*.2; hn=smoothstep(0.,.30,helada*1.12-(1.-smoothstep(.10,.92,abs(g.z)))*1.35-nn*.30)*.88;} if(nieve>0.&&!mar){float nn=N3(g*21.)*.55+N3g(g*63.)*.45; hn=max(hn,smoothstep(0.,.35,nieve*1.4-nn-1.6*smoothstep(.672,.638,g.z+.05*(N3(g*9.)-.5)))*.93*nieveO);} c=mix(c,vec3(.47,.53,.61),hn*(.80+.2*min(1.,sh)));
  // luz
  float so_=1.; if(NS>0&&ndl>.02){float dd=lch*.5,mn=1.; for(int i=0;i<NS;i++){vec3 q=p+s*lch*.10+sol*dd; float rq=length(q),rw; if(rq>1.+hmax) break; float hh=H(q/rq,max(0.,lod+1.),rw); mn=min(mn,(rq-1.-hh)/(dd*.10+1e-6)); dd*=1.5;} so_=smoothstep(-.35,.55,mn);} float hu=dia>.01?sombra(s,ndl):0.;
  vec3 calido=mix(vec3(1.,.50,.24),vec3(1.),smoothstep(.0,.42,ndl)); vec3 lu=vec3(.55,.72,1.)*amb*(1.-.35*hu)+suncol*calido*sunI*dia*so_*(1.-hu)*1.06; c*=mix(1.,sh,.92)*lu; c+=pow(t.rgb,vec3(2.2))*sh*vec3(1.,.34,.08)*brasaF*exp(-fg.b/(brasaR*3.+.05))*step(fg.g,brasa)*.8;
  // países que se levantan
  if(lift.x+lift.y+lift.z+lift.w+liftny>1e-5){vec4 m=textureLod(tm,k,max(0.,lod-.5)); float hh=dot(m,lift)+liftny*X.r,mx=max(max(lift.x,lift.y),max(lift.z,lift.w)); mx=max(mx,liftny); float on=dot(m,step(vec4(1e-5),lift)*lift/max(mx,1e-5))+X.r*liftny/max(mx,1e-5); vec3 e=vec3(dFdx(on),dFdy(on),0.); float bo=on*(1.-on)*4.; c=mix(c,c*1.45+vec3(.10,.045,.012)*on,clamp(on,0.,1.)); c=mix(c,vec3(1.,.55,.16)*1.15,clamp(bo,0.,1.)*.85*clamp(mx*80.,0.,1.)); }
  c=mix(c,vec3(.72,.76,.80)*lu,X.g*bord*(mar?0.:1.));
  // ciudades
  if(noct>0.){float v=.6*N3g(g*1.3)+.4*N3g(g*3.1); float viva=1.-smoothstep(quedan-.05,quedan+.05,v); float li=pow(X.a,1.25); c+=vec3(1.,.66,.30)*li*2.6*noct*viva; c+=vec3(1.,.45,.16)*pow(textureLod(tx,k,max(0.,lod)+2.5).a,1.1)*.9*noct*viva;}
  // falla que rompe
  float dj=fg.r+(N3(g*24.)-.5)*.34*min(1.,fallaW*3.)+(N3g(g*80.)-.5)*.16*min(1.,fallaW*3.); float ln=exp(-pow(dj/fallaW,2.)),ha=exp(-fg.r/(fallaW*4.5)); if(falla0>0.) c+=(vec3(1.,.12,.04)*ha*.30+vec3(1.,.30,.12)*ln*.7)*falla0; if(frente>0.){float qf=frente-fg.g,on=smoothstep(0.,.006,qf),cab=exp(-max(qf,0.)*26.)*on; c+=on*(vec3(1.,.20,.04)*ha*.62+vec3(1.,.55,.18)*ln*1.9)*(.62+1.7*cab); c+=vec3(1.,.72,.40)*exp(-fg.r/(fallaW*2.6))*cab*.9;}
  // brasas al pie de cada volcán
  if(brasaF>0.){float on=smoothstep(-.002,.012,brasa-fg.g); float r=fg.b/brasaR; c+=(vec3(1.,.21,.035)*exp(-r*1.05)*.9+vec3(1.,.62,.22)*exp(-r*r*5.)*1.8)*on*brasaF*(.8+.4*N3(g*9.+T*.21));}
  float fr=pow(1.-ci,3.2); c=mix(c,atmc*(.08+sunI*dia)*suncol,clamp(fr*.62*atm,0.,1.)); if(bruma>0.) c=mix(c,atmc*(.10+.75*sunI*dia),1.-exp(-tt*bruma)); col=c; }
 // ceniza y azufre
 float Rc=1.+cenH; float dc_=b*b-dot(ro,ro)+Rc*Rc; if(cen>0.&&dc_>0.){float s=sqrt(dc_),t0=max(0.,-b-s),t1=min(tt,-b+s); if(b<0.&&t1>t0+1e-5&&!pared){vec4 a=ceniza(ro,rd,t0,t1,1.); col=col*(1.-a.a)+a.rgb;}}
 float Rs=1.045; float dz=b*b-dot(ro,ro)+Rs*Rs; if(sul>0.&&dz>0.&&b<0.&&!pared){float ts=-b-sqrt(dz); if(ts>0.){vec3 s=(ro+rd*ts)/Rs,g=geo(s); vec3 f=textureLod(tk,uv(g),0.).rgb; float lo=atan(g.y,g.x); float ban=.5+.5*sin(g.z*17.+2.6*N3(g*1.3)+.6*sin(lo*2.+T*.35)); vec3 gz=vec3(g.x*cos(T*.05)+g.y*sin(T*.05),g.y*cos(T*.05)-g.x*sin(T*.05),g.z*2.6); float n=N3(gz*.9)*.55+N3(gz*2.7+.2)*.30+N3g(gz*vec3(5.,5.,9.))*.15;
   float cv=smoothstep(0.,16.,sul-f.b*(1.2-.5*ban)+14.*(n-.5)); float ci=max(.12,dot(s,-rd)); float es=smoothstep(.15,.85,n*.70+ban*.30); float a=clamp(cv*(.36+.50*es)*sulO/sqrt(ci)*.85,0.,.90)*smoothstep(0.,.16,dot(s,-rd)); float ndl=smoothstep(-.25,.5,dot(s,sol)); vec3 c=mix(vec3(.36,.29,.12),vec3(.62,.55,.33),es)*(.06+sunI*ndl*.72+amb*.5); col=mix(col,c,a);}}
 o=vec4(col,tt);}
"""
PV = "#version 330\nin vec2 q; in vec3 b,n; in vec4 k; in vec2 e; uniform vec3 cr,cu,ro; uniform mat4 vp; out vec3 wp; flat out vec3 fb,fn; flat out vec4 fk; flat out vec2 fe; void main(){vec3 c=b+n*k.x*.5; float r=sqrt(k.y*k.y*1.9+k.x*k.x*.25)*1.04; wp=c+(cr*q.x+cu*q.y)*r; fb=b; fn=n; fk=k; fe=e; gl_Position=vp*vec4(wp,1.);}"
PF = "#version 330\nin vec3 wp; flat in vec3 fb,fn; flat in vec4 fk; flat in vec2 fe; out vec4 o;\n" + COM + """
uniform sampler2D esc; uniform vec2 tam; uniform float sunI,amb; uniform vec3 suncol; uniform int NP,NL; uniform float pix; uniform float cd; uniform vec3 cn;
// fk: alto, radio, crecimiento, semilla · fe: fuego, opacidad
float prof(float y){float t=mix(.115,.30,pow(y,.8)); return mix(t,1.,smoothstep(.52,.84,y))*sqrt(max(0.,1.-smoothstep(.78,1.03,y)))+.015;}
vec3 dobla(vec3 l){float y=clamp(l.y,0.,1.2); l.x-=viento*(.55*y*y+.40*smoothstep(.55,1.,y)*max(0.,l.x)); return l;}
float D(vec3 l,float gr,float lod,bool fina){float y=l.y/gr; if(y<0.||y>1.05) return 0.; l=dobla(l); float R=prof(y)*mix(.50,1.,gr); float r=length(l.xz); if(r>R*1.45) return 0.; float asp=fk.x/fk.y; float sub=T*(.20-.10*y); float an=atan(l.z,l.x),re=.5+.5*smoothstep(.5,.85,y);
 vec3 q=vec3(l.x,(l.y*asp-sub*2.2),l.z)*.30+fk.w*vec3(.37,.71,.13); q.y-=smoothstep(.55,.9,y)*(r*.12); float n=textureLod(hum,q,lod).r*.66+textureLod(hum,q*2.3+vec3(.2,-T*.02,.4),lod+1.2).r*.34; float ce=smoothstep(-1.6,-3.2,lod); if(ce>0.) n=mix(n,textureLod(hum,q*1.5,lod+.6).r*.55+textureLod(hum,q*3.6+vec3(.2,-T*.03,.4),lod+1.9).r*.45,ce); n=(n-.54)*mix(1.,1.55,ce)+.54; float d=(1.10-r/R+(n-.56)*mix(1.15,1.9,re))/mix(.42,.20,ce); if(d<=0.) return 0.; if(fina&&d<1.6){float e=textureLod(hum,q*4.6+vec3(0.,-T*.05,0.),lod+2.2).g*.6+textureLod(hum,q*10.5+vec3(.3,-T*.08,.1),lod+3.9).g*.4; if(lod<0.) e=mix(e,textureLod(hum,q*25.+vec3(.1,-T*.12,.6),lod+5.1).g,.42*smoothstep(-1.2,-3.,lod)); d-=(1.-e)*mix(1.10,.40,clamp(lod*.5+.75,0.,1.))*(1.6-d)/1.6;} return clamp(d,0.,1.)*smoothstep(0.,.02,y)*mix(1.,mix(.72,1.2,ce),re);}
void main(){ vec3 rd=normalize(wp-ro); float ts=texture(esc,gl_FragCoord.xy/tam).a; vec3 a=ro-fb; float gg=mix(.5,1.,fk.z); float r=sqrt(fk.y*fk.y*1.9*gg*gg+fk.x*fk.x*.25*fk.z*fk.z)*1.05; vec3 c=a-fn*fk.x*.5*fk.z; float b=dot(c,rd),d=b*b-dot(c,c)+r*r; if(d<=0.) discard; d=sqrt(d); float t0=max(0.,-b-d),t1=min(ts+fk.y*.05,-b+d); if(cd>-.999){float v=dot(rd,cn),q=dot(ro,cn)-cd; if(q<0.&&v>1e-6) t0=max(t0,-q/v-fk.y*.6);} if(t1<=t0) discard;
 vec3 X=normalize(vec3(-fn.y,fn.x,1e-4)),Z=cross(X,fn); vec3 sl=vec3(dot(sol,X),dot(sol,fn),dot(sol,Z)); float ds=(t1-t0)/float(NP),x=t0+ds*ign(gl_FragCoord.xy+floor(fk.w*61.)); float al=0.; vec3 L=vec3(0.); float gr=fk.z,ndl=smoothstep(-.18,.32,dot(fn,sol)+.12); float lod=log2(max(.05,-b*pix*38./fk.y)); float mu=dot(rd,sol),fase=.60+.34*hg(mu,.55)+.10*hg(mu,-.25);
 for(int i=0;i<NP;i++,x+=ds){vec3 p=a+rd*x; vec3 l=vec3(dot(p,X)/fk.y,dot(p,fn)/fk.x,dot(p,Z)/fk.y); float de=D(l,gr,lod,true); if(de<=.01) continue; float od=0.,m=.10; vec3 q=l,pa=vec3(sl.x,sl.y*fk.y/fk.x,sl.z); for(int j=0;j<NL;j++){q+=pa*m; od+=D(q,gr,lod+.6,j<1)*m; m*=1.75;}
  float y=clamp(l.y/gr,0.,1.); vec3 ld=dobla(l); float ra=length(ld.xz)/prof(y); float dir=exp(-od*8.5)*.98+exp(-od*1.9)*.13,pol=1.-.5*exp(-de*3.-od*2.);
  float cielo=mix(.30,1.,smoothstep(.55,1.,y))*(.55+.45*smoothstep(.3,1.,ra)); vec3 alb=mix(vec3(.070,.058,.051),vec3(.200,.182,.170),smoothstep(.05,.85,y)); vec3 c=alb*(suncol*sunI*ndl*dir*fase*pol*1.0+vec3(.58,.72,1.)*amb*cielo*.95+.010);
  float gri=textureLod(hum,vec3(ld.x*.7,l.y*1.3-T*.16,ld.z*.7)+fk.w,lod+.5).g; c+=(vec3(1.,.21,.03)*(1.5*exp(-y*5.)*(.35+gri)+.55*exp(-y*3.4)*smoothstep(.45,.80,gri))+vec3(1.,.62,.22)*3.4*exp(-y*15.)*smoothstep(1.1,.1,ra)+vec3(1.,.26,.05)*.10*exp(-pow((y-.60)/.10,2.))*smoothstep(1.,.2,ra))*fe.x;
  float ab=1.-exp(-de*ds/fk.y*8.5); L+=(1.-al)*ab*c; al+=(1.-al)*ab; if(al>.985) break;}
 o=vec4(L,al)*fe.y;}
"""
MV = "#version 330\nin vec2 q; in vec4 m; in vec2 s; uniform vec2 px; uniform vec3 ro; uniform mat4 vp; out vec2 u; flat out float a,t; void main(){vec4 c=vp*vec4(m.xyz,1.); u=q; a=s.y; t=distance(ro,m.xyz); gl_Position=c+vec4((q+vec2(0.,.35))*s.x*px*c.w,0.,0.);}"
MF = "#version 330\nin vec2 u; flat in float a,t; out vec4 o; uniform sampler2D esc; uniform vec2 tam; void main(){float ts=texture(esc,gl_FragCoord.xy/tam).a; if(ts<t-.03) discard; vec2 p=vec2(abs(u.x),u.y+.55); float d=max(p.x*.866+p.y*.5-.55,-p.y); float e=smoothstep(.0,-.10,d),b=smoothstep(.22,.06,d); vec3 c=mix(vec3(.10,.02,.0),mix(vec3(1.,.30,.05),vec3(1.,.66,.20),clamp(p.y,0.,1.))*1.5,e); o=vec4(c,1.)*b*a; o.rgb+=vec3(1.,.28,.05)*exp(-dot(u,u)*2.6)*.35*a;}"
BRI = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D im; uniform vec2 px; uniform float um; void main(){vec2 k=u*.5+.5; vec3 s=vec3(0.); for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++) s+=min(texture(im,k+vec2(i,j)*px).rgb,vec3(6.))/9.; float l=max(s.r,max(s.g,s.b)); o=vec4(s*smoothstep(um,um+.6,l),1.);}"
BLU = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D im; uniform vec2 px; void main(){vec2 k=u*.5+.5; vec4 s=vec4(0.); float w=0.; for(int i=-9;i<=9;i++){float g=exp(-float(i*i)/32.); s+=texture(im,k+px*float(i))*g; w+=g;} o=s/w;}"
MOV = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D im,esc; uniform vec3 ro,cr,cu,cf; uniform vec2 tf; uniform mat4 va,vb; uniform float ob; void main(){vec2 k=u*.5+.5; float t=min(texture(esc,k).a,8.); vec3 p=ro+normalize(cf+cr*u.x*tf.x+cu*u.y*tf.y)*t; vec4 a=va*vec4(p,1.),b=vb*vec4(p,1.); vec2 v=(b.xy/max(b.w,1e-3)-a.xy/max(a.w,1e-3))*.5*ob; float l=length(v); v*=min(1.,.09/max(l,1e-6)); if(length(v)<.0006){o=texture(im,k); return;} vec4 s=vec4(0.); float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5; for(int i=0;i<13;i++) s+=texture(im,k+v*((float(i)+j)/12.-.5)); o=s/13.;}"
COM = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D im,esc,hu; uniform vec2 px; void main(){vec2 k=u*.5+.5; vec4 b=texture(im,k); float a=1e9,c=0.; for(int i=0;i<4;i++){float z=min(texture(esc,k+px*vec2(i<2?float(i*2-1):0.,i<2?0.:float(i*2-5))).a,50.); a=min(a,z); c=max(c,z);} if(c>a*1.06){vec4 s=b*2.; for(int i=0;i<4;i++) s+=texture(im,k+px*.75*vec2(i%2*2-1,i/2*2-1)); b=s/6.;} vec4 p=vec4(0.); float w=0.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){float g=exp(-float(x*x+y*y)*.36); p+=g*texture(hu,k+px*vec2(x,y)); w+=g;} p/=w; o=vec4(b.rgb*(1.-p.a)+p.rgb,b.a);}"
FIN = "#version 330\nin vec2 u; out vec4 o; uniform sampler2D im,b1,b2; uniform float expo,T,sat,des; uniform vec2 px; vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);} void main(){vec2 k=u*.5+.5; vec3 c=texture(im,k).rgb+texture(b1,k).rgb*.42+texture(b2,k).rgb*.40; c*=expo*(1.-.20*smoothstep(.55,1.5,length(u*vec2(.8,1.)))); c=aces(c); float l=dot(c,vec3(.3,.55,.15)); c=mix(vec3(l),c,sat); c=mix(c,vec3(l)*vec3(1.06,1.,.90),des); c=pow(c,vec3(1./2.2)); float g=fract(sin(dot(gl_FragCoord.xy+fract(T)*91.,vec2(12.9898,78.233)))*43758.5453)-.5; o=vec4(c+g*.012,1.);}"
class Globo:
    def __init__(s, w, h, ss=1.):
        s.sal = (w, h); s.W, s.Hh = int(w * ss) // 2 * 2, int(h * ss) // 2 * 2; c = s.c = moderngl.create_standalone_context(backend="egl"); L = lambda n: np.load(B + n + ".npy", mmap_mode="r")
        def tex(a, com, dt="f1", rx=True, mip=True): t = c.texture((a.shape[1], a.shape[0]), com, np.ascontiguousarray(a).tobytes(), dtype=dt, alignment=1); t.repeat_x, t.repeat_y = rx, False; mip and t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR if mip else moderngl.LINEAR), moderngl.LINEAR; return t
        s.tex = tex; s.tc = tex(L("color"), 4); s.th = tex(L("altura"), 1, "f2"); s.tm = tex(L("mascaras"), 4); s.tx = tex(np.dstack([L("ny"), L("fronteras"), L("cultivos"), L("noche")]), 4); s.tk = tex(L("campo"), 3, "f2", mip=False)
        h = humo(); s.hu = c.texture3d(h.shape[:3], 2, h.tobytes()); s.hu.repeat_x = s.hu.repeat_y = s.hu.repeat_z = True; s.hu.build_mipmaps(); s.hu.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; n = ruido(); s.tr = c.texture3d(n.shape[:3], 2, n.tobytes()); s.tr.repeat_x = s.tr.repeat_y = s.tr.repeat_z = True; s.tr.filter = moderngl.LINEAR, moderngl.LINEAR; s.dq = None; s.dt = {}
        s.pr, s.pp, s.pm = c.program(vertex_shader=VERT, fragment_shader=FRAG), c.program(vertex_shader=PV, fragment_shader=PF), c.program(vertex_shader=MV, fragment_shader=MF); s.pb, s.pl, s.pf, s.pv, s.pc = (c.program(vertex_shader=VERT, fragment_shader=q) for q in (BRI, BLU, FIN, MOV, COM))
        s.q = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()); s.va = {p: c.vertex_array(p, [(s.q, "2f", "q")]) for p in (s.pr, s.pb, s.pl, s.pf, s.pv, s.pc)}; s.ip, s.im = c.buffer(reserve=1200 * 48, dynamic=True), c.buffer(reserve=1200 * 24, dynamic=True)
        s.vp_ = c.vertex_array(s.pp, [(s.q, "2f", "q"), (s.ip, "3f 3f 4f 2f/i", "b", "n", "k", "e")]); s.vm = c.vertex_array(s.pm, [(s.q, "2f", "q"), (s.im, "4f 2f/i", "m", "s")])
        def obj(w, h, dt="f2"): t = c.texture((w, h), 4, dtype=dt); t.repeat_x = t.repeat_y = False; t.filter = moderngl.LINEAR, moderngl.LINEAR; return t, c.framebuffer([t])
        s.a, s.fa = obj(s.W, s.Hh); s.e, s.fe = obj(s.W, s.Hh); s.m, s.fm = obj(s.W, s.Hh); s.q, s.fq = obj(s.W, s.Hh); s.k, s.fk = obj(s.W, s.Hh); s.b = [obj(s.W // 4, s.Hh // 4) for _ in range(2)] + [obj(s.W // 16, s.Hh // 16) for _ in range(2)]; s.o, s.fo = obj(s.W, s.Hh, "f1"); c.gc_mode = "auto"
    def set(s, p, **k):
        for n, v in k.items():
            if n in p: p[n].value = v
    def det(s, q):
        if q != s.dq and q:
            for t in s.dt.values(): t.release()
            z, a, b, c, d, w, h = datos.REC[q]; s.dt = dict(c=s.tex(np.load(B + "d_" + q + ".npy"), 4, rx=False), h=s.tex(np.load(B + "h_" + q + ".npy"), 1, "f2", rx=False)); s.dr = ((a + 180) / 360, (90 - d) / 180, (b + 180) / 360, (90 - c) / 180); s.dw = w / (b - a) * 360 / 8192
        s.dq = q or s.dq
    def cuadro(s, V, U, plumas=None, marcas=None):
        """V: cámara (dict ro cr cu cf tf vp) · U: valores de la escena → imagen RGB"""
        c = s.c; T = U["T"]; q = U.get("det"); s.det(q); cam = {k: tuple(map(float, V[k])) for k in ("ro", "cr", "cu", "cf", "tf")}; pix = 2 * V["tf"][1] / s.Hh
        s.tc.use(0); s.th.use(1); s.tm.use(2); s.tx.use(3); s.tk.use(4); s.tr.use(7); s.hu.use(8)
        if s.dt: s.dt["c"].use(5); s.dt["h"].use(6)
        s.set(s.pr, tc=0, th=1, tm=2, tx=3, tk=4, dc=5, dh=6, rui=7, hum=8, pix=pix, drec=s.dr if s.dt else (0, 0, 1, 1), dw=getattr(s, "dw", 1.), dn=1. if q else 0., **cam); s.set(s.pr, **{k: v for k, v in U.items() if k != "det"})
        c.disable(moderngl.BLEND | moderngl.DEPTH_TEST); s.fa.use(); s.va[s.pr].render(moderngl.TRIANGLE_STRIP); im, fb = s.a, s.fa; s.fq.clear(0., 0., 0., 0.)
        if (plumas is not None and len(plumas)) or (marcas is not None and len(marcas)):
            c.copy_framebuffer(s.fe, s.fa); fb = s.fe; fb.use(); s.a.use(0); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; vp = tuple(V["vp"].T.astype("f4").ravel()); com = dict(esc=0, tam=(s.W, s.Hh), vp=vp, rui=7, hum=8, T=T, pix=pix, viento=U["viento"], **cam)
            if marcas is not None and len(marcas): s.im.orphan(); s.im.write(marcas.astype("f4").tobytes()); s.set(s.pm, px=(2 / 1080, 2 / 1920), **com); s.vm.render(moderngl.TRIANGLE_STRIP, instances=len(marcas))
            s.fq.use()
            if plumas is not None and len(plumas): s.ip.orphan(); s.ip.write(plumas.astype("f4").tobytes()); s.set(s.pp, NP=U.get("NP", 12), NL=U.get("NL", 3), sol=U["sol"], sunI=U["sunI"], amb=U["amb"], suncol=U["suncol"], cd=U["cd"], cn=U["cn"], **com); s.vp_.render(moderngl.TRIANGLE_STRIP, instances=len(plumas))
            c.disable(moderngl.BLEND); im = s.e
        def paso(p, src, dst, **k): dst.use(); src.use(0); s.set(p, im=0, **k); s.va[p].render(moderngl.TRIANGLE_STRIP)
        s.a.use(3); s.q.use(4); paso(s.pc, im, s.fk, esc=3, hu=4, px=(1 / s.W, 1 / s.Hh)); im = s.k
        if V.get("mov") is not None: s.a.use(3); A_, B_ = (tuple(q.T.astype("f4").ravel()) for q in V["mov"]); paso(s.pv, im, s.fm, esc=3, va=A_, vb=B_, ob=1., **cam); im = s.m
        (b0, f0), (b1, f1), (b2, f2), (b3, f3) = s.b; w, h = b0.size; W, H = b2.size
        paso(s.pb, im, f0, px=(1.3 / s.W, 1.3 / s.Hh), um=.80); paso(s.pl, b0, f1, px=(1 / w, 0)); paso(s.pl, b1, f0, px=(0, 1 / h)); paso(s.pl, b0, f2, px=(1.2 / w, 0)); paso(s.pl, b2, f3, px=(1.2 / W, 0)); paso(s.pl, b3, f2, px=(0, 1.2 / H))
        b0.use(1); b2.use(2); paso(s.pf, im, s.fo, b1=1, b2=2, expo=U.get("expo", 1.15), T=T, sat=U.get("sat", 1.), des=U.get("des", 0.)); return np.frombuffer(s.fo.read(components=3, alignment=1), "u1").reshape(s.Hh, s.W, 3)[::-1]
