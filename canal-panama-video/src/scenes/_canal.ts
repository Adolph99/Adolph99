// El mundo del canal: barco, esclusas con agua y compuertas que funcionan, locomotoras y selva.
// El barco viaja hacia -z. y = 0 es el nivel del mar; cada esclusa sube H metros.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {clamp, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Puffs, box as kbox, concrete as kconc, cyl, fbm, grimeTex, mat, normalTex, paint, sky, sun, fog, wood} from '../kit';
export type V3 = [number, number, number];
export const G = (...m: THREE.Object3D[]) => {const g = new THREE.Group(); g.add(...m); return g;};
/** Caja con la textura a escala real (sin estirar). */
export const box: typeof kbox = (w, h, d, m, p, r) => {const x = kbox(w, h, d, m, p, r), u = x.geometry.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < 24; i++) {const f = i >> 2, [a, b] = f < 2 ? [d, h] : f < 4 ? [w, d] : [w, h]; u.setXY(i, (u.getX(i) * a) / 5, (u.getY(i) * b) / 5);} return x;};
export const concrete = (c: THREE.ColorRepresentation, rep = 1) => mat(c, 0.92, {map: grimeTex('cemento', rep, 0.74), normalMap: normalTex('cemento', rep, 1.6)});
export const L = 17, W = 4.2, H = 3, D = 1.5, TOP = 0.6;
export const LAKE = 3 * H;

// ---------- luz y ambiente ----------
/** Día tropical. dir = hacia el sol. */
export const dia = (scene: THREE.Scene, dir: V3 = [0.6, 0.75, 0.5], r = 26, at: V3 = [0, 3, -10], o: Partial<Parameters<typeof sky>[1]> = {}) => {
  const s = sky(scene, {top: '#1f6fc4', mid: '#4fa9ea', horizon: '#cdeefa', ground: '#5d8a6a', sunDir: dir, sunColor: '#fff1cf', clouds: 0.36, cloudLight: '#ffffff', cloudDark: '#a9cbe6', sunPower: 8, glow: 0.35, envK: 0.55, seed: 4, ...o});
  fog(scene, '#bfe0ea', 0.0045); const l = sun(scene, dir, '#fff0cc', 3.3, r, at, 2048); l.shadow.normalBias = 0.07; return {...s, light: l};
};
/** Tarde dorada. */
export const tarde = (scene: THREE.Scene, dir: V3 = [0.35, 0.2, -1], r = 26, at: V3 = [0, 3, -10], o: Partial<Parameters<typeof sky>[1]> = {}) => {
  const s = sky(scene, {top: '#3866b8', mid: '#e58f7a', horizon: '#ffc486', ground: '#5a5a4a', sunDir: dir, sunColor: '#ffc873', clouds: 0.58, cloudLight: '#ffd9b8', cloudDark: '#b06a86', sunPower: 7, glow: 0.42, envK: 0.55, seed: 7, ...o});
  fog(scene, '#f0b987', 0.006); const l = sun(scene, [dir[0], Math.max(0.35, dir[1]), dir[2]], '#ffc98a', 3.4, r, at, 2048); l.shadow.normalBias = 0.07; return {...s, light: l};
};

// ---------- barco ----------
const COLS = ['#e2452f', '#f2a92c', '#2f7fc9', '#2aa38a', '#f4efe2', '#e86f2c', '#7b4fa8', '#c92f4a'];
const profile = (s: number, u: number) => {const a = lerp(0.3, 0.62, u); let k = 1; if (s > a) k = Math.pow(Math.max(0, 1 - ((s - a) / (1 - a)) ** 2), 0.72); if (s < -0.72) k *= 1 - (1 - u) * 0.55 * smooth((-0.72 - s) / 0.28); return k * (u < 0.12 ? lerp(0.82, 1, u / 0.12) : 1);};
export const SHIP = {len: 14, b: 1.6, deck: 1.62};
/** Barco portacontenedores (proa en -z, línea de flotación en y = 0). */
export const makeShip = (o: {hull?: string; name?: string; stack?: number; bays?: number} = {}) => {
  const K = -1, DK = SHIP.deck;
  const P = (s: number, y: number, side: number): V3 => {const u = (y - K) / (DK - K); const sheer = u * Math.max(0, s - 0.55) ** 1.5 * 2.2; return [side * SHIP.b * profile(s, u), y + sheer, -(s * 7) - Math.max(0, s - 0.45) * 1.8 * u];};
  const band = (y0: number, y1: number, m: THREE.Material, rows = 4, caps = false) => {
    const N = 64, v: number[] = [], ix: number[] = [];
    for (const side of [-1, 1]) for (let r = 0; r <= rows; r++) for (let i = 0; i <= N; i++) v.push(...P(-1 + (2 * i) / N, lerp(y0, y1, r / rows), side));
    const id = (q: number, r: number, i: number) => q * (rows + 1) * (N + 1) + r * (N + 1) + i;
    for (let r = 0; r < rows; r++) for (let i = 0; i < N; i++) {ix.push(id(0, r, i), id(0, r + 1, i), id(0, r, i + 1), id(0, r + 1, i), id(0, r + 1, i + 1), id(0, r, i + 1)); ix.push(id(1, r, i), id(1, r, i + 1), id(1, r + 1, i), id(1, r + 1, i), id(1, r, i + 1), id(1, r + 1, i + 1));}
    for (let r = 0; r < rows; r++) ix.push(id(0, r, 0), id(1, r, 0), id(0, r + 1, 0), id(0, r + 1, 0), id(1, r, 0), id(1, r + 1, 0));
    if (caps) for (let i = 0; i < N; i++) ix.push(id(0, 0, i), id(0, 0, i + 1), id(1, 0, i), id(1, 0, i), id(0, 0, i + 1), id(1, 0, i + 1));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals(); const me = new THREE.Mesh(g, m); me.castShadow = me.receiveShadow = true; return me;
  };
  const side = (c: string, r = 0.45) => mat(c, r, {side: THREE.DoubleSide});
  const g = G(band(K, -0.02, side('#b8342a'), 5, true), band(-0.02, 0.1, side('#f6efe0')), band(0.1, 1.42, side(o.hull ?? '#134a78'), 5), band(1.42, DK + 0.22, side('#f6efe0')));
  { // cubierta
    const N = 64, v: number[] = [], ix: number[] = []; for (let i = 0; i <= N; i++) for (const q of [-1, 1]) {const p = P(-1 + (2 * i) / N, DK - 0.02, q); v.push(p[0] * 0.985, p[1], p[2]);} for (let i = 0; i < N; i++) {const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);}
    const d = new THREE.BufferGeometry(); d.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); d.setIndex(ix); d.computeVertexNormals(); const m = new THREE.Mesh(d, mat('#8c4a3a', 0.8, {side: THREE.DoubleSide})); m.receiveShadow = true; g.add(m);
  }
  // contenedores
  const tx = paint(256, 96, (c, w, h) => {c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 10) {c.fillStyle = 'rgba(0,0,0,.2)'; c.fillRect(x, 0, 4, h); c.fillStyle = 'rgba(255,255,255,.4)'; c.fillRect(x + 4, 0, 2, h);} c.strokeStyle = 'rgba(0,0,0,.5)'; c.lineWidth = 8; c.strokeRect(0, 0, w, h);});
  const bays = o.bays ?? 5, col = 6, hgt = o.stack ?? 4, cg = new THREE.BoxGeometry(0.485, 0.5, 1.5); { // UV: que las costillas corran a lo largo
    const uv = cg.attributes.uv as THREE.BufferAttribute; for (let f = 2; f < 4; f++) for (let i = 0; i < 4; i++) {const k = f * 4 + i, a = uv.getX(k); uv.setXY(k, uv.getY(k), a);}}
  const I = new THREE.InstancedMesh(cg, mat('#fff', 0.55, {map: tx}), bays * col * (hgt + 1) + 1), ob = new THREE.Object3D(), c = new THREE.Color(); let k = 0;
  for (let b = 0; b < bays; b++) {const hh = hgt - (b === bays - 1 ? 1 : 0); for (let x = 0; x < col; x++) for (let y = 0; y < hh + (rnd(b * 7 + x, 3) > 0.72 ? 1 : 0) - (rnd(b * 5 + x, 9) > 0.8 ? 1 : 0); y++) {if (b === bays - 1 && (x === 0 || x === col - 1) && y > 1) continue; ob.position.set((x - (col - 1) / 2) * 0.5, DK + 0.27 + y * 0.51, 2.55 - b * 1.62); ob.updateMatrix(); I.setMatrixAt(k, ob.matrix); I.setColorAt(k, c.set(COLS[Math.floor(rnd(b * 97 + x * 13 + y * 5, 21) * COLS.length)])); k++;}}
  I.count = k; I.castShadow = I.receiveShadow = true; I.frustumCulled = false; g.add(I);
  // puente, chimenea y barandas
  const wh = mat('#f7f3ea', 0.5), gl = mat('#16303f', 0.15, {metalness: 0.4}), ye = mat('#f2b632', 0.5);
  g.add(box(2.7, 3.1, 1.15, wh, [0, DK + 1.55, 4.35]), box(3.3, 0.55, 1.0, wh, [0, DK + 3.3, 4.25]), box(3.32, 0.24, 1.02, gl, [0, DK + 3.36, 4.25]), box(2.9, 0.08, 1.3, wh, [0, DK + 3.63, 4.3]), cyl(0.03, 0.05, 1.2, wh, [0, DK + 4.2, 4.3]), box(0.8, 0.1, 0.1, wh, [0, DK + 4.8, 4.3]), box(1.0, 1.9, 0.9, mat(o.hull ?? '#134a78', 0.5), [0, DK + 0.95, 5.7]), box(1.03, 0.35, 0.93, ye, [0, DK + 1.35, 5.7]), box(0.7, 0.2, 0.6, mat('#222'), [0, DK + 1.95, 5.7]));
  for (let y = 0; y < 5; y++) for (let x = 0; x < 6; x++) for (const z of [3.76, 4.94]) g.add(box(0.2, 0.18, 0.02, gl, [(x - 2.5) * 0.42, DK + 0.35 + y * 0.52, z]));
  if (o.name !== '') for (const q of [-1, 1]) {const m = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.52), new THREE.MeshStandardMaterial({transparent: true, roughness: 0.6, map: paint(512, 104, (x) => {x.fillStyle = '#f6efe0'; x.font = '800 84px FrauncesV'; x.textAlign = 'center'; x.fillText(o.name ?? 'EL PATITO', 256, 82);})})); m.position.set(q * (SHIP.b + 0.012), 0.85, -0.6); m.rotation.y = (q * Math.PI) / 2; g.add(m);}
  return g;
};

// ---------- agua ----------
export class Pool {
  g = new THREE.Group(); private top: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshStandardMaterial>; private body: THREE.Mesh | null = null; private n: THREE.Texture; private cz: number; y = 0;
  /** Caja de agua entre x0..x1 y z0..z1 con fondo en `floor`. cut = se ve el corte lateral (+x). */
  constructor(scene: THREE.Object3D, private x0: number, x1: number, z0: number, z1: number, private floor: number, {cut = false, color = '#157f8f', deep = '#0d5f78', op = 0.94, cutOp = 0.62} = {}) {
    const w = x1 - x0, d = Math.abs(z1 - z0), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; this.cz = cz; this.n = normalTex('agua', 1, 4); this.n.repeat.set(w / 7, d / 7);
    const g = new THREE.PlaneGeometry(w, d); g.rotateX(-Math.PI / 2);
    this.top = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color, roughness: 0.13, metalness: 0.1, normalMap: this.n, normalScale: new THREE.Vector2(0.42, 0.42), transparent: true, opacity: cut ? 0.8 : op})); this.top.position.set(cx, 0, cz); this.top.receiveShadow = true; this.top.renderOrder = 2; this.g.add(this.top);
    if (cut) {const b = new THREE.PlaneGeometry(d, 1); b.translate(0, 0.5, 0); b.rotateY(Math.PI / 2); const t = paint(8, 256, (c) => {const q = c.createLinearGradient(0, 0, 0, 256); q.addColorStop(0, '#ffffff'); q.addColorStop(0.03, '#9fe8ea'); q.addColorStop(0.12, '#3fb9c6'); q.addColorStop(1, deep); c.fillStyle = q; c.fillRect(0, 0, 8, 256);});
      this.body = new THREE.Mesh(b, new THREE.MeshBasicMaterial({map: t, transparent: true, opacity: cutOp, depthWrite: false, fog: true})); this.body.position.set(x1 + 0.01, floor, cz); this.body.renderOrder = 4; this.g.add(this.body);}
    scene.add(this.g);
  }
  /** Recorta el borde que da a una compuerta cerrada (metros). */
  clip(q: number) {const g = this.top.geometry.parameters, d = g.height; this.top.scale.z = (d - q) / d; this.top.position.z = this.cz - q / 2;}
  set(y: number, t: number, boil = 0) {this.y = y; this.top.position.y = y; this.n.offset.set(t * 0.02 + Math.sin(t * 7) * 0.01 * boil, t * 0.035 + boil * t * 0.1); this.top.material.normalScale.setScalar(0.42 + boil * 0.9); this.g.visible = y > this.floor + 0.02; if (this.body) this.body.scale.y = Math.max(0.01, y - this.floor);}
}

// ---------- selva ----------
const blob = (() => {let g: THREE.BufferGeometry | null = null; return () => {if (!g) {const one = (x: number, y: number, z: number, r: number, s: number) => {const e = new THREE.IcosahedronGeometry(1, 2), P = e.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) {const v = new THREE.Vector3().fromBufferAttribute(P, i), k = r * (0.7 + fbm(v.x * 2.3 + 5 + s, v.y * 2.3 + v.z * 1.7 + 5, 3, 3) * 0.62); P.setXYZ(i, v.x * k + x, v.y * k * 0.85 + y, v.z * k + z);} e.computeVertexNormals(); return e;}; g = mergeGeometries([one(0, 1.25, 0, 0.75, 1), one(0.55, 0.95, 0.2, 0.55, 3), one(-0.5, 0.9, -0.25, 0.58, 5), one(0.05, 0.85, 0.55, 0.5, 7)]);} return g!.clone();};})();
const palmGeo = () => {const leaf: THREE.BufferGeometry[] = [], tr: THREE.BufferGeometry[] = []; const pts = Array.from({length: 6}, (_, i) => new THREE.Vector3(Math.sin(i * 0.35) * 0.35, i * 0.52, 0)); tr.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 8, 0.075, 6)); const top = pts[5];
  for (let i = 0; i < 9; i++) {const a = (i / 9) * 6.283, dr = 0.75 + rnd(i, 5) * 0.5, N = 6, v: number[] = [], ix: number[] = []; for (let k = 0; k <= N; k++) {const u = k / N, r = u * 1.35, y = top.y + Math.sin(u * 2.1) * 0.42 - u * u * dr, w = Math.sin(Math.PI * Math.min(1, u * 0.93 + 0.07)) * 0.2; for (const q of [-1, 0, 1]) v.push(top.x + Math.cos(a) * r - Math.sin(a) * w * q, y - Math.abs(q) * 0.07, Math.sin(a) * r + Math.cos(a) * w * q); if (k < N) {const b = k * 3; ix.push(b, b + 3, b + 1, b + 1, b + 3, b + 4, b + 1, b + 4, b + 2, b + 2, b + 4, b + 5);}} const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals(); leaf.push(g);}
  return {leaf: mergeGeometries(leaf), trunk: tr[0]};};
/** Selva instanciada. at(i) → [x, y, z, escala] o null. */
export const jungle = (scene: THREE.Object3D, n: number, at: (i: number) => [number, number, number, number] | null, {palms = 0.18, a = '#2f8a3f', b = '#7cb83a', seed = 0} = {}) => {
  const o = new THREE.Object3D(), c = new THREE.Color(), A = new THREE.Color(a), B = new THREE.Color(b), pg = palmGeo();
  const T = new THREE.InstancedMesh(blob(), mat('#fff', 0.9, {normalMap: normalTex('tela', 3, 5)}), n), PL = new THREE.InstancedMesh(pg.leaf, mat('#fff', 0.7, {side: THREE.DoubleSide}), n), PT = new THREE.InstancedMesh(pg.trunk, mat('#a98a62', 0.9), n); let t = 0, p = 0;
  for (let i = 0; i < n; i++) {const q = at(i); if (!q) continue; const palm = rnd(i, seed + 40) < palms; o.position.set(q[0], q[1] - 0.1, q[2]); o.rotation.set(0, rnd(i, seed + 41) * 6.28, 0); o.scale.set(q[3], q[3] * (0.85 + rnd(i, seed + 42) * 0.45), q[3]); o.updateMatrix(); c.copy(A).lerp(B, rnd(i, seed + 43)).multiplyScalar(0.75 + rnd(i, seed + 44) * 0.45);
    if (palm) {PL.setMatrixAt(p, o.matrix); PL.setColorAt(p, c); PT.setMatrixAt(p, o.matrix); p++;} else {T.setMatrixAt(t, o.matrix); T.setColorAt(t, c); t++;}}
  T.count = t; PL.count = PT.count = p; for (const m of [T, PL, PT]) {m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m);}
};

// ---------- compuerta ----------
const gateLeaf = (len: number, h: number, dir: 1 | -1) => {const m = mat('#44586a', 0.5, {metalness: 0.35}), d = mat('#2c3b49', 0.6, {metalness: 0.35}), y = mat('#f2b632', 0.5); const g = G(box(len, h, 0.22, m, [(dir * len) / 2, h / 2, 0])); const n = Math.max(2, Math.round(h / 0.75)); for (let i = 0; i <= n; i++) g.add(box(len, 0.09, 0.4, d, [(dir * len) / 2, 0.05 + ((h - 0.1) * i) / n, 0])); for (let i = 0; i <= 3; i++) g.add(box(0.09, h, 0.38, d, [dir * (0.05 + ((len - 0.1) * i) / 3), h / 2, 0])); g.add(box(len, 0.04, 0.04, y, [(dir * len) / 2, h + 0.36, 0.16]), box(len, 0.04, 0.04, y, [(dir * len) / 2, h + 0.2, 0.16])); for (let i = 0; i <= 4; i++) g.add(box(0.035, 0.36, 0.035, y, [dir * (0.03 + ((len - 0.06) * i) / 4), h + 0.18, 0.16])); return g;};
export class Gate {
  g = new THREE.Group(); private a: THREE.Group; private b: THREE.Group;
  constructor(scene: THREE.Object3D, z: number, y0: number, y1: number, w = W) {const len = w / 2 / Math.cos(0.35) - 0.03; this.a = gateLeaf(len, y1 - y0, 1); this.b = gateLeaf(len, y1 - y0, -1); this.a.position.x = -w / 2; this.b.position.x = w / 2; this.g.add(this.a, this.b); this.g.position.set(0, y0, z); scene.add(this.g);}
  /** 0 cerrada → 1 abierta. */
  open(k: number) {const r = lerp(0.35, Math.PI / 2 - 0.02, k); this.a.rotation.y = r; this.b.rotation.y = -r;}
}
/** Locomotora de arrastre («mula»). */
export const mule = () => {const s = mat('#cfd6da', 0.35, {metalness: 0.5}), y = mat('#f2b632', 0.5), k = mat('#1b2830', 0.3); const g = G(box(0.62, 0.42, 1.7, s, [0, 0.42, 0]), box(0.62, 0.5, 0.42, s, [0, 0.8, 0.55]), box(0.62, 0.5, 0.42, s, [0, 0.8, -0.55]), box(0.64, 0.2, 0.44, k, [0, 0.85, 0.55]), box(0.64, 0.2, 0.44, k, [0, 0.85, -0.55]), box(0.66, 0.12, 1.74, y, [0, 0.3, 0]), cyl(0.2, 0.2, 0.3, k, [0, 0.75, 0], [0, 0, 1.57])); for (const z of [-0.55, 0.55]) g.add(cyl(0.15, 0.15, 0.66, k, [0, 0.15, z], [0, 0, 1.57])); return g;};

// ---------- el canal ----------
/** Estado de la subida según p: entero k = el barco está en la cámara k-1, ya arriba, con la puerta k abierta. 0 = en el mar, 3 = listo para el lago, 3.35 = en el lago. */
export const zc = (k: number) => -L * k - L / 2 + 0.1;
export const lockState = (p: number, sea = 0) => {
  const k = Math.floor(Math.max(0, p)), f = p - k, lev = [0, 1, 2].map((j) => lerp(H * j, H * (j + 1), smooth(clamp((p - j - 0.45) / 0.4)))); lev[0] = lerp(sea, H, smooth(clamp((p - 0.45) / 0.4)));
  const from = k === 0 ? 14 : zc(k - 1), to = k < 3 ? zc(k) : zc(3) - 14, mv = smooth(clamp(f / 0.35)); const z = k > 3 ? to : lerp(from, to, mv);
  const cam = z > 0 ? 0 : z < -3 * L ? 3 : Math.min(2, Math.floor(-z / L)); const y = p < 0.35 ? sea : k >= 3 ? LAKE : f < 0.35 ? H * k : lev[Math.min(2, k)]; void cam;
  const gates = [0, 1, 2, 3].map((j) => (j === 0 ? 1 - smooth(clamp((p - 0.35) / 0.1)) : smooth(clamp((p - j + 0.13) / 0.12)) * (1 - smooth(clamp((p - j - 0.35) / 0.1)))));
  const boil = [0, 1, 2].map((j) => {const u = clamp((p - j - 0.45) / 0.4); return Math.sin(Math.PI * u);});
  return {z, y, lev, gates, boil};
};
export type CanalOpt = {cut?: boolean; trees?: number; mules?: boolean; seaColor?: string; ship?: Parameters<typeof makeShip>[0]; floorY?: number};
export class Canal {
  g = new THREE.Group(); ship: THREE.Group; pools: Pool[] = []; gates: Gate[] = []; sea: Pool; lake: Pool; mules: THREE.Group[] = []; private ropes: THREE.Mesh[] = []; foam: Puffs;
  constructor(scene: THREE.Object3D, private o: CanalOpt = {}) {
    const cut = !!o.cut, wl = 1.5, conc = concrete('#c9c2b2'), top = concrete('#e3dccb'), dark = concrete('#8e8a80'), rail = mat('#4a4238', 0.6, {metalness: 0.4}), yel = mat('#f2b632', 0.6), g = this.g; scene.add(g);
    const sides = cut ? [-1] : [-1, 1];
    for (let k = 0; k < 3; k++) {const z0 = -L * k, cz = z0 - L / 2, yt = H * (k + 1) + TOP, fl = H * k - D;
      g.add(box(W + (cut ? 0 : 0.2), 6, L, dark, [0, fl - 3, cz])); // suelo de la cámara
      for (const s of sides) {const x = s * (W / 2 + wl / 2); g.add(box(wl, yt + 6, L, conc, [x, (yt - 6) / 2, cz]), box(wl + 0.24, 0.16, L, top, [x, yt + 0.05, cz]), box(0.08, 0.1, L, yel, [s * (W / 2 + 0.1), yt + 0.16, cz]), box(0.09, 0.09, L, rail, [s * (W / 2 + 0.6), yt + 0.15, cz]), box(0.09, 0.09, L, rail, [s * (W / 2 + 1.05), yt + 0.15, cz]));
        for (let i = 0; i < 3; i++) g.add(box(0.03, yt - fl, 0.32, dark, [s * (W / 2 + 0.005), (yt + fl) / 2, cz + (i - 1) * 5])); // huecos de las escalas
        for (let i = 0; i < 2; i++) {const p = [s * (W / 2 + 1.4), yt, cz + (i ? 4.5 : -4.5)]; g.add(cyl(0.035, 0.05, 2.2, mat('#e9e4d8', 0.6), [p[0], p[1] + 1.1, p[2]], [0, 0, 0], 8), box(0.5, 0.06, 0.14, mat('#e9e4d8', 0.6, {emissive: '#ffe9b0', emissiveIntensity: 0.4}), [p[0] - s * 0.2, p[1] + 2.2, p[2]]));}}
      if (k) g.add(box(W + 0.2, H, 0.5, conc, [0, fl - H / 2, z0 - 0.22]));}
    for (const s of sides) {const x = s * (W / 2 + wl / 2); g.add(box(wl, 7, 9, conc, [x, -2.6, 4.5]), box(wl + 0.24, 0.16, 9, top, [x, 0.95, 4.5]), box(wl, 16, 10, conc, [x, LAKE + TOP - 8, -3 * L - 5]), box(wl + 0.24, 0.16, 10, top, [x, LAKE + TOP + 0.05, -3 * L - 5]));}
    g.add(box(W + 0.2, 8, 0.5, conc, [0, LAKE - D - 4, -3 * L - 0.25]));
    // terreno: rampas verdes que acompañan los escalones
    const hh = (x: number, z: number) => {const ax = Math.abs(x), e = clamp((ax - 4) / 5); const st = z > -2 ? 0.75 + ramp(-z, -14, -2) * 0.35 - clamp((z - 4) / 12) * 2.6 : z > -3 * L ? Math.min(3, Math.floor(-z / L) + 1 - smooth(clamp(1 - ((-z / L) % 1) * 5)) * (z < -L ? 1 : 0)) * H + 0.45 : LAKE + 0.45 - ramp(-z, 3 * L + 4, 3 * L + 20) * 2.6; const hill = z < 0 && z > -3 * L - 2 ? smooth(clamp((ax - 11) / 30)) * 9 * fbm(x * 0.06 + 9, z * 0.06 + 40, 2, 3) : 0; return ax < 3.55 ? -7 : st + hill + (fbm(x * 0.3, z * 0.3, 8, 3) - 0.45) * 0.5 * e;}; this.h = hh;
    const tg = (x0: number, x1: number) => {const w = x1 - x0, d = 130, sx = 46, sz = 190, geo = new THREE.PlaneGeometry(w, d, sx, sz); geo.rotateX(-Math.PI / 2); const P = geo.attributes.position as THREE.BufferAttribute, col = new Float32Array(P.count * 3), a = new THREE.Color('#5f9d3c'), b = new THREE.Color('#9cc552'), e = new THREE.Color('#b99d6a'), c = new THREE.Color(); for (let i = 0; i < P.count; i++) {const x = P.getX(i) + (x0 + x1) / 2, z = P.getZ(i) - 25, y = hh(x, z); P.setXYZ(i, x, y, z); c.copy(a).lerp(b, fbm(x * 0.2, z * 0.2, 4, 3) * 1.1); if ((z > 0 && y < 0.35) || (z < -3 * L && y < LAKE + 0.2)) c.lerp(e, 0.75); col.set([c.r, c.g, c.b], i * 3);} geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mat('#fff', 0.95, {vertexColors: true, normalMap: normalTex('tela', 30, 1), side: THREE.DoubleSide})); m.receiveShadow = true; g.add(m);};
    tg(-60, -3.55); if (!cut) tg(3.55, 60);
    const nT = o.trees ?? 420; jungle(g, nT, (i) => {const s = cut ? -1 : i % 2 ? 1 : -1, x = s * (7.2 + Math.pow(rnd(i, 1), 1.7) * 44), z = 8 - rnd(i, 2) * 92, y = hh(x, z); if ((z > -1 && y < 0.35) || (z < -3 * L - 6 && y < LAKE)) return null; return [x, y, z, 0.8 + rnd(i, 3) * 0.95];});
    // agua
    this.sea = new Pool(g, cut ? -70 : -90, cut ? W / 2 : 90, 0, 90, -4.2, {cut, color: o.seaColor ?? '#12738f'}); this.lake = new Pool(g, cut ? -70 : -120, cut ? W / 2 : 120, -3 * L, -3 * L - 160, LAKE - 4, {cut, color: '#1a8a86'});
    if (cut) {const ea = mat('#8f6440', 0.95, {map: grimeTex('cemento', 1, 0.7)}), eb = mat('#6e4a30', 0.95, {map: grimeTex('cemento', 1, 0.7)}); const col = (z: number, d: number, y: number) => g.add(box(W + 0.18, 90, d, ea, [0, y - 45, z]), box(W + 0.24, 0.5, d, eb, [0, y - 3, z]), box(W + 0.24, 0.9, d, eb, [0, y - 7.5, z])); for (let k = 0; k < 3; k++) col(-L * k - L / 2, L, H * k - D - 5.6); col(45, 90, -7); col(-3 * L - 60, 120, LAKE - 10);}
    if (cut) g.add(box(W + 0.2, 8, 60, dark, [0, -4.2 - 4, 30]), box(W + 0.2, 8, 70, dark, [0, LAKE - 4 - 4, -3 * L - 35]));
    for (let k = 0; k < 3; k++) this.pools.push(new Pool(g, -W / 2, W / 2, -L * k - 0.1, -L * (k + 1) + 0.1, H * k - D, {cut, color: '#1c8c93'}));
    for (let j = 0; j < 4; j++) this.gates.push(new Gate(g, -L * j - 0.15, j === 0 ? -D : H * j - D, j < 3 ? H * (j + 1) + TOP - 0.1 : LAKE + TOP - 0.1));
    this.ship = makeShip(o.ship); g.add(this.ship);
    if (o.mules !== false) for (const s of sides) for (const z of [-4.6, 3.6]) {const m = mule(); m.userData = {s, z}; g.add(m); this.mules.push(m); const r = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1, 5), mat('#2a2a2a', 0.8)); g.add(r); this.ropes.push(r);}
    this.foam = new Puffs(g, 90, {light: '#ffffff', shade: '#a8d8dc', order: 6});
  }
  h: (x: number, z: number) => number;
  /** p = avance de la subida (ver lockState). rev = el barco va de bajada (proa al mar). */
  update(t: number, p: number, {rev = false, sea = 0}: {rev?: boolean; sea?: number} = {}) {
    const s = lockState(p, sea); this.sea.set(sea + Math.sin(t * 0.8) * 0.02, t); this.lake.set(LAKE, t); s.lev.forEach((y, k) => this.pools[k].set(y, t, s.boil[k])); s.gates.forEach((k, j) => {this.gates[j].open(k); (this.pools[j] ?? this.lake).clip(k > 0.02 ? 0 : 0.85);});
    this.ship.position.set(noise1(t * 0.4, 3) * 0.04, s.y + Math.sin(t * 1.4) * 0.025, s.z); this.ship.rotation.set(Math.sin(t * 0.9) * 0.003, rev ? Math.PI : 0, Math.sin(t * 1.1) * 0.008);
    this.mules.forEach((m, i) => {const q = m.userData as {s: number; z: number}, z = clamp(s.z + q.z, -3 * L - 8, 8), k = z > 0 ? -1 : z < -3 * L ? 2 : Math.floor(-z / L); const u = clamp((((-z / L) % 1) + 1) % 1 / 0.12); const y0 = z > 0 ? 0.95 : H * (Math.min(2, k) + 1) + TOP; const prev = k <= 0 ? (k < 0 ? y0 : 0.95) : H * k + TOP; const y = z > 0 || z < -3 * L ? y0 : lerp(prev, y0, smooth(u)); m.position.set(q.s * (W / 2 + 0.82), y + 0.16, z); m.visible = s.z < 9 && s.z > -3 * L - 8;
      const r = this.ropes[i]; r.visible = m.visible; const A = new THREE.Vector3(m.position.x - q.s * 0.3, m.position.y + 0.75, z), B = new THREE.Vector3(q.s * 1.35, s.y + 1.85, s.z + q.z * 0.92); r.position.copy(A).add(B).multiplyScalar(0.5); r.scale.y = A.distanceTo(B); r.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.sub(A).normalize());});
    // hervor del llenado y estela
    for (let i = 0; i < 90; i++) {const k = i % 3; if (i < 60) {const b = s.boil[k], u = (t * (0.7 + rnd(i, 2) * 0.5) + rnd(i, 3)) % 1, cyc = Math.floor(t * (0.7 + rnd(i, 2) * 0.5) + rnd(i, 3)); this.foam.set(i, {p: [(rnd(i, 4 + cyc) - 0.5) * W * 0.95, s.lev[k] + 0.06, -L * k - 0.8 - rnd(i, 5 + cyc) * (L - 1.6)], s: 0.5 + u * 1.3, a: b * 0.75 * Math.sin(Math.PI * u), sy: 0.35, rot: 0});}
      else {const dir = rev ? -1 : 1, u = (i - 60) / 30, mv = Math.abs(lockState(p + 0.01, sea).z - s.z) > 0.02 && s.z > 0 ? 1 : 0; this.foam.set(i, {p: [(rnd(i, 1) - 0.5) * (1.4 + u * 2), s.y + 0.05, s.z + dir * (7 + u * 6)], s: 0.8 + u, a: 0.5 * mv * (1 - u), sy: 0.3});}}
    return s;
  }
}
export {cyl, mat, wood, grimeTex};
/** Aspecto base de día y de tarde. */
export const DIA = {exposure: 1, ao: 1, aoRadius: 0.8, bloom: 0.28, shadows: '#1f5a7a', highlights: '#fff1d2', tint: 0.2, sat: 1.12, contrast: 1.07, vignette: 0.36, grain: 0.03};
export const TARDE = {exposure: 1.02, ao: 1, aoRadius: 0.8, bloom: 0.32, shadows: '#3a3a6a', highlights: '#ffe2bd', tint: 0.16, sat: 1.08, contrast: 1.08, vignette: 0.45, grain: 0.035};
