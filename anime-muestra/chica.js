// Retrato de la chica del reel, dibujado con código. node chica.js [salida.png] [escala]
const VX=56,VY=-150,VW=1392,VH=1740,OW=1080,OH=1350,INK='#101317',MX=757;
let seed=11;const R=()=>{seed=(seed*16807)%2147483647;return seed/2147483647},rr=(a,b)=>a+(b-a)*R();
const f=v=>v.toFixed(1),mir=P=>P.map(([x,y])=>[2*MX-x,y]);
function spline(P,n=16){const o=[],g=i=>P[Math.max(0,Math.min(P.length-1,i))];for(let i=0;i<P.length-1;i++)for(let k=0;k<n;k++){const t=k/n,a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);
  o.push([0,1].map(j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t*t*t)))}o.push(P[P.length-1]);return o}
const poly=(p,z=true)=>'M'+p.map(q=>f(q[0])+' '+f(q[1])).join('L')+(z?'Z':'');
const nrm=(S,i)=>{const a=S[Math.max(0,i-2)],b=S[Math.min(S.length-1,i+2)],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return[-dy/l,dx/l]};
const wl=(w,t)=>{const x=Math.min(.99999,Math.max(0,t))*(w.length-1),i=Math.floor(x),g=j=>w[Math.max(0,Math.min(w.length-1,j))],u=x-i,a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);return Math.max(0,.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u*u*u))};
const at=(S,w,t,u)=>{const n=S.length-1,q=Math.max(0,Math.min(n-1e-6,t*n)),i=Math.floor(q),k=q-i,[ax,ay]=nrm(S,i),[bx,by]=nrm(S,i+1),W=wl(w,q/n),L=(a,b)=>a+(b-a)*k;return[L(S[i][0],S[i+1][0])+L(ax,bx)*u*W,L(S[i][1],S[i+1][1])+L(ay,by)*u*W]};
const edge=(S,w,u,a=0,b=1,k=70)=>Array.from({length:k+1},(_,i)=>at(S,w,a+(b-a)*i/k,u));
// tinta de grosor variable sobre puntos ya suavizados
function inkS(S,w,c=INK,x=''){const n=S.length-1,A=[],B=[];S.forEach((p,i)=>{const[nx,ny]=nrm(S,i),h=wl(w,i/n)/2;A.push([p[0]+nx*h,p[1]+ny*h]);B.push([p[0]-nx*h,p[1]-ny*h])});return`<path d="${poly(A.concat(B.reverse()))}" fill="${c}" ${x}/>`}
const ink=(P,w=3.4,c,x)=>inkS(spline(P),Array.isArray(w)?w:[.5,w,w*.9,.4],c,x);
const shp=(P,fill,x='')=>`<path d="${poly(spline(P))}" fill="${fill}" ${x}/>`;
let id=0;const clip=(d,body)=>{const c='c'+(++id);return`<clipPath id="${c}"><path d="${d}"/></clipPath><g clip-path="url(#${c})">${body}</g>`};
// reflejo en picos, como en la animación
function shine(S,w,tc,h,n,o={}){const a=o.a??-.43,b=o.b??.4,th=o.th??.16,T=[],B=[];
  for(let i=0;i<n;i++){const u=a+(b-a)*(i+.5+rr(-.22,.22))/n,m=Math.sin(Math.PI*(i+.8)/(n+.6));T.push([u,-h*(.45+.55*m)*rr(.55,1.1)])}
  const nb=n+(o.nb??0);for(let i=nb-1;i>=0;i--){const u=a+(b-a)*(i+.5+rr(-.2,.2))/nb+.03,m=Math.sin(Math.PI*(i+.8)/(nb+.6));B.push([u,h*(.45+.7*m)*rr(.5,1.15)])}
  const E0=[a-.04,rr(-.2,.3)*h],E1=[b+.05,rr(-.3,.2)*h],pt=([u,dt])=>at(S,w,tc+dt+(o.sk||0)*u,u),v=(p,q,sg)=>pt([(p[0]+q[0])/2,sg*h*th]);
  let d='M'+pt(E0).map(f).join(' '),c=E0;for(const p of T){d+='Q'+v(c,p,-1).map(f).join(' ')+' '+pt(p).map(f).join(' ');c=p}d+='Q'+v(c,E1,-1).map(f).join(' ')+' '+pt(E1).map(f).join(' ');c=E1;
  for(const p of B){d+='Q'+v(c,p,1).map(f).join(' ')+' '+pt(p).map(f).join(' ');c=p}d+='Q'+v(c,E0,1).map(f).join(' ')+' '+pt(E0).map(f).join(' ')+'Z';
  return`<path d="${d}" fill="${o.c||'url(#luz)'}" filter="url(#b14)" opacity=".42"/><path d="${d}" fill="${o.c||'url(#luz)'}" opacity="${o.o??.92}"/>`}
function hair(P,w,o={}){const S=spline(P,20),L=edge(S,w,-.5),Q=edge(S,w,.5),d=poly(L.concat([...Q].reverse()));let b=`<path d="${d}" fill="url(#${o.g||'pelo'})"/>`,g='';
  for(const[u,a,z,ww]of o.dark||[])g+=inkS(edge(S,w,u,a,z),[0,ww*.35,ww*.85,ww,ww*.8,ww*.35,0],'#191f22','opacity=".62"');
  for(const[u,a,z,ww]of o.lite||[])g+=inkS(edge(S,w,u,a,z),[0,ww,ww*.8,0],'#6d8289','opacity=".34"');
  for(const s of o.sh||[])g+=shine(S,w,...s);
  for(const[u,a,z]of o.ln||[])g+=inkS(edge(S,w,u,a,z),[.3,2.8,2.6,.3]);
  b+=clip(d,g);const e=o.e||[0,1];
  if(o.edge!==0){b+=inkS(edge(S,w,-.5,e[0],1),[.4,3.6,3.8,3.4,1.6])+inkS(edge(S,w,.5,e[0],1),[.4,3.6,3.8,3.4,1.6])}return b}
// ============ FONDO ============
let bg=`<rect x="${VX}" y="${VY}" width="${VW}" height="${VH}" fill="#4a4341"/><g filter="url(#b14)"><rect x="-100" y="-300" width="1800" height="345" fill="#e6d3cf"/><rect x="-100" y="42" width="1800" height="26" fill="#8d7c79"/><rect x="-100" y="68" width="1800" height="190" fill="#3e3634"/><rect x="-100" y="250" width="1800" height="30" fill="#211d1d"/><rect x="-100" y="280" width="1800" height="380" fill="#3a3535"/><rect x="-100" y="640" width="1800" height="1100" fill="#6d6766"/>`;
for(let x=-40;x<1600;x+=62)bg+=`<rect x="${x}" y="280" width="4" height="360" fill="#262222" opacity=".7"/>`;bg+='</g>';
// ============ PELO DE ATRÁS ============
let back=shp([[757,-330],[520,-290],[330,-130],[215,20],[150,240],[60,470],[20,760],[60,1000],[30,1240],[120,1440],[420,1500],[1094,1500],[1400,1440],[1490,1240],[1450,1000],[1494,760],[1454,470],[1364,240],[1299,20],[1184,-130],[994,-290],[757,-330]],'url(#atras)');
back+=ink([[330,-150],[215,20],[150,240],[70,450]],4)+ink([[1184,-150],[1299,20],[1364,240],[1444,450]],4);
// ============ BLUSA ============
let blouse='';
const hombro=[[-80,1120],[60,1090],[200,1130],[330,1200],[420,1330],[470,1480],[480,1640],[-80,1640],[-80,1120]];
for(const M of [p=>p,mir]){blouse+=shp(M(hombro),'#f3f4f8')+ink(M(hombro.slice(0,7)),4);
  blouse+=shp(M([[70,1180],[140,1300],[150,1460],[110,1640],[190,1640],[215,1450],[190,1290],[70,1180]]),'#cfd3dc')+shp(M([[250,1240],[320,1380],[330,1640],[400,1640],[385,1400],[250,1240]]),'#cfd3dc');
  for(const p of [[[70,1180],[150,1310],[160,1470],[120,1620]],[[250,1240],[325,1390],[335,1600]],[[10,1230],[60,1350],[40,1520]],[[180,1190],[230,1330],[250,1500]]])blouse+=ink(M(p),3.4)}
blouse+=shp([[600,1220],[757,1180],[914,1220],[960,1420],[900,1640],[614,1640],[554,1420],[600,1220]],'#dfe2e9');
blouse+=ink([[757,1395],[700,1352],[640,1345]],3)+ink([[790,1395],[850,1352],[900,1345]],3)+shp([[700,1356],[757,1400],[757,1420],[690,1374],[700,1356]],'#c3c8d2');
// ============ CARA ============
const FP=[[372,520],[376,660],[392,760],[432,850],[508,945],[610,1035],[698,1105],[757,1143],[816,1105],[904,1035],[1006,945],[1082,850],[1122,760],[1138,660],[1142,520],[1000,300],[757,200],[520,300],[372,520]];
const FD=poly(spline(FP));
let neck=shp([[660,1060],[757,1130],[854,1060],[846,1150],[822,1200],[790,1238],[757,1248],[724,1238],[692,1200],[668,1150],[660,1060]],'#0b1014');
let face=`<path d="${FD}" fill="url(#piel)"/>`;
// flequillo: curvas y anchos
const B=[
 [[[540,60],[492,230],[466,400],[476,520],[534,622]],[70,110,86,52,0]],
 [[[610,40],[572,220],[560,390],[574,510],[616,606]],[90,100,84,54,0]],
 [[[680,30],[662,220],[664,400],[684,530],[742,652]],[90,92,74,56,0]],
 [[[745,25],[738,220],[742,400],[768,530],[846,652]],[90,86,64,54,0]],
 [[[815,30],[826,220],[850,390],[886,510],[962,612]],[90,92,82,58,0]],
 [[[890,40],[928,220],[960,380],[996,490],[1072,590]],[90,104,88,54,0]],
 [[[950,70],[1010,240],[1046,400],[1062,520],[1040,640]],[70,90,70,40,0]],
];
let shade=B.map(([P,w])=>{const S=spline(P);return`<path d="${poly(edge(S,w,-.5).concat(edge(S,w,.5).reverse()))}" transform="translate(-10 20)" fill="#cbccd3"/>`}).join('');
let hatch='';for(const[a,b]of[[452,648],[872,1066]])for(let x=a;x<b;x+=rr(13,21)){const y=rr(770,792),l=rr(60,128);hatch+=ink([[x,y],[x-3,y+l/2],[x-5,y+l]],[.4,2.4,2.2,.3],'#a9a5ac','opacity=".75"')}
for(let x=733;x<782;x+=9)hatch+=ink([[x,rr(796,812)],[x-1,828],[x-2,rr(845,858)]],[.4,2.8,.3],'#8f8c94');
face+=clip(FD,shade+`<rect x="360" y="700" width="800" height="230" fill="url(#rubor)"/>`+shp([[380,760],[432,850],[508,945],[620,1040],[560,1060],[380,900],[380,760]],'#d3d5dd')+hatch);
face+=ink(FP.slice(0,8),[3,3.6,3.6,3.6,4])+ink(FP.slice(7,15),[4,3.6,3.6,3.6,3]);
face+=ink([[754,882],[747,900],[750,914],[760,926]],[.6,5,6,1]);
face+=ink([[664,997],[684,994],[712,1002],[752,1006],[792,1003],[826,998],[848,995]],[1,6,2.8,2.4,2.6,5,1])+ink([[718,1046],[753,1051],[790,1046]],[.4,3.2,.4],'#54585f');
face+=ink([[398,494],[480,470],[570,456],[652,450]],[2,11,14,11],'#262a2d')+ink([[862,450],[944,456],[1034,470],[1116,494]],[11,14,11,2],'#262a2d');
// ============ OJOS ============
function eye(ix,M){let s='';const iy=682;const up=M([[384,662],[424,622],[500,604],[572,610],[634,652]]),lo=M([[634,652],[628,712],[590,748],[520,766],[440,752],[392,716],[384,662]]);
  const d=poly(spline(up).concat(spline(lo)));let g=`<rect x="300" y="560" width="950" height="230" fill="#fbfbfd"/>`;
  g+=`<ellipse cx="${ix}" cy="${iy}" rx="75" ry="79" fill="url(#iris)"/>`;
  g+=`<path d="M${ix-75} ${iy-8}A75 79 0 0 1 ${ix+75} ${iy-8}Q${ix+50} ${iy+4} ${ix+40} ${iy-14}Q${ix} ${iy-30} ${ix-40} ${iy+2}Q${ix-58} ${iy+10} ${ix-75} ${iy-8}Z" fill="#15181b" opacity=".8"/>`;
  g+=`<ellipse cx="${ix-2}" cy="${iy+2}" rx="33" ry="34" fill="#08090b"/><path d="M${ix-34} ${iy+18}Q${ix+4} ${iy+58} ${ix+44} ${iy+16}Q${ix+4} ${iy+80} ${ix-34} ${iy+18}Z" fill="#eef0f3" opacity=".55"/>`;
  for(let i=0;i<17;i++){const a=.12*Math.PI+i/16*.78*Math.PI,l0=rr(.62,.74),l1=rr(.84,.95),c=Math.cos(a),n=Math.sin(a);g+=ink([[ix+75*l0*c,iy+79*l0*n],[ix+75*(l0+l1)/2*c,iy+79*(l0+l1)/2*n],[ix+75*l1*c,iy+79*l1*n]],[.5,rr(3,7),1],'#1d2125')}
  g+=`<ellipse cx="${ix}" cy="${iy}" rx="74" ry="78" fill="none" stroke="${INK}" stroke-width="5"/><path d="M${ix-73} ${iy-20}A74 78 0 0 0 ${ix+38} ${iy+67}" fill="none" stroke="${INK}" stroke-width="9" stroke-linecap="round"/>`;
  // brillos: grande irregular arriba a la derecha y ovalado a la izquierda
  g+=`<path d="M${ix+2} ${iy-62}Q${ix+36} ${iy-88} ${ix+70} ${iy-44}Q${ix+82} ${iy-12} ${ix+68} ${iy+20}Q${ix+62} ${iy-2} ${ix+50} ${iy-4}Q${ix+46} ${iy+2} ${ix+42} ${iy+8}Q${ix+44} ${iy-14} ${ix+28} ${iy-20}Q${ix+20} ${iy-20} ${ix+10} ${iy-12}Q${ix+22} ${iy-34} ${ix+2} ${iy-62}Z" fill="#fff"/>`;
  g+=`<ellipse cx="${ix-26}" cy="${iy-14}" rx="12" ry="9" fill="#fff" transform="rotate(-24 ${ix-26} ${iy-14})"/><ellipse cx="${ix-4}" cy="${iy-57}" rx="20" ry="6" fill="#7f878d" opacity=".8"/><circle cx="${ix-44}" cy="${iy+34}" r="6" fill="#fff"/><circle cx="${ix+40}" cy="${iy+42}" r="5" fill="#fff"/>`;
  g+=inkS(spline(up).map(([x,y])=>[x,y+18]),[8,24,28,24,8],'#5b626a','opacity=".45"');
  const bx=M([[640,700]])[0][0];g+=`<ellipse cx="${bx}" cy="704" rx="46" ry="62" fill="#e6e5e7" filter="url(#b9)"/>`;
  s+=clip(d,g);
  // párpado superior: banda negra con hebras claras
  s+=ink(M([[372,672],[402,634],[442,608],[505,594],[575,600],[616,626],[644,658]]),[5,20,33,36,32,19,1]);
  for(const[a,b,y]of[[440,560,600],[470,590,594],[452,530,606]])s+=ink(M([[a,y+4],[(a+b)/2,y-3],[b,y+2]]),[.3,1.8,.3],'#8d949a');
  for(const q of[[[404,634],[388,622],[372,622]],[[392,650],[374,644],[358,650]],[[428,614],[416,596],[402,588]],[[470,598],[464,580],[454,570]],[[548,594],[552,574],[562,560]],[[586,602],[598,582],[612,572]],[[606,616],[624,600],[640,596]],[[622,634],[640,628],[654,630]]])s+=ink(M(q),[9,4.5,.3]);
  s+=ink(M([[420,574],[490,552],[570,556],[622,584]]),[.4,2.8,2.6,.3],'#5a5f66')+ink(M([[600,520],[622,548],[628,570]]),[.3,2,.3],'#9a9ea5');
  s+=ink(M([[382,684],[402,730],[446,754],[510,767],[560,760]]),[11,8,3.4,2.6,.4]);
  for(const q of[[[390,712],[380,722],[376,734]],[[404,732],[396,746],[394,756]],[[424,745],[420,758],[422,768]],[[462,760],[462,770],[468,777]],[[560,760],[570,768],[582,768]],[[582,750],[592,756],[602,754]]])s+=ink(M(q),[4,2.6,.3],'#22262a');
  s+=`<ellipse cx="${M([[438,776]])[0][0]}" cy="776" rx="13" ry="6" fill="#fff" opacity=".9"/>`;return s}
face+=eye(515,p=>p)+eye(1001,mir);
// ============ MANOS ============
const mano=[[528,990],[588,992],[640,1032],[676,1096],[694,1170],[696,1250],[682,1320],[652,1420],[640,1560],[380,1560],[400,1400],[428,1270],[456,1190],[430,1150],[434,1080],[474,1020],[528,990]];
const palma=[[672,1090],[712,1140],[742,1190],[744,1240],[720,1280],[682,1312],[660,1240],[672,1090]];
let hands='';for(const M of[p=>p,mir]){const D=poly(spline(M(mano)));
  hands+=shp(M(palma),'#d5d8e0')+ink(M(palma.slice(0,6)),4);
  hands+=`<path d="${D}" fill="#eceef4"/>`+clip(D,shp(M([[430,1160],[480,1122],[560,1110],[500,1150],[470,1220],[430,1330],[400,1460],[370,1460],[400,1250],[430,1160]]),'#cdd1da')+shp(M([[640,1240],[690,1200],[700,1330],[660,1440],[630,1560],[600,1560],[630,1400],[640,1240]]),'#d3d6de'));
  hands+=ink(M(mano.slice(0,9)),[2,4,4,4,4,3.6,3])+ink(M(mano.slice(9,14)),[3,3.6,3.6,1])+ink(M(mano.slice(13)),[1,3.6,3.6,2]);
  hands+=ink(M([[456,1190],[472,1142],[504,1118],[552,1110]]),[3,3.4,3,.3])+ink(M([[640,1180],[650,1220],[636,1280]]),[.3,2.6,.3],'#8c919b')+ink(M([[494,1036],[520,1064],[528,1096]]),[.3,2.8,.3],'#70757f')}
// puños con volantes
let cuff='';for(const M of[p=>p,mir]){const c=[[318,1500],[350,1452],[396,1424],[440,1440],[482,1412],[530,1432],[574,1408],[620,1430],[664,1412],[700,1446],[716,1500],[740,1640],[300,1640],[318,1500]];cuff+=shp(M(c),'#f6f7fa');
  for(const p of[[[396,1430],[372,1520],[352,1640],[384,1640],[400,1520],[396,1430]],[[482,1420],[468,1520],[462,1640],[500,1640],[494,1520],[482,1420]],[[574,1416],[578,1520],[572,1640],[612,1640],[600,1520],[574,1416]],[[664,1420],[676,1520],[684,1640],[716,1640],[694,1520],[664,1420]]])cuff+=shp(M(p),'#cdd1db');
  cuff+=ink(M(c.slice(0,12)),4);for(const p of[[[396,1430],[374,1520],[354,1620]],[[440,1446],[428,1530],[424,1590]],[[482,1420],[470,1520],[464,1630]],[[530,1438],[530,1510],[538,1580]],[[574,1416],[580,1520],[574,1630]],[[620,1436],[634,1510],[640,1590]],[[664,1420],[678,1520],[688,1620]]])cuff+=ink(M(p),3.4)}
// ============ DIADEMA, CORONILLA, FLEQUILLO ============
const cap=[[757,-330],[540,-280],[420,-60],[440,200],[470,330],[560,300],[600,330],[660,290],[700,320],[757,270],[800,320],[860,290],[910,330],[960,300],[1040,330],[1070,200],[1090,-60],[970,-280],[757,-330]];
let top=shp(cap,'url(#pelo)');
top+=B.map(([P,w],i)=>hair(P,w,{e:[.3,1],sh:[0,1,1,0,1,1,0][i]?[[[0,.23,.27,0,.27,.24,0][i],[0,.17,.15,0,.14,.17,0][i],[0,2,1,0,1,2,0][i],{o:.8,th:.02,a:[0,-.36,-.1,0,-.3,-.3,0][i],b:[0,.34,.22,0,.1,.36,0][i]}]]:[],dark:[[.3,.45,1,16]],ln:[[rr(-.25,.1),rr(.2,.3),rr(.75,.9)]]})).join('');
for(const p of[[[706,60],[690,170],[676,290],[676,380]],[[757,110],[758,220],[762,330]],[[848,110],[862,220],[888,330]],[[600,170],[576,270],[564,360]],[[640,130],[622,240],[614,320]]])top+=ink(p,3);
top+=shp([[470,170],[520,96],[600,56],[757,36],[914,56],[994,96],[1044,170],[1040,20],[980,-60],[757,-100],[534,-60],[474,20],[470,170]],'#121518')+shp([[520,40],[620,-22],[757,-44],[894,-22],[994,40],[894,0],[757,-20],[620,0],[520,40]],'#3a4146','opacity=".3"')+ink([[470,170],[520,96],[600,56],[757,36],[914,56],[994,96],[1044,170]],4);
for(const p of[[[757,-320],[740,-200],[738,-104]],[[700,-300],[660,-200],[650,-94]],[[815,-300],[850,-200],[862,-94]]])top+=ink(p,3);
// ============ MECHONES LATERALES ============
let side='';
const lado=(M,v)=>{let s='';const j=v?14:0;
 // exterior largo ondulado
 s+=hair(M([[330,120],[210,430],[120,720],[110,930],[190,1090],[150,1270],[70,1420],[110,1590]]),[70,190,220,200,150,110,80,30],{g:'pelo',sh:[[.56,.17,3,{a:-.4,b:.22,th:0}]],dark:[[-.2,.1,.6,34],[.25,.3,.9,26]],lite:[[.05,.45,.9,16]],ln:[[-.3,.1,.6],[-.05,.2,.8],[.2,.3,.95],[.38,.4,.9]]});
 // punta que se abre hacia fuera
 s+=hair(M([[400,-60],[270,150],[170,350],[70,460],[-30,505+j]]),[0,112,86,40,0],{e:[.1,1],dark:[[.2,.3,1,18]],ln:[[-.1,.2,.8]]});
 // onda interior que cae por delante de la mano
 s+=hair(M([[250,640],[290,820],[270,1000],[205,1160],[225,1310],[330+j,1450],[330,1580]]),[120,190,170,120,84,58,0],{e:[.1,1],sh:[[.6,.19,3,{a:-.36,b:.3,th:0}]],dark:[[-.25,.1,.7,30],[.3,.4,1,18]],lite:[[.1,.5,.95,14]],ln:[[-.2,.15,.7],[.05,.2,.9],[.3,.3,.8]]});
 s+=hair(M([[352,540],[398,810],[462,910],[478,985],[420,1050],[368,1130],[372,1260],[350,1390],[250+j,1500]]),[20,92,104,96,84,74,70,48,0],{e:[.16,1],dark:[[.25,.1,.95,20]],lite:[[-.2,.5,.95,13]],ln:[[-.12,.1,.7],[.12,.3,.98]]});
 // gran mechón frontal
 s+=hair(M([[560,-190],[455,20],[375,230],[325,450],[312,640],[336,800],[372,900+j]]),[110,215,260,268,226,120,0],{e:[0,1],sh:[[.235,.165,4,{a:-.45,b:.1,sk:.06,th:.02}],[.2,.12,2,{a:.17,b:.43,th:.02}]],dark:[[-.02,.36,.86,64],[.3,.4,.97,22]],ln:[[-.38,.3,.8],[-.24,.38,.92],[.14,.36,.95],[.26,.3,.8],[.4,.42,.98]]});
 // rizo fino sobre la mejilla
 s+=hair(M([[404,640],[398,770],[452,850],[548,905],[618,965],[640,1062]]),[0,30,22,24,30,0],{e:[.05,1],ln:[]});
 return s};
side+=lado(p=>p,0);seed=77;side+=lado(P=>mir(P).map(([x,y])=>[x+13*Math.sin(y/150)+(y>700?6:0),y+(y>300?22*Math.sin(y/400):0)]),1);
const fino=[[[470,60],[440,330],[446,620],[432,900],[392,1000]],[[1046,120],[1068,420],[1078,700],[1110,850],[1190,890]],[[250,40],[160,260],[96,430]],[[1262,40],[1390,260],[1480,430]],[[660,300],[700,470],[716,560],[772,640]],[[826,300],[832,470],[872,580],[900,640]]];
fino.forEach((p,i)=>side+=ink(p,i<4?2.6:3,i==2||i==3?'#d9cfcd':'#23292c'));
// ============ COMPOSICIÓN ============
const G=(i,y0,y1,st)=>`<linearGradient id="${i}" gradientUnits="userSpaceOnUse" x1="0" y1="${y0}" x2="0" y2="${y1}">${st.map(([o,c,a=1])=>`<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</linearGradient>`;
const bl=(i,d)=>`<filter id="${i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${d}"/></filter>`;
const full=`x="${VX}" y="${VY}" width="${VW}" height="${VH}"`;
const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${VX} ${VY} ${VW} ${VH}" width="${OW}" height="${OH}"><defs>
${G('pelo',-200,1500,[[0,'#5b5150'],[.16,'#443f3f'],[.36,'#36383a'],[.56,'#2b363a'],[.76,'#213c46'],[1,'#214552']])}${G('atras',-200,1500,[[0,'#3a3535'],[.45,'#1b2225'],[1,'#122a32']])}
${G('luz',0,1350,[[0,'#d9c6c3'],[.35,'#cdbfbe'],[.7,'#c3ccd4'],[1,'#a9bfca']])}${G('piel',450,1140,[[0,'#eeeced'],[.4,'#e6e5e7'],[.7,'#ececf0'],[1,'#f3f4f8']])}
${G('rubor',700,930,[[0,'#cfc9cc',0],[.5,'#cfc8cc',.55],[1,'#cfc9cc',0]])}
<linearGradient id="iris" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1e21"/><stop offset=".45" stop-color="#4b5155"/><stop offset=".72" stop-color="#a7adb1"/><stop offset="1" stop-color="#d9dde0"/></linearGradient>
${bl('b14',13)}${bl('b9',11)}${bl('halo',20)}<radialGradient id="vin" cx=".5" cy=".5" r=".78"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#0a1418" stop-opacity=".38"/></radialGradient>
${G('tinte',VY,VY+VH,[[0,'#ffd6cf',.3],[.45,'#ffffff',0],[1,'#8fd0e2',.22]])}
<filter id="grano" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 .9 0 0 0 -.2"/></filter></defs>
${bg}<g id="fig">${back}${blouse}${neck}${face}${hands}${cuff}${top}${side}</g>
<use href="#fig" filter="url(#halo)" opacity=".1" style="mix-blend-mode:screen"/><rect ${full} fill="url(#tinte)" style="mix-blend-mode:soft-light"/><rect ${full} fill="url(#vin)"/><rect ${full} filter="url(#grano)" opacity=".1" style="mix-blend-mode:overlay"/></svg>`;
(async()=>{const{chromium}=require('playwright');const b=await chromium.launch();const p=await b.newPage({viewport:{width:OW,height:OH},deviceScaleFactor:+(process.argv[3]||1)});await p.setContent(`<style>*{margin:0}svg{display:block}</style>${svg}`);await p.screenshot({path:process.argv[2]||'chica.png'});await b.close()})();
