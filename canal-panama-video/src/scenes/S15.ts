// «Ahora sí, navegas por el lago.» Tarde dorada entre islas.
import * as THREE from 'three';
import {Built, aim, lerp, ramp, rnd} from '../engine';
import {Puffs, Sea} from '../kit';
import {Stick, stand} from '../stick';
import {S, word} from '../timing';
import {TARDE, jungle, makeShip, mat, tarde} from './_canal';
import {Birds, fill, onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.1, 700); const s = tarde(scene, [-0.32, 0.17, 1], 16, [0, 1, 0]); fill(scene, [0.6, 0.6, -1], '#cfe0ff', 1.5); const sea = new Sea(scene, 360, 360, [0, 0, 0], 0.13, '#2a6f86', 90, 0.14); const ship = makeShip(); scene.add(ship);
  const isl = Array.from({length: 9}, (_, i) => ({x: [-24, 21, -38, 34, -16, 46, -62, 14, 66][i], z: [26, 34, 52, 60, 78, 84, 92, 104, 110][i], r: [7, 6, 9, 8, 6, 10, 14, 7, 14][i]})); for (const o of isl) {const m = new THREE.Mesh(new THREE.SphereGeometry(1, 30, 16), mat('#6d8a3c', 0.95)); m.scale.set(o.r, o.r * 0.22, o.r * 0.8); m.position.set(o.x, -0.2, o.z); m.castShadow = m.receiveShadow = true; scene.add(m);}
  jungle(scene, 330, (i) => {const o = isl[i % 9], a = rnd(i, 1) * 6.28, q = Math.sqrt(rnd(i, 2)) * 0.85; return [o.x + Math.cos(a) * q * o.r, Math.sqrt(1 - q * q) * o.r * 0.22 - 0.3, o.z + Math.sin(a) * q * o.r * 0.8, 1 + rnd(i, 3) * 1.1];}, {palms: 0.3});
  const tu = new Stick('tu', 1, {ppm: 560}); tu.rim = {color: '#ffd9a0', side: 1, k: 0.9}; scene.add(tu.mesh); const birds = new Birds(scene, 11, [-7, 8.5, 6], 13, 0.8, '#fff3df'), foam = new Puffs(scene, 90, {light: '#fff4e2', shade: '#d9b9a0'}); const {from, to} = S('S15'), n = word('n1', 'navegas') - 0.2;
  return {scene, camera, look: {...TARDE, sun: s.sunPos, shafts: 0.22, shaftColor: '#ffc983'}, update(t) {
    sea.update(t); birds.update(t, 1.7); const z = -(t - from) * 1.5, k = ramp(t, from - 0.2, to + 0.3, (x) => x); ship.position.set(0, sea.h(0, z, t) * 0.5, z); ship.rotation.set(Math.sin(t * 1.2) * 0.012, 0, Math.sin(t * 0.9) * 0.02);
    const w = ramp(t, n, n + 0.35); tu.set({...stand(t), turn: 0.1, mood: t > n ? 'sonrisa' : 'neutral', head: -0.05 * w, hF: [lerp(0.2, 0.56, w), lerp(0.85, 1.42 + Math.sin(t * 3) * 0.03, w)], hB: [lerp(-0.2, -0.56, w), lerp(0.85, 1.42 - Math.sin(t * 3) * 0.03, w)]}, t); onShip(ship, tu, [0, 2.0, -6.5], camera, 0.82);
    for (let i = 0; i < 90; i++) {const sd = i % 2 ? 1 : -1, u = (t * 0.55 + rnd(i)) % 1; foam.set(i, {p: [sd * (0.5 + u * 3.4 + rnd(i, 1) * 0.5), 0.12, z - 7.9 + u * 11], s: 0.5 + u * 1.3, a: 0.6 * (1 - u) * Math.min(1, u * 8), sy: 0.4});}
    aim(camera, [lerp(5.2, 3.7, k), lerp(4.8, 3.7, k), z - lerp(16.5, 13.2, k)], [lerp(0.2, 0.1, k), lerp(3.6, 3.4, k), z - 3], t, 0.02);
  }};
};
