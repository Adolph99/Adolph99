// Mapa plano (Mercator, 1 unidad = 1 grado de longitud) con relieve real y capas que se encienden.
import * as T from 'three';
export const Y=la=>Math.asinh(Math.tan(la*Math.PI/180))*180/Math.PI;
export const lerp=(a,b,k)=>a+(b-a)*k, cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{const k=cl((x-a)/(b-a));return k*k*(3-2*k)};
export const vent=(t,a,b,e=.5,s=.5)=>ss(a,a+e,t)*(1-ss(b-s,b,t));
const load=u=>new T.TextureLoader().loadAsync(u);
export async function mapa(){
  const [sat,aux,cli,alt]=await Promise.all(['satelite.jpg','aux.jpg','clima.png','altura.png'].map(f=>load('/public/tex/'+f)));
  for(const x of[sat,aux,cli,alt]){x.wrapS=T.RepeatWrapping;x.anisotropy=4;x.colorSpace=T.NoColorSpace}
  const U={sat:{value:sat},aux:{value:aux},cli:{value:cli},alt:{value:alt},rel:{value:1},des:{value:0},ver:{value:0},hie:{value:0},cin:{value:new T.Vector2()},ecu:{value:0},luz:{value:1},atenua:{value:0},
    foco:{value:Array.from({length:7},()=>new T.Vector4(0,0,1,0))},verfoco:{value:new T.Vector4(0,0,1,0)},frio:{value:0},cen:{value:new T.Vector3(0,0,300)}};
  const m=new T.ShaderMaterial({uniforms:U,vertexShader:`
    uniform sampler2D alt;uniform float rel;varying vec2 p;varying float hh;
    void main(){vec3 q=(modelMatrix*vec4(position,1.)).xyz;p=q.xy;vec2 uv=vec2(q.x/360.+.5,q.y/360.+.5);
      float h=0.;if(abs(q.y)<179.){h=texture2D(alt,uv).r;h=h*h;}hh=h;q.z+=h*rel;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`,
   fragmentShader:`precision highp float;
    uniform sampler2D sat,aux,cli;uniform float des,ver,hie,ecu,luz,atenua,frio;uniform vec2 cin;uniform vec4 foco[7],verfoco;uniform vec3 cen;varying vec2 p;varying float hh;
    float lat(float y){return degrees(atan(sinh(radians(y))));}
    float banda(float la,float c,float w){return smoothstep(w+3.5,w-3.5,abs(la-c));}
    void main(){
      vec2 uv=vec2(p.x/360.+.5,clamp(p.y/360.+.5,.001,.999));
      vec3 s=texture2D(sat,uv).rgb,a=texture2D(aux,uv).rgb,c=texture2D(cli,uv).rgb;
      float la=lat(p.y),L=dot(s,vec3(.3,.55,.15)),hs=a.r,tierra=smoothstep(.35,.65,a.b);
      float rs=.35+1.3*hs;
      vec3 mar=mix(vec3(.018,.050,.105),vec3(.046,.112,.190),smoothstep(.05,.5,a.g))*(.72+.56*hs);
      vec3 seco=mix(vec3(.098,.112,.128),s*.42,.34)*rs*1.12;
      seco=mix(seco,vec3(.20,.215,.235)*rs,smoothstep(.72,.95,L)*.6);
      float lon=mod(p.x+180.,360.)-180.;
      float f=0.;for(int i=0;i<7;i++){vec2 d=(vec2(lon,la)-foco[i].xy)/foco[i].z;f+=foco[i].w*smoothstep(1.25,.75,length(d));}
      vec3 arena=mix(vec3(.50,.27,.10),vec3(1.,.77,.45),smoothstep(.15,.72,L))*(.42+1.16*hs);
      float kd=c.r*clamp(des*(1.-atenua*(1.-min(f,1.)))+f*(1.-des),0.,1.);
      vec3 t=mix(seco,arena*(1.+.22*f),kd);
      vec2 dv=(vec2(lon,la)-verfoco.xy)/verfoco.z;float vf=ver+verfoco.w*smoothstep(1.25,.6,length(dv));
      vec3 selva=mix(vec3(.040,.150,.085),vec3(.15,.37,.18),smoothstep(.05,.36,L))*(.45+1.15*hs);
      t=mix(t,selva*1.18,clamp(c.g*vf,0.,1.));
      t=mix(t,vec3(.60,.70,.80)*(.5+hs),c.b*hie*.62);
      vec3 o=mix(mar,t,tierra);
      o+=vec3(.10,.13,.16)*smoothstep(.0,.5,a.b)*smoothstep(1.,.5,a.b)*.5;
      float b=cin.x*banda(la,26.5,8.)+cin.y*banda(la,-25.5,7.);
      o=o*(1.+.35*b)+vec3(.30,.155,.045)*b*.55;
      o+=vec3(.42,.15,.03)*ecu*exp(-la*la/60.)*.62;
      // corriente fria pegada a la costa oeste de Sudamerica
      float costa=mix(-71.3,-81.,smoothstep(-20.,-4.,la));costa=mix(costa,-75.,smoothstep(-30.,-46.,la));
      o+=vec3(.02,.12,.21)*frio*(1.-tierra)*smoothstep(7.,0.,abs(lon-costa+2.5))*smoothstep(-52.,-38.,la)*smoothstep(-2.,-10.,la);
      vec3 fondo=vec3(.014,.038,.078);
      o=mix(fondo,o,smoothstep(83.,70.,la)*smoothstep(-80.,-66.,la));
      float d=length(p-cen.xy)/cen.z;o=mix(o,fondo,smoothstep(1.,2.1,d)*.95);
      o=1.-exp(-o*1.75);gl_FragColor=vec4(o*luz,1.);}`});
  const g=new T.PlaneGeometry(720,360,1440,720);const w=new T.Mesh(g,m);w.frustumCulled=false;
  // parche fino que sigue a la camara para que las montañas tengan detalle
  const fino=new T.Mesh(new T.PlaneGeometry(1,1,560,560),m);fino.frustumCulled=false;
  return{U,w,fino};
}
// Estelas: N particulas que recorren una funcion camino(i,u)->[lon,y,z], con cinta orientada a la pantalla.
export class Estelas{
  constructor(sc,N,K,aditivo=true){this.N=N;this.K=K;const n=N*K*2;this.p=new Float32Array(n*3);this.q=new Float32Array(n*3);this.c=new Float32Array(n*4);const s=new Float32Array(n),ix=[];
    for(let i=0;i<N;i++)for(let k=0;k<K;k++){const o=(i*K+k)*2;s[o]=1;s[o+1]=-1;if(k<K-1)ix.push(o,o+1,o+2,o+1,o+3,o+2)}
    const g=this.g=new T.BufferGeometry();g.setAttribute('position',this.ap=new T.BufferAttribute(this.p,3));g.setAttribute('sig',this.aq=new T.BufferAttribute(this.q,3));g.setAttribute('col',this.ac=new T.BufferAttribute(this.c,4));g.setAttribute('lado',new T.BufferAttribute(s,1));g.setIndex(ix);
    this.m=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:aditivo?T.AdditiveBlending:T.NormalBlending,uniforms:{w:{value:4}},
      vertexShader:`attribute vec3 sig;attribute vec4 col;attribute float lado;uniform float w;varying vec4 c;varying float l;
       void main(){vec4 a=projectionMatrix*viewMatrix*vec4(position,1.),b=projectionMatrix*viewMatrix*vec4(sig,1.);vec2 asp=vec2(1080.,1920.);vec2 d=(b.xy/b.w-a.xy/a.w)*asp;d=length(d)>.0001?normalize(d):vec2(1.,0.);vec2 n=vec2(-d.y,d.x);
       a.xy+=n*lado*w/asp*a.w;gl_Position=a;c=col;l=lado;}`,
      fragmentShader:`varying vec4 c;varying float l;void main(){float e=1.-l*l;gl_FragColor=vec4(c.rgb,c.a*e);}`}));
    this.m.frustumCulled=false;sc.add(this.m);this.f=Array.from({length:N},(_,i)=>azar(i*3.17+1))}
  // op:{t,vel,largo,camino,color(u,i)->[r,g,b,a],w,a,desde}
  pon({t,vel=.2,largo=.12,camino,color,w=4,a=1}){this.m.visible=a>.003;if(!this.m.visible)return;this.m.material.uniforms.w.value=w;const{N,K,p,q,c}=this;
    for(let i=0;i<N;i++){const h=((t*vel*(.8+.4*azar(i*7.7))+this.f[i])%1+1)%1*(1+largo);let ant=null;
      for(let k=0;k<K;k++){const u=h-largo*k/(K-1),v=cl(u),o=(i*K+k)*2;const P=camino(i,v);const S=k?ant:camino(i,cl(u+.004)===v?v-.004:v+.004);const inv=k===0&&cl(u+.004)===v;
        const C=color(v,i);const al=(u<0||u>1?0:1)*C[3]*a*(1-k/(K-1))*Math.min(1,k*2+.35);
        for(let z=0;z<2;z++){const j=(o+z)*3,y=(o+z)*4;p[j]=P[0];p[j+1]=P[1];p[j+2]=P[2];
          if(inv){q[j]=2*P[0]-S[0];q[j+1]=2*P[1]-S[1];q[j+2]=2*P[2]-S[2]}else{q[j]=S[0];q[j+1]=S[1];q[j+2]=S[2]}
          c[y]=C[0];c[y+1]=C[1];c[y+2]=C[2];c[y+3]=al}
        ant=P}}
    this.ap.needsUpdate=this.aq.needsUpdate=this.ac.needsUpdate=true}
}
export const azar=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
// Nubes: laminas suaves con ruido
export class Nubes{
  constructor(sc,N){this.N=N;this.g=new T.InstancedBufferGeometry();const b=new T.PlaneGeometry(1,1);this.g.index=b.index;this.g.attributes.position=b.attributes.position;this.g.attributes.uv=b.attributes.uv;
    this.a=new Float32Array(N*4);this.b=new Float32Array(N*4);this.g.setAttribute('ins',this.ia=new T.InstancedBufferAttribute(this.a,4));this.g.setAttribute('tin',this.ib=new T.InstancedBufferAttribute(this.b,4));this.g.instanceCount=N;
    this.m=new T.Mesh(this.g,new T.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:`attribute vec4 ins,tin;varying vec2 u;varying vec4 t;void main(){u=uv;t=tin;vec4 c=viewMatrix*vec4(ins.xyz,1.);c.xy+=position.xy*vec2(ins.w,ins.w*.62);gl_Position=projectionMatrix*c;}`,
      fragmentShader:`varying vec2 u;varying vec4 t;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      void main(){vec2 q=u-.5;float r=length(q)*2.;vec2 p=u*4.+t.w*37.;float f=n(p)*.5+n(p*2.1)*.28+n(p*4.3)*.15+n(p*9.)*.07;float d=smoothstep(.30,.78,f*1.15+.42-r*.85);gl_FragColor=vec4(t.rgb*(.72+.42*u.y+.2*(f-.5)),d*fract(t.w)*1.);}`}));
    this.m.frustumCulled=false;sc.add(this.m)}
  // lista de [x,y,z,tam,alpha,brillo]
  pon(l){this.m.visible=l.some(n=>n[4]>.004);for(let i=0;i<this.N;i++){const n=l[i]||[0,0,-99,0,0,1];this.a.set(n.slice(0,4),i*4);const b=n[5]??1;this.b.set([.80*b,.86*b,.93*b,i%23+Math.min(.98,n[4])],i*4)}this.ia.needsUpdate=this.ib.needsUpdate=true}
}
