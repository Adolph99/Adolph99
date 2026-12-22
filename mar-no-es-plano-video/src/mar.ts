// Piezas del vídeo: barco, mar en calma, rótulos de tiza, globo con el geoide real y corte de la Tierra (2.5D).
import * as THREE from 'three';
import {clamp, lerp, noise1, rnd, smooth} from './engine';
import {box, cyl, mat, normalTex, paint} from './kit';
import {D, geoide, mapaTex} from './datos';
export type Vec = [number, number, number];
export const C = {noche: '#04101c', hondo: '#062a4d', mar: '#0b5f8f', turq: '#2fe0d2', crema: '#fff8ea', sol: '#ffc928', coral: '#ff5d3f', lava: '#ff7a2a', violeta: '#6a3fe0'};
export const grp = (...m: THREE.Object3D[]) => {const g = new THREE.Group(); g.add(...m); return g;};
export const v3 = (p: Vec) => new THREE.Vector3(...p);

// ---------- barco (6 m de eslora, proa hacia +x, línea de flotación en y=0) ----------
export const barco = () => {
  const N = 26, M = 14, pos: number[] = [], col: number[] = [], idx: number[] = []; const roj = new THREE.Color('#d8402c'), bla = new THREE.Color('#fdf6e6'), tur = new THREE.Color('#138a92'), c = new THREE.Color();
  const manga = (u: number) => 1.12 * Math.pow(Math.max(0, 1 - Math.pow(clamp((u - 0.42) / 0.58), 2.4)), 0.62) * lerp(0.82, 1, smooth(clamp(u / 0.4))), borda = (u: number) => 0.72 + 0.62 * Math.pow(u, 2.6) + 0.1 * Math.pow(1 - u, 3);
  for (let i = 0; i <= N; i++) {const u = i / N, x = lerp(-3, 3, u) , b = manga(u), h = borda(u), q = -0.5 + 0.42 * Math.pow(u, 5);
    for (let j = 0; j <= M; j++) {const a = (j / M) * 2 - 1, k = Math.abs(a), y = lerp(q, h, Math.pow(k, 1.7)), z = Math.sign(a) * b * Math.pow(k, 0.55); pos.push(x + Math.max(0, y) * 0.28 * u * u, y, z); const r = (y - q) / (h - q); c.copy(y < 0.12 ? roj : r > 0.86 ? tur : bla); col.push(c.r, c.g, c.b); if (i < N && j < M) {const p = i * (M + 1) + j; idx.push(p, p + 1, p + M + 1, p + 1, p + M + 2, p + M + 1);}}}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
  const casco = new THREE.Mesh(g, new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.45, side: THREE.DoubleSide})); casco.castShadow = casco.receiveShadow = true;
  const S = new THREE.Shape(); for (let i = 0; i <= N; i++) {const u = i / N; S[i ? 'lineTo' : 'moveTo'](lerp(-3, 3, u), manga(u) * 0.86);} for (let i = N; i >= 0; i--) S.lineTo(lerp(-3, 3, i / N), -manga(i / N) * 0.86);
  const cub = new THREE.Mesh(new THREE.ShapeGeometry(S), mat('#b9824d', 0.8)); cub.rotation.x = -Math.PI / 2; cub.position.y = 0.5; cub.receiveShadow = true;
  const popa = new THREE.Mesh(new THREE.PlaneGeometry(1.84, 1.1), mat('#fdf6e6', 0.6, {side: THREE.DoubleSide})); popa.position.set(-2.98, 0.3, 0); popa.rotation.y = Math.PI / 2;
  const blanco = mat('#fbf3e2', 0.55), teal = mat('#138a92', 0.5), vid = mat('#0d2f45', 0.12, {metalness: 0.4, emissive: '#ffb45e', emissiveIntensity: 0.35}), osc = mat('#23313c', 0.6);
  const cab = grp(box(1.5, 1.35, 1.35, blanco, [-1.35, 1.15, 0]), box(1.95, 0.1, 1.65, teal, [-1.28, 1.88, 0]), box(1.52, 0.14, 1.37, teal, [-1.35, 0.72, 0]), box(0.04, 0.5, 1.05, vid, [-0.59, 1.36, 0]), box(0.5, 0.5, 0.03, vid, [-1.05, 1.36, 0.68]), box(0.5, 0.5, 0.03, vid, [-1.68, 1.36, 0.68]), box(0.5, 0.5, 0.03, vid, [-1.05, 1.36, -0.68]), box(0.5, 0.5, 0.03, vid, [-1.68, 1.36, -0.68]));
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.06, 10, 24), mat('#ff5d3f', 0.6)); aro.position.set(-1.36, 0.98, 0.72);
  const mast = grp(cyl(0.035, 0.045, 1.9, osc, [-1.5, 2.8, 0]), box(0.5, 0.03, 0.03, osc, [-1.5, 3.3, 0]), cyl(0.09, 0.11, 0.3, teal, [-1.95, 2.05, 0.35]));
  const luz = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd98a').multiplyScalar(5)})); luz.position.set(-1.5, 3.78, 0);
  const band = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.36, 8, 1), mat('#ff5d3f', 0.8, {side: THREE.DoubleSide, emissive: '#ff5d3f', emissiveIntensity: 0.15})); band.position.set(-1.83, 3.5, 0);
  const cosas = grp(cyl(0.2, 0.2, 0.34, mat('#d9a13b', 0.8), [-0.1, 0.68, 0.5]), box(0.42, 0.26, 0.36, mat('#8a5a35', 0.85), [0.15, 0.63, -0.45]), cyl(0.05, 0.05, 0.3, osc, [2.5, 1.2, 0]));
  const g2 = grp(casco, cub, popa, cab, aro, mast, luz, band, cosas);
  return {g: g2, flota: (t: number, amp = 1) => {g2.rotation.z = noise1(t * 0.7, 21) * 0.025 * amp; g2.rotation.x = noise1(t * 0.6, 22) * 0.04 * amp; band.rotation.y = Math.sin(t * 5) * 0.25;}};
};
export type Barco = ReturnType<typeof barco>;
export const CUBIERTA = 0.52; // altura de la cubierta

// ---------- mar abierto en calma, con brillo y estela ----------
export class Mar {
  mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshPhysicalMaterial>; private n: THREE.Texture; private n0: number;
  constructor(scene: THREE.Object3D, public amp = 0.05, color: THREE.ColorRepresentation = '#0a4a6b', size = 900, rough = 0.16) {
    const g = new THREE.PlaneGeometry(size, size, 220, 220); g.rotateX(-Math.PI / 2); const P = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) {const f = (x: number) => Math.sign(x) * Math.pow(Math.abs(x) / (size / 2), 2.6) * (size / 2); P.setX(i, f(P.getX(i))); P.setZ(i, f(P.getZ(i)));}
    const uv = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) uv.setXY(i, P.getX(i) / 9, P.getZ(i) / 9); this.n0 = P.count;
    this.n = normalTex('agua', 1, 4); this.n.anisotropy = 8;
    this.mesh = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({color, roughness: rough, metalness: 0.05, normalMap: this.n, normalScale: new THREE.Vector2(0.2, 0.2), specularIntensity: 1})); this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; scene.add(this.mesh);
  }
  h(x: number, z: number, t: number) {return this.amp * (Math.sin(x * 0.35 + z * 0.5 - t * 1.2) * 0.5 + Math.sin(x * 0.8 - z * 0.6 - t * 1.7) * 0.3 + Math.sin(x * 1.7 + z * 1.3 - t * 2.4) * 0.2);}
  /** vx = velocidad aparente (el barco queda quieto y el agua corre hacia atrás). */
  update(t: number, vx = 0) {const P = this.mesh.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < this.n0; i++) {const x = P.getX(i), z = P.getZ(i); P.setY(i, Math.abs(x) < 60 && Math.abs(z) < 60 ? this.h(x + vx * t, z, t) : 0);} P.needsUpdate = true; this.mesh.geometry.computeVertexNormals(); this.n.offset.set(((vx * t) / 9) % 1, (t * 0.02) % 1);}
}
/** Estela en V detrás del barco. */
export const estela = (scene: THREE.Object3D) => {
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {t: {value: 0}, k: {value: 1}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 u; uniform float t,k; float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    void main(){float d=1.-u.x, y=abs(u.y-.5)*2.; float w=.06+d*.8; float e=exp(-pow((y-w)/(.03+d*.05),2.)); float c=exp(-pow(y/(.09+d*.12),2.))*exp(-d*3.); float q=n(vec2(d*46.+t*9.,u.y*30.)); float a=(e*.6+c)*smoothstep(.25,.75,q+.25*c)*exp(-d*2.6)*smoothstep(0.,.03,d); gl_FragColor=vec4(vec3(.85,.97,1.)*1.1,a*.75*k);}`});
  const g = new THREE.Mesh(new THREE.PlaneGeometry(26, 9), m); g.rotation.x = -Math.PI / 2; g.position.set(-10.4, 0.07, 0); g.renderOrder = 2; scene.add(g); return {mesh: g, update: (t: number, k = 1) => {m.uniforms.t.value = t; m.uniforms.k.value = k;}};
};

// ---------- rótulos y líneas ----------
export type Rot = {mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>; set: (k: number, op?: number) => void; w: number; h: number};
/** Rótulo de tiza en 3D. alto = altura de la letra en unidades del mundo. set(k) lo escribe de izquierda a derecha. */
export const rotulo = (text: string, alto: number, {color = C.crema as string, font = 'Tiza', weight = 700, glow = 1, sombra = 0.5, sobre = true} = {}): Rot => {
  const L = text.split('\n'), px = 170, c0 = document.createElement('canvas').getContext('2d')!; c0.font = `${weight} ${px}px ${font}`; const w = Math.max(...L.map((l) => c0.measureText(l).width)) + 80, h = L.length * px * 1.08 + 70;
  const tx = paint(Math.ceil(w), Math.ceil(h), (c) => {c.font = `${weight} ${px}px ${font}`; c.textAlign = 'center'; c.textBaseline = 'middle'; L.forEach((l, i) => {const y = 35 + px * 1.08 * (i + 0.5); if (sombra) {c.shadowColor = `rgba(0,10,20,${sombra})`; c.shadowBlur = 26; c.fillStyle = color; c.fillText(l, w / 2, y);} c.shadowBlur = 0; c.fillStyle = color; c.strokeStyle = color; c.lineWidth = 7; c.lineJoin = 'round'; c.globalAlpha = 0.42; for (const [a, b] of [[-3, 0], [3, 0], [0, 3], [0, -3]]) c.fillText(l, w / 2 + a, y + b); c.globalAlpha = 1; c.strokeText(l, w / 2, y); c.fillText(l, w / 2, y);});});
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, depthTest: !sobre, side: THREE.DoubleSide, uniforms: {tx: {value: tx}, k: {value: 0}, op: {value: 1}, gl: {value: glow}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; uniform sampler2D tx; uniform float k,op,gl; void main(){vec4 c=texture2D(tx,u); float a=c.a*op*smoothstep(k*1.12,k*1.12-.1,u.x); if(a<.004)discard; gl_FragColor=vec4(c.rgb*gl,a);}'});
  const s = alto / px, mesh = new THREE.Mesh(new THREE.PlaneGeometry(w * s, h * s), m); mesh.renderOrder = 20; return {mesh, w: w * s, h: h * s, set: (k, op = 1) => {m.uniforms.k.value = k; m.uniforms.op.value = op; mesh.visible = k > 0.001 && op > 0.001;}};
};
/** Tubo luminoso a lo largo de una curva; set(k) lo dibuja progresivamente. */
export const trazo = (pts: Vec[], r: number, color: THREE.ColorRepresentation, k = 1.6, {dash = 0, sobre = false, seg = 160} = {}) => {
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(v3)), seg, r, 6); const m = new THREE.ShaderMaterial({transparent: true, depthTest: !sobre, depthWrite: false, uniforms: {c: {value: new THREE.Color(color).multiplyScalar(k)}, k: {value: 1}, d: {value: dash}, op: {value: 1}, f: {value: 0}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; uniform vec3 c; uniform float k,d,op,f; void main(){if(u.x>k||(d>0.&&fract(u.x*d-f)>.55))discard; gl_FragColor=vec4(c,op);}'});
  const mesh = new THREE.Mesh(g, m); mesh.renderOrder = 15; mesh.frustumCulled = false; return {mesh, set: (q: number, op = 1, flow = 0) => {m.uniforms.k.value = q; m.uniforms.op.value = op; m.uniforms.f.value = flow; mesh.visible = q > 0.001 && op > 0.001;}};
};
/** n flechas instanciadas; set(i, base, dirección, largo). */
export class Flechas {
  g = new THREE.Group(); private a: THREE.InstancedMesh; private b: THREE.InstancedMesh; private o = new THREE.Object3D(); private up = new THREE.Vector3(0, 1, 0); private d = new THREE.Vector3();
  constructor(scene: THREE.Object3D, public n: number, color: THREE.ColorRepresentation, k = 1.4, private r = 0.05, sobre = true) {const m = new THREE.MeshBasicMaterial({color: new THREE.Color(color).multiplyScalar(k), transparent: true, depthTest: !sobre, fog: false}); const c = new THREE.CylinderGeometry(1, 1, 1, 8), p = new THREE.ConeGeometry(1, 1, 14); c.translate(0, 0.5, 0); p.translate(0, 0.5, 0); this.a = new THREE.InstancedMesh(c, m, n); this.b = new THREE.InstancedMesh(p, m, n); this.a.frustumCulled = this.b.frustumCulled = false; this.a.renderOrder = this.b.renderOrder = 16; this.g.add(this.a, this.b); scene.add(this.g);}
  set(i: number, p: Vec, dir: Vec, L: number) {const r = this.r * clamp(L * 3), o = this.o; this.d.set(...dir).normalize(); o.quaternion.setFromUnitVectors(this.up, this.d); const hd = Math.min(L * 0.5, this.r * 5); o.position.set(...p); o.scale.set(r, Math.max(1e-4, L - hd), r); o.updateMatrix(); this.a.setMatrixAt(i, o.matrix); o.position.addScaledVector(this.d, L - hd); o.scale.set(r * 2.7, Math.max(1e-4, hd), r * 2.7); o.updateMatrix(); this.b.setMatrixAt(i, o.matrix); this.a.instanceMatrix.needsUpdate = this.b.instanceMatrix.needsUpdate = true;}
}
export const estrellas = (scene: THREE.Object3D, n = 900, R = 60, k = 1) => {const p = new Float32Array(n * 3), c = new Float32Array(n * 3); for (let i = 0; i < n; i++) {const u = rnd(i, 1) * 2 - 1, a = rnd(i, 2) * 6.283, s = Math.sqrt(1 - u * u); p.set([Math.cos(a) * s * R, u * R, Math.sin(a) * s * R], i * 3); const b = (0.15 + Math.pow(rnd(i, 3), 5) * 1.2) * k; c.set([b * 0.8, b * 0.95, b * 1.1], i * 3);} const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({size: 2.2, sizeAttenuation: false, vertexColors: true, fog: false, transparent: true})); m.frustumCulled = false; scene.add(m); return m;};

// ---------- globo con el geoide REAL (EGM96) ----------
export const dir = (lat: number, lon: number, r = 1): Vec => {const a = (lat * Math.PI) / 180, o = (lon * Math.PI) / 180; return [Math.cos(a) * Math.cos(o) * r, Math.sin(a) * r, -Math.cos(a) * Math.sin(o) * r];};
export const HUECO = {lat: 4.8, lon: 78.8, m: -107}; // mínimo real del geoide
const RUIDO = 'float h31(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));} float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);} float fb(vec3 p){return n3(p)*.5+n3(p*2.03)*.25+n3(p*4.1)*.125+n3(p*8.2)*.0625;}\n';
export class Globo {
  g = new THREE.Group(); u: Record<string, {value: any}>; atm: THREE.ShaderMaterial;
  constructor(scene: THREE.Object3D, seg = 420) {
    const nx = seg, ny = seg >> 1, uv = new Float32Array((nx + 1) * (ny + 1) * 2), pos = new Float32Array((nx + 1) * (ny + 1) * 3), id: number[] = [];
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {const k = j * (nx + 1) + i; uv[k * 2] = i / nx; uv[k * 2 + 1] = j / ny; pos.set(dir(90 - (j / ny) * 180, (i / nx) * 360 - 180), k * 3); if (i < nx && j < ny) id.push(k, k + nx + 1, k + 1, k + 1, k + nx + 1, k + nx + 2);}
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); G.setIndex(id);
    this.u = {geo: {value: D.geoTex}, mapa: {value: mapaTex()}, ex: {value: 0}, col: {value: 0}, lin: {value: 0}, t: {value: 0}, sol: {value: new THREE.Vector3(0.6, 0.5, 0.6).normalize()}, cam: {value: new THREE.Vector3()}, foco: {value: new THREE.Vector3(...dir(HUECO.lat, HUECO.lon))}, fk: {value: 0}, cut: {value: new THREE.Vector4(0, 0, 0, 0)}, dark: {value: 1}};
    const m = new THREE.ShaderMaterial({uniforms: this.u, side: THREE.DoubleSide,
      vertexShader: 'uniform sampler2D geo; uniform float ex; varying vec2 u; varying vec3 d,w; void main(){u=uv; d=normalize(position); float N=texture2D(geo,u).r/107.; vec4 p=modelMatrix*vec4(d*(1.+ex*N),1.); w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p;}',
      fragmentShader: RUIDO + `uniform sampler2D geo,mapa; uniform float ex,col,lin,t,fk,dark; uniform vec3 sol,cam,foco; uniform vec4 cut; varying vec2 u; varying vec3 d,w;
      vec3 rampa(float n){ // −107 m violeta → azul → turquesa → amarillo → coral +85 m
        vec3 a=vec3(.20,.03,.42),b=vec3(.10,.10,.62),c=vec3(.02,.30,.62),e=vec3(.03,.58,.56),f=vec3(.80,.66,.16),g=vec3(.95,.26,.10);
        float x=clamp((n+107.)/192.,0.,1.)*5.; return x<1.?mix(a,b,x):x<2.?mix(b,c,x-1.):x<3.?mix(c,e,x-2.):x<4.?mix(e,f,x-3.):mix(f,g,x-4.);}
      void main(){
        float lon=u.x*6.28318-3.14159; if(cut.w>.5){float a=mod(lon-cut.x+6.28318,6.28318); if(a<cut.y&&d.y<cut.z)discard;}
        vec2 px=vec2(1./720.,1./360.); float N=texture2D(geo,u).r; float cl=max(.12,sqrt(1.-d.y*d.y));
        float dx=(texture2D(geo,u+vec2(px.x*1.5,0.)).r-texture2D(geo,u-vec2(px.x*1.5,0.)).r)/107./(3.*px.x*6.28318*cl), dy=(texture2D(geo,u-vec2(0.,px.y*1.5)).r-texture2D(geo,u+vec2(0.,px.y*1.5)).r)/107./(3.*px.y*3.14159);
        vec3 e=normalize(vec3(d.z,0.,-d.x)), nn=cross(d,e); vec3 n=normalize(d-ex*(dx*e+dy*nn));
        vec3 M=texture2D(mapa,u).rgb; float tierra=smoothstep(.4,.6,M.r); vec2 mp=vec2(1./2048.,1./1024.); float rx=texture2D(mapa,u+vec2(mp.x,0.)).b-texture2D(mapa,u-vec2(mp.x,0.)).b, ry=texture2D(mapa,u-vec2(0.,mp.y)).b-texture2D(mapa,u+vec2(0.,mp.y)).b;
        vec3 V=normalize(cam-w); vec3 nt=normalize(n-(rx*e+ry*nn)*2.2); float ld=max(0.,dot(nt,sol)), lo=max(0.,dot(n,sol));
        vec3 agua=mix(vec3(.006,.045,.10),vec3(.02,.16,.27),.35+.65*fb(d*5.+vec3(0.,0.,t*.03))); agua=mix(agua,rampa(N)*.62,col);
        float r=max(0.,dot(reflect(-sol,n),V)); vec3 o=agua*(.30+.95*lo)+vec3(.55,.85,1.)*(pow(r,60.)*.55+pow(r,9.)*.07)*(1.-.5*col);
        float f=N/10.; float ln=1.-smoothstep(0.,1.4,abs(fract(f-.5)-.5)/max(fwidth(f),1e-4)); o+=ln*lin*mix(vec3(.15,.75,.85),vec3(.75,.95,1.),.3)*.38;
        vec3 ti=mix(vec3(.055,.075,.095),vec3(.24,.27,.27),M.b)*(.35+1.35*ld); ti=mix(ti,rampa(N)*.24*(.4+ld),col*.45); o=mix(o,ti,tierra); o+=M.g*vec3(.10,.62,.72)*.55*(1.-.35*col);
        float q=acos(clamp(dot(d,foco),-1.,1.)); if(fk>0.){float an=abs(q-(.10+.16*fract(t*.45))); o+=fk*vec3(.2,.95,1.)*exp(-an*an*9000.)*(1.-fract(t*.45))*1.3;}
        float fr=pow(1.-max(0.,dot(n,V)),3.); o+=vec3(.05,.42,.75)*fr*.75; if(!gl_FrontFacing)o=vec3(.02,.05,.08); gl_FragColor=vec4(o*dark,1.);}`});
    const s = new THREE.Mesh(G, m); s.frustumCulled = false; this.g.add(s);
    this.atm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending, uniforms: {k: {value: 1}}, vertexShader: 'varying vec3 n,p; void main(){n=normalize(normalMatrix*normal); vec4 q=modelViewMatrix*vec4(position,1.); p=q.xyz; gl_Position=projectionMatrix*q;}', fragmentShader: 'varying vec3 n,p; uniform float k; void main(){float f=max(0.,dot(-n,normalize(-p))); gl_FragColor=vec4(vec3(.03,.30,.72)*pow(f*1.75,4.6)*.75*k,1.);}'});
    this.g.add(new THREE.Mesh(new THREE.SphereGeometry(1.2, 64, 48), this.atm)); scene.add(this.g);
  }
  set(o: {ex?: number; col?: number; lin?: number; t?: number; fk?: number; dark?: number}, cam?: THREE.Camera) {for (const k in o) this.u[k].value = (o as Record<string, number>)[k]; if (cam) this.u.cam.value.copy(cam.position);}
  /** Punto de la superficie deformada. */
  p(lat: number, lon: number, alt = 0): Vec {return dir(lat, lon, 1 + (this.u.ex.value as number) * (geoide(lat, lon) / 107) + alt);}
}
/** Coloca un objeto tumbado sobre el globo, con su +y hacia el norte y mirando hacia fuera. */
export const sobreGlobo = (o: THREE.Object3D, p: Vec, giro = 0) => {const n = v3(p).normalize(), e = new THREE.Vector3(n.z, 0, -n.x).normalize(), N = new THREE.Vector3().crossVectors(n, e); o.position.set(...p); o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(e, N, n)); o.rotateZ(giro);};

// ---------- corte de la Tierra (2.5D): agua, corteza y manto hecho de granos ----------
export type Bulto = {c: number; w: number; a: number}; // centro, anchura y altura del relieve del mar
export class Corte {
  g = new THREE.Group(); b: Bulto[] = [0, 0, 0].map(() => ({c: 0, w: 3, a: 0})); u: Record<string, {value: any}>; private top: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshPhysicalMaterial>; private n: THREE.Texture; private NX = 200; private NZ = 26;
  constructor(scene: THREE.Object3D, private W = 26, private Z = 26, public fondo = 3.2, M = 15, color: THREE.ColorRepresentation = '#0c6d8d') {
    this.u = {b: {value: [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()]}, t: {value: 0}, D: {value: fondo}, dens: {value: [new THREE.Vector4(0, 0, 1, 0), new THREE.Vector4(0, 0, 1, 0), new THREE.Vector4(0, 0, 1, 0)]}, calor: {value: 0}, borde: {value: 0}, osc: {value: 1}};
    const H = 5; const p = new THREE.PlaneGeometry(W, H + M); p.translate(0, (H - M) / 2, 0);
    const m = new THREE.ShaderMaterial({uniforms: this.u, transparent: false, vertexShader: 'varying vec2 q; void main(){q=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: RUIDO + `varying vec2 q; uniform vec3 b[3]; uniform vec4 dens[3]; uniform float t,D,calor,borde,osc;
      float hs(float x){float s=0.; for(int i=0;i<3;i++){float k=(x-b[i].x)/b[i].y; s+=b[i].z*exp(-k*k);} return s;}
      vec2 h2(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}
      void main(){ float s=hs(q.x), d=s-q.y; if(d<0.)discard; float bed=-D+(fb(vec3(q.x*.7,3.,0.))-.47)*1.1; vec3 c;
        if(q.y>bed){ float k=clamp(d/D,0.,1.); c=mix(vec3(.05,.52,.58),vec3(.012,.07,.17),pow(k,.62)); float r=fb(vec3(q.x*1.3+q.y*.55,t*.18,1.)); c+=vec3(.10,.42,.45)*pow(r,3.)*3.*exp(-d*.75); c+=vec3(.35,1.,1.)*exp(-d*26.)*1.3; c+=vec3(.1,.5,.6)*exp(-d*5.)*.4; vec2 g=q*2.2+vec2(t*.12,t*.05); vec2 i=floor(g); vec2 o=h2(i); float bb=length(fract(g)-.2-o*.6); c+=vec3(.4,.8,.9)*smoothstep(.05,.0,bb)*.25*step(.6,o.x); }
        else { float z=bed-q.y; float dn=0.; for(int i=0;i<3;i++){vec2 e=(q-dens[i].xy)/vec2(dens[i].z*1.25,dens[i].z); dn+=dens[i].w*exp(-dot(e,e)*1.3);}
          // granos: radio según la densidad
          vec2 g=q*3.1+vec2(0.,t*.03); vec2 i=floor(g),f=fract(g); float best=9.; float tn=0.; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 o=vec2(x,y),r=h2(i+o); vec2 pp=o+.5+(r-.5)*.62+.05*sin(t*1.1+r*6.28); float e=length(f-pp)/(.33+.13*r.x+.24*dn); if(e<best){best=e; tn=r.y;}}
          float gr=smoothstep(1.,.86,best); vec3 man=mix(vec3(.30,.085,.055),vec3(.11,.025,.045),clamp(z/9.,0.,1.)); vec3 grn=mix(vec3(.62,.24,.12),vec3(.85,.40,.17),tn)*(.72+.4*(1.-best)); grn=mix(grn,vec3(1.,.62,.20)*1.15,clamp(dn,0.,1.)*.75); grn=mix(grn,vec3(.30,.16,.28),clamp(-dn*1.1,0.,1.));
          man=mix(man,vec3(.055,.03,.10),clamp(-dn,0.,1.)); c=mix(man,grn*(1.-clamp(z/16.,0.,.55)),gr*smoothstep(-1.02,-.35,dn+(.32-tn)*.9)); c+=vec3(1.,.28,.06)*calor*clamp(-dn,0.,1.)*(.25+.6*fb(vec3(q*1.1-vec2(0.,t*.7),t*.2)));
          float cr=smoothstep(1.05,.85,z); vec3 cor=mix(vec3(.20,.17,.17),vec3(.34,.29,.25),fb(vec3(q.x*1.2,q.y*7.,2.))); cor*=.75+.4*step(.5,fract(z*3.2+fb(vec3(q.x*.6,1.,1.)))); c=mix(c,cor,cr); c+=vec3(.75,.62,.42)*exp(-z*9.)*.5;
          for(int i=0;i<3;i++){vec2 e=(q-dens[i].xy)/vec2(dens[i].z*1.25,dens[i].z); float L=length(e); float an=atan(e.y,e.x); c+=borde*step(dens[i].w,-.05)*vec3(.5,.95,1.)*smoothstep(.03,.0,abs(L-.98))*step(.42,fract(an*5.1+t*.15))*1.5;} }
        gl_FragColor=vec4(c*osc,1.);}`});
    const fr = new THREE.Mesh(p, m); this.g.add(fr);
    const tg = new THREE.PlaneGeometry(W, Z, this.NX, this.NZ); tg.rotateX(-Math.PI / 2); tg.translate(0, 0, -Z / 2); const uv = tg.attributes.uv as THREE.BufferAttribute, P = tg.attributes.position as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, P.getX(i) / 7, P.getZ(i) / 7);
    this.n = normalTex('agua', 1, 4); this.top = new THREE.Mesh(tg, new THREE.MeshPhysicalMaterial({color, roughness: 0.2, normalMap: this.n, normalScale: new THREE.Vector2(0.4, 0.4)})); this.top.receiveShadow = true; this.g.add(this.top); scene.add(this.g);
  }
  h(x: number) {return this.b.reduce((s, b) => s + b.a * Math.exp(-(((x - b.c) / b.w) ** 2)), 0);}
  pend(x: number) {return Math.atan((this.h(x + 0.05) - this.h(x - 0.05)) / 0.1);}
  /** dens: [x, y, radio, densidad −1..1] */
  update(t: number, dens: [number, number, number, number][] = []) {
    this.u.t.value = t; this.b.forEach((b, i) => this.u.b.value[i].set(b.c, b.w, b.a)); for (let i = 0; i < 3; i++) this.u.dens.value[i].set(...(dens[i] ?? [0, 0, 1, 0]));
    const P = this.top.geometry.attributes.position as THREE.BufferAttribute; for (let j = 0; j <= this.NZ; j++) for (let i = 0; i <= this.NX; i++) {const k = j * (this.NX + 1) + i, x = P.getX(k), z = -(j / this.NZ) * this.Z; let s = 0; for (const b of this.b) {const e = ((x - b.c) / b.w) ** 2 + (Math.max(0, -z - 1.5) / (b.w * 1.6)) ** 2; s += b.a * Math.exp(-e);} P.setY(k, s);} P.needsUpdate = true; this.top.geometry.computeVertexNormals(); this.n.offset.set(t * 0.01, t * 0.02);
  }
}
