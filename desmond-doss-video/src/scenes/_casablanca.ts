// La Casa Blanca (fachada norte) con su jardín de otoño (D25 y D26). La fachada mira a +z; puerta en x=0, z=HOUSE.
import * as THREE from 'three';
import {lerp, noise1, rnd} from '../engine';
import {box, cyl, grimeTex, ground, mat, normalTex, sky, sun, wood} from '../kit';
import {flag48} from './_patio';

export const HOUSE = -30;
const G = (...m: THREE.Object3D[]) => {const g = new THREE.Group(); g.add(...m); return g;};

export const whiteHouse = () => {
  const white = mat('#e9e3d4', 0.75, {map: grimeTex('cemento', 3, 0.82)}), trim = mat('#fdf9ee', 0.6), shade = mat('#d3ccbb', 0.85), glass = mat('#22344a', 0.12, {metalness: 0.55, emissive: '#ffb45a', emissiveIntensity: 0.12}), roof = mat('#8d8a82', 0.8);
  const g = new THREE.Group(); const W = 15.2, H = 5.6, D = 6, y0 = 0.5;
  g.add(box(W + 0.3, y0, D + 0.3, shade, [0, y0 / 2, 0]), box(W, H, D, white, [0, y0 + H / 2, 0]));
  for (const [y, t, o] of [[y0 + 1.5, 0.16, 0.14], [y0 + H - 0.55, 0.14, 0.16], [y0 + H, 0.28, 0.5]]) g.add(box(W + o, t, D + o, trim, [0, y, 0]));
  for (let x = -W / 2 + 0.25; x <= W / 2; x += 0.34) g.add(cyl(0.055, 0.075, 0.45, trim, [x, y0 + H + 0.37, D / 2 + 0.06], [0, 0, 0], 6));
  g.add(box(W + 0.2, 0.12, 0.22, trim, [0, y0 + H + 0.64, D / 2 + 0.06]), box(W - 1, 0.5, D - 1.4, roof, [0, y0 + H + 0.3, -0.3]));
  for (const x of [-6, -4.2, 4.2, 6]) g.add(box(0.5, 1.1, 0.5, white, [x, y0 + H + 0.9, -1]), box(0.62, 0.12, 0.62, trim, [x, y0 + H + 1.48, -1]));
  // ventanas: tres pisos, con dintel, frontones alternos y parteluces
  const win = (x: number, y: number, h: number, ped: number) => {const z = D / 2; g.add(box(0.78, h + 0.14, 0.08, trim, [x, y, z + 0.02]), box(0.6, h, 0.06, glass, [x, y, z + 0.05]), box(0.04, h, 0.03, trim, [x, y, z + 0.09]), box(0.6, 0.04, 0.03, trim, [x, y, z + 0.09]), box(0.92, 0.09, 0.2, trim, [x, y - h / 2 - 0.1, z + 0.08]), box(0.94, 0.09, 0.18, trim, [x, y + h / 2 + 0.14, z + 0.07])); if (ped === 1) for (const s of [-1, 1]) g.add(box(0.52, 0.07, 0.16, trim, [x + s * 0.21, y + h / 2 + 0.3, z + 0.07], [0, 0, -s * 0.42])); if (ped === 2) {const a = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.045, 6, 16, Math.PI), trim); a.position.set(x, y + h / 2 + 0.17, z + 0.09); a.scale.y = 0.6; g.add(a);}};
  [-6.7, -5.35, -4.0, -2.65, 2.65, 4.0, 5.35, 6.7].forEach((x, i) => {win(x, y0 + 0.82, 0.8, 0); win(x, y0 + 2.62, 1.45, i % 2 ? 1 : 2); win(x, y0 + 4.3, 0.85, 0); g.add(box(0.1, H - 2.1, 0.06, trim, [x + (x < 0 ? -0.66 : 0.66), y0 + 3.3, D / 2 + 0.02]));});
  // pórtico: columnas jónicas, entablamento y frontón
  const pz = D / 2 + 1.55, ch = H - 0.75;
  for (const x of [-2.0, -0.68, 0.68, 2.0]) {g.add(cyl(0.2, 0.245, ch, trim, [x, y0 + ch / 2 + 0.2, pz], [0, 0, 0], 18), box(0.6, 0.2, 0.6, trim, [x, y0 + 0.1, pz]), box(0.58, 0.14, 0.5, trim, [x, y0 + ch + 0.27, pz])); for (const s of [-1, 1]) {const v = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.04, 8, 14), trim); v.position.set(x + s * 0.23, y0 + ch + 0.17, pz + 0.22); g.add(v);} for (let k = 0; k < 10; k++) {const a = -1.4 + k * 0.31; g.add(cyl(0.016, 0.02, ch - 0.2, shade, [x + Math.sin(a) * 0.222, y0 + ch / 2 + 0.2, pz + Math.cos(a) * 0.222], [0, 0, 0], 5));}}
  g.add(box(4.9, 0.55, 1.95, white, [0, y0 + ch + 0.62, pz - 0.68]), box(5.1, 0.12, 2.1, trim, [0, y0 + ch + 0.94, pz - 0.68]));
  const tri = new THREE.Shape(); tri.moveTo(-2.5, 0); tri.lineTo(2.5, 0); tri.lineTo(0, 1.25); const te = new THREE.ExtrudeGeometry(tri, {depth: 1.8, bevelEnabled: false}); const t = new THREE.Mesh(te, white); t.position.set(0, y0 + ch + 1.0, pz - 1.55); t.castShadow = t.receiveShadow = true; g.add(t);
  for (const s of [-1, 1]) g.add(box(2.85, 0.13, 2.0, trim, [s * 1.26, y0 + ch + 1.68, pz - 0.65], [0, 0, -s * 0.464]));
  // puerta, fanal y escalinata
  g.add(box(1.25, 2.5, 0.1, trim, [0, y0 + 1.25, D / 2 + 0.03]), box(0.9, 2.1, 0.08, wood('#2c1c14'), [0, y0 + 1.05, D / 2 + 0.08]), box(0.03, 2.1, 0.02, trim, [0, y0 + 1.05, D / 2 + 0.13]), box(5.0, 0.12, 2.3, shade, [0, y0 - 0.04, D / 2 + 1.0]));
  for (let i = 0; i < 3; i++) g.add(box(4.6 + i * 0.5, 0.14, 0.36, trim, [0, y0 - 0.14 - i * 0.14, pz + 0.55 + i * 0.3]));
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 10), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd590').multiplyScalar(3)})); lamp.position.set(0, y0 + ch - 0.2, pz - 0.7); g.add(lamp, cyl(0.01, 0.01, 0.6, mat('#222'), [0, y0 + ch + 0.2, pz - 0.7]));
  return g;
};

/** Sedán negro de los años 40, a lo largo de x. */
export const car = () => {
  const paintM = mat('#0f1116', 0.16, {metalness: 0.65}), chrome = mat('#dfe3e6', 0.18, {metalness: 0.95}), tire = mat('#15130f', 0.9), glass = mat('#5a7088', 0.08, {metalness: 0.7});
  const ex = (pts: (s: THREE.Shape) => void, d: number, m: THREE.Material) => {const s = new THREE.Shape(); pts(s); const x = new THREE.Mesh(new THREE.ExtrudeGeometry(s, {depth: d, bevelEnabled: true, bevelSize: 0.08, bevelThickness: 0.1, bevelSegments: 3, curveSegments: 10}), m); x.position.z = -d / 2; x.castShadow = x.receiveShadow = true; return x;};
  const g = G(ex((s) => {s.moveTo(-1.9, 0.45); s.quadraticCurveTo(-2.0, 0.95, -1.35, 1.02); s.lineTo(0.55, 1.05); s.quadraticCurveTo(1.7, 1.02, 1.9, 0.75); s.quadraticCurveTo(2.02, 0.45, 1.7, 0.4); s.lineTo(-1.9, 0.45);}, 1.25, paintM),
    ex((s) => {s.moveTo(-1.35, 1.0); s.quadraticCurveTo(-1.05, 1.68, -0.35, 1.68); s.quadraticCurveTo(0.45, 1.68, 0.72, 1.0); s.lineTo(-1.35, 1.0);}, 1.1, paintM));
  for (const s of [-1, 1]) {g.add(box(0.5, 0.38, 0.02, glass, [-0.62, 1.31, s * 0.66]), box(0.45, 0.38, 0.02, glass, [-0.04, 1.31, s * 0.66]), box(2.4, 0.07, 0.24, paintM, [0, 0.42, s * 0.76]), box(3.0, 0.025, 0.02, chrome, [0, 0.86, s * 0.74]));
    for (const x of [-1.35, 1.35]) {const f = new THREE.Mesh(new THREE.TorusGeometry(0.43, 0.12, 8, 18, Math.PI), paintM); f.position.set(x, 0.38, s * 0.7); f.castShadow = true; g.add(f, cyl(0.34, 0.34, 0.2, tire, [x, 0.34, s * 0.72], [Math.PI / 2, 0, 0], 20), cyl(0.17, 0.17, 0.22, chrome, [x, 0.34, s * 0.73], [Math.PI / 2, 0, 0], 16), cyl(0.06, 0.06, 0.25, paintM, [x, 0.34, s * 0.73], [Math.PI / 2, 0, 0], 10));}
    const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 10), chrome); lamp.position.set(1.85, 0.82, s * 0.5); g.add(lamp);}
  for (let i = -3; i <= 3; i++) g.add(box(0.03, 0.34, 0.04, chrome, [2.0, 0.62, i * 0.09]));
  g.add(box(0.12, 0.1, 1.6, chrome, [2.05, 0.4, 0]), box(0.12, 0.1, 1.6, chrome, [-2.02, 0.45, 0]));
  return g;
};

/** Árbol de otoño: copa de miles de hojas sueltas. */
export const autumnTree = (h: number, seed: number, colors = ['#e8a02c', '#c9601c', '#f2c54a', '#a83a1c', '#d8861e']) => {
  const bark = wood('#4a3424'); const g = G(cyl(0.08 * h / 4, 0.17 * h / 4, h * 0.55, bark, [0, h * 0.27, 0], [0, 0, 0.03], 8));
  for (let i = 0; i < 6; i++) g.add(cyl(0.02, 0.06, h * 0.36, bark, [Math.cos(i * 1.1) * h * 0.09, h * 0.57, Math.sin(i * 1.1) * h * 0.09], [Math.sin(i * 1.1) * 0.65, 0, -Math.cos(i * 1.1) * 0.65], 5));
  const N = 750, I = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 5), mat('#ffffff', 0.85, {side: THREE.DoubleSide, emissive: '#5a2a05', emissiveIntensity: 0.55}), N), o = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < N; i++) {const k = i % 9, a = k * 2.4 + seed, rr = k ? h * 0.19 : 0, cx = Math.cos(a) * rr, cz = Math.sin(a) * rr, cy = h * (0.68 + (rnd(k, seed) - 0.4) * 0.3); const u = rnd(i, seed + 1) * 6.283, v = Math.acos(2 * rnd(i, seed + 2) - 1), r = h * 0.17 * Math.pow(rnd(i, seed + 3), 0.35); o.position.set(cx + Math.sin(v) * Math.cos(u) * r, cy + Math.cos(v) * r * 0.85, cz + Math.sin(v) * Math.sin(u) * r); o.rotation.set(rnd(i, 4) * 6, rnd(i, 5) * 6, rnd(i, 6) * 6); o.scale.setScalar(h * (0.018 + rnd(i, seed + 4) * 0.014)); o.updateMatrix(); I.setMatrixAt(i, o.matrix); I.setColorAt(i, c.set(colors[(Math.floor(rnd(k, seed + 7) * 3) + (rnd(i, seed + 8) > 0.6 ? 1 : 0)) % colors.length]).multiplyScalar(0.75 + rnd(i, seed + 5) * 0.45));}
  I.castShadow = true; I.frustumCulled = false; g.add(I); return g;
};
/** Hojas que caen en una caja. update(t). */
export class Leaves {
  m: THREE.InstancedMesh; private o = new THREE.Object3D();
  constructor(scene: THREE.Object3D, private n: number, private from: [number, number, number], private to: [number, number, number], size = 0.07) {
    const s = new THREE.Shape(); s.moveTo(0, -1); s.quadraticCurveTo(0.9, -0.3, 0, 1); s.quadraticCurveTo(-0.9, -0.3, 0, -1); const g = new THREE.ShapeGeometry(s); g.scale(size, size, size);
    this.m = new THREE.InstancedMesh(g, mat('#ffffff', 0.8, {side: THREE.DoubleSide, emissive: '#7a3a08', emissiveIntensity: 0.6}), n); const c = new THREE.Color(); for (let i = 0; i < n; i++) this.m.setColorAt(i, c.set(['#e8a02c', '#c9601c', '#f2c54a', '#b84a1c'][i % 4])); this.m.frustumCulled = false; scene.add(this.m);
  }
  update(t: number) {const h = this.to[1] - this.from[1]; for (let i = 0; i < this.n; i++) {const v = 0.3 + rnd(i, 1) * 0.35; const y = this.from[1] + ((((rnd(i, 2) * h - t * v) % h) + h) % h); const x = lerp(this.from[0], this.to[0], rnd(i, 3)) + Math.sin(t * 1.3 + i) * 0.35 + noise1(t * 0.4, i) * 0.2; const z = lerp(this.from[2], this.to[2], rnd(i, 4)) + Math.cos(t * 1.1 + i * 2) * 0.2; this.o.position.set(x, y, z); this.o.rotation.set(t * (1 + rnd(i, 5) * 2) + i, t * 0.7 + i * 2, Math.sin(t * 2 + i)); this.o.updateMatrix(); this.m.setMatrixAt(i, this.o.matrix);} this.m.instanceMatrix.needsUpdate = true;}
}

export const casaBlanca = (scene: THREE.Scene) => {
  const s = sky(scene, {top: '#1f4c96', mid: '#5d92d0', horizon: '#cfe0ee', ground: '#8a8a60', sunDir: [-0.7, 0.55, 0.5], sunColor: '#ffdca0', clouds: 0.3, cloudLight: '#ffffff', cloudDark: '#9cb4d8', sunPower: 6, glow: 0.4});
  scene.fog = new THREE.FogExp2('#b4c8e4', 0.0045);
  const sl = sun(scene, [-0.6, 0.6, 0.65], '#ffd6a0', 3.0, 20, [0, 0, -14], 2048);
  ground(scene, 90, 90, 60, () => 0, '#5f8036', {color2: '#8c8a3a', rep: 40, kind: 'tela', at: [0, -0.01, -15]});
  // camino central, plazoleta y bordillos
  const gravel = mat('#d8ccb0', 0.95, {map: grimeTex('arena', 1, 0.75), normalMap: normalTex('arena', 6, 2)}), curb = mat('#efe9da', 0.8);
  const flat = (w: number, d: number, x: number, z: number, y = 0.012) => {const m = box(w, 0.02, d, gravel, [x, y, z]); m.castShadow = false; scene.add(m);};
  flat(3.0, 36, 0, -7); flat(30, 3.4, 0, -23.5, 0.016);
  for (const x of [-1.56, 1.56]) scene.add(box(0.12, 0.09, 36, curb, [x, 0.04, -7]));
  // fuente, setos y flores
  const stone = mat('#e8e2d2', 0.7), water = mat('#4a7a98', 0.06, {metalness: 0.6});
  for (const x of [-5.6, 5.6]) {const f = G(cyl(1.5, 1.6, 0.4, stone, [0, 0.2, 0], [0, 0, 0], 28), cyl(1.3, 1.3, 0.05, water, [0, 0.41, 0], [0, 0, 0], 28), cyl(0.16, 0.22, 0.9, stone, [0, 0.8, 0]), cyl(0.5, 0.2, 0.16, stone, [0, 1.3, 0], [0, 0, 0], 20)); f.position.set(x, 0, -17); scene.add(f);}
  const hedge = mat('#3c5a26', 1, {map: grimeTex('tela', 2, 0.5), normalMap: normalTex('tela', 6, 6)});
  for (const x of [-9.5, -6.8, -4.1, 4.1, 6.8, 9.5]) scene.add(box(2.4, 0.55, 0.7, hedge, [x, 0.27, -25.6]));
  const flowers = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.07, 0), mat('#ffffff', 0.8, {emissive: '#401008', emissiveIntensity: 0.6}), 600), o = new THREE.Object3D(), c = new THREE.Color(); for (let i = 0; i < 600; i++) {const side = i % 2 ? 1 : -1, z = 5 - rnd(i, 2) * 26; o.position.set(side * (1.85 + rnd(i, 1) * 0.55), 0.09 + rnd(i, 3) * 0.1, z); o.scale.setScalar(0.6 + rnd(i, 4) * 0.8); o.updateMatrix(); flowers.setMatrixAt(i, o.matrix); flowers.setColorAt(i, c.set(['#d83a2a', '#f0a020', '#f4e8d0', '#3f6a28', '#3f6a28'][Math.floor(rnd(i, 5) * 5)]));} flowers.frustumCulled = false; scene.add(flowers);
  const house = whiteHouse(); house.position.z = HOUSE - 3; scene.add(house);
  const flag = flag48(scene, [0, 6.1, HOUSE - 2], 3.0, 1.8);
  // alas laterales y arboleda del fondo
  for (const x of [-12.5, 12.5]) {scene.add(box(9, 2.6, 4, mat('#ece6d8', 0.8), [x, 1.3, HOUSE - 4]), box(9.3, 0.2, 4.3, mat('#fdf9ee', 0.7), [x, 2.7, HOUSE - 4])); for (let k = -3; k <= 3; k++) scene.add(box(0.55, 1.3, 0.05, mat('#22344a', 0.15, {metalness: 0.5}), [x + k * 1.2, 1.35, HOUSE - 1.97]), cyl(0.09, 0.1, 2.5, mat('#fdf9ee', 0.6), [x + k * 1.2 + 0.6, 1.25, HOUSE - 1.6]));}
  for (const [x, z, h, i] of [[-6.9, -26.6, 4.6, 13], [6.9, -26.9, 4.8, 14], [-5.4, -20.5, 3.4, 15], [5.6, -19.8, 3.6, 16], [-9.6, -26.5, 6.2, 1], [9.8, -26.8, 6.6, 2], [-13, -20, 7, 3], [13.2, -19, 6.4, 4], [-7.6, -12, 4.8, 5], [7.9, -11, 5.2, 6], [-6.2, -3.5, 4.2, 7], [6.4, -2.5, 4.6, 8], [-15, -36, 8, 9], [15, -37, 8.5, 10], [-9, -40, 8, 11], [10, -41, 7.5, 12]]) {const tr = autumnTree(h, i * 3.7); tr.position.set(x, 0, z); scene.add(tr);}
  // verja
  const iron = mat('#1c1e22', 0.4, {metalness: 0.7}); for (const side of [-1, 1]) {for (let x = 2.2; x < 16; x += 0.32) scene.add(box(0.035, 1.15, 0.035, iron, [side * x, 0.57, -21.2])); scene.add(box(14, 0.05, 0.05, iron, [side * 9, 1.0, -21.2]), box(0.4, 1.5, 0.4, stone, [side * 2.1, 0.75, -21.2]), (() => {const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), stone); b.position.set(side * 2.1, 1.66, -21.2); return b;})());}
  const leaves = new Leaves(scene, 260, [-7, 0.02, -22], [7, 7, 5]), fallen = new THREE.InstancedMesh(new THREE.CircleGeometry(0.06, 5), mat('#ffffff', 0.9, {side: THREE.DoubleSide}), 900);
  for (let i = 0; i < 900; i++) {o.position.set((rnd(i, 11) - 0.5) * 14 * (0.3 + rnd(i, 12)), 0.03 + rnd(i, 13) * 0.015, 8 - rnd(i, 14) * 30); o.rotation.set(-Math.PI / 2 + (rnd(i, 15) - 0.5) * 0.5, 0, rnd(i, 16) * 6); o.scale.set(1, 0.6 + rnd(i, 17) * 0.6, 1); o.updateMatrix(); fallen.setMatrixAt(i, o.matrix); fallen.setColorAt(i, c.set(['#d8902a', '#b0521c', '#e8b848', '#8a4a20'][i % 4]));} fallen.receiveShadow = true; fallen.frustumCulled = false; scene.add(fallen);

  return {sunPos: s.sunPos, sun: sl, update(t: number) {flag(t); leaves.update(t);}};
};
