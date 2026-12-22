import * as T from 'three';
import {mapa,Estelas,Nubes,Y,lerp,cl,ss,vent,azar} from '/src/mapa.js';
const W0=+(new URLSearchParams(location.search).get('w')||540);
T.ColorManagement.enabled=false;
const caja=document.getElementById('e');caja.style.transform=`scale(${W0/1080})`;
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.outputColorSpace=T.LinearSRGBColorSpace;R.setPixelRatio(1);R.setSize(W0,Math.round(W0*16/9),false);R.setClearColor(new T.Color(1-Math.exp(-.014*1.75),1-Math.exp(-.038*1.75),1-Math.exp(-.078*1.75)));caja.prepend(R.domElement);
const S=new T.Scene(),C=new T.PerspectiveCamera(28,9/16,.1,6000);
const {U,w:mundo,fino}=await mapa();S.add(mundo,fino);

// ---- cámara: [t, lon, lat, ancho en grados, inclinación, giro, relieve]
const K=[[0,19,6,294,0,0,2],[12.6,19,5,284,0,0,2],[16.5,19,4,281,0,0,2],[24.4,19,3,279,8,0,2],[26.2,15,2,250,20,0,2],[29.4,14,3,118,40,0,2.4],[34.6,12,3,104,52,-8,2.4],[41.6,11,3,100,54,-12,2.4],[43.4,8,1,150,38,-6,2.4],[45.9,17,2,286,4,0,2],[48.4,17,2,280,6,0,2],
[51.6,13,6,82,58,-16,2.4],[57.6,13,4,84,62,-20,2.4],[63.6,16,5,88,58,-16,2.4],[66.6,14,15,82,60,-18,2.4],[69.2,12,20,72,62,-22,2.4],[76,13,22,64,64,-12,2.4],[81.6,13,23,62,62,-4,2.4],[88.2,14,23,68,52,6,2.4],
[91,17,4,280,26,0,2],[92.8,-10,-6,220,20,0,2],[95.8,-69,-22,56,26,0,3],[100.2,-69,-23,44,36,0,3.4],[104,-69,-23,42,44,0,3.4],[106.4,-64,-18,41,54,10,3.8],[111.8,-64.5,-18.5,38,57,16,3.8],[114.2,-74,-26,50,34,0,3.4],[117.4,-74,-25,46,30,2,3.4],[121.4,-71.5,-23,30,42,14,3.4],[125.4,-70.5,-23,46,30,0,3.4],[127.6,-70.3,-19.2,22,40,10,2.6],[133.5,-70.2,-19,17.5,43,16,2.6],[134.9,0,8,215,14,4,2.4],
[136.4,97,36,106,14,0,2.6],[139.6,98,33,98,22,0,2.8],[143.6,96,31,88,38,-4,3.2],[146.2,14,20,84,20,0,2.2],[148.2,10,18,86,34,0,2.2],[151.4,-22,12,96,34,0,2.2],[155,-52,0,72,34,0,2.2],[157.6,-34,6,120,22,0,2.2],[160.6,-20,8,136,12,0,2.2],[163.6,14,6,284,6,0,2],[166.4,15,14,150,50,0,2.2],[169.5,14,19,112,60,0,2.4]];
const chan=[1,2,3,4,5,6].map(j=>K.map(k=>j===2?Y(k[2]):j===3?Math.log(k[3]):k[j])),ts=K.map(k=>k[0]);
const pend=chan.map(v=>{const n=v.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((v[i+1]-v[i])/(ts[i+1]-ts[i]));m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++){const a=d[i-1],b=d[i];m[i]=a*b<=0?0:(()=>{const h0=ts[i]-ts[i-1],h1=ts[i+1]-ts[i],w1=2*h1+h0,w2=h1+2*h0;return(w1+w2)/(w1/a+w2/b)})()}return m});
function cam(t){let i=0;while(i<ts.length-2&&t>ts[i+1])i++;const h=ts[i+1]-ts[i],x=cl((t-ts[i])/h);const r=chan.map((v,j)=>{const m=pend[j],x2=x*x,x3=x2*x;return(2*x3-3*x2+1)*v[i]+(x3-2*x2+x)*h*m[i]+(-2*x3+3*x2)*v[i+1]+(x3-x2)*h*m[i+1]});return{x:r[0],y:r[1],W:Math.exp(r[2]),inc:r[3]*Math.PI/180,az:r[4]*Math.PI/180,rel:r[5]}}

// ---- partículas
const celda=new Estelas(S,420,16),caida=new Estelas(S,260,14),vapor=new Estelas(S,260,10),lluvia=new Estelas(S,420,3),flujo=new Estelas(S,260,16),polvo=new Estelas(S,520,18),nubes=new Nubes(S,90);
const H=15,mix3=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const CAL=[1,.50,.16],PAL=[.86,.93,1],FRI=[.38,.68,1],SEC=[1,.62,.24];
const colCelda=u=>u<.3?mix3(CAL,PAL,ss(.05,.3,u)):u<.72?mix3(PAL,FRI,ss(.35,.7,u)):mix3(FRI,SEC,ss(.76,.97,u));
// tapa
const tapa=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{a:{value:0},t:{value:0}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'varying vec2 u;uniform float a,t;void main(){vec2 d=min(u,1.-u)*vec2(68.,17.);float e=min(d.x,d.y);float b=smoothstep(.35,.0,e);float s=.5+.5*sin((u.x*9.+u.y*3.-t*.5)*6.28);gl_FragColor=vec4(1.,.80,.52,a*(smoothstep(0.,2.,e)*.17+.03*s+b*.75));}'}));S.add(tapa);

// ---- rótulos: [texto, lon, lat, z, desde, hasta, clase, dx, dy, punto]
const L=[['Sáhara',8,24,0,5.4,16.4,'',0,-92],['Arabia',47,23,0,6.45,16.4,'',92,-64],['Sonora',-112,30,0,7.4,16.4,'',62,-66],['Kalahari',21,-24,0,10.15,16.4,'',0,74],['Atacama',-69.5,-23.5,0,10.85,16.4,'',0,86],['Australia',133,-25,0,11.8,16.4,'',-6,74],
['30° norte',-98,28,0,19.2,25,'s',34,-66],['30° sur',-98,-27,0,19.5,25,'s',34,66],['Ecuador',14,0,0,28,31.6,'g',0,0],
['Amazonía',-62,-4,0,46.05,49,'',0,-74],['Congo',22,0,0,46.95,49,'',0,-66],['Indonesia',114,-1,0,47.4,49,'',-10,-84],
['+10 km de altura',4,0,H,52,56.4,'',0,-62],['Sáhara',12,33,0,86.6,90,'g',0,-130],
['Atacama',-70.5,-23.5,0,95.4,99.8,'g',-200,0],['Amazonía',-62,-3,0,105.2,111.8,'',0,-30],['Atacama',-70.4,-23,0,107.4,111.9,'',-130,20],['Corriente de Humboldt',-80,-33,0,114.4,118,'',-90,0],
['Arica',-70.31,-18.48,0,126.3,134,'g',-150,-10,1],
['Gobi',104,42.5,0,134.9,143.9,'g',0,-96],['Himalaya',84,28.5,1.6,141.6,143.9,'',0,64],['Sáhara',10,34,0,144.8,149.2,'g',0,-70],['Amazonía',-62,-4,0,153.4,160.7,'',0,-100],['Sáhara',8,23,0,157.4,160.7,'',60,-96]];
const el=L.map(l=>{const d=document.createElement('div');d.className='l '+l[6];d.textContent=l[0];if(l[9]){const i=document.createElement('i');d._p=document.createElement('div');d._p.className='l';d._p.append(i);caja.append(d._p)}caja.append(d);return d});
const Q=[[100.3,103.9,'1. El aire que baja',''],[104.05,111.9,'2. Los Andes',''],[112.2,121.6,'3. El mar frío',''],[127.6,133.9,'Más de 14 años sin lluvia','Octubre de 1903 a enero de 1918']];
const qe=Q.map(q=>{const d=document.createElement('div');d.className='t';d.innerHTML=`<b>${q[2]}</b>${q[3]?`<span>${q[3]}</span>`:''}`;caja.append(d);return d});

// pie oriental de los Andes (longitud según latitud)
const PIE=[[-3,-77.5],[-8,-76],[-12,-71.8],[-15,-68.6],[-17,-65.4],[-20,-63.6],[-26,-65]];
const pie=la=>{for(let i=0;i<PIE.length-1;i++)if(la>=PIE[i+1][0])return lerp(PIE[i][1],PIE[i+1][1],cl((la-PIE[i][0])/(PIE[i+1][0]-PIE[i][0])));return -65};
const v3=new T.Vector3();
const FOC=[[6,23,30],[47,24,14],[-111,29,11],[21,-24,11],[-71,-22,14],[134,-25,20]],FT=[5.38,6.43,7.4,10.15,10.85,11.8];
window.cuadro=t=>{
  const c=cam(t),D=c.W/.5625/2/Math.tan(14*Math.PI/180),st=Math.sin(c.inc),ct=Math.cos(c.inc);
  C.position.set(c.x+Math.sin(c.az)*st*D,c.y-Math.cos(c.az)*st*D,ct*D);C.up.set(-Math.sin(c.az),Math.cos(c.az),0.0001);C.lookAt(c.x,c.y,0);C.near=D*.02;C.far=D*8;C.updateProjectionMatrix();C.updateMatrixWorld();
  U.rel.value=c.rel;U.cen.value.set(c.x,c.y,c.W*1.15);
  const f=c.W<95;fino.visible=f;mundo.visible=!f;if(f){fino.position.set(c.x,c.y,0);fino.scale.set(c.W*3.4,c.W*4.2,1);fino.updateMatrixWorld()}
  // capas
  const fin=ss(160.8,163,t);
  U.des.value=Math.max(ss(-.6,.5,t)*(1-ss(26,28.5,t)),ss(88.4,90,t)*(1-ss(92.6,94.5,t)),ss(94.6,96.4,t),0)*(t>134&&t<134?0:1);
  U.atenua.value=vent(t,5.1,12.9,.5,.8)*.8;
  U.hie.value=ss(-.6,.5,t)*(1-ss(4.8,5.6,t)*.6)*(1-ss(16,18,t));
  FOC.forEach((q,i)=>U.foco.value[i].set(q[0],q[1],q[2],vent(t,FT[i]-.05,13.4,.35,.8)));
  U.foco.value[6].set(t<92?12:104,t<92?23:42,t<92?34:24,t<92?ss(86.2,88.2,t)*(1-ss(89,90,t)):vent(t,134.8,144.2,.6,.8)*.8);
  const bn=Math.max(vent(t,17.6,26,.7,1),vent(t,88.8,93.6,.8,1),vent(t,137.4,143.4,.5,1)*.8,fin*.75),bs=Math.max(vent(t,18.2,26,.7,1),vent(t,90.3,93.6,.7,1),vent(t,100.5,104.2,.6,.6)*.7,fin*.75);U.cin.value.set(bn,bs);
  U.ecu.value=vent(t,27.6,38,1.6,3)*(.85+.15*Math.sin(t*2.2));
  U.ver.value=Math.max(vent(t,43.1,51.5,1.6,1.8),0);
  U.verfoco.value.set(-61,-5,20,Math.max(vent(t,104.8,112.2,.8,.8)*.8,ss(154,157,t)*(1-ss(162.5,164,t))*1));
  U.frio.value=vent(t,113.2,125.6,1.2,1.2);
  // vapor que sube del ecuador
  vapor.pon({t,vel:.26,largo:.22,w:5,a:vent(t,31.4,43.5,1.6,1.5)*.85,camino:(i,u)=>[-32+azar(i)*92+Math.sin(u*5+i)*.8,(azar(i+90)-.5)*15,u*H*.8*(.7+.5*azar(i+5))],color:u=>{const k=ss(.25,.8,u)*ss(36.6,38.6,t);const q=mix3(CAL,FRI,k);return[...q,ss(0,.15,u)*(1-ss(.75,1,u))*.8]}});
  // lluvia: ecuador o ladera de los Andes
  const an=t>100,ll=an?vent(t,109.2,112.3,.7,.6):vent(t,40.4,47,1,1.4);
  lluvia.pon({t,vel:an?1.1:.9,largo:an?.16:.24,w:an?2.6:2.6,a:ll,camino:an?(i,u)=>{const la=-7-azar(i+3)*16,lo=pie(la)-.6+azar(i)*4.2;return[lo,Y(la),lerp(4.4,.5,u)]}:(i,u)=>[-32+azar(i)*92,(azar(i+3)-.5)*14,lerp(H*.62,0,u)],color:u=>[.50,.76,1,.9*(1-ss(.9,1,u))]});
  // nubes
  const N=[];const ce=vent(t,37.4,46.6,2,1.4);
  if(ce>0)for(let i=0;i<60;i++){const z=H*(.60+.16*azar(i+4)),k=ss(0,1,cl(ce*1.6-azar(i+9)*.6));N.push([-35+azar(i)*98+t*.12,(azar(i+2)-.5)*13,z,(9+azar(i+7)*9)*(.6+.4*k),.72*k,.95])}
  const nt=vent(t,79.8,87,.8,1.2);if(nt>0)for(let i=0;i<30;i++){const c1=((t-80)*.23+azar(i+20))%1,z=lerp(.6,4.4,ss(0,.6,c1));N.push([-14+azar(i)*56,Y(20+azar(i+2)*9),z,lerp(2.5,6.5,ss(0,.6,c1)),nt*.62*ss(0,.2,c1)*(1-ss(.55,.95,c1)),1])}
  const nb=vent(t,120.6,125.8,1.4,1.2);if(nb>0)for(let i=0;i<88;i++){const la=-14.5-azar(i)*19;N.push([lerp(-70.9,-81,ss(-20,-4,la))-Math.pow(azar(i+3),1.5)*3.4+Math.sin(t*.3+i)*.2,Y(la),.25+.3*azar(i+8),1.6+azar(i+5)*2.4,nb*(.25+.3*azar(i+11)),1.02])}
  const nd=vent(t,106.8,112.3,1.2,.7);if(nd>0)for(let i=0;i<56;i++){const la=-6.5-azar(i)*16.5;N.push([pie(la)+.2+azar(i+3)*3.6,Y(la),4.2+azar(i+8)*.7,3+azar(i+5)*3,nd*.6,.9])}
  N.sort((a,b)=>b[1]-a[1]);nubes.pon(N);
  // celdas de aire
  const g1=vent(t,48.9,71.5,1,1.6),g2=vent(t,88.6,93.4,1.2,1),g3=ss(164,165.6,t);
  const cor=t<75?ss(59.7,62.8,t):1,ancho=g1>0&&t<75?0:1;
  const lim=t<75?(t<51.4?lerp(.2,.3,ss(49,51.2,t)):t<57.8?lerp(.3,.62,ss(51.6,57.6,t)):t<67.6?lerp(.62,.76,ss(62,66.5,t)):lerp(.76,1.02,ss(67.7,69.6,t))):1.1;
  celda.pon({t,vel:t<75?.13:.2,largo:.2,w:t<75?5.6:3.4,a:Math.max(g1*.95,g2*.7,g3*.85),camino:(i,u)=>{const s=i%2?1:-1,hh=(ancho?H*1.25:H)*(.86+.24*azar(i+1));const la=2.5*(azar(i+6)-.5)*2+s*28*ss(.2,.8,u);const lo=(ancho?-135+azar(i)*300:-22+azar(i)*62)+cor*20*Math.pow(ss(.25,.85,u),1.6);return[lo,Y(la),hh*ss(0,.32,u)*(1-ss(.72,1,u))+.3]},
    color:(u,i)=>{const s=i%2;let a=ss(0,.06,u)*(1-ss(lim-.05,lim,u));if(t<75&&u>.34)a*=s?ss(54.6,55.8,t):ss(56,57,t);return[...colCelda(u),a*.8]}});
  // aire que baja: Sáhara / Atacama
  const at=t>95;const qa=at?vent(t,100.2,104.6,.7,.8):vent(t,67.9,88.6,1.2,1.4)*lerp(1,.6,ss(81.5,83,t));
  caida.pon({t,vel:at?.42:.24,largo:.2,w:5.2,a:qa*.95,camino:at?(i,u)=>[-69.4+(azar(i)-.5)*6*lerp(1.5,.8,u),Y(-23.5)+(azar(i+4)-.5)*13*lerp(1.3,.9,u),lerp(11,.9,u)]:(i,u)=>{const k=lerp(1.35,.82,ss(0,1,u));const zb=lerp(.4,5.2,ss(81.7,82.8,t));return[13+(azar(i)-.5)*54*k,Y(24)+(azar(i+4)-.5)*13*k,lerp(H*1.15,zb,1-Math.pow(1-u,1.5))]},color:u=>[...mix3(FRI,SEC,ss(.3,.85,u)),ss(0,.12,u)*(1-ss(.93,1,u))*.8]});
  const ta=vent(t,81.8,88.8,.8,.8);tapa.visible=ta>0;tapa.material.uniforms.a.value=ta;tapa.material.uniforms.t.value=t;tapa.position.set(14,Y(24.5),5.1+Math.sin(t*1.3)*.08);tapa.scale.set(66,17.5,1);
  // humedad del Amazonas contra los Andes / Humboldt / humedad que no llega al Gobi / viento
  let fl={t,a:0,camino:()=>[0,0,-50],color:()=>[0,0,0,0]};
  if(t>=24&&t<29)fl={t,vel:.16,largo:.16,w:4,a:vent(t,24.5,28.4,.8,1.2)*.75,camino:(i,u)=>{const la=(azar(i)-.5)*110;const s=Math.abs(la)<30?-1:1;return[-150+azar(i+2)*330+s*u*46,Y(la)+Math.sin(u*4+i)*2.4,5]},color:u=>[.80,.90,1,Math.sin(u*Math.PI)*.7]};
  if(t>=104&&t<112.6)fl={t,vel:.24,largo:.2,w:5.4,a:vent(t,105.4,112.4,.9,.7),camino:(i,u)=>{const l0=-1-azar(i)*15,k=ss(0,1,u),lf=l0-7,la=l0-7*k,tope=pie(lf)-.4;return[lerp(-47-azar(i+4)*4,tope,u),Y(la),.7+3.1*ss(.66,1,u)+azar(i+9)*.5]},color:u=>[.30,.92,.78,ss(0,.12,u)*(1-ss(.9,1,u))*.85]};
  if(t>=112.6&&t<126.5)fl={t,vel:.12,largo:.13,w:4,a:vent(t,113.4,125.8,1.2,1.2),camino:(i,u)=>{const la=lerp(-50,-5,u);let co=lerp(-71.3,-81,ss(-20,-4,la));co=lerp(co,-75,ss(-30,-46,la));return[co-1-Math.pow(azar(i),1.3)*7*(.75+.5*Math.sin(la*.12+1))+Math.sin(u*14+i*2)*.35,Y(la),.25]},color:(u,i)=>[.42,.70,.88,ss(0,.1,u)*(1-ss(.8,1,u))*(.25+.35*azar(i+6))]};
  if(t>=134&&t<146)fl={t,vel:.2,largo:.17,w:5.2,a:vent(t,140,144.6,.7,.8),camino:(i,u)=>i%3?[lerp(70+azar(i)*26,76+azar(i)*22,u),Y(lerp(6,27.6-cl((lerp(76,98,azar(i))-80)/18)*.8,u)),.6+1.5*ss(.8,1,u)]:[lerp(146,118-azar(i+1)*6,u),Y(24+azar(i)*18+u*4),.8],color:(u,i)=>[.30,.88,.86,ss(0,.12,u)*(1-(i%3?ss(.92,1,u):ss(.45,1,u)))*.85]};
  flujo.pon(fl);
  const fr=lerp(0,1.05,ss(147.4,154.2,t));
  polvo.pon({t,vel:.085,largo:.12,w:4.6,a:vent(t,147.2,162.2,.8,1.4)*.8,camino:(i,u)=>{const e=(azar(i)-.5),lo=lerp(4+azar(i+2)*26,-66+azar(i+3)*13,u),la=lerp(20,-3.5,ss(.22,1,u))+e*lerp(13,15,u)+Math.sin(u*9+i)*.9;return[lo,Y(la),.4+2.6*Math.sin(Math.PI*cl(u*1.05))]},color:(u,i)=>{const q=mix3([1,.66,.32],[1,.84,.58],azar(i+4));return[...q,ss(0,.08,u)*(1-ss(.93,1,u))*(1-ss(fr-.06,fr,u))*.62]}});
  U.luz.value=ss(-.3,.35,t)*(1-ss(168.2,169,t));
  R.render(S,C);
  // rótulos
  L.forEach((l,i)=>{const o=vent(t,l[4],l[5],.35,.4),d=el[i];d.style.opacity=o;if(d._p)d._p.style.opacity=o;if(o<=0)return;v3.set(l[1],Y(l[2]),l[3]).project(C);const x=(v3.x+1)*540,y=(1-v3.y)*960;if(d._p)d._p.style.transform=`translate(${x-6.5}px,${y-6.5}px)`;d.style.transform=`translate(${x+l[7]}px,${y+l[8]+(1-ss(l[4],l[4]+.45,t))*14}px) translate(-50%,-50%)`});
  Q.forEach((q,i)=>{const o=vent(t,q[0],q[1],.4,.4);qe[i].style.opacity=o;qe[i].style.transform=`translateY(${(1-ss(q[0],q[0]+.5,t))*18}px)`});
};
await document.fonts.load('700 40px Archivo');await document.fonts.ready;window.cuadro(1);window.listo=true;
