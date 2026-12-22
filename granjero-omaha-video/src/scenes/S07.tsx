// 25.3–31.5 · «A las seis y media bajan las rampas. Cientos de jóvenes saltan al agua, cargados, sin dónde esconderse.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp, rnd} from '../engine';
import {Boom, Foam, Puffs, Sea, Tracers, balloon, fog, ground, hedgehog, landingCraft, mist, ship, sky, stake, sun} from '../kit';
import {Outfit, Stick, rifle, run} from '../stick';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.1, 600);
  const s = sky(scene, {top: '#3d5468', mid: '#7d8c94', horizon: '#d9b892', ground: '#46525a', sunDir: [0.55, 0.16, -1], sunColor: '#ffcf98', clouds: 0.75, cloudLight: '#e9d3b8', cloudDark: '#4c5963', sunPower: 9});
  fog(scene, '#a99f92', 0.012); sun(scene, [0.55, 0.42, -1], '#ffd0a0', 3.4, 13, [0, 0, 1]);
  const beach = (x: number, z: number) => clamp((z - 2) * (z > 2 ? 0.16 : 0.06), -1.4, 2.4) + Math.sin(x * 0.4 + z * 0.2) * 0.05;
  ground(scene, 70, 50, 70, beach, '#8f7f66', {color2: '#6d6353', at: [0, 0, 16], rep: 16, rough: 0.55});
  const sea = new Sea(scene, 260, 200, [0, -0.02, -94], 0.42, '#2c4a52', 90, 0.24), foam = new Foam(scene, 70, 4.2, 0.09, 2.2, 3);
  const boats = [0, 1, 2].map((i) => {const b = landingCraft(); scene.add(b); return {b, x: [-0.4, -9.5, 10][i], z: [-6.5, -11, -13][i], r: [0.1, -0.12, 0.2][i], t: 25.55 + i * 0.35};});
  for (let i = 0; i < 9; i++) {const h = i % 3 === 2 ? stake(1.1) : hedgehog(1.05), x = [-4.6, 4.2, 7.5, -8, 2.9, -3.4, 11, -12, 6][i], z = [1.5, 2.6, -1, 0.5, -3.4, 6.4, 3, 4, 7.5][i]; h.position.set(x, beach(x, z) - 0.12, z); h.rotation.y = i * 1.3; h.traverse((o) => {o.castShadow = true;}); scene.add(h);}
  for (let i = 0; i < 7; i++) {const h = ship(i % 2 ? 'transporte' : 'destructor', '#5b676c'); h.position.set(-90 + i * 32, -1.2, -100 - rnd(i, 4) * 60); h.rotation.y = 0.5 + rnd(i, 5) * 0.7; scene.add(h);} for (let i = 0; i < 4; i++) {const b = balloon(); b.position.set(-34 + i * 21, 0, -62 - i * 7); scene.add(b);}
  const N = 15, men = Array.from({length: N}, (_, i) => {const o: Outfit = i === 2 ? 'silva' : 'yanqui'; const k = new Stick(o, i, {ppm: i < 4 ? 380 : 230}); k.rim = {color: '#ffd9a6', side: 1, k: 0.8}; scene.add(k.mesh); return {k, b: i < 10 ? 0 : i < 13 ? 1 : 2, t: 25.95 + (i < 10 ? i * 0.52 : (i - 10) * 0.6 + 0.4), side: (i % 2 ? 1 : -1) * (0.35 + rnd(i) * 0.5), v: 2.5 + rnd(i, 3) * 0.8};});
  const smoke = new Puffs(scene, 170, {light: '#ffe2c2', shade: '#4c4a4e'}), fire = new Puffs(scene, 170, {add: true}); for (let i = 136; i < 170; i++) fire.hide(i);
  const booms = [new Boom(scene, smoke, fire, 0, [3.1, 0, -6], 26.75, 1.25, 'agua'), new Boom(scene, smoke, fire, 34, [-2.9, 0.05, 0.4], 28.15, 0.9, 'tierra'), new Boom(scene, smoke, fire, 68, [-4.6, 0, -11], 29.2, 1.8, 'agua'), new Boom(scene, smoke, fire, 102, [2.9, 0.1, -0.6], 30.2, 1, 'tierra')];
  const spl = new Puffs(scene, 120, {light: '#ffffff', shade: '#9fb4ba'}), tr = new Tracers(scene, 26, '#ffd28a', 7);
  return {scene, camera, look: {exposure: 1.02, sun: s.sunPos, shafts: 0.55, shaftColor: '#ffcf98', bloom: 0.45, ao: 1, aoRadius: 0.8, focus: 11, focusRange: 7, dof: 0.6, sat: 0.86, contrast: 1.12, shadows: '#24465a', highlights: '#ffdcae', tint: 0.4}, update(t) {
    sea.update(t); foam.update(t);
    for (const o of boats) {const y = sea.h(o.x, o.z, t); o.b.position.set(o.x, y - 0.35, o.z + ramp(t, 25, 26.4, easeOut) * 1.2); o.b.rotation.set(Math.sin(t * 1.3 + o.x) * 0.03, o.r, Math.sin(t * 1.1 + o.x) * 0.035); (o.b.userData.ramp as THREE.Group).rotation.x = ramp(t, o.t, o.t + 0.55, (k) => k * k) * 1.72;}
    const shock = booms.reduce((a, b) => a + (t > b.t0 ? Math.exp(-(t - b.t0) * 5) * b.size : 0), 0);
    aim(camera, [lerp(1.7, 0.5, ramp(t, 25, 31.7)), lerp(1.75, 1.35, ramp(t, 25, 31.7)) + shock * 0.05, lerp(10.4, 9.2, ramp(t, 25, 31.7))], [-0.2, 1.1, -5], t, 0.05 + shock * 0.12, Math.sin(t * 9) * shock * 0.02);
    let q = 0;
    men.forEach((m, i) => {const o = boats[m.b], d = (t - m.t) * m.v, z0 = o.z + 2.2; const z = z0 + Math.max(-2.4, d), x = o.x + m.side + (d > 0 ? d * m.side * 0.42 : 0); const inBoat = z < o.z + 6.6, bed = beach(x, z); const wet = !inBoat && z < 3.6; const y = inBoat ? o.b.position.y + 0.28 - clamp((z - o.z - 5.4) * 0.6, 0, 0.8) : Math.max(bed, wet ? sea.h(x, z, t) - 0.62 : bed); const g = run(d * 0.9 + i, t + i); m.k.set({...g, front: rifle(), hF: [0.12, 1.0 + (wet ? 0.28 : 0)], hB: [0.46, 1.12 + (wet ? 0.3 : 0)], turn: 0.15, face: m.side > 0 ? 1 : -1, mood: i % 3 === 0 ? 'asombro' : 'miedo'}, t).at(x, y, z, camera);
      for (let k = 0; k < 8; k++) {if (wet && d > 0) {const u = (t * 2.4 + k / 8 + i * 0.13) % 1; spl.set(q++, {p: [x + (rnd(k, i) - 0.5) * 1.1, sea.h(x, z, t) + Math.sin(u * Math.PI) * 0.55 * rnd(k, i + 5), z + 0.25 + (rnd(k, i + 9) - 0.5) * 0.4], s: 0.22 + u * 0.5, a: 0.75 * (1 - u), rot: k});} else spl.hide(q++);}});
    booms.forEach((b) => b.update(t)); mist(smoke, t, {from: [-26, 0.6, -40], to: [26, 5, -8], size: 11, a: 0.3, color: '#cbbba5', i0: 136, n: 34, wind: 0.9});
    tr.update(t, (i) => [-14 + rnd(i) * 30, 7 + rnd(i, 2) * 2, 26], (i) => [(rnd(i, 3) - 0.5) * 18, 0.1, -12 + rnd(i, 4) * 12], {rate: 13, speed: 75, len: 2.4, w: 0.04});
  }};
};
