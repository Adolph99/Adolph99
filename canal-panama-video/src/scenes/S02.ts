// «Tiene que subir 26 metros, como un edificio de 8 pisos, pero flotando.» Un tanque de agua sube el barco junto al edificio.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {Puffs} from '../kit';
import {Stick, stand} from '../stick';
import {S, T, word} from '../timing';
import {DIA, Pool, box, concrete, cyl, dia, jungle, makeShip, mat} from './_canal';
import {Birds, label, onShip} from './_lib';
export const FH = 1.25;
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 500); dia(scene, [0.85, 0.7, 0.35], 16, [0, 6, 0], {clouds: 0.42, seed: 9});
  const gd = new THREE.Mesh(new THREE.CircleGeometry(200, 40).rotateX(-Math.PI / 2), mat('#86bb4c', 0.95)); gd.receiveShadow = true; scene.add(gd, box(16, 0.12, 20, concrete('#cfc7b6'), [2, 0.02, 0]));
  jungle(scene, 150, (i) => {const x = -9 - rnd(i, 1) * 45, z = (rnd(i, 2) - 0.5) * 90; return [x, 0, z, 1 + rnd(i, 3) * 1.2];});
  // edificio (fachada a +x)
  const wall = mat('#f3dcb8', 0.9), trim = mat('#fff7e6', 0.8), X = -3.2, BW = 9.6; scene.add(box(5, FH * 8 + 0.5, BW, wall, [X - 2.5, FH * 4 + 0.25, 0]), box(5.4, 0.25, BW + 0.4, trim, [X - 2.5, FH * 8 + 0.55, 0]), box(1.6, 1.2, 1.6, mat('#c9563c', 0.8), [X - 2.5, FH * 8 + 1.2, -2]));
  const nums: THREE.Mesh[] = [], wins: THREE.MeshStandardMaterial[][] = [];
  for (let f = 0; f < 8; f++) {const y = f * FH + 0.25; scene.add(box(0.5, 0.1, BW + 0.2, trim, [X + 0.15, y, 0])); const row: THREE.MeshStandardMaterial[] = []; for (let i = 0; i < 4; i++) {const z = 2.95 - i * 2.05 - 0.85, m = mat('#35596e', 0.2, {emissive: '#ffd27a', emissiveIntensity: 0}); row.push(m); scene.add(box(0.06, 0.82, 1.15, m, [X + 0.01, y + 0.65, z]), box(0.14, 0.08, 1.3, trim, [X + 0.05, y + 0.22, z]), box(0.1, 0.82, 0.05, trim, [X + 0.03, y + 0.65, z])); if (rnd(f * 4 + i, 8) > 0.6) scene.add(box(0.3, 0.16, 1.0, mat('#b5532f'), [X + 0.2, y + 0.3, z]));} wins.push(row); const n = label(String(f + 1), 0.86, '#c23a2b', {unlit: false}); n.position.set(X + 0.06, y + 0.62, 4.25); n.rotation.y = Math.PI / 2; scene.add(n); nums.push(n);}
  // tanque
  const TW = 1.7, TL = 4.5, TH = FH * 8 + 1.1, gl = mat('#dff6fa', 0.1, {transparent: true, opacity: 0.06, depthWrite: false}), fr = mat('#44586a', 0.4, {metalness: 0.5}); const pool = new Pool(scene, -TW, TW, TL, -TL, 0.1, {cut: true, cutOp: 0.72});
  for (const x of [-TW, TW]) for (const z of [-TL, TL]) scene.add(box(0.16, TH, 0.16, fr, [x, TH / 2, z])); for (const y of [0.1, TH]) scene.add(box(0.14, 0.14, TL * 2, fr, [TW, y, 0]), box(0.14, 0.14, TL * 2, fr, [-TW, y, 0]), box(TW * 2, 0.14, 0.14, fr, [0, y, TL]), box(TW * 2, 0.14, 0.14, fr, [0, y, -TL])); const g1 = box(0.03, TH, TL * 2, gl, [TW, TH / 2, 0]); g1.castShadow = false; scene.add(g1);
  const ship = makeShip(); ship.scale.setScalar(0.56); scene.add(ship);
  const tu = new Stick('tu', 1, {ppm: 520}); scene.add(tu.mesh); const vec = [[1, 0], [3, 2], [5, 1], [7, 0], [6, 3]].map(([f, i], k) => {const s = new Stick(k % 2 ? 'vecina' : 'vecino', 10 + k, {ppm: 260}); scene.add(s.mesh); return {s, f, z: 2.95 - i * 2.05 - 0.85};});
  const foam = new Puffs(scene, 70, {light: '#fff', shade: '#a8d8dc'}), birds = new Birds(scene, 7, [-10, 14, 4], 12, 0.8);
  const a = S('S02').from, b = T('h4').b, h5 = word('h5', 'flotando');
  return {scene, camera, look: {...DIA}, update(t) {
    birds.update(t, 1.2); const k = ramp(t, a + 0.1, b - 0.05, (x) => smooth(x) * 0.6 + x * 0.4), y = lerp(1.0, FH * 8 + 0.25, k), boil = clamp((b - t) * 3) * 0.9; pool.set(y, t, boil);
    const bob = ramp(t, b, b + 0.5); ship.position.set(0, y + Math.sin(t * 3.2) * 0.05 * (0.4 + bob), 0.1); ship.rotation.set(Math.sin(t * 2.6) * 0.022 * (0.3 + bob), 0, Math.sin(t * 2.1) * 0.03 * (0.4 + bob));
    wins.forEach((r, f) => {const on = ramp(y, f * FH + 0.7, f * FH + 1.3); r.forEach((m, i) => {m.emissiveIntensity = on * (0.55 + 0.35 * rnd(f * 4 + i));}); nums[f].scale.setScalar(1 + 0.55 * Math.max(0, 1 - Math.abs(y - (f + 0.8) * FH) / 0.9));});
    const cy = lerp(4.2, FH * 8 + 1.2, k), z2 = ramp(t, h5 - 0.4, h5 + 0.8); aim(camera, [lerp(22, 14.5, z2), cy + lerp(2.6, 1.6, z2), lerp(7, -7.5, z2)], [lerp(-0.8, 0, z2), cy + lerp(-0.9, -0.6, z2), lerp(0.75, -0.9, z2)], t, 0.02);
    const w = 0.5 + 0.5 * Math.sin(t * 9); tu.set({...stand(t), face: 1, turn: 0.4, mood: 'sonrisa', hF: [0.34 + w * 0.16, 1.72], hB: [-0.24, 0.9]}, t); onShip(ship, tu, [0, 1.85, -6.1], camera, 0.62);
    vec.forEach((v, i) => {const s = Math.sin(t * 8 + i); v.s.set({...stand(t, i), turn: 0.2, mood: y > v.f * FH ? 'asombro' : 'neutral', hF: [0.32 + s * 0.1, 1.6], look: [0, clamp((y - v.f * FH) * 0.4, -1, 1)]}, t).at(X + 0.32, v.f * FH - 0.17, v.z, camera, 0.56);});
    for (let i = 0; i < 70; i++) {const u = (t * (0.8 + rnd(i) * 0.6) + rnd(i, 1)) % 1; foam.set(i, {p: [(rnd(i, 2) - 0.5) * TW * 1.9, y + 0.06, (rnd(i, 3) - 0.5) * TL * 1.9], s: 0.3 + u * 0.8, a: 0.7 * boil * Math.sin(Math.PI * u), sy: 0.4});} void cyl; void easeOut;
  }};
};
