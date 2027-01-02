// Decorados y efectos compartidos. Unidades en metros. Todo procedural y determinista (rnd/noise1, nunca Math.random).
import * as THREE from 'three';
import {clamp, easeOut, lerp, noise1, ramp, renderer, rnd, smooth} from './engine';
export type RGB = THREE.ColorRepresentation;
type Vec = [number, number, number];

// ---------- ruido y texturas ----------
const hash = (x: number, y: number, s: number) => {const n = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return n - Math.floor(n);};
/** Ruido 2D; per = período para que sea repetible (0 = no). */
export const noise2 = (x: number, y: number, s = 0, per = 0) => {const X = Math.floor(x), Y = Math.floor(y), a = smooth(x - X), b = smooth(y - Y), m = (v: number) => (per ? ((v % per) + per) % per : v); return lerp(lerp(hash(m(X), m(Y), s), hash(m(X + 1), m(Y), s), a), lerp(hash(m(X), m(Y + 1), s), hash(m(X + 1), m(Y + 1), s), a), b);};
export const fbm = (x: number, y: number, s = 0, o = 5, per = 0) => {let v = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) {v += a * noise2(x * f, y * f, s + i, per * f); a *= 0.5; f *= 2;} return v;};
const memo = new Map<string, HTMLCanvasElement>();
const canvas = (k: string, w: number, h: number, f: (c: CanvasRenderingContext2D) => void) => {let c = memo.get(k); if (!c) {c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')!); memo.set(k, c);} return c;};
const texOf = (c: HTMLCanvasElement, rep = 1, srgb = false) => {const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;};
/** Textura propia pintada en 2D (carteles, papeles, mapas...). La función recibe el contexto y el tamaño. */
export const paint = (w: number, h: number, f: (c: CanvasRenderingContext2D, w: number, h: number) => void) => {const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')!, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const height = (kind: string, u: number, v: number) => kind === 'agua' ? fbm(u * 6, v * 6, 3, 5, 6) : kind === 'arena' ? fbm(u * 10, v * 10, 5, 6, 10) * 0.94 + 0.06 * Math.sin((v * 9 + noise2(u * 4, v * 4, 2, 4) * 2.6) * 6.283) : kind === 'madera' ? fbm(u * 3, v * 40, 9, 4, 0) : kind === 'cemento' ? fbm(u * 8, v * 8, 11, 6, 8) : fbm(u * 16, v * 16, 13, 4, 16);
/** Mapa de normales repetible: 'agua' | 'arena' | 'madera' | 'cemento' | 'tela'. */
export const normalTex = (kind: 'agua' | 'arena' | 'madera' | 'cemento' | 'tela', rep = 1, k = 3) => texOf(canvas('n' + kind + k, 256, 256, (c) => {const N = 256, H = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) H[y * N + x] = height(kind, x / N, y / N); const d = c.createImageData(N, N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {const a = H[y * N + ((x + 1) % N)] - H[y * N + ((x + N - 1) % N)], b = H[((y + 1) % N) * N + x] - H[((y + N - 1) % N) * N + x]; const v = new THREE.Vector3(-a * k * 4, b * k * 4, 1).normalize(), i = (y * N + x) * 4; d.data[i] = v.x * 127 + 128; d.data[i + 1] = v.y * 127 + 128; d.data[i + 2] = v.z * 127 + 128; d.data[i + 3] = 255;} c.putImageData(d, 0, 0);}), rep);
/** Variación de color (gris claro) para `map`. */
export const grimeTex = (kind: 'arena' | 'madera' | 'cemento' | 'tela', rep = 1, dark = 0.55) => texOf(canvas('g' + kind + dark, 256, 256, (c) => {const d = c.createImageData(256, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {const v = 255 * lerp(dark, 1, clamp(height(kind, x / 256, y / 256) * 1.5 - 0.15)), i = (y * 256 + x) * 4; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255;} c.putImageData(d, 0, 0);}), rep, true);
export const mat = (color: RGB, rough = 0.9, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({color, roughness: rough, ...o});
export const wood = (color: RGB = '#8a5f3a', rep = 1) => mat(color, 0.75, {map: grimeTex('madera', rep, 0.45), normalMap: normalTex('madera', rep, 2)});
export const concrete = (color: RGB = '#9a968a', rep = 1) => mat(color, 0.95, {map: grimeTex('cemento', rep, 0.5), normalMap: normalTex('cemento', rep, 3)});
export const box = (w: number, h: number, d: number, m: THREE.Material, p: Vec = [0, 0, 0], r: Vec = [0, 0, 0]) => {const x = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); x.position.set(...p); x.rotation.set(...r); x.castShadow = x.receiveShadow = true; return x;};
export const cyl = (a: number, b: number, h: number, m: THREE.Material, p: Vec = [0, 0, 0], r: Vec = [0, 0, 0], seg = 14) => {const x = new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, seg), m); x.position.set(...p); x.rotation.set(...r); x.castShadow = x.receiveShadow = true; return x;};

// ---------- cielo, luz y niebla ----------
export type SkyOpt = {top: RGB; mid: RGB; horizon: RGB; ground?: RGB; sunDir: Vec; sunColor: RGB; sunPower?: number; sunSize?: number; glow?: number; clouds?: number; cloudLight?: RGB; cloudDark?: RGB; seed?: number; stars?: number; envK?: number};
/** Cielo HDR pintado + iluminación ambiental (IBL) coherente con él. sunDir = hacia el sol. */
export const sky = (scene: THREE.Scene, o: SkyOpt) => {
  const W = 1024, H = 512, d = new Float32Array(W * H * 4), C = (c: RGB) => new THREE.Color(c); const top = C(o.top), mid = C(o.mid), hor = C(o.horizon), gr = C(o.ground ?? o.horizon).multiplyScalar(0.6), sc = C(o.sunColor), cl = C(o.cloudLight ?? '#fff'), cd = C(o.cloudDark ?? '#667'); const s = new THREE.Vector3(...o.sunDir).normalize(), v = new THREE.Vector3(), c = new THREE.Color(), q = new THREE.Color();
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const el = ((y + 0.5) / H - 0.5) * Math.PI, az = ((x + 0.5) / W - 0.5) * 2 * Math.PI; v.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)); const u = v.y;
    if (u < 0) c.copy(hor).lerp(gr, clamp(-u * 5)); else if (u < 0.28) c.copy(hor).lerp(mid, smooth(u / 0.28)); else c.copy(mid).lerp(top, smooth(clamp((u - 0.28) / 0.6)));
    const a = Math.max(0, v.dot(s)); const gl = (Math.pow(a, 6) * 0.35 + Math.pow(a, 40) * 0.8 + Math.pow(a, 300) * 1.8) * (o.glow ?? 1);
    if (o.stars && u > 0.03) {const n = hash(x, y, 77); if (n > 1 - 0.0022 * o.stars) c.addScalar((n - (1 - 0.0022 * o.stars)) * 500 * smooth(clamp(u * 4)));}
    if ((o.clouds ?? 0) > 0 && u > -0.02) {const pr = 1 / (Math.max(u, 0) + 0.16); const n = fbm(v.x * pr * 1.5 + 9, v.z * pr * 1.5 + 5, o.seed ?? 1, 6), n2 = fbm((v.x + s.x * 0.1) * pr * 1.5 + 9, (v.z + s.z * 0.1) * pr * 1.5 + 5, o.seed ?? 1, 4); const k = smooth(clamp((n - (0.74 - o.clouds! * 0.5)) * 4.5)) * clamp(u * 10 + 0.35); const li = clamp(0.5 + (n - n2) * 5 + a * 0.35); q.copy(cd).lerp(cl, li).lerp(sc, Math.pow(a, 5) * 0.6); q.multiplyScalar(1 + Math.pow(a, 12) * 1.2); c.lerp(q, k * 0.92);}
    c.r += sc.r * gl; c.g += sc.g * gl; c.b += sc.b * gl;
    const disc = smooth(clamp((a - Math.cos(o.sunSize ?? 0.035)) / 0.0004)) * (o.sunPower ?? 12) * (u > -0.02 ? 1 : 0); c.r += sc.r * disc; c.g += sc.g * disc; c.b += sc.b * disc;
    const i = (y * W + x) * 4; d[i] = c.r; d[i + 1] = c.g; d[i + 2] = c.b; d[i + 3] = 1;
  }
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat, THREE.FloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.LinearSRGBColorSpace; t.needsUpdate = true;
  const pm = new THREE.PMREMGenerator(renderer()); scene.background = t; scene.environment = pm.fromEquirectangular(t).texture; scene.environmentIntensity = o.envK ?? 0.7; pm.dispose();
  return {sunPos: s.clone().multiplyScalar(300), tex: t};
};
/** Ambientación interior: solo IBL de dos tonos (sin cielo visible). */
export const room = (scene: THREE.Scene, up: RGB, down: RGB, k = 0.35) => {const h = new THREE.HemisphereLight(up, down, k * 3); scene.add(h); scene.background = new THREE.Color(down).multiplyScalar(0.25); return h;};
export const fog = (scene: THREE.Scene, color: RGB, density: number) => {scene.fog = new THREE.FogExp2(color, density); return scene.fog as THREE.FogExp2;};
/** Sol/luna direccional con sombras; r = radio cubierto alrededor de `at`. */
export const sun = (scene: THREE.Scene, dir: Vec, color: RGB, k: number, r = 12, at: Vec = [0, 0, 0], res = 1024) => {const l = new THREE.DirectionalLight(color, k); const d = new THREE.Vector3(...dir).normalize().multiplyScalar(60); l.position.set(at[0] + d.x, at[1] + d.y, at[2] + d.z); l.target.position.set(...at); l.castShadow = true; l.shadow.mapSize.set(res, res); const c = l.shadow.camera; c.left = c.bottom = -r; c.right = c.top = r; c.near = 1; c.far = 140; l.shadow.bias = -0.0006; l.shadow.normalBias = 0.07; l.shadow.radius = 4; scene.add(l, l.target); return l;};
/** Foco cálido/frío con sombras (lámparas, ventanas). */
export const spot = (scene: THREE.Object3D, p: Vec, at: Vec, color: RGB, k: number, angle = 0.6, pen = 0.7, shadow = true) => {const l = new THREE.SpotLight(color, k, 0, angle, pen, 1.6); l.position.set(...p); l.target.position.set(...at); l.castShadow = shadow; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02; l.shadow.radius = 5; l.shadow.camera.near = 0.1; scene.add(l, l.target); return l;};
export const point = (scene: THREE.Object3D, p: Vec, color: RGB, k: number, dist = 0) => {const l = new THREE.PointLight(color, k, dist, 1.7); l.position.set(...p); scene.add(l); return l;};

// ---------- terreno y mar ----------
/** Suelo ondulado; h(x,z) = altura. */
export const ground = (scene: THREE.Object3D, w: number, d: number, seg: number, h: (x: number, z: number) => number, color: RGB, o: {kind?: 'arena' | 'tela' | 'cemento'; rep?: number; at?: Vec; color2?: RGB; rough?: number; nk?: number} = {}) => {
  const g = new THREE.PlaneGeometry(w, d, seg, Math.round((seg * d) / w)); g.rotateX(-Math.PI / 2); const [ax, ay, az] = o.at ?? [0, 0, 0]; const P = g.attributes.position as THREE.BufferAttribute, col = new Float32Array(P.count * 3), a = new THREE.Color(color), b = new THREE.Color(o.color2 ?? color), c = new THREE.Color();
  for (let i = 0; i < P.count; i++) {const x = P.getX(i) + ax, z = P.getZ(i) + az; P.setY(i, h(x, z)); c.copy(a).lerp(b, clamp(fbm(x * 0.13, z * 0.13, 4, 4) * 2 - 0.45)); col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;}
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); const rep = o.rep ?? w / 4; const n = normalTex(o.kind ?? 'arena', rep, 2), m = grimeTex(o.kind ?? 'arena', rep, 0.72); n.repeat.set(rep, (rep * d) / w); m.repeat.copy(n.repeat);
  const me = new THREE.Mesh(g, new THREE.MeshStandardMaterial({vertexColors: true, roughness: o.rough ?? 0.95, normalMap: n, normalScale: new THREE.Vector2(o.nk ?? 1, o.nk ?? 1), map: m})); me.position.set(ax, ay, az); me.receiveShadow = true; scene.add(me); return me;
};
/** Mar con oleaje real y reflejo del cielo. update(t). El borde cercano a la orilla puedes taparlo con Foam. */
export class Sea {
  mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshStandardMaterial>; private n: THREE.Texture; private bx: Float32Array;
  constructor(scene: THREE.Object3D, w: number, d: number, at: Vec, private amp = 0.25, color: RGB = '#1d3b46', seg = 90, rough = 0.22) {
    const g = new THREE.PlaneGeometry(w, d, seg, seg); g.rotateX(-Math.PI / 2); this.n = normalTex('agua', 1, 4); this.n.repeat.set(w / 14, d / 14);
    this.mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color, roughness: rough, metalness: 0.15, normalMap: this.n, normalScale: new THREE.Vector2(0.7, 0.7)})); this.mesh.position.set(...at); this.mesh.receiveShadow = true; this.bx = (g.attributes.position.array as Float32Array).slice(); scene.add(this.mesh);
  }
  /** Altura de la ola en un punto del mundo (para que floten barcos y soldados). */
  h(x: number, z: number, t: number) {const a = this.amp; return this.mesh.position.y + a * (Math.sin(x * 0.12 + z * 0.55 - t * 1.5) * 0.55 + Math.sin(x * 0.37 - z * 0.3 - t * 1.9) * 0.25 + Math.sin(x * 0.8 + z * 1.1 - t * 2.6) * 0.14);}
  update(t: number) {const P = this.mesh.geometry.attributes.position as THREE.BufferAttribute, o = this.mesh.position; for (let i = 0; i < P.count; i++) P.setY(i, this.h(this.bx[i * 3] + o.x, this.bx[i * 3 + 2] + o.z, t) - o.y); P.needsUpdate = true; this.mesh.geometry.computeVertexNormals(); this.n.offset.set(t * 0.012, t * 0.03);}
}
/** Espuma de orilla: franjas que suben y bajan por la arena. La orilla corre a lo largo de x en z = `z`; `y` altura. */
export class Foam {
  private m: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshBasicMaterial>[] = [];
  constructor(scene: THREE.Object3D, w: number, private z: number, y: number, private run = 1.6, n = 3, color: RGB = '#dfe9ea', private dir = 1) {for (let i = 0; i < n; i++) {const al = texOf(canvas('foam' + i, 1024, 128, (c) => {const d = c.createImageData(1024, 128); for (let Y = 0; Y < 128; Y++) for (let X = 0; X < 1024; X++) {const e = 0.62 + (noise2(X / 64, i, 5, 16) - 0.5) * 0.5, v = 1 - Y / 128; const k = clamp((e - v) * 9) * (0.25 + 0.75 * Math.pow(clamp(v / e), 2.5)) * clamp(fbm(X / 24, Y / 14, 8 + i, 4) * 2.4 - 0.55 + clamp(1 - Math.abs(e - v) * 9)); const j = (Y * 1024 + X) * 4; d.data[j] = d.data[j + 1] = d.data[j + 2] = clamp(k) * 255; d.data[j + 3] = 255;} c.putImageData(d, 0, 0);})); al.repeat.set(w / 30, 1); al.offset.x = i * 0.37;
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, 3.2), new THREE.MeshBasicMaterial({color, alphaMap: al, transparent: true, depthWrite: false, fog: true, opacity: 0.8})); me.rotation.x = -Math.PI / 2; if (dir < 0) me.rotation.z = Math.PI; me.position.set(0, y + 0.015 + i * 0.006, z); me.renderOrder = 2; scene.add(me); this.m.push(me);}}
  update(t: number) {this.m.forEach((m, i) => {const p = t * 0.17 + i / this.m.length, k = p - Math.floor(p); m.position.z = this.z + this.dir * (Math.sin(k * Math.PI) * this.run - this.run * 0.6); m.material.opacity = 0.85 * Math.sin(Math.PI * Math.pow(k, 0.7));});}
}

// ---------- partículas ----------
const puffTex = () => texOf(canvas('puff', 128, 128, (c) => {const d = c.createImageData(128, 128); for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) {const r = Math.hypot(x - 63.5, y - 63.5) / 63.5, n = fbm(x / 22, y / 22, 21, 5); const k = clamp((1 - r) * 1.7 - 0.1) * clamp(n * 2.1 - 0.35 + (1 - r) * 0.35), i = (y * 128 + x) * 4; d.data[i] = 130 + n * 180; d.data[i + 1] = clamp(1 - y / 128) * 255; d.data[i + 2] = 0; d.data[i + 3] = clamp(k) * 255;} c.putImageData(d, 0, 0);}));
export type Puff = {p: Vec; s: number; a: number; rot?: number; c?: RGB; e?: number; sy?: number}; // posición, tamaño (m), opacidad, giro, color, emisión (fuego>1), estirado vertical
/** Nube de partículas suaves (humo, fuego, espuma, polvo, niebla). set(i, …) en cada update; a=0 oculta. `add` = mezcla aditiva (chispas, fuego). */
export class Puffs {
  mesh: THREE.InstancedMesh<THREE.PlaneGeometry, THREE.ShaderMaterial>; private A: THREE.InstancedBufferAttribute; private B: THREE.InstancedBufferAttribute; private D: THREE.InstancedBufferAttribute; private c = new THREE.Color();
  constructor(scene: THREE.Object3D, public n: number, {add = false, light = '#ffffff' as RGB, shade = '#4a4a55' as RGB, order = 5} = {}) {
    const g = new THREE.PlaneGeometry(1, 1); const at = (k: number) => new THREE.InstancedBufferAttribute(new Float32Array(n * k), k); this.A = at(4); this.B = at(4); this.D = at(3); g.setAttribute('A', this.A); g.setAttribute('B', this.B); g.setAttribute('D', this.D);
    const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, fog: true, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: {...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), tx: {value: null}, li: {value: new THREE.Color(light)}, sh: {value: new THREE.Color(shade)}},
      vertexShader: '#include <fog_pars_vertex>\nattribute vec4 A,B; attribute vec3 D; varying vec2 u; varying vec4 col; varying float em; void main(){u=uv; col=vec4(B.rgb,B.a); em=D.y; float s=sin(D.x),c=cos(D.x); vec2 q=position.xy*A.w; q=vec2(q.x*c-q.y*s,(q.x*s+q.y*c)*D.z); vec4 mvPosition=viewMatrix*vec4(A.xyz,1.); mvPosition.xy+=q; gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}',
      fragmentShader: `#include <fog_pars_fragment>\nuniform sampler2D tx; uniform vec3 li,sh; varying vec2 u; varying vec4 col; varying float em; void main(){vec4 x=texture2D(tx,u); float a=x.a*col.a; if(a<.004)discard; vec3 c=col.rgb*mix(sh,li,smoothstep(.25,.95,x.r*.55+u.y*.5))*(1.+em*x.r); gl_FragColor=vec4(c,a);\n${add ? '#ifdef USE_FOG\nfloat ff=1.-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth); gl_FragColor.a*=1.-ff;\n#endif' : '#include <fog_fragment>'}\n}`});
    m.uniforms.tx.value = puffTex(); this.mesh = new THREE.InstancedMesh(g, m, n); this.mesh.frustumCulled = false; this.mesh.renderOrder = order; scene.add(this.mesh);
  }
  set(i: number, o: Puff) {this.c.set(o.c ?? '#fff'); this.A.setXYZW(i, o.p[0], o.p[1], o.p[2], o.a > 0.003 ? o.s : 0); this.B.setXYZW(i, this.c.r, this.c.g, this.c.b, clamp(o.a)); this.D.setXYZ(i, o.rot ?? 0, o.e ?? 0, o.sy ?? 1); this.A.needsUpdate = this.B.needsUpdate = this.D.needsUpdate = true;}
  hide(i: number) {this.set(i, {p: [0, -99, 0], s: 0, a: 0});}
}
/** Niebla/humo ambiental que deriva: n nubes grandes en una caja. */
export const mist = (p: Puffs, t: number, o: {from: Vec; to: Vec; size: number; a: number; color: RGB; wind?: number; i0?: number; n?: number}) => {const n = o.n ?? p.n; for (let k = 0; k < n; k++) {const w = o.to[0] - o.from[0]; const u = (((rnd(k, 1) + (t * (o.wind ?? 0.5) * (0.6 + rnd(k, 5) * 0.8)) / w) % 1) + 1) % 1; p.set((o.i0 ?? 0) + k, {p: [o.from[0] + u * w, lerp(o.from[1], o.to[1], rnd(k, 2)), lerp(o.from[2], o.to[2], rnd(k, 3))], s: o.size * (0.6 + rnd(k, 4) * 0.8), a: o.a * Math.sin(Math.PI * u), rot: rnd(k, 6) * 6 + t * 0.05 * (rnd(k, 7) - 0.5), c: o.color});}};
/** Columna de humo continua desde un punto. */
export const plume = (p: Puffs, t: number, i0: number, n: number, at: Vec, o: {h: number; size: number; color: RGB; a?: number; wind?: number; speed?: number; seed?: number}) => {for (let k = 0; k < n; k++) {const u = (((k / n + t * (o.speed ?? 0.08)) % 1) + 1) % 1, s = (o.seed ?? 0) + k; p.set(i0 + k, {p: [at[0] + (o.wind ?? 1.5) * u * u * o.h * 0.5 + (rnd(s, 1) - 0.5) * o.size * u, at[1] + u * o.h, at[2] + (rnd(s, 2) - 0.5) * o.size * u], s: o.size * (0.35 + u * 1.5), a: (o.a ?? 0.7) * Math.sin(Math.PI * Math.pow(u, 0.5)), rot: rnd(s, 3) * 6 + t * 0.3 * (rnd(s, 4) - 0.5), c: o.color});}};
