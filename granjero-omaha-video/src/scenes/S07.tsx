// 25.3–31.5 · «A las seis y media bajan las rampas. Cientos de jóvenes saltan al agua, cargados, sin dónde esconderse.»
// Dos planos: la rampa cae y saltan al agua (hasta CUT); travelling pegado a los que corren por la arena.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp, rnd} from '../engine';
import {Boom, Foam, Puffs, Sea, Tracers, balloon, fog, ground, hedgehog, landingCraft, mist, ship, sky, stake, sun, wire, box, mat} from '../kit';
import {Outfit, Stick, rifle, run} from '../stick';

const CUT = 29.36;
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.1, 600);
  const s = sky(scene, {top: '#3d5468', mid: '#7d8c94', horizon: '#d9b892', ground: '#46525a', sunDir: [0.55, 0.16, -1], sunColor: '#ffcf98', clouds: 0.75, cloudLight: '#e9d3b8', cloudDark: '#4c5963', sunPower: 9});
  fog(scene, '#a99f92', 0.012); sun(scene, [0.55, 0.42, -1], '#ffd0a0', 3.4, 13, [0, 0, 1]);
  const beach = (x: number, z: number) => clamp((z - 2) * (z > 2 ? 0.16 : 0.06), -1.4, 2.4) + Math.sin(x * 0.4 + z * 0.2) * 0.05;
  ground(scene, 70, 50, 70, beach, '#8f7f66', {color2: '#6d6353', at: [0, 0, 16], rep: 16, rough: 0.55});
  const sea = new Sea(scene, 260, 200, [0, -0.02, -94], 0.42, '#2c4a52', 90, 0.24), foam = new Foam(scene, 70, 4.2, 0.09, 2.2, 3);
  const boats = [0, 1, 2].map((i) => {const b = landingCraft(); scene.add(b); return {b, x: [-0.4, -9.5, 10][i], z: [-6.5, -11, -13][i], r: [0.1, -0.12, 0.2][i], t: 25.55 + i * 0.35};});
  for (let i = 0; i < 9; i++) {const h = i % 3 === 2 ? stake(1.1) : hedgehog(1.05), x = [-4.6, 4.2, 7.5, -8, 2.9, -3.4, 11, -12, 6][i], z = [1.5, 2.6, -1, 0.5, -3.4, 5.2, 3, 4, -2.2][i]; h.position.set(x, beach(x, z) - 0.12, z); h.rotation.y = i * 1.3; h.traverse((o) => {o.castShadow = true;}); scene.add(h);}
  for (let i = 0; i < 7; i++) {const h = ship(i % 2 ? 'transporte' : 'destructor', '#5b676c'); h.position.set(-90 + i * 32, -1.2, -100 - rnd(i, 4) * 60); h.rotation.y = 0.5 + rnd(i, 5) * 0.7; scene.add(h);} for (let i = 0; i < 4; i++) {const b = balloon(); b.position.set(-34 + i * 21, 0, -62 - i * 7); scene.add(b);}
  const N = 15, men = Array.from({length: N}, (_, i) => {const o: Outfit = i === 2 ? 'silva' : 'yanqui'; const k = new Stick(o, i, {ppm: i < 4 ? 380 : 230}); k.rim = {color: '#ffd9a6', side: 1, k: 0.8}; scene.add(k.mesh); return {k, b: i < 10 ? 0 : i < 13 ? 1 : 2, t: 25.95 + (i < 10 ? i * 0.52 : (i - 10) * 0.6 + 0.4), side: (i % 2 ? 1 : -1) * (0.35 + rnd(i) * 0.5), v: 2.5 + rnd(i, 3) * 0.8};});
  // primer término: obstáculos, alambrada, piedras y equipo perdido
  const put = (o: THREE.Object3D, x: number, z: number, dy = -0.1, ry = 0) => {o.position.set(x, beach(x, z) + dy, z); o.rotation.y = ry; o.traverse((m) => {m.castShadow = m.receiveShadow = true;}); scene.add(o); return o;};
  put(hedgehog(0.62), 1.75, 3.1, -0.08, 0.6); put(hedgehog(0.55), -1.9, 2.4, -0.08, 2.1); put(stake(0.8), -3.1, 0.6, -0.1, 0.4);
  for (const [x, z, k] of [[4.4, 6.9, 0.55], [2.6, 1.2, 0.85], [6.2, 2.2, 0.95], [8.4, 1.0, 1], [7.4, 6.8, 0.5]]) put(hedgehog(k), x, z, -0.08, x * 1.7);
  const w1 = wire(7, 0.26); put(w1, 4.2, 7.3, 0.12, 0.08); const w2 = wire(3.4, 0.2); put(w2, -2.6, 3.7, 0.1, -0.25);
  const rockM = mat('#4e483f', 0.95), crateM = mat('#59603f', 0.85), rg = new THREE.DodecahedronGeometry(1, 0);
  for (let i = 0; i < 70; i++) {const x = -4 + rnd(i, 31) * 15, z = 1.4 + rnd(i, 32) * 6.4, k = 0.025 + rnd(i, 33) ** 3 * 0.13, m = new THREE.Mesh(rg, rockM); m.scale.set(k * 1.4, k * 0.8, k); put(m, x, z, k * 0.2, i);}
  for (const [x, z, a] of [[-0.9, 3.9, 0.4], [3.4, 5.2, 1.2], [6.6, 4.9, 2.3]]) {put(box(0.42, 0.24, 0.26, crateM), x, z, 0.08, a); const h = new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 10, 0, 7, 0, 1.6), mat('#4c5434', 0.6)); put(h, x + 0.55, z + 0.3, 0.0, a); h.rotation.z = 0.25;}
  const runners = Array.from({length: 6}, (_, i) => {const k = new Stick(i === 1 ? 'silva' : 'yanqui', 40 + i, {ppm: i < 3 ? 420 : 260}); k.rim = {color: '#ffd9a6', side: 1, k: 0.9}; scene.add(k.mesh); return {k, x: [-1.0, 0.45, 1.9, -0.3, 1.2, 2.9][i], z: [4.3, 3.5, 4.1, 2.2, 1.7, 2.4][i], v: 2.9 + rnd(i, 44) * 0.35};});
  const smoke = new Puffs(scene, 170, {light: '#ffe2c2', shade: '#4c4a4e'}), fire = new Puffs(scene, 170, {add: true}); for (let i = 136; i < 170; i++) fire.hide(i);
  const booms = [new Boom(scene, smoke, fire, 0, [3.1, 0, -6], 26.75, 1.25, 'agua'), new Boom(scene, smoke, fire, 34, [-2.7, 0.05, -0.4], 28.15, 0.9, 'tierra'), new Boom(scene, smoke, fire, 68, [-4.6, 0, -11], 29.2, 1.8, 'agua'), new Boom(scene, smoke, fire, 102, [4.3, 0.1, 0.6], 30.2, 1.1, 'tierra')];
  const spl = new Puffs(scene, 180, {light: '#ffffff', shade: '#9fb4ba'}), tr = new Tracers(scene, 26, '#ffd28a', 7);
  const look = {exposure: 1.02, sun: s.sunPos, shafts: 0.55, shaftColor: '#ffcf98', bloom: 0.45, ao: 1, aoRadius: 0.8, focus: 11, focusRange: 7, dof: 0.6, sat: 0.86, contrast: 1.12, shadows: '#24465a', highlights: '#ffdcae', tint: 0.4};
  return {scene, camera, look, update(t) {
    const B = t >= CUT, u = t - CUT;
    sea.update(t); foam.update(t);
    for (const o of boats) {const y = sea.h(o.x, o.z, t); o.b.position.set(o.x, y - 0.35, o.z + ramp(t, 25, 26.4, easeOut) * 1.2); o.b.rotation.set(Math.sin(t * 1.3 + o.x) * 0.03, o.r, Math.sin(t * 1.1 + o.x) * 0.035); (o.b.userData.ramp as THREE.Group).rotation.x = ramp(t, o.t, o.t + 0.55, (k) => k * k) * 1.72;}
    const shock = booms.reduce((a, b) => a + (t > b.t0 ? Math.exp(-(t - b.t0) * 5) * b.size : 0), 0);
    if (!B) {const k = ramp(t, 25.2, CUT, (x) => x); aim(camera, [lerp(1.5, 0.35, k), lerp(1.95, 1.3, k) + shock * 0.05, lerp(8.0, 5.7, k)], [lerp(0.1, -0.15, k), lerp(0.75, 0.95, k), -4], t, 0.045 + shock * 0.12, Math.sin(t * 9) * shock * 0.02); look.focus = 9; look.focusRange = 6;}
    else {aim(camera, [0.35 + u * 2.95, 1.72 + Math.abs(Math.sin(u * 9)) * 0.035 + shock * 0.06, 8.5 - u * 0.25], [0.75 + u * 2.95, 1.22, 3.4], t, 0.05 + shock * 0.14, -0.03 + Math.sin(t * 9) * shock * 0.025); look.focus = 4.7; look.focusRange = 2.2;}
    let q = 0;
    runners.forEach((m, i) => {m.k.mesh.visible = B; if (!B) return; const x = m.x + u * m.v, duck = Math.max(0, 1 - Math.abs(t - 30.35 - i * 0.03) / 0.35), g = run(x * 0.95 + i * 0.7, t + i);
      m.k.set({...g, lean: g.lean + 0.12 + duck * 0.22, head: -0.08 + duck * 0.2, front: rifle(), hF: [0.14, 1.0], hB: [0.48, 1.12], turn: 0.45, face: 1, mood: duck > 0.3 ? 'dolor' : i % 2 ? 'miedo' : 'asombro'}, t).at(x, beach(x, m.z), m.z, camera);
      for (let k = 0; k < 9; k++) {const w = (t * 2.6 + k / 9 + i * 0.21) % 1, bx = x - 0.1 - w * 0.7; spl.set(q++, {p: [bx + (rnd(k, i) - 0.5) * 0.25, beach(bx, m.z) + 0.06 + Math.sin(w * Math.PI) * 0.3 * rnd(k, i + 5), m.z + 0.12], s: 0.12 + w * 0.34, a: 0.6 * (1 - w), rot: k, c: i % 2 ? '#c9b189' : '#ffffff'});}});
    men.forEach((m, i) => {const o = boats[m.b], d = (t - m.t) * m.v, z0 = o.z + 2.2; const z = z0 + Math.max(-2.4, d), x = o.x + m.side + (d > 0 ? d * m.side * 0.42 : 0); m.k.mesh.visible = z < (B ? 1.2 : 4.3); const inBoat = z < o.z + 6.6, bed = beach(x, z); const wet = !inBoat && z < 3.6; const y = inBoat ? o.b.position.y + 0.28 - clamp((z - o.z - 5.4) * 0.6, 0, 0.8) : Math.max(bed, wet ? sea.h(x, z, t) - 0.62 : bed); const g = run(d * 0.9 + i, t + i); m.k.set({...g, front: rifle(), hF: [0.12, 1.0 + (wet ? 0.28 : 0)], hB: [0.46, 1.12 + (wet ? 0.3 : 0)], turn: 0.15, face: m.side > 0 ? 1 : -1, mood: i % 3 === 0 ? 'asombro' : 'miedo'}, t).at(x, y, z, camera);
      for (let k = 0; k < 8; k++) {if (wet && d > 0 && m.k.mesh.visible) {const u = (t * 2.4 + k / 8 + i * 0.13) % 1; spl.set(q++, {p: [x + (rnd(k, i) - 0.5) * 1.1, sea.h(x, z, t) + Math.sin(u * Math.PI) * 0.55 * rnd(k, i + 5), z + 0.25 + (rnd(k, i + 9) - 0.5) * 0.4], s: 0.22 + u * 0.5, a: 0.75 * (1 - u), rot: k});} else spl.hide(q++);}});
    booms.forEach((b) => b.update(t)); mist(smoke, t, {from: [-26, 0.6, -40], to: [26, 5, -8], size: 11, a: 0.3, color: '#cbbba5', i0: 136, n: 34, wind: 0.9});
    tr.update(t, (i) => [-14 + rnd(i) * 30, 7 + rnd(i, 2) * 2, 26], (i) => [(rnd(i, 3) - 0.5) * 18 + 2, 0.1, -12 + rnd(i, 4) * 12], {rate: 13, speed: 75, len: 2.4, w: 0.04});
  }};
};
