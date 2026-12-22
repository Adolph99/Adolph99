// «Un barco que cruza Panamá no navega, sube escaleras.» El barco saca piernas y sube una escalinata que sale del mar.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {Puffs, Sea} from '../kit';
import {T, word} from '../timing';
import {DIA, G, box, concrete, cyl, dia, jungle, makeShip, mat} from './_canal';
import {Birds} from './_lib';

const ZS = -9, SD = 3, SH = 1.6, BED = -0.7;
const zAt = (q: number) => ZS - SD / 2 - SD * (q - 1), yAt = (q: number) => (q <= 0 ? BED : BED + SH * q);
class Leg {
  g = new THREE.Group(); a: THREE.Mesh; b: THREE.Mesh; k: THREE.Mesh; boot: THREE.Group; static A = 2.05;
  constructor(scene: THREE.Object3D, private x: number) {const p = mat('#1f3f66', 0.8), r = mat('#e0402c', 0.45), sole = mat('#2a1712', 0.8); this.a = cyl(0.3, 0.26, 1, p); this.b = cyl(0.26, 0.23, 1, p); this.k = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 12), p); this.boot = G(box(0.78, 0.5, 1.35, r, [0, 0.36, -0.28]), box(0.86, 0.16, 1.5, sole, [0, 0.08, -0.28]), cyl(0.36, 0.36, 0.8, r, [0, 0.85, 0.08])); const toe = new THREE.Mesh(new THREE.SphereGeometry(0.39, 18, 12), r); toe.scale.set(1, 0.75, 1); toe.position.set(0, 0.34, -0.95); this.boot.add(toe); this.g.add(this.a, this.b, this.k, this.boot); this.g.traverse((o) => {o.castShadow = true;}); scene.add(this.g);}
  set(h: THREE.Vector3, fz: number, fy: number, tip = 0) {const f = new THREE.Vector3(this.x, fy + 0.9, fz + 0.05), d = f.clone().sub(h), L = clamp(d.length(), 0.3, Leg.A * 2 - 0.01); const dir = d.normalize(), q = Math.sqrt(Math.max(0, Leg.A ** 2 - (L / 2) ** 2)); const n = new THREE.Vector3(0, -dir.z, dir.y); if (n.z > 0) n.negate(); const kn = h.clone().addScaledVector(dir, L / 2).addScaledVector(n, q), e = h.clone().addScaledVector(dir, L); const bar = (m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3) => {m.position.copy(a).add(b).multiplyScalar(0.5); m.scale.y = a.distanceTo(b); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());}; bar(this.a, h, kn); bar(this.b, kn, e); this.k.position.copy(kn); this.boot.position.set(e.x, e.y - 0.9, e.z - 0.05); this.boot.rotation.x = tip;}
}
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(48, 0.5625, 0.1, 700); dia(scene, [0.75, 0.7, 0.45], 24, [0, 5, -6], {clouds: 0.42});
  const sea = new Sea(scene, 260, 260, [0, 0, 0], 0.28, '#0f7794', 110, 0.16);
  const c = concrete('#d2cab8'), e = concrete('#f0e9d8'), y = mat('#f2b632', 0.6), N = 30;
  for (let i = 1; i <= N; i++) {const z = ZS - SD * (i - 0.5), yy = yAt(i); scene.add(box(11, yy + 4, SD, c, [0, (yy - 4) / 2, z]), box(11.2, 0.16, 0.4, e, [0, yy - 0.07, z + SD / 2 - 0.1])); for (const s of [-1, 1]) {scene.add(box(1.5, yy + 6, SD, c, [s * 6.2, (yy - 4) / 2 + 1, z]), box(1.75, 0.2, SD, e, [s * 6.2, yy + 2, z]), box(0.1, 0.12, SD, y, [s * 5.5, yy + 2.15, z])); if (i % 3 === 1) scene.add(cyl(0.06, 0.08, 3, mat('#fff'), [s * 6.2, yy + 3.5, z]), box(0.5, 0.35, 0.5, mat('#ffe9b0', 0.4, {emissive: '#ffd070', emissiveIntensity: 1.2}), [s * 6.2, yy + 5.1, z]));}}
  jungle(scene, 230, (i) => {const s = i % 2 ? 1 : -1, z = -8 - rnd(i, 2) * 84, x = s * (8.6 + rnd(i, 1) ** 1.6 * 34), k = Math.max(0, (-z + ZS) / SD); return [x, yAt(k) + 0.5 - (Math.abs(x) - 8) * 0.12, z, 1.1 + rnd(i, 3) * 1.4];});
  const hill = new THREE.PlaneGeometry(130, 92, 30, 30); hill.rotateX(-Math.PI / 2); {const P = hill.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) {const z = P.getZ(i) - 54, x = P.getX(i); P.setY(i, yAt(Math.max(0, (-z + ZS) / SD)) - 0.4 - Math.max(0, Math.abs(x) - 8) * 0.12 - (Math.abs(x) < 7 ? 6 : 0));} hill.computeVertexNormals();} const hm = new THREE.Mesh(hill, mat('#7cb145', 0.95)); hm.position.z = -54; hm.receiveShadow = true; scene.add(hm);
  const ship = makeShip(); scene.add(ship); const legs = [-1, 1].flatMap((s) => [-1, 1].map((q) => ({l: new Leg(scene, s * 0.85), s, q})));
  const foam = new Puffs(scene, 120, {light: '#ffffff', shade: '#a9d6df'}), dust = new Puffs(scene, 40, {light: '#fff6e0', shade: '#b8a98c'}), birds = new Birds(scene, 9, [-6, 17, -20], 16, 1.1);
  const T1 = word('h1', 'no navega') - 0.05, T2 = T('h2').a - 0.05;
  return {scene, camera, look: {...DIA, dof: 0}, update(t) {
    sea.update(t); birds.update(t);
    const up = ramp(t, T1, T1 + 0.42, (k) => {const s = 1.9; return 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2;}); // salto con rebote
    const c = t < T2 ? lerp(-3.4, -1.9, ramp(t, 0, T1 + 0.3, (k) => k)) + ramp(t, T1 + 0.3, T2) * 0.9 : -1.0 + (t - T2) * 2.35; // ciclos de paso (cadera delantera)
    const i = Math.floor(c), f = c - i, base = (q: number) => (q < 0 ? BED : q < 1 ? lerp(BED, yAt(1), smooth(q)) : BED + SH * q);
    const yF = base(c + 0.35), yR = base(c - 3 + 0.35), pit = Math.atan2(yF - yR, 9) * up, stomp = Math.abs(Math.sin(c * Math.PI * 2)) * 0.18 * (t > T2 ? 1 : 0);
    ship.position.set(0, lerp(sea.h(0, zAt(c) + 4.5, t) * 0.6, (yF + yR) / 2 + 4.35 + stomp, up), zAt(c) + 4.5); ship.rotation.set(pit + Math.sin(t * 1.6) * 0.02 * (1 - up), 0, Math.sin(c * Math.PI * 2) * 0.045 * up); ship.updateMatrixWorld();
    for (const {l, s, q} of legs) {const h = ship.localToWorld(new THREE.Vector3(s * 0.85, -0.7, q * 4.5)); const g = (s > 0) === (q > 0) ? smooth(clamp(f * 2)) : smooth(clamp(f * 2 - 1)); const m = i + (q > 0 ? -3 : 0), lift = Math.sin(Math.PI * g) * (t > T1 ? 1.5 : 0); const fy = lerp(yAt(m), yAt(m + 1), smooth(clamp(g * 1.6))) + lift; l.g.visible = up > 0.03; l.set(h, zAt(m + g), Math.max(fy, lerp(h.y - 1.2, fy, clamp(up * 1.4))), -Math.sin(Math.PI * g) * 0.35);}
    for (let k = 0; k < 120; k++) {const u = (t * (0.9 + rnd(k) * 0.4) + rnd(k, 1)) % 1; if (k < 50) {const w = 1 - up; foam.set(k, {p: [(k % 2 ? 1 : -1) * (0.6 + u * 2.2), 0.1, ship.position.z - 7 + u * 13], s: 0.7 + u * 1.3, a: 0.7 * w * (1 - u), sy: 0.4});} else {const d = t - T1 - rnd(k, 2) * 0.25, a = rnd(k, 3) * 6.28; foam.set(k, {p: [Math.cos(a) * (1.8 + d * 2.4), Math.max(0, d * 7 * (0.5 + rnd(k, 4)) - d * d * 9), ship.position.z + Math.sin(a) * (6 + d * 2)], s: 0.7 + d * 1.2, a: d > 0 && d < 1.2 ? 0.85 * (1 - d / 1.2) : 0});}}
    for (let k = 0; k < 40; k++) {const n = k >> 2, ct = (n + 1) * 0.5 - 1, d = (c - ct) / 2.35; const m = Math.floor(ct); dust.set(k, {p: [(k % 2 ? 0.85 : -0.85) + (rnd(k, 5) - 0.5) * 1.4 * (1 + d), yAt(m + 1) + 0.25 + d * 0.7, zAt(m + 1) + (rnd(k, 6) - 0.5) * 2], s: 0.5 + d * 1.8, a: d > 0 && d < 0.6 && m > 0 ? 0.6 * (1 - d / 0.6) : 0});}
    const z = ship.position.z, k = ramp(t, T1, T2 + 1.6);
    aim(camera, [lerp(15, 18.5, k), lerp(3.2, 5.0, k) + Math.max(0, yR) * 0.9, z + lerp(17, 20, k)], [0, lerp(4.2, 5.4, k) + Math.max(0, yR) * 0.9, z - lerp(2.2, 2.6, k)], t, 0.03 + (t > T2 ? 0.05 : 0)); void easeOut; void T;
  }};
};
