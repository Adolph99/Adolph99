// Piezas de la toma única: bandera de Panamá, columnas de agua y placas de hace 120 millones de años (giran sobre la propia esfera).
import * as THREE from 'three';
import {RH, clamp, lerp, rnd} from '../engine';
import {D, REG, Ring} from '../datos';
import {SOL, Vec} from '../luz';
import {Mapa, pintura} from '../mapa';
import {paint} from '../kit';
export const banderaPanama = () => {
  return pintura('panama', 3072, (c, ruta, X, Y) => {const [a, b, u, v] = [X(-83.1), X(-77.1), Y(9.75), Y(7.1)], w = (b - a) / 2, h = (v - u) / 2; const estr = (x: number, y: number, r: number, k: string) => {c.fillStyle = k; c.beginPath(); for (let i = 0; i < 10; i++) {const q = -Math.PI / 2 + (i * Math.PI) / 5, z = i % 2 ? r * 0.4 : r; c.lineTo(x + Math.cos(q) * z, y + Math.sin(q) * z);} c.fill();};
    D.PAN.forEach((q) => {ruta(q); c.save(); c.clip(); c.fillStyle = '#f2efe8'; c.fillRect(a, u, 2 * w, 2 * h); c.fillStyle = '#d3202c'; c.fillRect(a + w, u, w, h); c.fillStyle = '#123f9c'; c.fillRect(a, u + h, w, h); estr(a + w * 0.45, u + h * 0.62, 120, '#123f9c'); estr(a + w * 1.42, u + h * 1.25, 120, '#d3202c'); c.restore(); ruta(q); c.lineJoin = 'round'; c.lineWidth = 9; c.strokeStyle = '#fff'; c.stroke();});});
};
/** Ruido, oleaje menudo y cáusticas del agua de los bloques. */
const AGUA = `float hx(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float nn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hx(i),hx(i+vec2(1,0)),f.x),mix(hx(i+vec2(0,1)),hx(i+vec2(1,1)),f.x),f.y);}
float ola(vec2 p,float t){return .0055*sin(dot(p,vec2(9.,5.))+t*1.9)+.0040*sin(dot(p,vec2(-6.,13.))-t*2.3)+.0022*sin(dot(p,vec2(21.,-9.))+t*3.1);}
float rizo(vec2 p,float t){mat2 r=mat2(.8,.6,-.6,.8); return ola(p,t)*2.2+.020*nn(p*11.+vec2(t*.6,-t*.3))+.007*nn(r*p*25.-vec2(t*.7,t*.5));}
float caus(vec2 u,float t){vec2 p=mod(u*6.28318,6.28318)-250.,i=p; float c=1.; for(int n=0;n<4;n++){float a=t*(1.-3.5/float(n+1)); i=p+vec2(cos(a-i.x)+sin(a+i.y),sin(a-i.y)+cos(a+i.x)); c+=1./length(vec2(p.x/(sin(i.x+a)/.005),p.y/(cos(i.y+a)/.005)));} c=1.17-pow(c/4.,1.4); return pow(abs(c),8.);}
`;
/** Hueco que deja un bloque de agua al salir del mar: paredes de agua y fondo oscuro. Va por debajo del mapa, que se recorta encima. */
export const hueco = (scene: THREE.Object3D, color: string) => {
  const L = 0.5, u = {c: {value: new THREE.Color(color)}, h: {value: 1}, t: {value: 0}}, m = new THREE.ShaderMaterial({side: THREE.BackSide, uniforms: u, vertexShader: 'varying vec3 p,nw,w; void main(){p=position; nw=normal; w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: AGUA + `varying vec3 p,nw,w; uniform vec3 c; uniform float h,t;
    void main(){if(abs(dot(normalize(nw),normalize(w-cameraPosition)))<.035)discard; float d=max(0.,(.5-p.y)*h); vec2 q=vec2(p.x+p.z,d); float ra=nn(vec2((q.x-d*.35)*10.+t*.2,t*.15))*.6+nn(vec2((q.x-d*.35)*24.-t*.3,3.))*.4,c1=caus(q*1.9,t*.55);
      vec3 o=c*mix(.50,.05,smoothstep(0.,.62,d)); o+=c*1.1*pow(smoothstep(.40,.95,ra),1.5)*exp(-d*4.)*.7+vec3(.5,.80,.92)*c1*exp(-d*3.4)*.30; o*=abs(nw.x)>.5?1.:.66; // la pared que da al sol, más clara
      float co=min(${L / 2}-abs(p.x),${L / 2}-abs(p.z)); if(abs(nw.y)<.5)o*=mix(.62,1.,smoothstep(0.,.10,abs(nw.x)>.5?${L / 2}-abs(p.z):${L / 2}-abs(p.x))); else o=c*.045*smoothstep(0.,.12,co); o+=vec3(.72,.92,1.)*exp(-d*85.)*.55; gl_FragColor=vec4(o,1.);}`});
  const x = new THREE.Mesh(new THREE.BoxGeometry(L * 1.012, 1, L * 1.012), m); x.frustumCulled = false; scene.add(x); return {set: (en: Vec, h: number, t: number, on: boolean) => {x.visible = on; x.scale.set(1, h, 1); x.position.set(en[0], en[1] - h / 2 - 0.004, en[2]); u.h.value = h; u.t.value = t;}};
};
export const columna = (scene: THREE.Object3D, color: string, n: number, s0: number, absorbe: Vec) => {
  const L = 0.5, g = new THREE.Group(); scene.add(g); const u = {c: {value: new THREE.Color(color)}, ab: {value: new THREE.Vector3(...absorbe)}, h: {value: 1}, t: {value: 0}, op: {value: 1}, sol: {value: SOL}};
  // Agua de verdad: el rayo se refracta al entrar, se mide cuánta agua atraviesa (absorción), y se suman rayos de sol, cáusticas, reflejo del cielo y brillo.
  const m = new THREE.ShaderMaterial({transparent: true, premultipliedAlpha: true, depthWrite: false, uniforms: u, vertexShader: AGUA + 'uniform float h,t; varying vec3 q,nw,w; void main(){vec3 p=position; q=vec3(p.x,(p.y+.5)*h,p.z); if(p.y>.49)q.y+=ola(q.xz,t); nw=normal; vec4 a=modelMatrix*vec4(p.x,q.y/h-.5,p.z,1.); w=a.xyz; gl_Position=projectionMatrix*viewMatrix*a;}', fragmentShader: AGUA + `varying vec3 q,nw,w; uniform vec3 c,ab,sol; uniform float h,t,op; const float R=${L / 2};
    vec3 cielo(vec3 d){float a=clamp(d.y,0.,1.); vec3 o=mix(vec3(.16,.30,.46),vec3(.035,.09,.19),pow(a,.55)); o+=vec3(.85,.95,1.)*smoothstep(.55,.95,dot(d,normalize(vec3(-.35,.62,.45))))*.55; return o;} // cielo con una zona clara, como una ventana grande
    void main(){ vec3 rd=normalize(w-cameraPosition),n=nw; vec2 k=smoothstep(vec2(R-.030),vec2(R),abs(q.xz)); // cantos redondeados por la tensión del agua
      float ts=smoothstep(h-.030,h,q.y);
      if(nw.y>.5){float e=.004; vec2 g=vec2(rizo(q.xz+vec2(e,0.),t)-rizo(q.xz-vec2(e,0.),t),rizo(q.xz+vec2(0.,e),t)-rizo(q.xz-vec2(0.,e),t))/(2.*e); n=normalize(vec3(-g.x+sign(q.x)*k.x*.8,1.,-g.y+sign(q.z)*k.y*.8));}
      else{vec2 s=abs(nw.x)>.5?q.zy:q.xy; float a=nn(s*7.+t*.25)-.5,b=nn(s*7.+vec2(9.,-t*.3))-.5; n=nw+(abs(nw.x)>.5?vec3(0.,a,b):vec3(b,a,0.))*.10; n+=abs(nw.x)>.5?vec3(0.,0.,sign(q.z)*k.y*.9):vec3(sign(q.x)*k.x*.9,0.,0.); n.y+=ts*.9; n=normalize(n);}
      vec3 rf=refract(rd,n,.752),ce=vec3(0.,h*.5,0.),hf=vec3(R,h*.5,R),tt=(sign(rf)*hf-(q-ce))/(rf+1e-5*sign(rf)); tt=max(tt,0.); float l=min(tt.x,min(tt.y,tt.z)); vec3 E=q+rf*l; vec3 fn=l==tt.y?vec3(0.,sign(rf.y),0.):l==tt.x?vec3(sign(rf.x),0.,0.):vec3(0.,0.,sign(rf.z));
      vec3 T=exp(-ab*l); float dm=h-(q.y+E.y)*.5,de=h-E.y; vec3 S=c*(.07+.66*exp(-dm*2.1));
      float ra=0.; for(int i=0;i<9;i++){vec3 p=q+rf*l*(float(i)+.5)/9.; float d=h-p.y; vec2 x=p.xz-vec2(.42,.30)*d; ra+=smoothstep(.46,.92,nn(x*13.+t*.22)*.62+nn(x*29.-t*.3)*.38)*exp(-d*1.9);} ra/=9.; // haces de sol dentro del agua
      vec3 o=S*(1.-T)+c*ra*1.9*(1.-T*.6);
      vec2 ec=abs(fn.x)>.5?E.zy:abs(fn.z)>.5?E.xy:E.xz; float ca=caus(ec*1.9,t*.55); o+=mix(c,vec3(.8,.97,1.),.55)*T*ca*exp(-de*2.0)*.55; // cáusticas en las caras del fondo
      vec3 be=smoothstep(hf-.016,hf-.002,abs(E-ce)); o+=T*c*max(max(be.x*be.y,be.y*be.z),be.x*be.z)*.26; // aristas de atrás vistas a través del agua
      float tir=smoothstep(.70,.55,dot(rf,fn))*step(abs(fn.y),.5); o+=S*tir*.35*(1.-T*.5);
      float F=.02+.98*pow(1.-clamp(dot(-rd,n),0.,1.),5.); vec3 rl=reflect(rd,n); o=o*(1.-F)+cielo(rl)*F; o+=vec3(1.,.97,.90)*pow(max(0.,dot(rl,sol)),nw.y>.5?70.:90.)*(nw.y>.5?.55:.45)+vec3(.7,.88,1.)*pow(max(0.,dot(rl,sol)),18.)*.05;
      if(nw.y<.5)o+=vec3(.70,.92,1.)*exp(-max(h-q.y,0.)*95.)*.40; float li=nw.y>.5?max(k.x,k.y):max(abs(nw.x)>.5?k.y:k.x,0.); o+=vec3(.60,.85,1.)*pow(li,5.)*.12;
      float A=clamp(1.-dot(T,vec3(.25,.45,.30))*.72+F,0.,1.); gl_FragColor=vec4(o,A)*op;}`});
  const geo = new THREE.BoxGeometry(L, 1, L, 40, 1, 40), box = new THREE.Mesh(geo, m); box.renderOrder = 23; box.frustumCulled = false; g.add(box);
  const P = new Float32Array(n * 3), pg = new THREE.BufferGeometry(), at = new THREE.BufferAttribute(P, 3); pg.setAttribute('position', at); const pm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: {op: {value: 0}}, vertexShader: `varying float v; void main(){vec4 p=modelViewMatrix*vec4(position,1.); v=fract(sin(position.x*913.+position.z*377.)*437.5); gl_PointSize=${(RH / 1440).toFixed(3)}*(34.+28.*v)/-p.z; gl_Position=projectionMatrix*p;}`, fragmentShader: 'uniform float op; varying float v; void main(){vec2 q=gl_PointCoord-.5; float r=length(q),a=smoothstep(.30,.14,max(abs(q.x*.8+q.y*.6),abs(q.y*.8-q.x*.6)))+.22*exp(-r*r*26.); gl_FragColor=vec4(vec3(1.,.985,.95)*(.72+.5*step(q.y*.8-q.x*.6,0.)),min(a,1.)*(.55+.45*v)*op);}'}), pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 24; g.add(pts);
  // sombra arrojada sobre el mapa: la base barrida en dirección contraria al sol
  const su = {s: {value: new THREE.Vector2()}, s0: {value: new THREE.Vector2()}, ao: {value: 1}, op: {value: 0.62}}, sm = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: su, vertexShader: 'varying vec2 p; void main(){p=vec2(position.x,-position.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 p; uniform vec2 s,s0; uniform float op,ao; void main(){float a=0.; for(int i=0;i<40;i++){float k=float(i)/39.; vec2 q=abs(p-mix(s0,s,k))-${L / 2}; float d=max(q.x,q.y); a=max(a,smoothstep(.05+.20*k,-.05-.12*k,d)*(1.-.35*k));} float o=exp(-max(max(abs(p.x),abs(p.y))-${L / 2},0.)*9.)*.5*ao; gl_FragColor=vec4(0.,.012,.03,max(a,o)*op);}`})); sm.rotation.x = -Math.PI / 2; sm.position.y = 0.012; sm.renderOrder = 21; g.add(sm);
  // agua que escurre de la base mientras el bloque sube
  const G = 46, Q = new Float32Array(G * 3), gg = new THREE.BufferGeometry(), ga = new THREE.BufferAttribute(Q, 3); gg.setAttribute('position', ga); const gm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {op: {value: 0}, c: {value: new THREE.Color(color).lerp(new THREE.Color('#dff4ff'), 0.6)}}, vertexShader: `void main(){vec4 p=modelViewMatrix*vec4(position,1.); gl_PointSize=${((62 * RH) / 1440).toFixed(1)}/-p.z; gl_Position=projectionMatrix*p;}`, fragmentShader: 'uniform float op; uniform vec3 c; void main(){vec2 q=(gl_PointCoord-.5)*vec2(4.6,1.); float a=smoothstep(.5,.1,length(q)); gl_FragColor=vec4(c,a*op);}'}), gotas = new THREE.Points(gg, gm); gotas.frustumCulled = false; gotas.renderOrder = 22; g.add(gotas);
  return {/** b = altura de la base sobre el mar (−h: el bloque aún está dentro); op = opacidad; agua = cuánto escurre. */ set: (en: Vec, h: number, sal: number, t: number, {b: base = 0, op = 1, agua = 0} = {}) => {
    const x0 = Math.max(0, base), x1 = Math.max(0, base + h), kx = -SOL.x / SOL.y, kz = -SOL.z / SOL.y; su.s0.value.set(kx * x0, kz * x0); su.s.value.set(kx * x1, kz * x1); su.ao.value = clamp(1 - x0 * 3) * clamp(x1 * 4); su.op.value = 0.62 * op * clamp(x1 * 3) * (1 - 0.6 * clamp(x0)); sm.visible = x1 > 0.01; u.op.value = op;
    gotas.visible = agua > 0.01; gm.uniforms.op.value = agua * op * 0.85; for (let i = 0; i < G; i++) {const f = (t * (0.75 + 0.4 * rnd(i, 61)) + rnd(i, 62)) % 1, o = rnd(i, 63) < 0.6, a = (rnd(i, 64) - 0.5) * L * 0.96, c = o ? (rnd(i, 65) < 0.5 ? -1 : 1) * L * 0.48 : (rnd(i, 66) - 0.5) * L * 0.9; Q[i * 3] = rnd(i, 67) < 0.5 ? a : c; Q[i * 3 + 1] = base - 0.02 - f * f * 1.5; Q[i * 3 + 2] = rnd(i, 67) < 0.5 ? c : a;} ga.needsUpdate = true;
    g.position.set(...en); g.visible = h > 0.01 && op > 0.01; box.scale.set(1, h, 1); box.position.y = h / 2 + base + 0.004; u.h.value = h; u.t.value = t; pm.uniforms.op.value = sal * op; for (let i = 0; i < n; i++) {const a = rnd(i, s0), b = rnd(i, s0 + 1), c = rnd(i, s0 + 2); P[i * 3] = (a - 0.5) * L * 0.9; P[i * 3 + 1] = base + h * (0.04 + 0.92 * ((b + 0.012 * Math.sin(t * 1.3 + i)) % 1)); P[i * 3 + 2] = (c - 0.5) * L * 0.9;} at.needsUpdate = true;}};
};

const AFR: Ring = [[-25, 38], [11, 37.6], [20, 33.5], [34, 33], [36.3, 37], [42, 37], [48.3, 30], [51, 27.5], [57, 26.2], [61, 20], [61, -45], [-25, -45]];
/** Prepara África (R), India (G) y Australia (B) como piezas que el sombreador del globo puede girar. v: 0 = hace 120 millones de años, 1 = hoy. */
export const placas = (mapas: Mapa[]) => {
  const [X0, X1, Y0, Y1] = REG.placas, W = 1760, K = W / (X1 - X0), H = Math.round((Y1 - Y0) * K); type Q = CanvasRenderingContext2D;
  const px = (r: Ring, c: Q) => {c.beginPath(); r.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo']((x - X0) * K, (Y1 - y) * K)); c.closePath();}, cen = (r: Ring) => {let x = 0, y = 0; r.forEach((p) => {x += p[0]; y += p[1];}); return [x / r.length, y / r.length];}, aus = (r: Ring) => cen(r)[1] < -10 && cen(r)[0] > 110;
  const t = paint(W, H, (c) => {
    c.fillStyle = '#000'; c.fillRect(0, 0, W, H); c.save(); px(AFR, c); c.clip(); c.fillStyle = '#f00'; D.tierra.forEach((r) => {px(r, c); c.fill();}); c.restore();
    c.fillStyle = '#00f'; D.tierra.filter(aus).forEach((r) => {px(r, c); c.fill();}); c.fillStyle = '#0f0'; D.india.forEach((r) => {px(r, c); c.fill();});
  }); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true;
  const base = (lo: number, la: number, r: number) => {const a = (lo * Math.PI) / 180, f = (la * Math.PI) / 180, e = new THREE.Vector3(-Math.sin(a), Math.cos(a), 0), n = new THREE.Vector3(-Math.sin(f) * Math.cos(a), -Math.sin(f) * Math.sin(a), Math.cos(f)), u = new THREE.Vector3(Math.cos(f) * Math.cos(a), Math.cos(f) * Math.sin(a), Math.sin(f)); return new THREE.Matrix4().makeBasis(e.clone().multiplyScalar(Math.cos(r)).addScaledVector(n, Math.sin(r)), n.clone().multiplyScalar(Math.cos(r)).addScaledVector(e, -Math.sin(r)), u);};
  // [pivote, posición antigua, giro antiguo]; se guarda la rotación INVERSA (de la pantalla a la posición de hoy)
  const P: [Ring[0], Ring[0], number][] = [[[25, 5], [17, -14], 0.12], [[79, 21], [63, -30], 0.95], [[134, -25], [108, -52], 0.5]], R = mapas[0].u.plR.value as THREE.Matrix3[];
  mapas.forEach((m) => {m.u.plM.value = t; m.u.plT.value = D.map.placas; m.u.plH.value = D.hT.placas; m.u.plR.value = R;});
  /** Devuelve dónde está ahora la India. */
  return (pal: number, v: number): [number, number] => {
    mapas.forEach((m) => (m.u.pal.value = pal)); const w = clamp(v), pos = (i: number): [number, number] => {const [a, b] = P[i], k = i === 1 ? clamp(w * 1.15) : w; return [lerp(b[0], a[0], k), lerp(b[1], a[1], i === 1 ? Math.pow(w, 0.9) : w)];};
    P.forEach(([a, , g], i) => {const [lo, la] = pos(i); R[i].setFromMatrix4(base(a[0], a[1], 0).multiply(base(lo, la, g * (1 - w)).transpose()));}); return pos(1);
  };
};
