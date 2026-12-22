// «Y está allá arriba, a esos 26 metros. O subes, o no pasas.» Corte del canal: el barco choca contra el muro.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp, rnd} from '../engine';
import {Puffs} from '../kit';
import {T, S, word} from '../timing';
import {DIA, G, Pool, box, concrete, cyl, dia, jungle, makeShip, mat} from './_canal';
import {Birds, label} from './_lib';
export const build = (): Built => {
  // El corte se ve desde +x; el canal corre a lo largo de z (izquierda = +z)
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, 0.5625, 0.1, 500); dia(scene, [0.85, 0.65, 0.55], 18, [0, 4, 0], {clouds: 0.42, seed: 6});
  const HH = 2.4, X = 3, wall = concrete('#d8cfbc'), edge = mat('#f2b632', 0.6), earth = mat('#8a5f3c', 0.95), e2 = mat('#6f4a30', 0.95), grass = mat('#79b544', 0.95);
  const slab = (z0: number, z1: number, y: number) => {const d = z0 - z1, z = (z0 + z1) / 2; scene.add(box(X * 2, 1, d, wall, [0, y - 0.5, z]), box(X * 2, y + 5, d, earth, [0, (y - 7) / 2, z]), box(X * 2 + 0.02, 1.2, d, e2, [0, -4.2, z]));};
  slab(30, 7, -2.2); for (let i = 0; i < 3; i++) {slab(7 - i * 2.6, 7 - (i + 1) * 2.6, i * HH - 0.7);} slab(-0.8, -26, 3 * HH - 1.6);
  for (let i = 0; i < 4; i++) {const z = 7 - i * 2.6, y0 = i ? i * HH - 0.7 : -2.2, y1 = Math.min(3, i + 1) * HH + 0.45; scene.add(box(X * 2 + 0.05, y1 - y0, 0.3, mat('#44586a', 0.5, {metalness: 0.3}), [0, (y0 + y1) / 2, z]), box(X * 2 + 0.06, 0.12, 0.42, edge, [0, y1, z]));}
  const sea = new Pool(scene, -X, X, 30, 7.15, -2.2, {cut: true}), lake = new Pool(scene, -X, X, -0.95, -26, 3 * HH - 1.6, {cut: true, color: '#1a8a86'}), st = [0, 1, 2].map((i) => new Pool(scene, -X, X, 6.85 - i * 2.6, 7 - (i + 1) * 2.6 + 0.15, i * HH - 0.7, {cut: true}));
  for (let i = 0; i < 3; i++) scene.add(box(30, 30, 2.6, grass, [-X - 15, (i + 1) * HH + 0.3 - 15, 5.7 - i * 2.6])); scene.add(box(30, 30, 60, grass, [-X - 15, 3 * HH + 0.3 - 15, -30.8]), box(30, 20, 40, grass, [-X - 15, 0.5 - 10, 27])); jungle(scene, 200, (i) => {const z = 28 - rnd(i, 1) * 52, x = -X - 1.4 - rnd(i, 2) * 20; return [x, z < 7 ? Math.min(3, Math.floor((7 - z) / 2.6) + 1) * HH + 0.25 : 0.4, z, 0.9 + rnd(i, 3) * 0.9];});
  // cota de 26 m
  const yl = new THREE.MeshBasicMaterial({color: '#ffd34a'}); const bar = G(cyl(0.07, 0.07, 1, yl)); const zb = 9.6; const tip = new THREE.Mesh(new THREE.ConeGeometry(0.26, 0.6, 16), yl), dash = Array.from({length: 16}, (_, i) => box(0.05, 0.07, 0.36, yl, [X + 0.1, 3 * HH, zb - 0.6 - i * 0.62])); scene.add(bar, tip, ...dash); const lb = label('26 m', 1.25, '#ffd34a', {stroke: 'rgba(15,40,60,.8)'}); scene.add(lb);
  const ship = makeShip({name: ''}); ship.scale.setScalar(0.34); scene.add(ship); const foam = new Puffs(scene, 60, {light: '#fff', shade: '#a8d8dc'}), birds = new Birds(scene, 8, [-6, 13, 4], 10, 0.7);
  const a = S('S05').from, up = word('l3', 'allá'), hit = word('l4', 'no') - 0.02, hit2 = hit + 0.62;
  return {scene, camera, look: {...DIA}, update(t) {
    birds.update(t, 1); sea.set(0, t); lake.set(3 * HH, t); st.forEach((p, i) => p.set(i * HH + 0.2, t));
    const go = ramp(t, hit - 0.75, hit, (k) => k * k), b1 = t > hit ? Math.sin(clamp((t - hit) / 0.62) * Math.PI) : 0, b2 = t > hit2 ? Math.sin(clamp((t - hit2) / 0.5) * Math.PI) * 0.35 : 0; const kick = (t > hit ? Math.exp(-(t - hit) * 6) : 0) + (t > hit2 ? 0.5 * Math.exp(-(t - hit2) * 6) : 0);
    ship.position.set(0.6, Math.sin(t * 2) * 0.05 + kick * 0.25, lerp(12.6, 9.95, go) + b1 * 1.0 + b2 + (1 - ramp(t, a - 0.3, a + 1.2, easeOut)) * 2.5); ship.rotation.set(-kick * 0.28 * Math.cos((t - hit) * 18) + Math.sin(t * 1.7) * 0.02, 0, 0);
    const h = ramp(t, up - 0.1, up + 0.75, easeOut) * 3 * HH; bar.scale.y = Math.max(0.01, h); bar.position.set(X + 0.15, h / 2, zb); tip.position.set(X + 0.15, h - 0.1, zb); tip.visible = bar.visible = h > 0.2; dash.forEach((d, i) => {d.visible = t > up + 0.6 + i * 0.03;}); const lp = ramp(t, word('l3', '26') - 0.1, word('l3', '26') + 0.25, easeOut); lb.position.set(X + 0.3, 3 * HH * 0.62, zb + 2.0); lb.rotation.y = Math.PI / 2; lb.scale.setScalar(Math.max(0.001, lp * (1.25 - 0.25 * lp)));
    const k = ramp(t, a, up + 0.8), z2 = ramp(t, hit - 0.7, hit + 0.1); for (let i = 0; i < 60; i++) {const s = i < 36 ? hit : hit2, d = t - s, r = rnd(i, 1); foam.set(i, {p: [(r - 0.5) * 3 + 0.6, 0.2 + d * (3 + rnd(i, 2) * 4) - d * d * 9, 7.5 + rnd(i, 3) * 1.2 * d * 2], s: 0.45 + d * 1.2, a: d > 0 && d < 0.8 ? 0.85 * (1 - d / 0.8) : 0});}
    aim(camera, [lerp(29, 23, z2), lerp(2.6, 6.4, k) - z2 * 2.4, lerp(14, 11.5, k) + z2 * 0.6], [0, lerp(0.8, 4.4, k) - z2 * 2.0, lerp(11.2, 8.0, k) + z2 * 1.6], t, 0.02 + kick * 0.25);
  }};
};
