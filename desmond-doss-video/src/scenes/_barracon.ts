// Barracón de reclutas (D02 y D05). Pasillo a lo largo de z (fondo en -z), literas dobles a ambos lados, bombillas que oscilan, lluvia en las ventanas.
import * as THREE from 'three';
import {noise1, rnd} from '../engine';
import {Puffs, box, cyl, grimeTex, mat, normalTex, paint, room, spot, wood} from '../kit';
import {Stick} from '../stick';
import {fill, halo, motes} from './_lib';

export const BACK = -9.4, SIDE = 2.75;
const plane = (s: THREE.Object3D, w: number, h: number, m: THREE.Material, p: [number, number, number], r: [number, number, number] = [0, 0, 0]) => {const x = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); x.position.set(...p); x.rotation.set(...r); x.receiveShadow = true; s.add(x); return x;};
const planks = (n: number, base: [number, number, number], vert: boolean, seed: number) => {const t = paint(512, 512, (c) => {const W = 512 / n; for (let i = 0; i < n; i++) {const k = 0.75 + rnd(i, seed) * 0.45; c.fillStyle = `rgb(${base[0] * k},${base[1] * k},${base[2] * k})`; c.save(); if (!vert) {c.translate(512, 0); c.rotate(Math.PI / 2);} c.fillRect(i * W, 0, W, 512); c.strokeStyle = 'rgba(25,12,4,.3)'; c.lineWidth = 1.5; for (let j = 0; j < 7; j++) {c.beginPath(); const x = i * W + rnd(i * 9 + j, seed) * W; c.moveTo(x, 0); c.bezierCurveTo(x + 9, 170, x - 9, 340, x + 3, 512); c.stroke();} c.fillStyle = 'rgba(15,8,3,.85)'; c.fillRect(i * W, 0, 3, 512); c.fillRect(i * W, rnd(i, seed + 1) * 500, W, 3); for (let j = 0; j < 2; j++) {c.beginPath(); c.arc(i * W + W / 2, rnd(i, seed + 2 + j) * 512, 3, 0, 7); c.fill();} c.restore();}}); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;};

export type Barracon = ReturnType<typeof barracon>;
export const barracon = (scene: THREE.Scene, {camera, watchers = true, back = BACK}: {camera: THREE.Camera; watchers?: boolean; back?: number}) => {
  const hemi = room(scene, '#5d6f9e', '#3a2a1e', 0.3); scene.fog = new THREE.FogExp2('#1b1c2c', 0.045);
  const wallT = planks(10, [120, 84, 55], true, 3); wallT.repeat.set(3, 1); const sideT = planks(10, [105, 74, 50], true, 5); sideT.repeat.set(5, 1);
  const floorT = planks(8, [112, 80, 52], true, 9); floorT.repeat.set(3, 5); const ceilT = planks(8, [80, 58, 40], false, 11); ceilT.repeat.set(2, 5);
  const wm = mat('#ffffff', 0.9, {map: wallT, normalMap: normalTex('madera', 4, 2)});
  plane(scene, 2 * SIDE, 3.6, wm, [0, 1.8, back]);
  for (const s of [-1, 1]) plane(scene, 16, 3.6, mat('#ffffff', 0.9, {map: sideT}), [s * SIDE, 1.8, 4 - 8.0], [0, -s * Math.PI / 2, 0]);
  plane(scene, 2 * SIDE, 16, mat('#ffffff', 0.5, {map: floorT, normalMap: normalTex('madera', 6, 2)}), [0, 0, 4 - 8.0], [-Math.PI / 2, 0, 0]);
  plane(scene, 2 * SIDE, 16, mat('#ffffff', 0.95, {map: ceilT}), [0, 3.15, 4 - 8.0], [Math.PI / 2, 0, 0]);
  const beam = wood('#4a2f1e', 2);
  for (let z = back + 0.3; z < 4; z += 1.6) scene.add(box(2 * SIDE, 0.14, 0.12, beam, [0, 3.05, z]));
  for (const s of [-1, 1]) {scene.add(box(0.1, 0.1, 16, beam, [s * 1.6, 3.0, 4 - 8.0])); for (let z = back + 0.7; z < 3; z += 1.7) scene.add(box(0.1, 3.1, 0.12, beam, [s * (SIDE - 0.05), 1.55, z]));}
  // ---- ventanas con lluvia ----
  const night = paint(256, 320, (c, w, h) => {const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#172445'); g.addColorStop(0.7, '#3d5684'); g.addColorStop(1, '#1b2440'); c.fillStyle = g; c.fillRect(0, 0, w, h); c.fillStyle = '#0b1122'; for (let i = 0; i < 5; i++) {const x = i * 62 - 14; c.fillRect(x, 232 - rnd(i) * 30, 54, 100); c.beginPath(); c.moveTo(x - 5, 234 - rnd(i) * 30); c.lineTo(x + 27, 205 - rnd(i) * 30); c.lineTo(x + 59, 234 - rnd(i) * 30); c.fill();} c.fillStyle = '#ffbf66'; for (let i = 0; i < 6; i++) c.fillRect(14 + i * 42 + rnd(i, 4) * 12, 246 + rnd(i, 5) * 30, 7, 9); for (let i = 0; i < 90; i++) {c.fillStyle = 'rgba(190,215,255,.5)'; c.beginPath(); c.arc(rnd(i, 7) * w, rnd(i, 8) * h, 1 + rnd(i, 9) * 1.6, 0, 7); c.fill();}});
  const rainT = paint(256, 512, (c) => {c.lineCap = 'round'; for (let i = 0; i < 170; i++) {const x = rnd(i, 1) * 256, y = rnd(i, 2) * 512, L = 14 + rnd(i, 3) * 40; c.strokeStyle = `rgba(200,222,255,${0.25 + rnd(i, 4) * 0.55})`; c.lineWidth = 1 + rnd(i, 5) * 1.6; for (const oy of [0, -512]) {c.beginPath(); c.moveTo(x, y + oy); c.lineTo(x - L * 0.22, y + oy + L); c.stroke();}}}); rainT.wrapS = rainT.wrapT = THREE.RepeatWrapping; rainT.repeat.set(1, 0.7);
  const skyM = new THREE.MeshBasicMaterial({map: night, fog: false}), rainM = new THREE.MeshBasicMaterial({map: rainT, transparent: true, depthWrite: false, fog: false});
  const trim = wood('#8a6a48');
  const windowAt = (x: number, y: number, z: number, ry: number, w = 0.82, h = 1.0) => {const g = new THREE.Group(); plane(g, w, h, skyM, [0, 0, 0.012]); plane(g, w, h, rainM, [0, 0, 0.018]); for (const s of [-1, 0, 1]) g.add(box(s ? 0.07 : 0.035, h + 0.06, 0.06, trim, [s * w / 2, 0, 0.04])); for (const s of [-1, 0.05, 1]) g.add(box(w + 0.12, Math.abs(s) === 1 ? 0.07 : 0.035, 0.07, trim, [0, s * h / 2, 0.04])); g.add(box(w + 0.2, 0.05, 0.14, trim, [0, -h / 2 - 0.04, 0.07])); g.position.set(x, y, z); g.rotation.y = ry; scene.add(g);};
  for (const x of [-1.6, 0, 1.6]) windowAt(x, 1.95, back, 0);
  for (const s of [-1, 1]) for (const z of [-6.6, -3.2, 0.2].filter((z) => z > back + 0.6)) windowAt(s * (SIDE - 0.005), 1.95, z, -s * Math.PI / 2);
  // ---- literas ----
  const iron = mat('#3d4046', 0.45, {metalness: 0.7}), sheet = mat('#d9d2bf', 0.95, {normalMap: normalTex('tela', 2, 3)}), blank = mat('#5f6238', 1, {map: grimeTex('tela', 2, 0.6), normalMap: normalTex('tela', 3, 4)}), blank2 = mat('#6b5a3c', 1, {map: grimeTex('tela', 2, 0.6)}), chest = wood('#4f4a2c');
  const bunk = (x: number, z: number, s: number, i: number) => {
    const g = new THREE.Group(); const L = 1.9, W = 0.8;
    for (const px of [-L / 2, L / 2]) for (const pz of [-W / 2, W / 2]) g.add(cyl(0.028, 0.028, 1.9, iron, [px, 0.95, pz], [0, 0, 0], 8), cyl(0.045, 0.045, 0.05, iron, [px, 1.9, pz], [0, 0, 0], 8));
    for (const px of [-L / 2, L / 2]) for (const y of [0.62, 0.88, 1.6, 1.82]) g.add(cyl(0.016, 0.016, W, iron, [px, y, 0], [Math.PI / 2, 0, 0], 6));
    for (const y of [0.42, 1.38]) {for (const pz of [-W / 2, W / 2]) g.add(box(L, 0.07, 0.04, iron, [0, y, pz])); g.add(box(L - 0.06, 0.13, W - 0.06, sheet, [0, y + 0.08, 0]), box(L * 0.64, 0.07, W - 0.02, (i + (y > 1 ? 1 : 0)) % 3 ? blank : blank2, [s * -L * 0.14, y + 0.15, 0], [0, 0, 0]), box(0.34, 0.1, W * 0.62, sheet, [s * (L / 2 - 0.24), y + 0.19, 0], [0, 0, s * 0.12]));}
    g.add(box(0.72, 0.34, 0.4, chest, [s * -(L / 2 - 0.5), 0.17, W / 2 + 0.02], [0, (rnd(i, 3) - 0.5) * 0.12, 0]), box(0.74, 0.05, 0.42, iron, [s * -(L / 2 - 0.5), 0.34, W / 2 + 0.02]));
    if (i % 2) g.add(box(0.18, 0.3, 0.03, blank2, [s * -(L / 2 + 0.03), 1.24, W / 2 + 0.03], [0, 0, 0.05]), cyl(0.11, 0.11, 0.42, blank, [s * -(L / 2 - 0.1), 0.62, W / 2 + 0.08], [0, 0, 1.45], 10));
    const hel = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 10, 0, 7, 0, 1.6), mat('#3c3e28', 0.75, {side: THREE.DoubleSide})); hel.position.set(s * -(L / 2), 1.88, W / 2); hel.rotation.z = 0.25 * s; hel.castShadow = true; if (i % 3 !== 1) g.add(hel);
    for (let k = 0; k < 2; k++) g.add(box(0.11, 0.2, 0.2, mat('#33241a', 0.6), [s * -(L / 2 - 1.05 - k * 0.17), 0.1, W / 2 + 0.06]), box(0.11, 0.07, 0.3, mat('#33241a', 0.6), [s * -(L / 2 - 1.05 - k * 0.17), 0.035, W / 2 + 0.11]));
    g.position.set(x, 0, z); scene.add(g);
  };
  const ROWS = [-8.6, -6.9, -5.2, -3.5, -1.8].filter((z) => z > back + 0.5); let i = 0; for (const z of ROWS) for (const s of [-1, 1]) bunk(s * 1.7, z, s, i++);
  // estufa de carbón y tubo
  const black = mat('#22201f', 0.5, {metalness: 0.6});
  scene.add(cyl(0.24, 0.28, 0.75, black, [0, 0.45, back + 0.7]), cyl(0.06, 0.06, 2.4, black, [0, 2, back + 0.7]), box(0.16, 0.14, 0.02, mat('#2a0d04', 1, {emissive: '#ff6a1e', emissiveIntensity: 3}), [0, 0.42, -8.43]));
  // ---- compañeros que miran desde las literas ----
  const who: {s: Stick; x: number; y: number; z: number; side: number; k: number}[] = [];
  if (watchers) [[-1.02, 0, -3.0, 0], [0.98, 0, -4.7, 1], [-1.0, 0, -6.4, 2], [1.0, 0, -1.3, 3]].forEach(([x, y, z, k]) => {const s = new Stick(k % 2 ? 'recluta' : 'burlon', 20 + k, {ppm: 260, glow: 0.14}); scene.add(s.mesh); who.push({s, x, y, z, side: x < 0 ? 1 : -1, k});});
  // ---- bombillas ----
  const bulbs = [-0.75, -5.6].map((z, n) => {
    const piv = new THREE.Group(); piv.position.set(0.02, 3.1, z); scene.add(piv); const L = n ? 0.7 : 0.66;
    const glass = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd590').multiplyScalar(9), fog: false})); glass.position.y = -L - 0.1; glass.scale.y = 1.25;
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.21, 0.13, 20, 1, true), mat('#2c4a42', 0.4, {metalness: 0.5, side: THREE.DoubleSide, emissive: '#ffb860', emissiveIntensity: 0.12})); shade.position.y = -L + 0.01;
    piv.add(cyl(0.006, 0.006, L, black, [0, -L / 2, 0]), cyl(0.03, 0.04, 0.09, black, [0, -L + 0.02, 0]), glass, shade);
    const h = halo(piv, '#ffb860', 0.85, 0.65, [0, -L - 0.1, 0.05]);
    const l = spot(scene, [0, 2.2, z], [0, 0, z], '#ffbe74', n ? 14 : 26, 1.35, 0.6, !n);
    const p = new THREE.PointLight('#ff9e50', n ? 3 : 4, 7, 1.6); scene.add(p);
    return {piv, l, p, h, L, z, n, k: n ? 14 : 26};
  });
  const key = fill(scene, [-3, 2.2, 4], '#7f9cff', 0.75);
  const dust = new Puffs(scene, 50, {add: true});
  return {hemi, key, bulbs, skyM, windowAt, update(t: number) {
    rainT.offset.set(t * 0.04, t * 1.35);
    bulbs.forEach((b) => {const a = Math.sin(t * 2.5 + b.n * 2) * (b.n ? 0.14 : 0.2) + noise1(t * 1.7, b.n) * 0.04; b.piv.rotation.z = a; b.piv.rotation.x = Math.sin(t * 1.9 + b.n) * 0.05; const y = 3.1 - Math.cos(a) * (b.L + 0.1), x = 0.02 + Math.sin(a) * (b.L + 0.1); b.l.position.set(x, y - 0.02, b.z); b.l.target.position.set(x + Math.sin(a) * 2.6, 0, b.z); b.p.position.set(x, y - 0.12, b.z + 0.2); const f = 1 + noise1(t * 13, 5 + b.n) * 0.07; b.l.intensity = b.k * f; (b.h.material as THREE.SpriteMaterial).opacity = f;});
    for (const w of who) {const seat = 0.55, br = Math.sin(t * 2 + w.k) * 0.008, lean = 0.22 + Math.sin(t * 0.9 + w.k * 2) * 0.05; w.s.set({face: w.side as 1 | -1, hip: [-0.05, seat + 0.06], lean, head: -0.04 + noise1(t * 0.8, w.k) * 0.08, turn: 0.55, fF: [0.42, 0], fB: [0.32, 0], hF: [0.34, seat + 0.24 + br], hB: [0.3, seat + 0.22 + br], mood: w.k % 2 ? 'asombro' : 'serio', look: [0.8, 0.1], talk: w.k === 3 ? Math.max(0, Math.sin(t * 9)) * 0.5 : 0, helmet: false, roll: 0}, t).at(w.x, w.y, w.z, camera);}
    motes(dust, t, [-1.2, 0.6, -3.5], [1.2, 2.5, 0.8], '#ffb566', 0.4, 0.016);
  }};
};
