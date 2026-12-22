// Las esclusas en 3D. El barco sube hacia -z (del mar al lago). y=0 es el mar. Alturas exageradas ×2 respecto al largo para que se entiendan.
import * as THREE from 'three';
import {Built, clamp, lerp, ramp, renderer, rnd, smooth} from './engine';
import {Barco, ESL, barco} from './barco';
import {CIELO, DIA, Dia, V3, baranda, caja, cieloU, cil, copias, fbm, mats} from './materiales';
import {T, altura, pixels} from './tex';
export const L = 132, G = 10, P = L + G, W = 25, H = 17, LAGO = 3 * H, FONDO = 12, BORDE = 3.2; // cámara, macizo de compuerta, paso, ancho, subida, lámina de agua mínima
export const zc = (k: number) => -k * P; // compuerta k (0..3)
const MURO = 12, X2 = W + MURO; // muro central y eje del segundo carril
const FI = 0.33; // ángulo de la compuerta cerrada
// ---------- agua ----------
const AFS = CIELO + `uniform sampler2D wn,refl; uniform float t,ola,hay,alfa,turb,lim; uniform vec3 agua,agua2; uniform vec2 res; varying vec3 Pw; varying vec4 Ps;
  void main(){ vec2 q=Pw.xz; float dd=length(cameraPosition-Pw); vec3 V=(cameraPosition-Pw)/dd; float f=clamp(90./dd,.12,1.);
    vec3 a=texture2D(wn,q*.045+vec2(t*.020,t*.013)).xyz+texture2D(wn,q*.013-vec2(t*.008,t*.011)).xyz+texture2D(wn,q.yx*.11+vec2(-t*.03,t*.024)).xyz*.8-1.4;
    if(turb>0.){a+=(texture2D(wn,q*.08+vec2(t*.09,-t*.07)).xyz-.5)*turb*2.4;}
    vec3 N=normalize(vec3(a.x*ola*f,1.,a.y*ola*f)); float nv=max(dot(N,V),.02); float F=.025+.975*pow(1.-nv,5.); vec3 r=reflect(-V,N); r.y=abs(r.y); vec3 sk=cielo(r,1.); vec3 rf=sk;
    if(hay>.5){vec2 uv=Ps.xy/Ps.w*.5+.5; uv+=N.xz*vec2(.35,.5)*clamp(26./dd,.04,.5); vec4 k=vec4(0.); vec2 e=vec2(.0012,.004)*clamp(60./dd,.3,1.6); for(int i=0;i<8;i++){float g=float(i)-3.5; k+=texture2D(refl,clamp(uv+e*vec2(sin(g*2.4),g),.002,.998))*.125;} rf=mix(sk,k.rgb,k.a);}
    vec3 base=mix(agua,agua2,clamp(a.x*.5+.35,0.,1.)*.5); base*=.75+.45*max(sol.y,0.); vec3 c=mix(base,min(rf,vec3(6.)),F*.92+.03); vec3 hv=normalize(V+sol); c+=vec3(1.,.86,.62)*pow(max(dot(N,hv),0.),380.)*2.6;
    c+=turb*smoothstep(.62,1.05,a.x+a.y+.5)*vec3(.55,.62,.62)*.55; float hz=1.-exp(-dd*lim); c=mix(c,cielo(vec3(-V.x,.02,-V.z),0.),hz);
    gl_FragColor=vec4(c,mix(alfa,1.,F)); }`;
export class Agua {
  rt: THREE.WebGLRenderTarget; cam = new THREE.PerspectiveCamera(); u: Record<string, {value: unknown}>; ms: {m: THREE.Mesh; mat: THREE.ShaderMaterial}[] = []; nivel = 0;
  constructor(public d: Dia) {this.rt = new THREE.WebGLRenderTarget(540, 960, {type: THREE.HalfFloatType}); this.u = {...cieloU(d), wn: {value: T.waternormals}, refl: {value: this.rt.texture}, t: {value: 0}, res: {value: new THREE.Vector2()}, lim: {value: d.niebla}};}
  lamina(w: number, d: number, p: V3, o: {ola?: number; agua?: string; agua2?: string; alfa?: number; geo?: THREE.BufferGeometry; refleja?: boolean} = {}) {
    const mat = new THREE.ShaderMaterial({transparent: (o.alfa ?? 1) < 1, uniforms: {...this.u, ola: {value: o.ola ?? 0.16}, hay: {value: 0}, alfa: {value: o.alfa ?? 1}, turb: {value: 0}, agua: {value: new THREE.Color(o.agua ?? '#0c2a3e')}, agua2: {value: new THREE.Color(o.agua2 ?? '#1b465e')}},
      vertexShader: 'varying vec3 Pw; varying vec4 Ps; void main(){vec4 w=modelMatrix*vec4(position,1.); Pw=w.xyz; Ps=projectionMatrix*viewMatrix*w; gl_Position=Ps;}', fragmentShader: AFS});
    const g = o.geo ?? new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), m = new THREE.Mesh(g, mat); m.position.set(...p); m.renderOrder = 5; this.ms.push({m, mat}); return m;
  }
  /** Reflejo plano real para las láminas que están a la altura `nivel`. */
  pre(r: THREE.WebGLRenderer, sc: THREE.Scene, c: THREE.PerspectiveCamera, y: number) {
    const vis = this.ms.map((q) => q.m.visible); for (const q of this.ms) {q.mat.uniforms.hay.value = Math.abs(q.m.getWorldPosition(new THREE.Vector3()).y - y) < 0.6 ? 1 : 0; q.m.visible = false;}
    if (c.position.y > y + 0.2) {
      const k = this.cam; k.copy(c, false); const e = new THREE.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * y, 0, 0, 1, 0, 0, 0, 0, 1); k.matrixAutoUpdate = false; k.matrixWorldAutoUpdate = false; k.matrixWorld.multiplyMatrices(e, c.matrixWorld); k.matrixWorldInverse.copy(k.matrixWorld).invert(); k.projectionMatrix.copy(c.projectionMatrix); k.projectionMatrix.elements[1] *= 1;
      const q = new THREE.Matrix4().makeScale(1, -1, 1); k.matrixWorld.multiply(q); k.matrixWorldInverse.copy(k.matrixWorld).invert(); k.projectionMatrix.multiply(q); k.projectionMatrixInverse.copy(k.projectionMatrix).invert();
      const a = r.shadowMap.autoUpdate, cp = r.clippingPlanes; r.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 1, 0), -y + 0.05)]; r.setRenderTarget(this.rt); r.clear(); r.render(sc, k); r.setRenderTarget(null); r.clippingPlanes = cp; r.shadowMap.autoUpdate = a;
    }
    this.ms.forEach((q, i) => (q.m.visible = vis[i]));
  }
}
/** Volumen de agua visto en corte: cara translúcida que se oscurece hacia el fondo, con cáusticas. */
export const caraAgua = (u: Record<string, {value: unknown}>, op = 0.4) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: {t: u.t, wn: u.wn, op: {value: op}, alto: {value: 1}, turb: {value: 0}}, vertexShader: 'varying vec3 Pw; varying vec2 u; void main(){u=uv; vec4 w=modelMatrix*vec4(position,1.); Pw=w.xyz; gl_Position=projectionMatrix*viewMatrix*w;}',
  fragmentShader: `uniform float t,op,alto,turb; uniform sampler2D wn; varying vec3 Pw; varying vec2 u; void main(){float d=(1.-u.y)*alto; vec3 c=mix(vec3(.06,.25,.37),vec3(.009,.05,.11),1.-exp(-d*.085)); vec2 q=vec2(Pw.z+Pw.x*.93,Pw.y); float k=texture2D(wn,vec2(q.x*.02+q.y*.012+t*.015,q.x*.004-t*.01)).x; c+=vec3(.18,.40,.55)*pow(k,4.)*exp(-d*.10)*.9; float b=texture2D(wn,q*.05+vec2(0.,-t*.16)).x*texture2D(wn,q*.11+vec2(.3,-t*.23)).y; c+=turb*smoothstep(.20,.50,b)*vec3(.40,.58,.60)*.8; float s=smoothstep(.55,0.,d); c+=s*vec3(.22,.46,.66)*.7; gl_FragColor=vec4(c,mix(op,.86,max(s,1.-exp(-d*.012)))); }`})); m.renderOrder = 6; return m;};
/** Recorta el foco de sombras alrededor de un punto. */
export const enfoca = (dir: THREE.DirectionalLight, d: Dia, p: V3, r: number, D = 650) => {const c = dir.shadow.camera; c.left = c.bottom = -r; c.right = c.top = r; c.near = D * 0.05; c.far = D * 2.2; c.updateProjectionMatrix(); dir.target.position.set(...p); dir.position.set(...d.sol).normalize().multiplyScalar(D).add(dir.target.position); dir.target.updateMatrixWorld();};
/** Cielo, reflejos de entorno, sol con sombras y luz ambiente. */
export const ambiente = (s: THREE.Scene, d: Dia) => {
  s.fog = new THREE.FogExp2(new THREE.Color(d.cH).multiplyScalar(0.95), d.niebla * 2.2);
  const cup = new THREE.Mesh(new THREE.SphereGeometry(6000, 48, 24), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, uniforms: cieloU(d), vertexShader: 'varying vec3 D; void main(){D=position; vec4 p=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.); gl_Position=p.xyww;}', fragmentShader: CIELO + 'varying vec3 D; void main(){gl_FragColor=vec4(cielo(normalize(D),1.),1.);}'})); cup.frustumCulled = false; cup.renderOrder = -5; s.add(cup);
  const es = new THREE.Scene(); es.add(cup.clone()); const pm = new THREE.PMREMGenerator(renderer()); s.environment = pm.fromScene(es, 0, 0.1, 9000).texture; s.environmentIntensity = 0.55; pm.dispose();
  const sol = new THREE.Vector3(...d.sol).normalize(); const dir = new THREE.DirectionalLight(d.luz, d.fuerza); dir.position.copy(sol).multiplyScalar(600); dir.castShadow = true; const c = dir.shadow; c.mapSize.set(2048, 2048); c.bias = -0.0006; c.normalBias = 0.35; s.add(dir, dir.target); 
  s.add(new THREE.HemisphereLight(new THREE.Color(d.cM).lerp(new THREE.Color('#ffffff'), 0.35), '#6d7258', 1.0)); const rel = new THREE.DirectionalLight('#cfe2ff', 0.55); rel.position.set(300, 200, 100); s.add(rel);
  return dir;
};
// ---------- compuerta de dos hojas ----------
class Puerta {
  g = new THREE.Group(); a: THREE.Group; b: THREE.Group;
  constructor(alto: number, z: number, base: number, x = 0) {
    const m = mats(), l = W / 2 / Math.cos(FI) + 0.15; const hoja = (s: number) => {
      const q = new THREE.Group(); q.position.x = (s * W) / 2; const c = (w: number, h: number, d: number, p: V3, mm: THREE.Material = m.acero) => q.add(caja(w, h, d, mm, [p[0] * -s, p[1], p[2]], 12)); c(l, alto, 1.3, [l / 2, alto / 2, 0]); const nh = Math.round(alto / 3.2); for (let i = 0; i <= nh; i++) for (const f of [-1, 1]) c(l, 0.35, 0.5, [l / 2, (alto * i) / nh, f * 0.85]); for (let i = 0; i <= 4; i++) for (const f of [-1, 1]) c(0.35, alto, 0.45, [(l * i) / 4, alto / 2, f * 0.82]);
      c(l, 0.2, 2.2, [l / 2, alto + 0.2, 0], m.gris); for (const f of [-1, 1]) q.add(baranda([[0, alto + 0.3, f], [-s * l, alto + 0.3, f]], 1.15, m.amarillo, 2, 0.06)); return q;};
    this.a = hoja(1); this.b = hoja(-1); this.g.add(this.a, this.b); this.g.position.set(x, base, z);
  }
  /** k: 0 cerrada, 1 abierta (recogida contra el muro). La punta mira al lago, que empuja y sella. */
  set(k: number) {const r = lerp(FI, Math.PI / 2, smooth(clamp(k))); this.a.rotation.y = -r; this.b.rotation.y = r; if (this.corte) {this.a.scale.x = Math.max(0.01, 1 - k * 1.15); this.a.visible = this.a.scale.x > 0.02;}}
  corte = false; // en corte no hay muro delantero: la hoja de delante se recoge para no tapar el barco
}
// ---------- árboles ----------
let AG: THREE.BufferGeometry | null = null, PG: THREE.BufferGeometry | null = null;
const arbolG = () => (AG ??= (() => {const Ps: number[] = [], N: number[] = [], U: number[] = [], I: number[] = [], v = new THREE.Vector3(), n = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(); for (let i = 0; i < 64; i++) {const t = rnd(i, 1) * 6.28, y = rnd(i, 2) * 1.45 - 0.45, r = Math.sqrt(Math.max(0, 1 - y * y)) * (0.75 + rnd(i, 3) * 0.3); v.set(Math.cos(t) * r, y * 0.62, Math.sin(t) * r); n.copy(v).add(new THREE.Vector3(0, 0.35, 0)).normalize(); a.set(rnd(i, 4) - 0.5, rnd(i, 5) - 0.5, rnd(i, 6) - 0.5).cross(n).normalize(); b.crossVectors(n, a).addScaledVector(n, (rnd(i, 8) - 0.5) * 1.1).normalize(); const s = 0.4 + rnd(i, 7) * 0.24, o = Ps.length / 3; for (const [x, w] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {Ps.push(v.x + (a.x * x + b.x * w) * s, v.y + 0.75 + (a.y * x + b.y * w) * s, v.z + (a.z * x + b.z * w) * s); N.push(n.x, n.y, n.z); U.push((x + 1) / 2, (w + 1) / 2);} I.push(o, o + 1, o + 2, o, o + 2, o + 3);} const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(Ps, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g;})());
export const arboles = (L_: V3[], esc = 1) => {const g = new THREE.Group(), m = mats(); g.add(copias(arbolG(), m.hojas, L_.map((p, i) => {const s = (7 + rnd(i, 21) * 7) * esc; return {p: [p[0], p[1] + s * 0.25, p[2]] as V3, s: [s, s * (0.9 + rnd(i, 22) * 0.6), s] as V3, r: rnd(i, 23) * 6.28, c: new THREE.Color().setHSL(0.235 + rnd(i, 24) * 0.07, 0.24 + rnd(i, 25) * 0.2, 0.36 + rnd(i, 26) * 0.26)};}))); g.add(copias(new THREE.CylinderGeometry(0.05, 0.09, 1, 6), m.tronco, L_.map((p, i) => ({p: [p[0], p[1] + 2.5, p[2]] as V3, s: [7, 8, 7] as V3})), false)); return g;};
// ---------- terreno: foto real de Gatún girada para que el eje de las esclusas coincida ----------
const TX = (x: number, z: number) => {const s = 122 / (3 * P), dx = -0.138, dy = 0.99; const k = -z * s, r = x * s; return {u: (473 + k * dx - r * dy) / 1000, v: (318 + k * dy + r * dx) / 875};};
/** Cota de coronación de los muros en z. */
export const coron = (z: number) => {const k = clamp(Math.floor((-z + G / 2) / P), 0, 2); return (k + 1) * H + BORDE;};
const suelo = (x: number, z: number) => {const e = Math.max(0, Math.max(-x - W / 2 - MURO, x - X2 - W / 2 - MURO)), b = z > 0 ? lerp(H + BORDE, 3, ramp(z, 0, 110)) - 0.6 : coron(z) - 0.6, lejos = 4 + (LAGO + 2) * clamp(-z / (3 * P)); const r = lerp(b, lejos, ramp(e, 18, 90)) + (fbm(x / 900 + 5.3, z / 900 + 7.1, 5, 4) - 0.42) * 46 * ramp(e, 50, 420); return Math.max(r, z < -3 * P - 30 ? -1e3 : 1.5);};
export type OE = {dia?: Dia; corte?: boolean; arboles?: number; sinBarco?: boolean; semilla?: number; segundo?: boolean};
export class Esclusas {
  scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(42, 1, 1, 9000); agua: Agua; barco: Barco; puertas: Puerta[] = []; puertas2: Puerta[] = []; cam: THREE.Mesh[] = []; caras: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>[] = []; caraL!: typeof this.caras[0]; caraM!: typeof this.caras[0]; mulas = new THREE.Group(); cables: THREE.Mesh[] = []; niveles = [0, H, 2 * H]; nb = 0; dir: THREE.DirectionalLight; dia: Dia; mar!: THREE.Mesh; lago!: THREE.Mesh; estela!: THREE.Mesh;
  constructor(public o: OE = {}) {
    const m = mats(), s = this.scene, d = (this.dia = o.dia ?? DIA), corte = !!o.corte; this.agua = new Agua(d); const A = this.agua;
    this.dir = ambiente(s, d); this.sombra([0, 0, -P], 200);
    // muros: izquierdo, central, segundo carril y (si no hay corte) nada más: la cámara mira desde +x o desde arriba
    const X = (x: number) => (corte ? -x : x); // en corte el segundo carril queda detrás
    const muro = (x: number, w: number, z0: number, z1: number, top: number, bot: number) => s.add(caja(w, top - bot, z0 - z1, m.hormigon, [x, (top + bot) / 2, (z0 + z1) / 2], 22));
    for (let k = 0; k < 3; k++) {const top = (k + 1) * H + BORDE, bot = k * H - FONDO, z0 = zc(k) + G / 2, z1 = zc(k + 1) + G / 2 - (k === 2 ? G : 0);
      muro(X(X2 / 2), MURO, z0, z1, top, bot - 6); muro(X(X2 + W / 2 + MURO / 2), MURO, z0, z1, top, bot - 6); if (!corte) muro(-W / 2 - MURO / 2, MURO, z0, z1, top, bot - 6);
      s.add(caja(W, 6, z0 - z1, m.hormigonOsc, [0, bot - 3, (z0 + z1) / 2], 22)); s.add(caja(W, 6, z0 - z1, m.hormigonOsc, [X(X2), bot - 3, (z0 + z1) / 2], 22)); if (k) {s.add(caja(W, H, 2.5, m.hormigonOsc, [0, bot - H / 2, z0 - 1.2], 22)); s.add(caja(W, H, 2.5, m.hormigonOsc, [X(X2), bot - H / 2, z0 - 1.2], 22));}
      // línea de humedad y raíles de las mulas
      for (const x of corte ? [X(X2 / 2)] : [-W / 2 - MURO / 2, X2 / 2, X2 + W / 2 + MURO / 2]) for (const q of [-3.2, -1.7, 1.7, 3.2]) s.add(caja(0.22, 0.25, z0 - z1, m.gris, [x + q, top + 0.12, (z0 + z1) / 2], 16, false));
      for (const x of corte ? [X(W / 2 + 0.9)] : [-W / 2 - 0.9, W / 2 + 0.9, X2 - W / 2 - 0.9]) s.add(baranda([[x, top, z0], [x, top, z1]], 1.15, m.blanco, 3.5, 0.07));
      const lz: V3[] = []; for (let i = 0; i < 4; i++) for (const x of corte ? [X(X2 / 2)] : [-W / 2 - MURO + 1.5, X2 / 2, X2 + W / 2 + MURO - 1.5]) lz.push([x, top, z0 - 16 - i * 33]); s.add(copias(new THREE.CylinderGeometry(0.12, 0.2, 1, 8), m.gris, lz.map((p) => ({p: [p[0], p[1] + 7, p[2]] as V3, s: [1, 14, 1] as V3})))); s.add(copias(new THREE.BoxGeometry(2.6, 0.35, 0.8), m.blanco, lz.map((p) => ({p: [p[0], p[1] + 14, p[2]] as V3}))));
      const ag = A.lamina(W, L + G - 1, [0, 0, (zc(k) + zc(k + 1)) / 2], {ola: 0.09, alfa: corte ? 0.82 : 1}); s.add(ag); this.cam.push(ag); s.add(A.lamina(W, L + G - 1, [X(X2), (k + (k === 1 ? 1 : 0)) * H + (k === 1 ? 0 : 0.02), (zc(k) + zc(k + 1)) / 2], {ola: 0.09}));
      if (corte) {const c0 = caraAgua(A.u); c0.rotation.y = Math.PI / 2; s.add(c0); this.caras.push(c0 as never);}
    }
    for (let k = 0; k < 4; k++) {const base = (k === 0 ? 0 : k - 1) * H - FONDO + (k ? H : 0), top = Math.min(3, k + 1) * H + BORDE, p = new Puerta(top - base - 0.5, zc(k), base), p2 = new Puerta(top - base - 0.5, zc(k), base, X(X2)); p.corte = corte; p.set(0); p2.set(k === 2 ? 1 : 0); this.puertas.push(p); this.puertas2.push(p2); s.add(p.g, p2.g);}
    // muros de aproximación y edificio de control
    const ap = X(X2 / 2); s.add(caja(MURO, 20, 210, m.hormigon, [ap, H * 0.5 + BORDE - 10 - 4, 5 + 105], 22)); s.add(caja(MURO, LAGO + 20, 190, m.hormigon, [ap, (LAGO + BORDE - 12) / 2, zc(3) - G / 2 - 95], 22)); if (!corte) {s.add(caja(MURO, 22, 90, m.hormigon, [-W / 2 - MURO / 2, H * 0.5 + BORDE - 15, 50], 22)); s.add(caja(MURO, 26, 70, m.hormigon, [-W / 2 - MURO / 2, LAGO + BORDE - 13, zc(3) - 40], 22));}
    const torre = (z: number, y: number) => {const g = new THREE.Group(); g.add(caja(9, 8, 26, m.blanco, [0, 4, 0])); g.add(caja(9.2, 1.7, 26.2, m.vidrio, [0, 5.4, 0])); g.add(caja(7, 5, 9, m.blanco, [0, 10.4, 0])); g.add(caja(7.2, 2, 9.2, m.vidrio, [0, 11, 0])); for (const [w, h, l, yy] of [[8.4, 3, 21, 8], [6.6, 2.8, 7.6, 12.9]] as const) {const r = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 1, h, 4, 1).rotateY(Math.PI / 4), m.teja); r.scale.set(w, 1, l * 0.78); r.position.y = yy + h / 2; r.castShadow = true; g.add(r);} g.position.set(ap, y, z); s.add(g);}; torre(zc(2) - 30, LAGO + BORDE); torre(zc(1) - 44, 2 * H + BORDE);
    // mar y lago
    this.mar = A.lamina(5200, 2600, [0, 0, 1300 - 3], {agua: '#0c2640', agua2: '#18405c', alfa: corte ? 0.9 : 1}); this.lago = A.lamina(5200, 3600, [0, LAGO, zc(3) - 1800 - 1], {agua: '#0c2640', agua2: '#18405c', alfa: corte ? 0.9 : 1}); s.add(this.mar, this.lago);
    if (corte) this.haceCorte(); this.terreno(corte);
    // mulas (locomotoras) y barco
    this.barco = barco({semilla: o.semilla ?? 1, nombre: 'GATÚN STAR'}); if (!o.sinBarco) {s.add(this.barco.g); for (const sx of corte ? [-1] : [-1, 1]) for (const sz of [-1, 1]) {const g = new THREE.Group(); g.add(caja(3, 1.6, 9.5, m.aceroCl, [0, 1.5, 0])); for (const q of [-1, 1]) {g.add(caja(2.9, 2, 2.6, m.aceroCl, [0, 3.2, q * 3.4])); g.add(caja(3, 0.9, 2.3, m.vidrio, [0, 3.5, q * 3.4]));} g.add(caja(3.1, 0.3, 9.6, m.amarillo, [0, 0.75, 0])); g.userData = {sx, sz}; this.mulas.add(g); const cb = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1, 6), m.negro); cb.userData = {sx, sz}; this.cables.push(cb); s.add(cb);} s.add(this.mulas);}
    const lej = barco({semilla: 7, casco: '#7a2420', pilas: 4}); lej.g.position.set(X(X2), 2 * H, -(P + P / 2) + 2); lej.g.rotation.y = Math.PI; if (o.segundo !== false) s.add(lej.g);
    s.traverse((q) => {const e = q as THREE.Mesh; if (e.isMesh && (e.material as THREE.MeshStandardMaterial).isMeshStandardMaterial) (e.material as THREE.MeshStandardMaterial).envMapIntensity = 1;});
  }
  private haceCorte() {
    const m = mats(), s = this.scene, x = W / 2; // perfil: hormigón de los umbrales y tierra debajo
    const sh = new THREE.Shape(); sh.moveTo(700, -FONDO - 6); sh.lineTo(zc(0) + G / 2, -FONDO - 6); for (let k = 1; k < 3; k++) {sh.lineTo(zc(k) + G / 2, (k - 1) * H - FONDO - 6); sh.lineTo(zc(k) + G / 2, k * H - FONDO - 6);} sh.lineTo(zc(3) - G / 2, 2 * H - FONDO - 6); sh.lineTo(-1400, 2 * H - FONDO - 6); sh.lineTo(-1400, -1100); sh.lineTo(700, -1100);
    // roca real; se apaga con la profundidad para que mande el canal
    const tg = new THREE.ShapeGeometry(sh), u = tg.attributes.uv, p = tg.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, p.getX(i) / 95, p.getY(i) / 95); const mt = new THREE.MeshStandardMaterial({map: T.roca, bumpMap: T.roca, bumpScale: 3, roughness: 1, side: THREE.DoubleSide, color: '#b9ab94'}); mt.onBeforeCompile = (q) => {q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 Pq;').replace('#include <begin_vertex>', '#include <begin_vertex>\nPq=position;'); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 Pq;').replace('#include <opaque_fragment>', `float hy=clamp(Pq.x/${(2 * P).toFixed(1)},0.,1.)*${(2 * H).toFixed(1)}-${(FONDO + 6).toFixed(1)}-Pq.y; outgoingLight=mix(outgoingLight*.8,vec3(.0035,.0075,.015),1.-exp(-max(hy,0.)/46.));\n#include <opaque_fragment>`);};
    const t = new THREE.Mesh(tg, mt); t.rotation.y = -Math.PI / 2; t.position.x = x - 0.02; t.receiveShadow = true; s.add(t);
    s.add(caja(W, 6, 700, m.hormigonOsc, [0, -FONDO - 3, 5 + 350], 22)); s.add(caja(W, 6, 1000, m.hormigonOsc, [0, 2 * H - FONDO - 3, zc(3) - G / 2 - 500], 22));
    this.caraM = caraAgua(this.agua.u) as never; this.caraL = caraAgua(this.agua.u) as never; for (const c of [this.caraM, this.caraL]) {c.rotation.y = Math.PI / 2; s.add(c);} this.cara(this.caraM, 700, 0, -FONDO, 0); this.cara(this.caraL, zc(3), -1400, 2 * H - FONDO, LAGO);
  }
  cara(c: THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial>, z0: number, z1: number, y0: number, y1: number) {c.scale.set(z0 - z1, Math.max(0.01, y1 - y0), 1); c.position.set(W / 2, (y0 + y1) / 2, (z0 + z1) / 2); c.material.uniforms.alto.value = y1 - y0;}
  private terreno(corte: boolean) {
    const m = mats(), s = this.scene, sg = corte ? -1 : 1, px = pixels('gatun_n'), agua = (x: number, z: number) => {const q = TX(x, z), i = clamp(Math.floor(q.u * px.width), 0, px.width - 1), j = clamp(Math.floor(q.v * px.height), 0, px.height - 1); return px.data[(j * px.width + i) * 4 + 2] / 255;}, tm = new THREE.MeshStandardMaterial({map: T.gatun, roughness: 1, color: '#8f927c'});
    tm.onBeforeCompile = (q) => {q.uniforms.hb = {value: m.tex.hierba}; q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 Pq;').replace('#include <begin_vertex>', '#include <begin_vertex>\nPq=position;'); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 Pq; uniform sampler2D hb;').replace('#include <map_fragment>', '#include <map_fragment>\n vec3 h1=texture2D(hb,Pq.xz/7.).rgb; float gr=mix(1.,texture2D(hb,Pq.zx/53.).g/.084,.35)*mix(1.,texture2D(hb,Pq.xz/190.).g/.084,.3); diffuseColor.rgb=mix(diffuseColor.rgb*(.55+5.*h1.g),h1*vec3(.62,.80,.58),mix(.8,.45,smoothstep(70.,300.,abs(Pq.x)-18.)))*gr;');};
    const N = 150, M_ = 190, Ps: number[] = [], U: number[] = [], I: number[] = [], esp = (k: number) => Math.sign(k) * Math.pow(Math.abs(k), 2.3) * 1500; const hv = (x: number, z: number) => {const e = Math.min(Math.abs(x + W / 2 + MURO), Math.abs(x - X2 - W / 2 - MURO)), den = x > -W / 2 - MURO + 0.4 && x < X2 + W / 2 + MURO - 0.4; if (den) return -40; const a = e < 14 && z < 60 && z > zc(3) - 70 ? 0 : agua(x, z), h = suelo(x, z); return z > 0 || z < zc(3) - 20 ? lerp(h < -100 ? LAGO + 3 + (fbm(x / 700 + 3.1, z / 700 + 9.4, 5, 4) - 0.4) * 40 : h, z > 0 ? -6 : LAGO - 6, ramp(a, 0.3, 0.7)) : h;};
    for (let j = 0; j <= M_; j++) for (let i = 0; i <= N; i++) {const x = esp((i / N) * 2 - 1) + X2 / 2, z = esp((j / M_) * 2 - 1) * 1.25 - 1.5 * P, y = hv(x, z), q = TX(x, z); Ps.push(x * sg, y, z); U.push(q.u, 1 - q.v); if (i && j) {const a = j * (N + 1) + i; sg > 0 ? I.push(a - N - 2, a - 1, a - N - 1, a - N - 1, a - 1, a) : I.push(a - N - 2, a - N - 1, a - 1, a - N - 1, a, a - 1);}}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(Ps, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const te = new THREE.Mesh(g, tm); te.receiveShadow = true; s.add(te);
    if (corte) {const cl = new THREE.Plane(new THREE.Vector3(-1, 0, 0), W / 2 - 0.05); tm.clippingPlanes = [cl]; for (const w of [this.mar, this.lago]) (w.material as THREE.ShaderMaterial).clipping = true, (w.material as THREE.ShaderMaterial).clippingPlanes = [cl], ((w.material as THREE.ShaderMaterial).vertexShader = (w.material as THREE.ShaderMaterial).vertexShader.replace('varying vec4 Ps;', 'varying vec4 Ps;\n#include <clipping_planes_pars_vertex>\n').replace('Ps=projectionMatrix*viewMatrix*w;', 'vec4 mvPosition=viewMatrix*w; Ps=projectionMatrix*mvPosition;\n#include <clipping_planes_vertex>\n')), ((w.material as THREE.ShaderMaterial).fragmentShader = (w.material as THREE.ShaderMaterial).fragmentShader.replace('varying vec4 Ps;', 'varying vec4 Ps;\n#include <clipping_planes_pars_fragment>\n').replace('void main(){ vec2 q=Pw.xz;', 'void main(){\n#include <clipping_planes_fragment>\n vec2 q=Pw.xz;'));}
    const col = pixels('gatun'), Ls: V3[] = [], n = this.o.arboles ?? 2600; for (let i = 0; i < n * 5 && Ls.length < n; i++) {const x = (rnd(i, 31) < 0.5 ? -1 : 1) * Math.pow(rnd(i, 32), 1.5) * 620 + X2 / 2, z = lerp(520, -1150, rnd(i, 33)), e = Math.max(-x - W / 2 - MURO, x - X2 - W / 2 - MURO); if (e < (corte ? 30 : 62) || agua(x, z) > 0.2) continue; if (corte && x * sg > -20) continue; const q = TX(x, z), o = (Math.floor(clamp(q.v) * (col.height - 1)) * col.width + Math.floor(clamp(q.u) * (col.width - 1))) * 4; if (e > 80 && col.data[o] > 95) continue; if (e <= 80 && rnd(i, 34) > 0.35) continue; Ls.push([x * sg, hv(x, z) - 0.5, z]);} s.add(arboles(Ls));
  }
  sombra(p: V3, r: number) {enfoca(this.dir, this.dia, p, r);}
  /** Fija el estado: niveles de las 3 cámaras, apertura de las 4 compuertas, posición del barco. */
  pon(t: number, e: {n: number[]; g: number[]; z: number; y: number; turb?: number[]; vuelta?: boolean}) {
    this.agua.u.t.value = t; this.niveles = e.n; this.nb = e.y; e.n.forEach((n, k) => {this.cam[k].position.y = n; const u = (this.cam[k].material as THREE.ShaderMaterial).uniforms; u.turb.value = e.turb?.[k] ?? 0; if (this.caras[k]) {this.cara(this.caras[k], zc(k) - 0.5, zc(k + 1) + 0.5, k * H - FONDO, n); this.caras[k].material.uniforms.turb.value = e.turb?.[k] ?? 0;}}); e.g.forEach((g, k) => this.puertas[k].set(g));
    const b = this.barco.g; b.position.set(0, e.y + Math.sin(t * 0.9) * 0.06, e.z); b.rotation.set(Math.sin(t * 0.7) * 0.0012, e.vuelta ? Math.PI : 0, Math.sin(t * 0.8) * 0.0025);
    for (const m of this.mulas.children) {const {sx, sz} = m.userData, z = e.z + sz * (ESL / 2 - 8), x = sx < 0 ? -W / 2 - MURO / 2 : W / 2 + MURO / 2; m.visible = z < 2 && z > zc(3) + 2; m.position.set(x, coron(z) + 0.2, z);}
    for (const c of this.cables) {const {sx, sz} = c.userData, z = e.z + sz * (ESL / 2 - 8), a = new THREE.Vector3(sx * (W / 2 + MURO / 2 - 1.6), coron(z) + 2.4, z), q = new THREE.Vector3(sx * 9, e.y + 8.7, e.z + sz * (ESL / 2 - 20)); c.visible = z < 2 && z > zc(3) + 2; c.position.copy(a).lerp(q, 0.5); c.scale.y = a.distanceTo(q); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), q.sub(a).normalize());}
  }
  /** Progreso de subida: 0 = en el mar; k entero = dentro de la cámara k-1, ya arriba y con la compuerta k abierta; hasta 4 = en el lago. */
  sube(t: number, p: number, vuelta = false) {
    const k = clamp(Math.floor(p), 0, 3), f = p - k, zk = (i: number) => (i < 0 ? 95 : i > 2 ? zc(3) - 110 : (zc(i) + zc(i + 1)) / 2), n = [0, 1, 2].map((i) => (i < k ? (i + 1) * H : i * H)), g = [0, 0, 0, 0], tb = [0, 0, 0]; if (k > 0 || f >= 0) g[k] = 1;
    const mv = k === 3 ? ramp(f, 0, 1) : ramp(f, 0, 0.42), z = lerp(zk(k - 1), zk(k), mv); let y = k * H; if (k < 3) {const c = ramp(f, 0.42, 0.55), ll = ramp(f, 0.55, 0.9), ab = ramp(f, 0.9, 1); g[k] = 1 - c; n[k] = lerp(k * H, (k + 1) * H, ll); y = n[k]; g[k + 1] = ab; tb[k] = Math.min(1, 6 * ll * (1 - ll)) * (ll > 0 && ll < 1 ? 1 : 0);} this.pon(t, {n, g, z, y, turb: tb, vuelta});
  }
  mira(p: V3, a: V3, fov = 42, rollo = 0) {const c = this.camera; c.fov = fov; c.position.set(...p); c.up.set(0, 1, 0); c.lookAt(...a); if (rollo) c.rotateZ(rollo); c.near = 4; c.far = 7000;}
  built(look: Built['look'], update: (t: number) => void, hud?: Built['hud']): Built {return {scene: this.scene, camera: this.camera, look: {...LOOK_E, ...look}, update, hud, pre: (r) => this.agua.pre(r, this.scene, this.camera, this.nb)};}
}
export const LOOK_E: Built['look'] = {ao: 0.85, aoRadius: 4, bloom: 0.22, threshold: 1.6, vignette: 0.48, tint: 0.1, exposure: 1.0, contrast: 1.14, sat: 0.9, oliva: 1};
