// 5.0–8.0 · «No sabía que ese muchacho iba a salvarlos.» Adelanto: ocaso, solo en el borde del risco, baja a un herido con la cuerda.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Boom, CargoNet, Puffs, RISCO, Rope, fog, mist, plume, risco, rifle3d, sky, steelHelmet, stump, sun, topH, wallZ} from '../kit';
import {Stick, belay, dragged, lie, wrapped} from '../stick';
import {fill, motes} from './_lib';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  const s = sky(scene, {top: '#2a2f4a', mid: '#9a5f4a', horizon: '#ffb060', ground: '#4a3a34', sunDir: [1, 0.1, -0.18], sunColor: '#ffb25a', clouds: 0.72, cloudLight: '#ffb27a', cloudDark: '#4a3548', sunPower: 10, sunSize: 0.05});
  fog(scene, '#b0785c', 0.012); sun(scene, [1, 0.3, 0.25], '#ffb880', 3.2, 11, [0, -1, 0]); fill(scene, [-6, 4, 5], '#7f9ff0', 1.9);
  risco(scene, {w: 46, dirt: '#6d6050', dirt2: '#3a3436', rock: '#a39a8c', rock2: '#4c4a4e'});
  new CargoNet(scene, 4.2, 3.2);
  for (const [x, z, h] of [[3.4, -3.4, 2.6], [7, -6.5, 3.2], [1.5, -8, 2.4], [12, -4, 2.8], [-1.6, -5.6, 1.7]]) {const o = stump(h, x); o.position.set(x, topH(x, z) - 0.1, z); scene.add(o);}
  for (let i = 0; i < 7; i++) {const o = i % 2 ? steelHelmet() : rifle3d(), x = -2.4 + rnd(i, 3) * 6, z = -1.2 - rnd(i, 4) * 3.4; o.position.set(x, topH(x, z) + 0.05, z); o.rotation.set(0.1, i * 1.7, i % 2 ? 0.5 : 0.1); scene.add(o);}
  const doss = new Stick('doss', 1, {ppm: 520}), man = new Stick('yanqui', 5, {ppm: 520}), wait = [0, 1].map((i) => new Stick('yanqui', 11 + i, {ppm: 360}));
  doss.rim = {color: '#ffcf8a', side: 1, k: 1}; man.rim = {color: '#ffcf8a', side: 1, k: 1}; wait.forEach((w) => {w.rim = {color: '#ffcf8a', side: 1, k: 0.9}; scene.add(w.mesh);}); scene.add(doss.mesh, man.mesh);
  const rope = new Rope(scene, 30, 0.026, '#ffe2a8'), tail = new Rope(scene, 26, 0.024, '#ffe2a8');
  const smoke = new Puffs(scene, 150, {light: '#ffc890', shade: '#4a3238'}), fire = new Puffs(scene, 150, {add: true}), dust = new Puffs(scene, 40, {add: true}); for (let i = 34; i < 150; i++) fire.hide(i);
  const boom = new Boom(scene, smoke, fire, 0, [9, 0, -9], 5.9, 1.6, 'tierra');
  const look = {exposure: 1.0, sun: s.sunPos, shafts: 0.7, shaftColor: '#ffb060', bloom: 0.55, aoRadius: 0.8, focus: 7, focusRange: 4, dof: 0.55, sat: 0.92, contrast: 1.12, shadows: '#2a3f74', highlights: '#ffd9b0', tint: 0.35};
  return {scene, camera, look, update(t) {
    const k = ramp(t, 5, 8.2, (x) => x), shock = t > boom.t0 ? Math.exp(-(t - boom.t0) * 4) : 0, d = (t - 5) * 0.2;
    // cámara al costado (−x) mirando a +x: meseta a la izquierda, vacío a la derecha
    aim(camera, [lerp(-7.9, -7.0, k), lerp(-1.5, 0.7, easeOut(k)), lerp(4.4, 2.6, k)], [0.3, lerp(-0.75, -0.6, k), lerp(-0.25, -0.35, k)], t, 0.03 + shock * 0.1, shock * 0.015 * Math.sin(t * 40));
    const strain = Math.sin(d * 5) * 0.5 + 0.5, dz = -0.95;
    doss.set({...belay(t, d), head: -0.05 + strain * 0.12, look: [0.4, -0.7], mood: strain > 0.4 ? 'dolor' : 'foco'}, t).at(0, topH(0, dz), dz, camera, 1.12);
    const my = -1.42 - d, sw = noise1(t * 0.9, 7) * 0.1, mz = Math.max(wallZ(0, my), wallZ(0, my + 0.7), wallZ(0.5, my + 0.4), wallZ(-0.5, my + 0.9)) + 0.72 + sw;
    man.set({...dragged(t), roll: -0.42 + sw, hip: [0, 0.2], hF: [0.16, 0.72], hB: [0.1, 0.62], front: wrapped('cabeza'), helmet: false, mood: 'cerrado'}, t).at(0, my, mz, camera, 1.12);
    const hand: [number, number, number] = [-0.03, topH(0, dz) + 0.7, dz + 0.38], lip: [number, number, number] = [-0.03, 0.04, 0.1], knot: [number, number, number] = [-0.03, my + 0.86, mz - 0.18];
    rope.set((u) => {const a = 0.24; if (u < a) {const q = u / a; return [lerp(hand[0], lip[0], q), lerp(hand[1], lip[1], q), lerp(hand[2], lip[2], q)];} const q = (u - a) / (1 - a); return [lerp(lip[0], knot[0], q), lerp(lip[1], knot[1], q), lerp(lip[2], knot[2], q) + Math.sin(q * Math.PI) * 0.03];});
    tail.set((u) => {const z = lerp(hand[2] - 0.12, -2.4, Math.pow(u, 0.7)); return [-0.05 + u * 0.5 + Math.sin(u * 11 + d * 3) * 0.1 * u, topH(0, z) + 0.03 + 0.66 * Math.pow(1 - Math.min(1, u * 2.2), 2), z];});
    wait.forEach((w, i) => w.set({...lie(t, true, i * 2), front: wrapped(i ? 'pierna' : 'brazo'), helmet: i === 0}, t).at([1.1, 2.6][i], topH(1, [-2.5, -3.6][i]), [-2.5, -3.6][i], camera));
    boom.update(t); plume(smoke, t, 34, 40, [10, 0, -14], {h: 14, size: 5, color: '#5a4038', a: 0.5, wind: -1.2}); mist(smoke, t, {from: [-3, 0.2, -16], to: [22, 3.5, -3], size: 6, a: 0.26, color: '#d99a68', i0: 74, n: 76, wind: 0.8});
    motes(dust, t, [-5, -3, -2], [4, 3, 4], '#ffb060', 0.8, 0.045);
  }};
};
void RISCO;
