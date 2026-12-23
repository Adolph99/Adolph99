// Lote C — utilería nocturna: faroles, charcos de luz, halos, bengalas, lluvia fina, campo de cráteres y vistas de espaldas.
import * as THREE from 'three';
import {clamp, lerp, noise1, rnd} from '../engine';
import {Puffs, box, cyl, fbm, ground, mat, paint, stump} from '../kit';
import {Draw, V2} from '../stick';
import {halo} from './_lib';

export type H = (x: number, z: number) => number;
const radial = (stops: [number, string][]) => paint(256, 256, (c) => {const g = c.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([k, col]) => g.addColorStop(k, col)); c.fillStyle = g; c.fillRect(0, 0, 256, 256);});

/** Charco de luz pegado al terreno (aditivo): finge la luz de un farol sin gastar luces. */
export const pool = (scene: THREE.Object3D, x: number, z: number, r: number, h: H, color: THREE.ColorRepresentation = '#ff9a3a', k = 0.5) => {
  const g = new THREE.PlaneGeometry(r * 2, r * 2, 14, 14); g.rotateX(-Math.PI / 2); const P = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < P.count; i++) {P.setX(i, P.getX(i) + x); P.setZ(i, P.getZ(i) + z); P.setY(i, h(P.getX(i), P.getZ(i)) + 0.05);}
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({map: radial([[0, 'rgba(255,255,255,1)'], [0.35, 'rgba(255,255,255,.45)'], [1, 'rgba(255,255,255,0)']]), color: new THREE.Color(color).multiplyScalar(k), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: true}));
  m.renderOrder = 2; scene.add(m); return m;
};

/** Farol de queroseno. Devuelve flicker(t) que hace titilar halo y charco. */
export const lantern = (scene: THREE.Object3D, p: [number, number, number], o: {s?: number; halo?: number; k?: number; seed?: number; h?: H; pool?: number; poolK?: number; post?: number} = {}) => {
  const s = o.s ?? 1, g = new THREE.Group(), iron = mat('#23201c', 0.5, {metalness: 0.7});
  g.add(cyl(0.085 * s, 0.1 * s, 0.05 * s, iron, [0, 0.025 * s, 0]), cyl(0.055 * s, 0.07 * s, 0.16 * s, new THREE.MeshBasicMaterial({color: new THREE.Color('#ffc468').multiplyScalar(3.2)}), [0, 0.13 * s, 0]), cyl(0.02 * s, 0.08 * s, 0.07 * s, iron, [0, 0.245 * s, 0]));
  for (const a of [0, 2.1, 4.2]) g.add(cyl(0.006 * s, 0.006 * s, 0.2 * s, iron, [Math.cos(a) * 0.075 * s, 0.13 * s, Math.sin(a) * 0.075 * s]));
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.075 * s, 0.006 * s, 5, 16, Math.PI), iron); ring.position.y = 0.27 * s; g.add(ring);
  g.children.forEach((c) => (c.castShadow = false)); g.position.set(...p); scene.add(g);
  if (o.post) scene.add(cyl(0.025, 0.035, o.post, mat('#3a2c1e', 0.9), [p[0], p[1] - o.post / 2, p[2]]));
  const hs = (o.halo ?? 1.4) * s, k = o.k ?? 0.9, sp = halo(scene, '#ff9c3c', hs, k, [p[0], p[1] + 0.14 * s, p[2]]);
  const pl = o.h && o.pool ? pool(scene, p[0], p[2], o.pool, o.h, '#ff8f30', o.poolK ?? 0.3) : null;
  const seed = o.seed ?? 1, base = pl ? (pl.material as THREE.MeshBasicMaterial).color.clone() : null;
  return (t: number) => {const f = 1 + noise1(t * 7, seed) * 0.09 + noise1(t * 17, seed + 5) * 0.05; sp.scale.setScalar(hs * f); if (pl) (pl.material as THREE.MeshBasicMaterial).color.copy(base!).multiplyScalar(f);};
};

/** Bengala con paracaídas: cabeza brillante, halo y estela de humo (usa n partículas desde i0). pos(t) la da la escena. */
export class Flare {
  private s: THREE.Sprite; private core: THREE.Mesh; private chute: THREE.Mesh;
  constructor(scene: THREE.Object3D, private smoke: Puffs | null, private i0 = 0, private n = 14, size = 1) {
    this.s = halo(scene, '#ffe9c0', 5 * size, 1.1); this.core = new THREE.Mesh(new THREE.SphereGeometry(0.09 * size, 10, 8), new THREE.MeshBasicMaterial({color: new THREE.Color('#fff6dc').multiplyScalar(9), fog: false}));
    this.chute = new THREE.Mesh(new THREE.SphereGeometry(0.45 * size, 12, 6, 0, 6.3, 0, 1.25), new THREE.MeshBasicMaterial({color: '#8a8478', side: THREE.DoubleSide})); scene.add(this.core, this.chute);
  }
  update(t: number, pos: (t: number) => [number, number, number]) {const p = pos(t); this.core.position.set(...p); this.s.position.set(...p); this.s.scale.setScalar(this.s.scale.x); this.chute.position.set(p[0] + noise1(t, 3) * 0.15, p[1] + 1.1, p[2]);
    if (this.smoke) for (let k = 0; k < this.n; k++) {const u = (((k / this.n + t * 0.5) % 1) + 1) % 1, q = pos(t - u * 2.2); this.smoke.set(this.i0 + k, {p: [q[0] + noise1(u * 4 + k, 2) * 0.35 * u, q[1] + u * 1.6, q[2]], s: 0.25 + u * 1.3, a: 0.4 * (1 - u), rot: k * 2 + t * 0.3, c: '#cfc8b8'});}
  }
}

/** Lluvia fina: hebras inclinadas cayendo dentro de una caja. */
export class Rain {
  private m: THREE.InstancedMesh; private o = new THREE.Object3D();
  constructor(scene: THREE.Object3D, private n: number, private from: [number, number, number], private to: [number, number, number], a = 0.28, private len = 0.4) {this.m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.006, 1, 0.006), new THREE.MeshBasicMaterial({color: '#aac4ee', transparent: true, opacity: a, depthWrite: false}), n); this.m.frustumCulled = false; this.m.renderOrder = 6; scene.add(this.m);}
  update(t: number) {const {from: a, to: b} = this, h = b[1] - a[1]; for (let i = 0; i < this.n; i++) {const y = b[1] - (((rnd(i, 2) * h + t * (7 + rnd(i, 4) * 3)) % h) + h) % h; this.o.position.set(lerp(a[0], b[0], rnd(i, 1)) + (b[1] - y) * 0.08, y, lerp(a[2], b[2], rnd(i, 3))); this.o.rotation.set(0, 0, 0.08); this.o.scale.set(1, this.len * (0.6 + rnd(i, 5)), 1); this.o.updateMatrix(); this.m.setMatrixAt(i, this.o.matrix);} this.m.instanceMatrix.needsUpdate = true;}
}

/** Altura de un campo de barro con cráteres [x,z,radio]; `flat` = radio llano en torno al origen. */
export const craterH = (CR: [number, number, number][], rough = 0.35, flat = 3): H => (x, z) => {let y = (fbm(x * 0.35 + 4, z * 0.35 + 9, 31, 4) - 0.5) * rough * clamp((Math.hypot(x, z) - flat) / 3 + 0.15) * 2; for (const [a, b, r] of CR) {const d = Math.hypot(x - a, z - b) / r; if (d < 1.6) y += d < 1 ? -0.3 * r * (1 - d * d) + 0.1 * r * d ** 6 : 0.1 * r * Math.max(0, 1 - (d - 1) / 0.6) ** 2;} return y;};

/** Campo nocturno: barro mojado, charcos, piedras, tocones y restos. */
export const mudfield = (scene: THREE.Object3D, h: H, o: {w?: number; d?: number; at?: [number, number, number]; color?: string; color2?: string; clear?: number; stumps?: number; seed?: number} = {}) => {
  const w = o.w ?? 36, d = o.d ?? 44, at = o.at ?? [0, 0, -8], seed = o.seed ?? 3, clear = o.clear ?? 2.6;
  ground(scene, w, d, Math.round(w * 3.6), h, o.color ?? '#564736', {color2: o.color2 ?? '#2e2822', at, rep: w / 2.6, rough: 0.78, nk: 1.6});
  const N = 240, rocks = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), mat('#ffffff', 0.85), N), q = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < N; i++) {let x = (rnd(i, seed) - 0.5) * w * 0.8, z = at[2] + (rnd(i, seed + 1) - 0.5) * d * 0.8; const k = 0.02 + rnd(i, seed + 2) ** 4 * 0.2; if (Math.hypot(x, z) < clear && k > 0.06) x += clear * 1.4; q.position.set(x, h(x, z) + k * 0.2, z); q.rotation.set(i, i * 2.3, i * 0.7); q.scale.set(k * 1.3, k * 0.7, k); q.updateMatrix(); rocks.setMatrixAt(i, q.matrix); rocks.setColorAt(i, c.set('#4a4036').multiplyScalar(0.6 + rnd(i, seed + 3) * 0.8));}
  rocks.castShadow = rocks.receiveShadow = true; scene.add(rocks);
  for (let i = 0; i < (o.stumps ?? 9); i++) {const x = (i % 2 ? 1 : -1) * (2.6 + rnd(i, seed + 4) * 9), z = -3.5 - rnd(i, seed + 5) * 16; const s = stump(1.2 + rnd(i, seed + 6) * 2.4, i + seed); s.position.set(x, h(x, z) - 0.1, z); scene.add(s);}
  for (let i = 0; i < 7; i++) {const x = (rnd(i, seed + 7) - 0.5) * 16, z = -2.5 - rnd(i, seed + 8) * 12; scene.add(box(0.9 + rnd(i, 3), 0.06, 0.12, mat('#35281c', 0.9), [x, h(x, z) + 0.12, z], [0, rnd(i, 4) * 3, (rnd(i, 5) - 0.5) * 0.8]));}
};
/** Charco brillante (refleja el cielo). */
export const puddle = (scene: THREE.Object3D, x: number, y: number, z: number, r: number, color = '#1c2c48') => {const g = new THREE.CircleGeometry(r, 20); const P = g.attributes.position as THREE.BufferAttribute; for (let i = 1; i < P.count; i++) {const k = 0.7 + rnd(i, Math.floor(x * 7 + z * 3)) * 0.6; P.setXY(i, P.getX(i) * k, P.getY(i) * k);} const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({color, roughness: 0.08, metalness: 0.75, envMapIntensity: 1.6})); m.rotation.x = -Math.PI / 2; m.scale.y = 0.55; m.position.set(x, y, z); m.receiveShadow = true; scene.add(m); return m;};

// ---------- vistas de espaldas (se dibujan por encima de la cara) ----------
type C = CanvasRenderingContext2D;
const INK = '#17120f';
/** Monigote visto de espaldas: nuca, casco y mochila. Úsalo como `front` (o `mid` + `front`). */
export const back = (o: {helmet?: string; coat?: string; pack?: boolean; hair?: string; tilt?: number} = {}): Draw => (c: C, j) => {
  const mx = lerp(j.hip[0], j.neck[0], 0.55), my = lerp(j.hip[1], j.neck[1], 0.55), [hx, hy] = j.headC;
  if (o.pack !== false) {c.save(); c.translate(mx, my); c.rotate(-(j.neck[0] - j.hip[0]) * 1.2); c.fillStyle = INK; c.fillRect(-0.16, -0.2, 0.32, 0.4); c.fillStyle = '#8d8154'; c.fillRect(-0.14, -0.18, 0.28, 0.36); c.fillStyle = '#6f643d'; c.fillRect(-0.14, 0.05, 0.28, 0.13); c.fillStyle = '#4a4028'; c.fillRect(-0.09, -0.18, 0.035, 0.36); c.fillRect(0.055, -0.18, 0.035, 0.36); c.restore();}
  c.save(); c.translate(hx, hy); c.rotate(o.tilt ?? 0);
  c.fillStyle = '#d8c9ae'; c.strokeStyle = INK; c.lineWidth = 0.022; c.beginPath(); c.ellipse(0, -0.01, 0.195, 0.205, 0, 0, 7); c.fill(); c.stroke();
  c.fillStyle = o.hair ?? '#4a3020'; c.beginPath(); c.ellipse(0, 0.03, 0.188, 0.15, 0, 0, 7); c.fill();
  c.fillStyle = o.helmet ?? '#66603a'; c.beginPath(); c.moveTo(-0.25, -0.005); c.bezierCurveTo(-0.24, 0.33, 0.24, 0.33, 0.25, -0.005); c.quadraticCurveTo(0, 0.045, -0.25, -0.005); c.closePath(); c.fill(); c.stroke();
  c.strokeStyle = 'rgba(25,22,10,.5)'; c.lineWidth = 0.007; c.save(); c.clip(); for (let i = -9; i < 10; i++) {c.beginPath(); c.moveTo(i * 0.055, 0); c.lineTo(i * 0.055 + 0.2, 0.3); c.moveTo(i * 0.055, 0); c.lineTo(i * 0.055 - 0.2, 0.3); c.stroke();} c.restore(); c.restore();
};
/** Manta de lana que cubre de pecho a pies a un monigote tumbado (usar como `front` con lie). */
export const blanket = (color = '#6a6e58', from = 0.55): Draw => (c: C, j) => {
  const p = (a: V2, b: V2, k: number): V2 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; const a = p(j.hip, j.neck, from), f: V2 = [(j.fF[0] + j.fB[0]) / 2, (j.fF[1] + j.fB[1]) / 2 - 0.04];
  const dx = f[0] - a[0], dy = f[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L; const q = (k: number, s: number): V2 => [a[0] + dx * k + nx * s, a[1] + dy * k + ny * s];
  const path = () => {c.beginPath(); const A = q(0, -0.19), B = q(0.45, -0.21), C2 = q(0.98, -0.14), D = q(0.98, 0.14), E = q(0.55, 0.19), F = q(0.25, 0.23), G = q(0, 0.19); c.moveTo(...A); c.quadraticCurveTo(...B, ...C2); c.lineTo(...D); c.quadraticCurveTo(...E, ...F); c.lineTo(...G); c.closePath();};
  path(); c.fillStyle = color; c.fill(); c.strokeStyle = INK; c.lineWidth = 0.022; c.stroke();
  c.strokeStyle = 'rgba(0,0,0,.28)'; c.lineWidth = 0.014; for (const k of [0.3, 0.55, 0.78]) {c.beginPath(); c.moveTo(...q(k, -0.14)); c.quadraticCurveTo(...q(k + 0.08, 0), ...q(k + 0.02, 0.14)); c.stroke();}
  c.strokeStyle = 'rgba(255,240,210,.5)'; c.lineWidth = 0.03; c.beginPath(); c.moveTo(...q(0.04, -0.16)); c.lineTo(...q(0.04, 0.16)); c.stroke();
};
export const both = (...d: Draw[]): Draw => (c, j) => d.forEach((f) => f(c, j));
