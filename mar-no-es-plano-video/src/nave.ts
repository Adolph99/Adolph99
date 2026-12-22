// Portacontenedores en 3D iluminado por el mismo sol que el mapa: sombra propia, sombra en el agua y estela de espuma. Proa hacia −z; eslora ≈ 0,92.
import * as THREE from 'three';
import {clamp, lerp, rnd} from './engine';
import {paint} from './kit';
import {RUIDO, SOL, Vec} from './luz';
const B = 0.074; // media manga
const manga = (u: number, cub: boolean) => {const a = cub ? 0.17 : 0.27, p = Math.min(u / a, 1), k = cub ? 1 - Math.pow(1 - p, 2.5) : 1 - Math.pow(1 - p, 1.7); const s = clamp((u - (cub ? 0.92 : 0.84)) / (cub ? 0.08 : 0.16)); return B * k * (1 - (cub ? 0.13 : 0.38) * s * s);};
const Z = (u: number) => -0.46 + 0.92 * u, arrufo = (u: number) => 0.040 + 0.013 * Math.pow(clamp(1 - u / 0.2), 1.5);
/** Banda del casco entre dos alturas (0 = flotación, 1 = cubierta), por los dos costados y la popa. */
const banda = (h0: number, h1: number, extra = 0) => {
  const n = 72, P: number[] = [], I: number[] = []; const pt = (u: number, h: number, s: number) => {const y = lerp(-0.02, arrufo(u) + extra * (h === 1 ? 1 : 0), h), b = lerp(manga(u, false), manga(u, true), Math.pow(h, 0.8)); P.push(s * b, y, Z(u) - 0.012 * h * clamp(1 - u / 0.1));};
  for (const s of [-1, 1]) for (let i = 0; i <= n; i++) {const u = Math.pow(i / n, 1.35); for (let j = 0; j <= 4; j++) pt(u, lerp(h0, h1, j / 4), s);}
  for (let q = 0; q < 2; q++) for (let i = 0; i < n; i++) for (let j = 0; j < 4; j++) {const a = q * (n + 1) * 5 + i * 5 + j, b = a + 5; q ? I.push(a, a + 1, b, a + 1, b + 1, b) : I.push(a, b, a + 1, a + 1, b, b + 1);}
  const o = P.length / 3; for (let j = 0; j <= 4; j++) for (const s of [-1, 1]) pt(1, lerp(h0, h1, j / 4), s); for (let j = 0; j < 4; j++) {const a = o + j * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
};
const cubierta = () => {const n = 60, P: number[] = [], I: number[] = []; for (let i = 0; i <= n; i++) {const u = Math.pow(i / n, 1.35); for (const s of [-1, 1]) P.push(s * manga(u, true) * 0.985, arrufo(u) - 0.001, Z(u) - 0.012 * clamp(1 - u / 0.1));} for (let i = 0; i < n; i++) {const a = i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);} const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;};
const COL = ['#a8402c', '#b9502f', '#2d6a90', '#3b83a6', '#b4c2c6', '#d8d4c4', '#2f7354', '#cf8330', '#3f5180', '#8a3d38', '#c3c8c6', '#c65a36'];
const ESTELA = RUIDO + `varying vec2 u; uniform float t,op,lar; uniform vec3 sol;
  float hb(float y){float p=clamp(y/.27,0.,1.); return .074*(1.-pow(1.-p,1.7));}
  float enc(vec2 p){float a=fb(p),b=fb(p*2.7+11.); return a*.62+b*.38;}
  void main(){float y=(1.-u.y)*9.-.04, x=(u.x-.5)*7., ax=abs(x); if(y<-.03)discard;
    vec2 q=vec2(x,y-t*.055); float g=enc(q*vec2(26.,17.)), f=enc(q*vec2(64.,46.)+3.);
    // espuma pegada al casco
    float d=ax-hb(y), den=(y<.95?1.:0.)*smoothstep(-.02,.0,d)*exp(-max(d,0.)*mix(95.,42.,clamp(y,0.,1.)))*(.75+.35*smoothstep(.0,.08,y))*1.15;
    // ola de proa: brazos en V con crestas escalonadas
    float yb=max(y-.02,0.), arm=.03+.235*yb, w=.006+.030*yb, c=(ax-arm)/w; float cr=exp(-c*c*1.1)*exp(-yb*.62); float peine=.55+.45*sin((yb-ax*1.6)*46.+g*5.); den+=cr*peine*1.05*smoothstep(0.,.05,yb);
    // chorro de las hélices
    float ys=max(y-.93,0.), ws=.050+.030*sqrt(ys)+.016*ys; float ch=smoothstep(ws,ws*.45,ax)*step(.93,y); den+=ch*exp(-ys*.7)*.80; float bor=exp(-pow((ax-ws*.86)/(.012+.01*ys),2.))*step(.93,y)*exp(-ys*.33); den+=bor*.55;
    float e=smoothstep(1.-den,1.28-den,g*.75+f*.55); // encaje de espuma: umbral según densidad
    // agua batida, turquesa, que dura más
    float teal=ch*exp(-ys*.26)*.55+cr*.22+den*.25;
    // ondas de Kelvin entre los brazos
    float ond=sin(yb*38.-ax*ax*30.+g*1.5)*smoothstep(arm,arm*.55,ax)*step(.95,y)*exp(-ys*.6)+sin((yb*.8-ax*2.1)*52.)*exp(-c*c*.25)*exp(-yb*.5)*.8;
    float luzE=.80+.45*(f-.4); vec3 esp=vec3(1.02,.98,.90)*luzE*(.55+.45*smoothstep(.2,.7,g)); vec3 tq=vec3(.035,.11,.22); float ao=clamp(abs(ond)*.20,0.,.3); vec3 oc=ond>0.?vec3(.30,.42,.44):vec3(.0,.012,.02);
    float A=clamp(teal,0.,.75); vec3 col=tq; col=mix(col,oc,ao/(ao+A+.001)); A=max(A,ao); col=mix(col,esp,e); A=max(A,e*.95); A*=smoothstep(lar,lar*.45,y)*smoothstep(3.5,2.6,ax)*op; gl_FragColor=vec4(col,A);}`;
export const nave = (scene: THREE.Object3D) => {
  const g = new THREE.Group(), q = new THREE.Group(); scene.add(g); g.add(q); const mats: THREE.Material[] = []; const M = (color: string, r = 0.7, o: THREE.MeshStandardMaterialParameters = {}) => {const m = new THREE.MeshStandardMaterial({color, roughness: r, metalness: 0.05, transparent: true, ...o}); mats.push(m); return m;};
  const pon = (geo: THREE.BufferGeometry, m: THREE.Material, p: Vec = [0, 0, 0]) => {const x = new THREE.Mesh(geo, m); x.position.set(...p); x.castShadow = x.receiveShadow = true; x.renderOrder = 30; x.frustumCulled = false; q.add(x); return x;}, caja = (w: number, h: number, d: number, m: THREE.Material, p: Vec) => pon(new THREE.BoxGeometry(w, h, d), m, p);
  const bl = M('#dfe2dd', 0.55), osc = M('#0d1418', 0.25, {metalness: 0.3}), acero = M('#59626a', 0.6), nar = M('#e0591f', 0.5);
  pon(banda(0, 0.45), M('#a63325', 0.7, {side: THREE.DoubleSide})); pon(banda(0.45, 0.485), M('#d9d9d0', 0.6, {side: THREE.DoubleSide})); pon(banda(0.485, 1, 0.004), M('#2a5274', 0.42, {side: THREE.DoubleSide, metalness: 0.2})); pon(cubierta(), M('#7c4637', 0.85, {side: THREE.DoubleSide}));
  // contenedores, uno a uno
  const tx = paint(96, 96, (c) => {c.fillStyle = '#fff'; c.fillRect(0, 0, 96, 96); for (let i = 0; i < 96; i += 6) {c.fillStyle = 'rgba(0,0,0,.16)'; c.fillRect(0, i, 96, 3);} for (let i = 0; i < 26; i++) {c.fillStyle = `rgba(60,34,18,${0.05 + 0.1 * rnd(i, 4)})`; c.fillRect(rnd(i, 1) * 96, rnd(i, 2) * 96, 4 + 18 * rnd(i, 3), 2 + 6 * rnd(i, 5));} c.strokeStyle = 'rgba(0,0,0,.62)'; c.lineWidth = 7; c.strokeRect(0, 0, 96, 96);}); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  const W = 0.0079, H = 0.0088, L = 0.0345, T = new THREE.Object3D(), lista: {p: Vec; c: THREE.Color}[] = []; let bay = 0;
  for (const [z0, n, alto] of [[-0.372, 6, 5], [-0.112, 8, 8], [0.228, 5, 7]] as Vec[]) for (let b = 0; b < n; b++, bay++) {
    const z = z0 + b * (L + 0.0042), u = (z + 0.46) / 0.92, med = Math.min(manga(Math.max(0, u - 0.02), true), manga(Math.min(1, u + 0.02), true)) - 0.003, na = Math.floor((2 * med) / W), base = arrufo(u) + 0.003, tope = Math.max(2, alto - (z0 < -0.3 ? Math.max(0, 3 - b) : 0) - Math.floor(rnd(bay, 9) * 2.4));
    caja(na * W, 0.003, L, acero, [0, base - 0.001, z]); if (b) caja(na * W * 0.99, H * 3.4, 0.0016, acero, [0, base + H * 1.7, z - L / 2 - 0.0021]);
    for (let k = 0; k < na; k++) {const lote = Math.floor(rnd(bay * 7 + Math.floor(k / 3), 21) * 12), h = Math.max(1, tope - (rnd(bay * 31 + k, 5) > 0.8 ? 1 : 0) - (rnd(bay * 17 + Math.floor(k / 4), 6) > 0.82 ? 1 : 0)); for (let j = 0; j < h; j++) {if (j < h - 3 && k > 0 && k < na - 1) continue; const r = rnd(bay * 101 + k * 13 + j, 8), c = new THREE.Color(COL[r > 0.45 ? lote : Math.floor(rnd(bay * 53 + k * 7 + j, 3) * 12)]).offsetHSL(0, -0.12, 0).multiplyScalar(0.8 + 0.5 * rnd(k + j * 9 + bay * 3, 12)); lista.push({p: [(k - (na - 1) / 2) * W, base + H * (j + 0.5), z], c});}}
  }
  const inst = new THREE.InstancedMesh(new THREE.BoxGeometry(W * 0.95, H * 0.97, L), M('#ffffff', 0.62, {map: tx}), lista.length); lista.forEach(({p, c}, i) => {T.position.set(...p); T.updateMatrix(); inst.setMatrixAt(i, T.matrix); inst.setColorAt(i, c);}); inst.castShadow = inst.receiveShadow = true; inst.renderOrder = 30; inst.frustumCulled = false; q.add(inst);
  // puente
  const zp = -0.139, yp = 0.043; caja(0.118, 0.084, 0.017, bl, [0, yp + 0.042, zp]); caja(0.153, 0.0085, 0.013, bl, [0, yp + 0.088, zp]); caja(0.1535, 0.0042, 0.0134, osc, [0, yp + 0.0888, zp]); caja(0.066, 0.004, 0.013, bl, [0, yp + 0.0945, zp]); for (let j = 0; j < 7; j++) caja(0.1185, 0.0026, 0.0174, osc, [0, yp + 0.018 + j * 0.0095, zp]);
  caja(0.0022, 0.022, 0.0022, bl, [0, yp + 0.107, zp]); caja(0.018, 0.0015, 0.002, bl, [0, yp + 0.111, zp]); for (const s of [-1, 1]) {const e = pon(new THREE.SphereGeometry(0.0042, 14, 10), bl, [s * 0.024, yp + 0.1, zp]); void e; const bo = pon(new THREE.CapsuleGeometry(0.0036, 0.012, 4, 8), nar, [s * 0.066, yp + 0.028, zp]); bo.rotation.x = Math.PI / 2;}
  // chimenea
  const zc = 0.196; caja(0.1, 0.052, 0.02, bl, [0, yp + 0.026, zc]); caja(0.036, 0.040, 0.021, M('#17405c', 0.5), [0, yp + 0.071, zc]); caja(0.0365, 0.008, 0.0215, bl, [0, yp + 0.074, zc]); for (const s of [-1, 0, 1]) pon(new THREE.CylinderGeometry(0.0034, 0.0034, 0.012, 12), osc, [s * 0.010, yp + 0.095, zc]);
  // proa: palo, molinetes y escotilla
  caja(0.0022, 0.034, 0.0022, bl, [0, 0.067, -0.432]); caja(0.024, 0.005, 0.008, acero, [0, 0.055, -0.415]); for (const s of [-1, 1]) pon(new THREE.CylinderGeometry(0.0042, 0.0042, 0.012, 12), acero, [s * 0.017, 0.055, -0.402]).rotation.z = Math.PI / 2; caja(0.05, 0.004, 0.012, acero, [0, 0.045, 0.437]);
  // luz, sombra en el agua y estela
  const l = new THREE.DirectionalLight('#fff0dc', 4.7), tg = new THREE.Object3D(); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.radius = 2.5; l.target = tg; scene.add(l, tg, new THREE.HemisphereLight('#9fc4e6', '#274a66', 2.4));
  const som = new THREE.ShadowMaterial({color: '#00060c', opacity: 0.8, depthTest: false, depthWrite: false}), sp = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.8), som); sp.rotation.x = -Math.PI / 2; sp.receiveShadow = true; sp.renderOrder = 29; sp.frustumCulled = false; g.add(sp);
  const est = new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, uniforms: {t: {value: 0}, op: {value: 1}, lar: {value: 9}, sol: {value: SOL}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: ESTELA}); const e = new THREE.Mesh(new THREE.PlaneGeometry(7, 9), est); e.rotation.x = -Math.PI / 2; e.position.z = 4.5 - 0.5; e.renderOrder = 28; e.frustumCulled = false; q.add(e);
  const UP = new THREE.Vector3(0, 1, 0);
  return {g, /** rumbo en grados (0 = norte); L = eslora; n = normal de la superficie */ set: (p: Vec, E: number, rumbo: number, t: number, {op = 1, n, estela = 1, largo = 9}: {op?: number; n?: Vec; estela?: number; largo?: number} = {}) => {
    g.visible = op > 0.01; g.position.set(...p); g.scale.setScalar(E); q.rotation.y = (-rumbo * Math.PI) / 180; g.quaternion.setFromUnitVectors(UP, n ? new THREE.Vector3(...n).normalize() : UP); est.uniforms.t.value = t; est.uniforms.lar.value = largo; est.uniforms.op.value = op * estela; mats.forEach((m) => (m.opacity = op)); som.opacity = 0.8 * op;
    tg.position.set(...p); l.position.copy(tg.position).addScaledVector(SOL, 1.5 * E); const c = l.shadow.camera; c.left = c.bottom = -0.62 * E; c.right = c.top = 0.62 * E; c.near = 0.5 * E; c.far = 2.6 * E; c.updateProjectionMatrix(); l.shadow.normalBias = 0.0012 * E; l.shadow.bias = -0.0004;
  }};
};
