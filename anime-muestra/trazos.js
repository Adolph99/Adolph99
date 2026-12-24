// Herramientas de dibujo compartidas: curvas, tinta, mechones y reflejos.
const INK='#101317',MX=757;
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
  const E0=[a-.04,rr(-.2,.3)*h],E1=[b+.05,rr(-.3,.2)*h],pt=([u,dt])=>at(S,w,tc+dt+(o.sk||0)*u,u),v=(p,q,sg)=>pt([(p[0]+q[0])/2,sg*h*([p,q].some(z=>z===E0||z===E1)?(o.te??th):th)]);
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
const G=(i,y0,y1,st)=>`<linearGradient id="${i}" gradientUnits="userSpaceOnUse" x1="0" y1="${y0}" x2="0" y2="${y1}">${st.map(([o,c,a=1])=>`<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</linearGradient>`;
const bl=(i,d)=>`<filter id="${i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${d}"/></filter>`;
module.exports={INK,MX,setSeed:v=>{seed=v},rr,f,mir,spline,poly,edge,inkS,ink,shp,clip,shine,hair,G,bl};
