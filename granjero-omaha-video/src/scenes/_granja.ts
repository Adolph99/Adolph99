// La granja de los Severloh (S03, S04 y S14): cielo, senda, trigal, casa, granero, árboles, valla, espantapájaros, carro, pacas.
import * as THREE from 'three';
import {Puffs, Wheat, box, cyl, farmhouse, fbm, fog, ground, mat, plume, sky, sun, tree, wood} from '../kit';
import {clamp, rnd} from '../engine';
import {fill} from './_lib';

export type Season = 'verano' | 'guerra' | 'otono';
export const pathX = (z: number) => Math.sin(z * 0.11) * 0.9;

const barn = () => {
  const g = new THREE.Group(), red = wood('#8a4432', 2), dark = wood('#3c261a'), roof = mat('#5a453a', 0.9);
  g.add(box(6, 3, 5, red, [0, 1.5, 0]));
  const s = new THREE.Shape(); s.moveTo(-2.5, 0); s.lineTo(2.5, 0); s.lineTo(1.4, 1.5); s.lineTo(0, 2.1); s.lineTo(-1.4, 1.5); const e = new THREE.ExtrudeGeometry(s, {depth: 6, bevelEnabled: false}); e.rotateY(Math.PI / 2); e.translate(-3, 3, 0); g.add(new THREE.Mesh(e, red));
  for (const sd of [-1, 1]) g.add(box(6.6, 0.14, 1.9, roof, [0, 3.85, sd * 2], [sd * 0.94, 0, 0]), box(6.6, 0.14, 1.6, roof, [0, 4.85, sd * 0.7], [sd * 0.4, 0, 0]));
  g.add(box(2.2, 2.4, 0.1, dark, [0, 1.2, 2.55]), box(0.1, 3.1, 0.12, red, [0, 1.2, 2.6], [0, 0, 0.74]), box(0.1, 3.1, 0.12, red, [0, 1.2, 2.6], [0, 0, -0.74]), box(0.8, 0.8, 0.08, dark, [0, 3.7, 3.05]));
  return g;
};
const scarecrow = () => {
  const g = new THREE.Group(), w = wood('#5a3f28'), shirt = mat('#7a5a86', 0.95), straw = mat('#d8b04e', 0.9);
  g.add(cyl(0.035, 0.045, 1.9, w, [0, 0.95, 0]), cyl(0.028, 0.028, 1.2, w, [0, 1.42, 0], [0, 0, Math.PI / 2]), box(0.42, 0.55, 0.18, shirt, [0, 1.2, 0]), box(0.95, 0.16, 0.14, shirt, [0, 1.42, 0]));
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.17, 14, 10), mat('#c9a878', 1)); head.position.y = 1.67; g.add(head, cyl(0.3, 0.3, 0.03, straw, [0, 1.79, 0], [0, 0, 0.1]), cyl(0.12, 0.17, 0.16, straw, [0, 1.87, 0], [0, 0, 0.1]));
  for (let i = 0; i < 14; i++) {const s = i % 2 ? 1 : -1; g.add(cyl(0.004, 0.012, 0.22, straw, [s * (0.56 + rnd(i) * 0.08), 1.38 - rnd(i, 1) * 0.08, 0], [0, 0, s * (1.2 + rnd(i, 2))], 4));}
  for (const x of [-0.06, 0.06]) g.add(box(0.035, 0.035, 0.02, mat('#1a1410'), [x, 1.7, 0.165]));
  g.traverse((o) => {o.castShadow = true;});
  return g;
};
const wheel = (r: number, m: THREE.Material) => {const g = new THREE.Group(); const t = new THREE.Mesh(new THREE.TorusGeometry(r, 0.05, 8, 24), m); t.castShadow = true; g.add(t); for (let i = 0; i < 5; i++) g.add(box(r * 2, 0.04, 0.04, m, [0, 0, 0], [0, 0, (i * Math.PI) / 5])); g.add(cyl(0.08, 0.08, 0.14, m, [0, 0, 0], [Math.PI / 2, 0, 0])); return g;};
const cart = () => {const g = new THREE.Group(), w = wood('#7a5030'); g.add(box(1.7, 0.1, 0.95, w, [0, 0.62, 0])); for (const z of [-0.48, 0.48]) {g.add(box(1.7, 0.3, 0.06, w, [0, 0.82, z])); const k = wheel(0.45, w); k.position.set(-0.2, 0.47, z * 1.25); g.add(k);} g.add(box(1.3, 0.06, 0.07, w, [1.35, 0.5, 0.25], [0, 0, -0.3]), box(1.3, 0.06, 0.07, w, [1.35, 0.5, -0.25], [0, 0, -0.3])); const hay = new THREE.Mesh(new THREE.SphereGeometry(0.62, 16, 10), mat('#d4a748', 1)); hay.scale.set(1.25, 0.72, 0.75); hay.position.set(0, 0.95, 0); hay.castShadow = true; g.add(hay); return g;};
export const bale = () => {const g = new THREE.Group(); g.add(cyl(0.6, 0.6, 1, mat('#d8ac4c', 1, {map: wood('#fff', 3).map}), [0, 0.6, 0], [Math.PI / 2, 0, 0], 20)); for (const z of [-0.3, 0.3]) {const t = new THREE.Mesh(new THREE.TorusGeometry(0.605, 0.012, 6, 28), mat('#8a6a30', 1)); t.position.set(0, 0.6, z); g.add(t);} return g;};

export const farm = (scene: THREE.Scene, season: Season, o: {house?: [number, number]; ry?: number; lit?: number; wheatN?: number; clear?: (x: number, z: number) => boolean} = {}) => {
  const V = season === 'verano', G = season === 'guerra';
  const s = V ? sky(scene, {top: '#5b86b8', mid: '#e9c48e', horizon: '#ffd48a', ground: '#7a5c34', sunDir: [-0.2, 0.19, -1], sunColor: '#ffc878', clouds: 0.45, cloudLight: '#ffe6c0', cloudDark: '#b98a78', sunPower: 9, envK: 0.75})
    : G ? sky(scene, {top: '#1f2c40', mid: '#4a5a70', horizon: '#8e96a0', ground: '#39404a', sunDir: [-0.5, 0.25, -1], sunColor: '#9fb4cc', clouds: 1, cloudLight: '#9aa8ba', cloudDark: '#232c3c', sunPower: 0, glow: 0.35, seed: 8, envK: 0.8})
    : sky(scene, {top: '#3c4f78', mid: '#9a8a9c', horizon: '#f0a878', ground: '#5a4438', sunDir: [-0.55, 0.12, -1], sunColor: '#ff9e60', clouds: 0.62, cloudLight: '#f4b890', cloudDark: '#4e4866', sunPower: 6, seed: 4, envK: 0.7});
  fog(scene, V ? '#e7bd84' : G ? '#66707e' : '#a88a86', V ? 0.011 : G ? 0.02 : 0.014);
  const key = sun(scene, V ? [-0.55, 0.42, -0.8] : G ? [-0.4, 0.8, -0.3] : [-0.7, 0.3, -0.55], V ? '#ffc070' : G ? '#aebfd8' : '#ffa868', V ? 3.6 : G ? 1.4 : 2.6, 14, [0, 0, -4], 2048);
  const front = fill(scene, [2, 2, 6], V ? '#ffe4c4' : G ? '#c0cce0' : '#c8c4e0', V ? 1.0 : G ? 0.9 : 0.8);
  const [hx, hz] = o.house ?? [3.2, -19];
  const inYard = (x: number, z: number) => Math.hypot(x - hx, (z - hz) * 1.1) < 6.2 || Math.hypot(x - hx + 10, z - hz - 1) < 4.5 || (z > hz && z < hz + 8 && Math.abs(x - hx) < 3);
  const h = (x: number, z: number) => fbm(x * 0.07, z * 0.07, 2, 3) * 0.3 - 0.14 + clamp((-z - 30) / 40) * 5 * fbm(x * 0.03 + 3, z * 0.03, 6, 3) * (Math.abs(x) > 3 ? 1 : 0.6);
  const g = ground(scene, 90, 90, 150, h, V ? '#8f7a34' : G ? '#565a34' : '#7a5a2c', {color2: V ? '#b0913c' : G ? '#6a6438' : '#8e6a30', at: [0, 0, -30], rep: 30, kind: 'tela'});
  const P = g.geometry.attributes.position, C = g.geometry.attributes.color, dirt = new THREE.Color(V ? '#c49a66' : G ? '#6e604e' : '#9a7450'), c = new THREE.Color();
  for (let i = 0; i < P.count; i++) {const x = P.getX(i), z = P.getZ(i) - 30; const d = Math.abs(x - pathX(z)); const k = Math.max(clamp((1.15 - d + (fbm(x * 2, z * 2, 3, 3) - 0.5) * 0.8) * 2.2) * (z > hz + 3 ? 1 : 0), clamp((5 - Math.hypot(x - hx, z - hz - 3)) * 0.8)); c.fromBufferAttribute(C as THREE.BufferAttribute, i).lerp(dirt, k); C.setXYZ(i, c.r, c.g, c.b);}
  const skip = (x: number, z: number) => Math.abs(x - pathX(z)) < 1.25 || inYard(x, z) || !!o.clear?.(x, z);
  const col = V ? '#e8b450' : G ? '#98905c' : '#b88a44';
  const near = new Wheat(scene, o.wheatN ?? 2600, [-9, -14], [9, 8], h, col, skip, 1, V || G ? 0.9 : 0.55);
  const far = new Wheat(scene, V || G ? 3600 : 2000, [-24, -46], [24, -13], h, col, skip, 2, V || G ? 0.95 : 0.55);
  const house = farmhouse(o.lit ?? (G ? 0.5 : V ? 0.12 : 0.9)); house.position.set(hx, 0, hz); house.rotation.y = o.ry ?? -0.18; scene.add(house);
  const b = barn(); b.position.set(hx - 10.5, 0, hz - 2); b.rotation.y = 0.45; scene.add(b);
  const leaf = V ? '#76863a' : G ? '#3f4c38' : '#c06a28';
  ([[hx + 6.5, hz - 2, 6.5], [hx - 5.5, hz - 5, 7.5], [-9, -8, 4.5], [10, -11, 5.5], [-15, -30, 7], [13, -31, 8], [-6, -38, 6], [4, -40, 7], [19, -22, 6], [-21, -18, 6], [-11, -44, 8], [11, -46, 7], [24, -40, 8], [-27, -38, 8]] as [number, number, number][]).forEach(([x, z, H], i) => {const t = tree(H, i % 3 === 1 && !V ? '#8a5a26' : leaf, i + 3); t.position.set(x, h(x, z) - 0.1, z); scene.add(t);});
  const w = wood('#7a5a3c');
  for (let z = 7; z > hz + 6; z -= 1.5) for (const s of [-1, 1]) {const x = pathX(z) + s * 1.55, x2 = pathX(z - 1.5) + s * 1.55; scene.add(box(0.11, 0.85 + rnd(z * 7, s) * 0.15, 0.11, w, [x, 0.38, z], [0, rnd(z, 2), (rnd(z, s + 3) - 0.5) * 0.14])); for (const y of [0.4, 0.66]) scene.add(box(0.05, 0.08, Math.hypot(x2 - x, 1.5), w, [(x + x2) / 2, y, z - 0.75], [0, Math.atan2(x - x2, 1.5), 0]));}
  const sc = scarecrow(); sc.position.set(-3.1, 0, -5.5); sc.rotation.y = 0.3; scene.add(sc);
  const ct = cart(); ct.position.set(hx - 4.6, 0, hz + 5); ct.rotation.y = -0.5; scene.add(ct);
  for (const [x, z, r] of [[4.2, -8, 0.5], [5.4, -9.4, -0.3], [-5.5, -11, 1.2]] as [number, number, number][]) {const bl = bale(); bl.position.set(x, h(x, z), z); bl.rotation.y = r; scene.add(bl);}
  const smoke = new Puffs(scene, 16, {light: V ? '#ffe4c8' : '#c8c0c8', shade: '#6a6068'});
  const chim = new THREE.Vector3(2, 6.95, -0.6).applyAxisAngle(new THREE.Vector3(0, 1, 0), house.rotation.y).add(house.position);
  return {sunPos: s.sunPos, key, front, house, h, near, far, update(t: number, wind = 1) {near.update(t, wind); far.update(t, wind); plume(smoke, t, 0, 16, [chim.x, chim.y, chim.z], {h: 4.5, size: 0.75, color: V ? '#e8dccc' : '#a8a2ac', a: 0.6, wind: 0.7 * wind, speed: 0.11});}};
};
