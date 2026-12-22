// Piezas de la toma única: bandera de Panamá, columnas de agua y placas de hace 120 millones de años (giran sobre la propia esfera).
import * as THREE from 'three';
import {clamp, lerp, rnd} from '../engine';
import {D, REG, Ring} from '../datos';
import {SOL, Vec} from '../luz';
import {Mapa, pintura} from '../mapa';
import {paint} from '../kit';
export const banderaPanama = () => {
  return pintura('panama', 3072, (c, ruta, X, Y) => {const [a, b, u, v] = [X(-83.1), X(-77.1), Y(9.75), Y(7.1)], w = (b - a) / 2, h = (v - u) / 2; const estr = (x: number, y: number, r: number, k: string) => {c.fillStyle = k; c.beginPath(); for (let i = 0; i < 10; i++) {const q = -Math.PI / 2 + (i * Math.PI) / 5, z = i % 2 ? r * 0.4 : r; c.lineTo(x + Math.cos(q) * z, y + Math.sin(q) * z);} c.fill();};
    D.PAN.forEach((q) => {ruta(q); c.save(); c.clip(); c.fillStyle = '#f2efe8'; c.fillRect(a, u, 2 * w, 2 * h); c.fillStyle = '#d3202c'; c.fillRect(a + w, u, w, h); c.fillStyle = '#123f9c'; c.fillRect(a, u + h, w, h); estr(a + w * 0.45, u + h * 0.62, 120, '#123f9c'); estr(a + w * 1.42, u + h * 1.25, 120, '#d3202c'); c.restore(); ruta(q); c.lineJoin = 'round'; c.lineWidth = 9; c.strokeStyle = '#fff'; c.stroke();});});
};
export const columna = (scene: THREE.Object3D, color: string, n: number, s0: number) => {
  const L = 0.5, g = new THREE.Group(); scene.add(g); const u = {c: {value: new THREE.Color(color)}, h: {value: 1}, t: {value: 0}, op: {value: 1}};
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 p,n,w,nw; void main(){p=position; n=normalize(normalMatrix*normal); nw=normal; w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 p,n,w,nw; uniform vec3 c; uniform float h,t,op; float hx(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float nn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hx(i),hx(i+vec2(1,0)),f.x),mix(hx(i+vec2(0,1)),hx(i+vec2(1,1)),f.x),f.y);} void main(){vec3 e=vec3(smoothstep(.95,1.,abs(p.x)*2./${L}),smoothstep(.988,1.,abs(p.y)*2.),smoothstep(.95,1.,abs(p.z)*2./${L})); float b=max(max(e.x*e.y,e.y*e.z),e.x*e.z),y=p.y+.5,hy=y*h,d=(1.-y)*h; vec3 f=abs(n); vec2 q=vec2(p.x+p.z,hy); vec3 V=normalize(cameraPosition-w); float fr=pow(1.-abs(dot(normalize(nw),V)),3.);
      float ra=nn(vec2((q.x+d*.45)*9.+t*.2,t*.15))*.6+nn(vec2((q.x+d*.45)*21.-t*.3,3.))*.4,c1=abs(nn(q*13.+vec2(t*.4,t*.25)+2.*nn(q*5.+t*.2))-.5),c2=abs(nn(q*17.-vec2(t*.35,-t*.2)+7.)-.5);
      vec3 o=c*mix(.10,.62,pow(y,1.4)); o+=c*1.5*pow(smoothstep(.40,.95,ra),1.5)*exp(-d*2.4)*.8; o+=vec3(.55,.8,.9)*exp(-(c1+c2)*15.)*exp(-d*3.)*.22; o*=nw.x>.5?1.:nw.y>.5?1.:.72;
      if(nw.y>.5){vec2 r=vec2(p.x,p.z)*16.; float a=nn(r+vec2(t*.5,0.))+.5*nn(r*2.2-vec2(0.,t*.7)),g=a-nn(r+vec2(t*.5+.5,.4))-.5*nn((r+vec2(.5,.4))*2.2-vec2(0.,t*.7)); o=c*(.85+.9*g)+vec3(.8,.9,.95)*pow(clamp(g*1.5,0.,1.),3.)*.8;}
      o+=vec3(.45,.65,.8)*fr*.30+vec3(.75,.88,1.)*b*.26+vec3(.8,.95,1.)*exp(-d*70.)*.45*step(nw.y,.5); gl_FragColor=vec4(o,(.74+.2*b+.2*fr)*op);}`});
  const geo = new THREE.BoxGeometry(L, 1, L), box = new THREE.Mesh(geo, m); box.renderOrder = 23; g.add(box);
  const P = new Float32Array(n * 3), pg = new THREE.BufferGeometry(), at = new THREE.BufferAttribute(P, 3); pg.setAttribute('position', at); const pm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: {op: {value: 0}}, vertexShader: 'void main(){vec4 p=modelViewMatrix*vec4(position,1.); gl_PointSize=44./-p.z; gl_Position=projectionMatrix*p;}', fragmentShader: 'uniform float op; void main(){float a=smoothstep(.40,.22,length(gl_PointCoord-.5)); gl_FragColor=vec4(vec3(1.,.98,.92)*(.75+.5*step(gl_PointCoord.y,.5)),a*op);}'}), pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 24; g.add(pts);
  // sombra arrojada sobre el mapa: la base barrida en dirección contraria al sol
  const su = {s: {value: new THREE.Vector2()}, op: {value: 0.62}}, sm = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: su, vertexShader: 'varying vec2 p; void main(){p=vec2(position.x,-position.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 p; uniform vec2 s; uniform float op; void main(){float a=0.; for(int i=0;i<40;i++){float k=float(i)/39.; vec2 q=abs(p-s*k)-${L / 2}; float d=max(q.x,q.y); a=max(a,smoothstep(.02+.10*k,-.02-.05*k,d)*(1.-.35*k));} float ao=exp(-max(max(abs(p.x),abs(p.y))-${L / 2},0.)*9.)*.5; gl_FragColor=vec4(0.,.012,.03,max(a,ao)*op);}`})); sm.rotation.x = -Math.PI / 2; sm.position.y = 0.012; sm.renderOrder = 21; g.add(sm);
  return {set: (en: Vec, h: number, sal: number, t: number) => {su.s.value.set((-SOL.x / SOL.y) * h, (-SOL.z / SOL.y) * h); g.position.set(...en); g.visible = h > 0.01; box.scale.set(1, h, 1); box.position.y = h / 2; u.h.value = h; u.t.value = t; pm.uniforms.op.value = sal; for (let i = 0; i < n; i++) {const a = rnd(i, s0), b = rnd(i, s0 + 1), c = rnd(i, s0 + 2); P[i * 3] = (a - 0.5) * L * 0.9; P[i * 3 + 1] = h * (0.04 + 0.92 * ((b + 0.012 * Math.sin(t * 1.3 + i)) % 1)); P[i * 3 + 2] = (c - 0.5) * L * 0.9;} at.needsUpdate = true;}};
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
