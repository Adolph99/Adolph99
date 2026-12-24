// Ilustración original en SVG: retrato anime casi monocromo. node dibujo.js [salida.png] [escala]
const fs=require('fs'),path=require('path');
const W=1080,H=1350,INK='#14171b';
let seed=7;const R=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const rr=(a,b)=>a+(b-a)*R();
// ---- geometría ----
function spline(P,n=14){const o=[];const g=i=>P[Math.max(0,Math.min(P.length-1,i))];
  for(let i=0;i<P.length-1;i++)for(let k=0;k<n;k++){const t=k/n,a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);
    o.push([0,1].map(j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t)))}
  o.push(P[P.length-1]);return o}
const f=v=>v.toFixed(1);
const poly=(p,z=true)=>'M'+p.map(q=>f(q[0])+' '+f(q[1])).join('L')+(z?'Z':'');
const nrm=(S,i)=>{const a=S[Math.max(0,i-1)],b=S[Math.min(S.length-1,i+1)];const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return[-dy/l,dx/l]};
const lerpW=(w,t)=>{const x=t*(w.length-1),i=Math.min(w.length-2,Math.floor(x)),u=x-i,s=u*u*(3-2*u);return w[i]+(w[i+1]-w[i])*s};
function ribbon(P,w,off=()=>0){const S=spline(P),n=S.length-1,A=[],B=[];
  S.forEach((p,i)=>{const t=i/n,[nx,ny]=nrm(S,i),h=lerpW(w,t)/2,o=off(t);A.push([p[0]+nx*(o+h),p[1]+ny*(o+h)]);B.push([p[0]+nx*(o-h),p[1]+ny*(o-h)])});
  return {A,B,d:poly(A.concat(B.reverse()))}}
// trazo de tinta con grosor variable
const ink=(P,w=3,o={})=>`<path d="${ribbon(P,o.w||[.4,w,w*.9,.3]).d}" fill="${o.c||INK}" ${o.x||''}/>`;
const sub=(P,t0,t1)=>{const S=spline(P),n=S.length-1;return S.slice(Math.round(t0*n),Math.round(t1*n)+1)};
function sliver(P,w,t0,t1,off,sw,fill){const S=spline(P),n=S.length-1,a=Math.round(t0*n),b=Math.round(t1*n);const A=[],B=[];
  for(let i=a;i<=b;i++){const u=(i-a)/(b-a),[nx,ny]=nrm(S,i),W0=lerpW(w,i/n),h=sw*Math.pow(Math.sin(Math.PI*u),1.3)/2,o=off*W0;
    A.push([S[i][0]+nx*(o+h),S[i][1]+ny*(o+h)]);B.push([S[i][0]+nx*(o-h),S[i][1]+ny*(o-h)])}
  return `<path d="${poly(A.concat(B.reverse()))}" fill="${fill}"/>`}
let id=0;
// mechón: relleno, sombra lateral, reflejos en punta, hebras y contorno
function lock(P,w,o={}){const r=ribbon(P,w),c='k'+(++id),g=o.g||'pelo';let s=`<clipPath id="${c}"><path d="${r.d}"/></clipPath><path d="${r.d}" fill="url(#${g})"/><g clip-path="url(#${c})">`;
  const side=o.side??1;s+=`<path d="${ribbon(P,w.map(v=>v*.5),t=>side*lerpW(w,t)*.36).d}" fill="#0c1a20" opacity="${o.sh??.38}"/>`;
  if(o.hl){const [a,b]=o.hl,m=Math.max(3,Math.round(Math.max(...w)/17));for(let i=0;i<m;i++){const q=(i+.5)/m-.5,k=Math.cos(q*2.6);
      const c0=(a+b)/2+rr(-.03,.03),h=(b-a)/2*(.45+.75*k)*rr(.55,1.1);
      s+=sliver(P,w,Math.max(0,c0-h),Math.min(1,c0+h*rr(.7,1.3)),q*.84,rr(11,19)*Math.min(1,Math.max(...w)/52),o.hc||'url(#brillo)')}}
  for(let i=0;i<(o.n??3);i++){const q=rr(-.4,.4),a=rr(.12,.4);s+=sliver(P,w,a,Math.min(1,a+rr(.35,.6)),q,rr(1.4,2.6),'#0b1013')}
  s+=`</g>`;const e=o.e||2.4;
  s+=`<path d="${poly(r.A,false)}M${poly(r.B,false).slice(1)}" fill="none" stroke="${INK}" stroke-width="${e}" stroke-linejoin="round" stroke-linecap="round"/>`;
  return s}
const hair1=(P,w=2.2)=>ink(P,w,{w:[.8,w,w*.8,.2],c:'#1b2529'});
// ---- ojos ----
function eye(cx,cy,m){// m=1 ojo de la derecha de la imagen
  const X=x=>cx+m*x,p=(a)=>a.map(([x,y])=>[X(x),cy+y]);let s='';
  const up=p([[-55,10],[-44,-16],[-14,-38],[22,-40],[52,-22],[66,6]]),lo=p([[66,4],[54,33],[22,51],[-14,50],[-42,34],[-57,8]]);
  const shape=poly(spline(up).concat(spline(lo)));const c='o'+(++id);
  s+=`<clipPath id="${c}"><path d="${shape}"/></clipPath><path d="${shape}" fill="#fdfdfe"/><g clip-path="url(#${c})">`;
  const ix=cx+GAZE[0],iy=cy+2+GAZE[1];
  s+=`<ellipse cx="${ix}" cy="${iy}" rx="43" ry="52" fill="url(#iris)" stroke="${INK}" stroke-width="5"/>`;
  s+=`<ellipse cx="${ix}" cy="${iy+4}" rx="35" ry="43" fill="none" stroke="#1c2226" stroke-width="1.4" opacity=".55"/>`;
  for(let i=0;i<30;i++){const a=(i/30)*Math.PI*2,l=rr(.6,.78),L=.92;const co=Math.cos(a),si=Math.sin(a);const low=si>-.1;
    s+=`<path d="M${f(ix+co*38*l)} ${f(iy+si*47*l)}L${f(ix+co*39*L)} ${f(iy+si*48*L)}" stroke="${low?'#20282d':'#07090b'}" stroke-width="${f(rr(1.2,3))}" opacity="${low?.75:.5}" stroke-linecap="round"/>`}
  s+=`<ellipse cx="${ix}" cy="${iy+2}" rx="18" ry="23" fill="#07090b"/>`;
  s+=`<path d="M${ix-34} ${iy+16}Q${ix} ${iy+62} ${ix+34} ${iy+16}Q${ix} ${iy+40} ${ix-34} ${iy+16}Z" fill="#f4f7f9" opacity=".5"/>`;
  s+=`<path d="${shape}" fill="none" stroke="#6c7480" stroke-width="0"/>`;
  s+=`<path d="${ribbon(up,[10,34,42,40,30,10],()=>0).d}" fill="#29313a" opacity=".42" transform="translate(0 8)"/>`;
  // brillos (misma dirección de luz en los dos ojos)
  s+=`<path d="M${ix+4} ${iy-40}C${ix+22} ${iy-48} ${ix+38} ${iy-32} ${ix+35} ${iy-12}C${ix+30} ${iy-2} ${ix+18} ${iy-4} ${ix+10} ${iy-14}C${ix+2} ${iy-22} ${ix-4} ${iy-32} ${ix+4} ${iy-40}Z" fill="#fff"/>`;
  s+=`<ellipse cx="${ix-22}" cy="${iy+25}" rx="8" ry="10" fill="#fff" transform="rotate(24 ${ix-22} ${iy+25})"/><circle cx="${ix-24}" cy="${iy-14}" r="4" fill="#fff" opacity=".9"/><circle cx="${ix+20}" cy="${iy+32}" r="3.4" fill="#fff" opacity=".85"/>`;
  s+=`</g>`;
  // pestaña superior
  s+=ink(p([[-57,8],[-46,-17],[-14,-42],[24,-45],[56,-26],[76,8]]),0,{w:[1,7,13,16,16,4]});
  [[[56,-28],[72,-34],[88,-46]],[[62,-16],[80,-19],[96,-28]],[[68,-4],[84,-3],[98,-8]],[[40,-42],[52,-54],[62,-68]],[[18,-50],[24,-62],[30,-73]],[[-8,-48],[-9,-58],[-7,-67]],[[-30,-36],[-37,-46],[-40,-53]]].forEach((q,i)=>s+=ink(p(q),0,{w:[i<3?9:6,i<3?5:3.4,.2]}));
  // pliegue del párpado
  s+=ink(p([[-44,-42],[-18,-62],[22,-67],[56,-50]]),2.4,{c:'#3b4148'});
  // pestañas de abajo
  s+=ink(p([[70,8],[56,37],[28,54],[2,56]]),0,{w:[3.6,3.4,2.2,.3]});
  [[[62,30],[72,38],[79,41]],[[52,41],[60,51],[66,55]],[[38,50],[43,61],[47,65]],[[22,55],[24,64],[26,68]]].forEach(q=>s+=ink(p(q),0,{w:[2.6,1.8,.2]}));
  s+=ink(p([[-34,45],[-22,54],[-10,57]]),1.4,{c:'#555c64'});
  return s}
const GAZE=[5,1];
// ================= FONDO =================
let bg=`<rect width="${W}" height="${H}" fill="url(#noche)"/><g filter="url(#b26)">`;
[[0,0,190,1350,'#1b282d'],[210,120,120,900,'#34444a'],[850,0,230,1350,'#202b30'],[760,240,110,800,'#4a5558']].forEach(([x,y,w,h,c])=>bg+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`);
bg+=`<rect x="0" y="1010" width="1080" height="340" fill="#56666c"/><path d="M0 0H1080V150Q540 330 0 170Z" fill="#c9b7b5" opacity=".34"/></g><g filter="url(#b9)">`;
[[70,330,46,'#e9d9d3',.7],[165,470,30,'#dfe8ea',.5],[40,610,34,'#a9c2c9',.5],[985,300,54,'#ead6cf',.66],[900,455,28,'#e4ecee',.55],[1030,560,40,'#a9c2c9',.5],[930,690,34,'#f0dfd8',.5],[140,760,40,'#e8d9d4',.42],[860,190,24,'#dfe8ea',.5],[210,200,26,'#eadbd6',.45],[1010,860,32,'#dfe8ea',.4],[60,920,26,'#dfe8ea',.4]].forEach(([x,y,r,c,o])=>bg+=`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" opacity="${o}"/><circle cx="${x}" cy="${y}" r="${r-3}" fill="none" stroke="#fff" stroke-width="4" opacity="${o*.5}"/>`);
bg+='</g>';
// ================= PELO DE ATRÁS =================
let back='';
const bk=[[[560,300],[380,390],[290,600],[270,820],[212,985],[250,1070]],[[560,300],[720,390],[800,600],[815,820],[880,990],[838,1080]]];
back+=`<path d="${poly(spline([[540,220],[400,258],[306,400],[276,600],[262,800],[236,960],[300,1060],[540,1080],[790,1060],[850,960],[822,800],[806,600],[776,400],[680,258],[540,220]]))}" fill="url(#peloAtras)" stroke="${INK}" stroke-width="2.4"/>`;
back+=lock(bk[0],[40,120,120,110,70,0],{hl:[.5,.68],side:-1,n:6})+lock(bk[1],[40,120,120,110,70,0],{hl:[.5,.68],n:6});
back+=lock([[330,560],[275,740],[232,880],[166,960],[120,948]],[60,64,48,26,0],{hl:[.38,.58],side:-1})+lock([[752,560],[812,740],[846,880],[916,962],[968,940]],[60,64,50,26,0],{hl:[.38,.58]});
back+=lock([[380,760],[330,900],[318,1010],[366,1090]],[70,76,50,0],{hl:[.25,.5],side:-1})+lock([[704,760],[752,900],[770,1010],[722,1096]],[70,76,50,0],{hl:[.25,.5]});
// ================= CUELLO Y CARA =================
const faceP=[[358,520],[356,620],[366,702],[394,772],[446,836],[502,878],[540,890],[578,878],[634,836],[686,772],[714,702],[724,620],[722,520],[680,400],[540,360],[400,400],[358,520]];
const faceD=poly(spline(faceP));
let neck=`<path d="M470 820L462 1000H626L612 820Z" fill="#c4c9d2" stroke="${INK}" stroke-width="2.6"/><path d="M466 800L464 880Q540 962 624 872L614 800Z" fill="#12191e"/>`;
// bangs (definidos antes para poder proyectar su sombra)
const RT=[602,282];
const bangs=[
 [[[RT[0]-8,280],[470,322],[384,452],[352,590],[362,690],[338,782]],[24,86,84,58,34,0],{hl:[.27,.46],side:-1,n:4}],
 [[[RT[0]-4,282],[492,342],[418,470],[392,580],[404,646]],[20,70,58,27,0],{hl:[.3,.52],side:-1}],
 [[[RT[0]-2,284],[526,350],[470,470],[452,560],[466,612]],[18,64,52,22,0],{hl:[.32,.56],side:-1}],
 [[[RT[0],286],[560,360],[520,480],[506,580],[524,668]],[16,58,52,24,0],{hl:[.3,.54],side:-1}],
 [[[RT[0]+2,286],[592,370],[570,480],[560,560],[572,622]],[14,48,42,18,0],{hl:[.34,.6],side:1}],
 [[[RT[0]+4,284],[640,360],[634,470],[620,550],[604,606]],[14,56,50,24,0],{hl:[.32,.58]}],
 [[[RT[0]+6,282],[684,356],[690,470],[676,556],[654,614]],[16,64,54,26,0],{hl:[.3,.54]}],
 [[[RT[0]+3,284],[596,380],[588,470],[584,530],[574,574]],[12,40,38,20,0],{hl:[.42,.66],n:2}],
 [[[RT[0]+10,280],[718,340],[744,470],[728,590],[732,690],[762,790]],[20,80,80,56,34,0],{hl:[.28,.48],n:4}],
];
let face=`<clipPath id="cara"><path d="${faceD}"/></clipPath><path d="${faceD}" fill="#f7f5f6"/><g clip-path="url(#cara)">`;
face+=`<path d="M340 700Q372 800 470 862L540 900L340 900Z" fill="#cdd0d8" opacity=".75"/><path d="M345 340H735V566Q640 528 540 552Q440 528 345 580Z" fill="#cdd0d8"/>`;
face+=bangs.map(b=>`<path d="${ribbon(b[0],b[1]).d}" transform="translate(-7 24)" fill="#c6cad3"/>`).join('');
face+=`<rect x="350" y="640" width="380" height="150" fill="url(#rubor)"/>`;
for(const [x0,x1,y] of [[384,452,742],[628,698,742]])for(let x=x0;x<=x1;x+=8.5){const h=rr(20,38);face+=`<path d="M${f(x+4)} ${f(y-h/2+rr(-4,4))}L${f(x-4)} ${f(y+h/2)}" stroke="#8e8790" stroke-width="1.5" opacity=".45" stroke-linecap="round"/>`}
for(let x=522;x<562;x+=7)face+=`<path d="M${x+2} ${f(722+rr(-3,3))}L${x-2} ${f(738+rr(-3,3))}" stroke="#8e8790" stroke-width="1.2" opacity=".5"/>`;
face+='</g>';
face+=`<path d="${poly(spline(faceP.slice(0,13)),false)}" fill="none" stroke="${INK}" stroke-width="2.8"/>`+ink([[470,858],[506,881],[540,891],[574,881],[610,858]],0,{w:[1,5,7,5,1]});
face+=eye(442,664,-1)+eye(638,664,1);
// nariz y boca
face+=ink([[545,752],[538,766],[541,775]],0,{w:[.6,4,1]})+`<path d="M541 776L552 780L543 785Z" fill="#c3c6cf"/>`;
face+=`<path d="${poly(spline([[518,813],[530,817],[542,815],[554,817],[566,812]]).concat(spline([[566,812],[554,825],[542,829],[529,825],[518,813]])))}" fill="#b9a4ab"/>`;
face+=ink([[507,807],[522,815],[541,814],[560,815],[577,806]],0,{w:[4.2,2.6,2,2.6,4.2]})+ink([[524,826],[541,831],[558,826]],1.8,{c:'#59616a'})+ink([[528,846],[542,849],[554,846]],2,{c:'#9a9ea6'});
// cejas
const brows=ink([[386,590],[420,570],[462,566],[492,576]],0,{w:[1,6,8,4],c:'#22292d'})+ink([[588,576],[618,566],[660,570],[696,590]],0,{w:[4,8,6,1],c:'#22292d'});
// ================= PELO DE DELANTE =================
let front=`<path d="${poly(spline([[352,560],[322,470],[340,360],[420,262],[540,222],[668,252],[752,350],[770,470],[738,560],[716,500],[660,486],[602,470],[530,478],[430,490],[352,560]],10))}" fill="url(#pelo)" stroke="${INK}" stroke-width="2.4"/>`;
const order=[7,4,3,5,2,6,1,0,8];front+=order.map(i=>lock(...bangs[i])).join('');
// coronilla: mechones que suben desde la raya
front+=lock([[604,254],[520,246],[410,292],[330,404],[300,560],[286,700],[250,820]],[0,42,66,72,60,40,0],{hl:[.36,.54],side:-1,n:5});
front+=lock([[600,254],[672,260],[738,316],[784,430],[800,570],[806,710],[846,830]],[0,38,60,66,56,38,0],{hl:[.36,.54],n:5});
front+=ink([[602,296],[602,276],[600,254],[592,234]],0,{w:[1,4,6,.5]});
// hebras sueltas
[[[560,240],[470,214],[372,250],[296,352]],[[620,246],[720,232],[800,320],[836,440]],[[330,640],[300,760],[322,860],[296,930]],[[770,640],[796,770],[776,860],[812,930]],[[300,420],[232,500],[206,620],[160,680]],[[790,470],[860,560],[880,660],[934,706]]].forEach(p=>front+=hair1(p,2.4));
// horquilla de estrella, único toque de color
const star=(x,y,r,rot,fill,st)=>{const p=[];for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5+rot,q=i%2?r*.5:r;p.push([x+Math.cos(a)*q,y+Math.sin(a)*q])}return `<path d="${poly(p)}" fill="${fill}" stroke="${INK}" stroke-width="${st}" stroke-linejoin="round"/>`};
front+=ink([[690,500],[728,487],[766,478]],0,{w:[8,9,8]})+ink([[692,499],[728,487],[764,479]],0,{w:[3.5,4.5,3.5],c:'#f5dc1e'})+star(724,488,32,.22,'#f5dc1e',3)+`<path d="M708 474L722 462L727 476Z" fill="#fffbd0"/>`+'';
// ================= ROPA =================
let cloth='';
const coat=[[60,1350],[92,1220],[170,1130],[300,1072],[400,1040],[690,1040],[790,1072],[916,1130],[992,1220],[1026,1350]];
cloth+=`<path d="${poly(spline(coat))}" fill="url(#abrigo)" stroke="${INK}" stroke-width="3"/>`;
cloth+=`<path d="M60 1350Q90 1200 180 1130Q150 1230 168 1350Z" fill="#16242a" opacity=".6"/><path d="M850 1350Q880 1230 930 1140Q1006 1210 1026 1350Z" fill="#16242a" opacity=".6"/>`;
[[[206,1350],[212,1270],[240,1200]],[[878,1350],[868,1270],[842,1200]],[[130,1300],[160,1252],[172,1206]],[[952,1300],[930,1250],[916,1210]]].forEach(p=>cloth+=ink(p,3));
cloth+=`<path d="M318 1070L236 1130L288 1226L256 1256L404 1350H520L470 1150Z" fill="#5a6c74" stroke="${INK}" stroke-width="2.8" stroke-linejoin="round"/><path d="M790 1070L862 1130L812 1226L842 1256L716 1350H560L640 1150Z" fill="#5a6c74" stroke="${INK}" stroke-width="2.8" stroke-linejoin="round"/><path d="M340 1110L300 1150L420 1300L470 1350H520L470 1150Z" fill="#33464e" opacity=".75"/><path d="M770 1110L800 1160L740 1260L716 1350H640L700 1150Z" fill="#33464e" opacity=".75"/>`;
cloth+=ink([[288,1226],[330,1210],[372,1204]],2.6)+ink([[812,1226],[784,1210],[756,1204]],2.6);
// bufanda
const sc=(pts,fill='#f6f5f7')=>`<path d="${poly(spline(pts))}" fill="${fill}" stroke="${INK}" stroke-width="2.8" stroke-linejoin="round"/>`;
const tail=[[586,1080],[690,1090],[716,1180],[742,1270],[752,1370],[574,1370],[566,1260],[560,1160],[586,1080]];
cloth+=sc(tail)+`<clipPath id="cola"><path d="${poly(spline(tail))}"/></clipPath><g clip-path="url(#cola)"><path d="M588 1100Q640 1150 716 1136L722 1180Q640 1200 562 1160Z" fill="#c9ccd5"/><path d="M566 1200Q590 1280 584 1370H606Q612 1270 588 1190Z" fill="#c9ccd5"/></g>`;
[[[626,1130],[640,1230],[640,1360]],[[668,1130],[694,1240],[700,1360]],[[606,1170],[612,1230],[610,1290]]].forEach(p=>cloth+=ink(p,2.4));
const loop2=[[288,1040],[320,1000],[430,1020],[560,1046],[690,1016],[778,990],[806,1036],[770,1108],[676,1158],[560,1174],[430,1156],[330,1110],[288,1040]];
cloth+=sc(loop2)+`<path d="${poly(spline([[290,1050],[380,1092],[520,1118],[660,1100],[804,1040],[770,1108],[676,1158],[560,1174],[430,1156],[330,1110],[290,1050]]))}" fill="#cbced7"/>`;
[[[330,1050],[420,1096],[520,1112]],[[352,1108],[440,1136],[530,1142]],[[780,1036],[700,1086],[610,1106]],[[748,1100],[680,1130],[600,1142]],[[470,1062],[540,1084],[610,1076]]].forEach(p=>cloth+=ink(p,2.8));
const loop1=[[322,968],[348,916],[404,908],[470,936],[545,950],[620,932],[684,902],[738,908],[766,960],[740,1022],[650,1062],[545,1074],[430,1062],[344,1022],[322,968]];
cloth+=sc(loop1)+`<path d="${poly(spline([[404,908],[470,936],[545,950],[620,932],[684,902],[660,950],[600,980],[545,988],[486,980],[430,952],[404,908]]))}" fill="#b9bdc9"/><path d="${poly(spline([[324,980],[420,1030],[545,1046],[670,1028],[764,970],[740,1022],[650,1062],[545,1074],[430,1062],[344,1022],[324,980]]))}" fill="#cfd2da"/>`;
[[[404,908],[440,958],[500,984],[552,988]],[[684,902],[656,950],[600,980],[540,988]],[[350,950],[410,1000],[490,1020]],[[742,944],[690,1000],[610,1020]],[[372,924],[410,972],[452,996]],[[720,926],[684,972],[640,996]],[[440,1040],[520,1054],[590,1050]]].forEach(p=>cloth+=ink(p,2.8));
// mechones por delante de la bufanda
let over=lock([[336,600],[296,800],[330,920],[306,1020],[258,1086]],[0,58,50,30,0],{hl:[.42,.62],side:-1})+lock([[752,600],[796,800],[766,930],[792,1030],[848,1092]],[0,58,48,28,0],{hl:[.42,.62]})
 +lock([[352,620],[350,790],[388,890],[372,960]],[0,32,20,0],{hl:[.4,.66],n:1,side:-1})+lock([[730,620],[738,800],[704,900],[728,968]],[0,32,20,0],{hl:[.4,.66],n:1});
// ================= NIEVE Y TEXTO =================
let snow='';for(let i=0;i<64;i++){const x=rr(0,W),y=rr(0,H),big=R()<.16,r=big?rr(9,19):rr(2,5.5);if(x>330&&x<760&&y>240&&y<1190)continue;snow+=`<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="#fff" opacity="${f(big?rr(.35,.6):rr(.6,.95))}" ${big?'filter="url(#b5)"':r>4?'filter="url(#b1)"':''}/>`}
const txt=process.env.TEXTO==='0'?'':`<g font-family="Liberation Sans" letter-spacing="-5.5" fill="#fff" font-size="70"><text x="56" y="1226">quédate</text><text x="112" y="1280">un rato</text></g><text x="196" y="1318" font-family="Mrs Saint Delafield" font-size="120" fill="#f5dc1e" stroke="#f5dc1e" stroke-width="1">más</text>`;
const grad=(i,st,x='x1="0" y1="230" x2="0" y2="1090"')=>`<linearGradient id="${i}" gradientUnits="userSpaceOnUse" ${x}>${st.map(([o,c,a])=>`<stop offset="${o}" stop-color="${c}" stop-opacity="${a??1}"/>`).join('')}</linearGradient>`;
const blur=(i,d)=>`<filter id="${i}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${d}"/></filter>`;
const TILT='rotate(-4 540 960)';
const svg=`<svg id="s" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><defs>
${grad('pelo',[[0,'#564c4a'],[.3,'#403e3e'],[.6,'#2a383d'],[1,'#1c4350']])}${grad('peloAtras',[[0,'#2c2a2b'],[.5,'#17252a'],[1,'#15333d']])}
${grad('brillo',[[0,'#f3e4e1'],[.45,'#dcd9da'],[.8,'#9fbac3'],[1,'#7fa4b0']])}${grad('noche',[[0,'#8f8584'],[.4,'#3c494e'],[1,'#24343a']],'x1="0" y1="0" x2="0" y2="1350"')}
${grad('abrigo',[[0,'#4c5d64'],[1,'#25363d']],'x1="0" y1="1040" x2="0" y2="1350"')}
<linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0d10"/><stop offset=".42" stop-color="#363e45"/><stop offset=".75" stop-color="#9aa5ad"/><stop offset="1" stop-color="#dfe6ea"/></linearGradient>
<linearGradient id="rubor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8c3c6" stop-opacity="0"/><stop offset=".55" stop-color="#d8bfc3" stop-opacity=".55"/><stop offset="1" stop-color="#d8c3c6" stop-opacity="0"/></linearGradient>
${blur('b26',26)}${blur('b9',5)}${blur('b5',5)}${blur('b1',1)}${blur('halo',16)}
<radialGradient id="vin" cx=".5" cy=".47" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#071318" stop-opacity=".5"/></radialGradient>
<linearGradient id="tinte" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9d2" stop-opacity=".3"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#79c3d6" stop-opacity=".2"/></linearGradient>
<filter id="grano"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 .9 0 0 0 -.2"/></filter></defs>
${bg}<g id="fig"><g transform="${TILT}">${back}</g>${neck}<g transform="${TILT}">${face}${front}<g opacity=".72">${brows}</g></g>${cloth}<g transform="${TILT}">${over}</g></g>
<use href="#fig" filter="url(#halo)" opacity=".11" style="mix-blend-mode:screen"/>${snow}<rect width="${W}" height="${H}" fill="url(#tinte)" style="mix-blend-mode:soft-light"/><rect width="${W}" height="${H}" fill="url(#vin)"/>${txt}
<rect width="${W}" height="${H}" filter="url(#grano)" opacity=".13" style="mix-blend-mode:overlay"/></svg>`;
(async()=>{const out=process.argv[2]||'salida.png',k=+(process.argv[3]||1);
 const font=path.join(__dirname,'MrsSaintDelafield-Regular.ttf');const ff=fs.existsSync(font)?`@font-face{font-family:"Mrs Saint Delafield";src:url(data:font/ttf;base64,${fs.readFileSync(font).toString('base64')})}`:'';
 const {chromium}=require('playwright');const b=await chromium.launch();const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:k});
 await p.setContent(`<style>${ff}*{margin:0}svg{display:block}</style>${svg}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:out});await b.close()})();
