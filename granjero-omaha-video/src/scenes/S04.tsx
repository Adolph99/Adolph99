// 14.25–15.95 · «Pero la guerra se lo llevó.»
import * as THREE from 'three';
import {Built, aim, easeIn, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, mat, spot, wood} from '../kit';
import {Stick, sit} from '../stick';
import {farm, pathX} from './_granja';
import {Birds, halo} from './_lib';

const truck = () => {
  const g = new THREE.Group(), body = mat('#4c5440', 0.7, {metalness: 0.25}), dark = mat('#2c3128', 0.8), canvas = mat('#77745a', 0.95, {side: THREE.DoubleSide, map: wood('#fff', 3).map}), tire = mat('#141312', 0.9), hub = mat('#6a6e58', 0.6, {metalness: 0.4}), wd = wood('#6a5234');
  // caja: suelo a 0.95, cola en z = +1.6, cabina hacia −z
  g.add(box(2.1, 0.16, 3.1, wd, [0, 0.9, 0.05]), box(2, 0.3, 4.6, dark, [0, 0.68, -0.7]));
  for (const s of [-1, 1]) {g.add(box(0.1, 0.5, 3.1, body, [s * 1.05, 1.22, 0.05])); for (let i = 0; i < 4; i++) g.add(box(0.14, 0.56, 0.08, dark, [s * 1.06, 1.22, -1.3 + i * 0.95])); g.add(box(0.07, 1.1, 3, canvas, [s * 1.04, 2.0, 0]), box(0.12, 0.12, 0.05, mat('#500', 0.4, {emissive: '#ff2a18', emissiveIntensity: 3}), [s * 0.9, 0.72, 1.66]));}
  const arch = new THREE.Mesh(new THREE.CylinderGeometry(1.08, 1.08, 3, 24, 1, true, -Math.PI / 2, Math.PI), canvas); arch.rotation.x = -Math.PI / 2; arch.scale.z = 0.6; arch.position.set(0, 2.52, 0); arch.castShadow = true; g.add(arch);
  for (const z of [-1.45, 1.5]) {const r = new THREE.Mesh(new THREE.TorusGeometry(1.08, 0.04, 8, 28, Math.PI), dark); r.position.set(0, 2.52, z); r.scale.y = 0.6; g.add(r); for (const s of [-1, 1]) g.add(box(0.08, 1.1, 0.08, dark, [s * 1.07, 2, z]));}
  g.add(box(2.05, 1.7, 0.1, canvas, [0, 2.0, -1.5]), box(2.1, 0.4, 0.08, body, [0, 0.66, 1.68]));
  // cabina y morro
  g.add(box(2.1, 1.35, 1.3, body, [0, 1.55, -2.2]), box(2.15, 0.14, 1.4, dark, [0, 2.28, -2.2]), box(1.5, 0.85, 1.1, body, [0, 1.25, -3.35]), box(1.55, 0.7, 0.06, dark, [0, 1.25, -3.92]));
  for (const s of [-1, 1]) {g.add(box(0.5, 0.12, 1.0, dark, [s * 0.98, 1.2, -3.3])); const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 8), mat('#ffe', 0.3, {emissive: '#ffe2a0', emissiveIntensity: 6})); lamp.position.set(s * 0.95, 1.38, -3.9); g.add(lamp);}
  const wheels: THREE.Group[] = [];
  for (const z of [0.85, -0.25, -3.2]) for (const s of [-1, 1]) {const w = new THREE.Group(); w.add(cyl(0.47, 0.47, 0.32, tire, [0, 0, 0], [0, 0, Math.PI / 2], 20), cyl(0.22, 0.22, 0.36, hub, [0, 0, 0], [0, 0, Math.PI / 2], 12)); for (let i = 0; i < 6; i++) {const a = (i * Math.PI) / 3; w.add(box(0.38, 0.06, 0.06, dark, [0, Math.sin(a) * 0.13, Math.cos(a) * 0.13]));} w.position.set(s * 1.05, 0.47, z); g.add(w); wheels.push(w);}
  g.traverse((o) => {o.castShadow = o.receiveShadow = true;});
  g.userData.wheels = wheels; return g;
};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 500);
  const F = farm(scene, 'guerra', {house: [-6.6, -15], ry: 0.45, wheatN: 2400, clear: (x, z) => z > 4.6 && Math.abs(x) < 3});
  const T = truck(); scene.add(T);
  const H = new Stick('soldado', 1, {ppm: 520, glow: 0.14}); H.rim = {color: '#cfe0ff', side: -1, k: 0.85}; scene.add(H.mesh);
  const lamp = spot(T, [0, 1.5, -4], [0, 0, -12], '#ffdc9a', 260, 0.5, 0.6, false);
  const inner = new THREE.PointLight('#ffc890', 1.2, 4, 1.6); inner.position.set(0.3, 2.2, 1.9); T.add(inner);
  const flare = [-1, 1].map((s) => halo(T, '#ffd890', 2.2, 1.6, [s * 1.05, 1.38, -4.05]));
  [-1, 1].forEach((s) => halo(T, '#ff3020', 0.55, 1.5, [s * 0.9, 0.72, 1.75]));
  const dust = new Puffs(scene, 60, {light: '#c8b8a0', shade: '#504840'}), leaves = new Puffs(scene, 50, {light: '#d8c890', shade: '#6a5a38', order: 6});
  const birds = new Birds(scene, 9, [2, 7.5, -22], 6, 0.7, '#14161c');
  // la guadaña clavada en primer término
  const sc = new THREE.Group(), steel = mat('#dfe6ec', 0.22, {metalness: 0.85, emissive: '#303a44', side: THREE.DoubleSide});
  const sh = new THREE.Shape(); sh.moveTo(0, 0.05); sh.quadraticCurveTo(-0.5, 0.12, -0.95, -0.36); sh.quadraticCurveTo(-0.5, -0.06, 0, -0.1);
  const bl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 0.015, bevelEnabled: false}), steel); bl.position.set(0, 1.72, 0); bl.scale.set(0.6, 0.6, 1); bl.castShadow = true;
  sc.add(cyl(0.028, 0.034, 1.95, wood('#9a7048'), [0, 0.86, 0]), bl, box(0.22, 0.045, 0.045, wood('#6a4a2a'), [0.1, 0.95, 0]), box(0.09, 0.12, 0.09, mat('#3a3c40', 0.4, {metalness: 0.7}), [0, 1.72, 0]));
  const rag = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.1, 10, 1), mat('#d8c8a0', 1, {side: THREE.DoubleSide})); sc.add(rag); scene.add(sc);
  const rp = (rag.geometry.attributes.position.array as Float32Array).slice();
  const rim = new THREE.DirectionalLight('#dce8ff', 1.4); rim.position.set(-5, 3, -3); scene.add(rim);
  const look = {exposure: 1.08, sun: null, shafts: 0, bloom: 0.55, threshold: 1, ao: 1, aoRadius: 0.7, focus: 5, focusRange: 2, dof: 0.55, sat: 0.8, contrast: 1.12, shadows: '#1c3050', highlights: '#d8e4f4', tint: 0.45, vignette: 0.7};
  return {scene, camera, look, update(t) {
    const k = ramp(t, 14.25, 16.15, (x) => x), go = 0.5 * k + 0.5 * easeIn(k);
    F.update(t, 2.4);
    aim(camera, [lerp(0.05, 0.3, k), lerp(1.72, 1.95, k), lerp(8.6, 9.0, k)], [lerp(0.05, 0.2, k), lerp(1.45, 1.5, k), 0], t, 0.025);
    const z = lerp(1.1, -4.6, go), x = lerp(0.45, 0.85, go), bump = noise1(t * 9, 3) * 0.035;
    T.position.set(x, bump, z); T.rotation.set(noise1(t * 6, 5) * 0.008, -0.2, noise1(t * 7, 8) * 0.012);
    for (const w of T.userData.wheels as THREE.Group[]) w.rotation.x = (z - 1.1) / 0.47 - (t - 14.25) * 2;
    T.updateMatrixWorld();
    const seat = T.localToWorld(new THREE.Vector3(-0.22, 0.98, 1.6));
    const p = sit(t, 0.02);
    H.set({...p, helmet: false, turn: 0.12, lean: 0.14, hip: [-0.05, 0.1], fF: [0.22, -0.44 + Math.sin(t * 9) * 0.015], fB: [-0.16, -0.44 - Math.sin(t * 9) * 0.015], hF: [0.3, 0.22], hB: [-0.34, 0.2], head: 0.1 + noise1(t * 2, 4) * 0.03, mood: 'triste', look: [-0.3, -0.1]}, t).at(seat.x, seat.y + bump, seat.z + 0.36, camera, 1.12);
    lamp.intensity = 260; flare.forEach((f, i) => {f.material.opacity = 0.9 + noise1(t * 20, i) * 0.1;});
    sc.position.set(-0.66, -0.02, 5.4); sc.scale.set(1, 1.43, 1); sc.rotation.set(-0.04, Math.PI - 0.25, 0.035 + noise1(t * 3, 2) * 0.012);
    const P = rag.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) {const u = rp[i * 3] + 0.21; P.setXYZ(i, 0.02 + u, rp[i * 3 + 1] * (1 - u) + Math.sin(u * 16 - t * 17) * 0.09 * u - u * u * 0.3, 0.04 + Math.cos(u * 11 - t * 13) * 0.05 * u);} P.needsUpdate = true; rag.position.set(0, 1.42, 0); rag.geometry.computeVertexNormals();
    for (let i = 0; i < 60; i++) {const u = (t * 1.1 + i / 60) % 1, s = i % 2 ? 1 : -1; const born = lerp(1.1, -4.6, Math.max(0, go - u * 0.55)); dust.set(i, {p: [x + s * (1.0 + rnd(i) * 0.5) + u * s * 0.8 + u * 0.7, 0.2 + u * (0.5 + rnd(i, 2) * 0.9), born + 0.9 + rnd(i, 3) * 0.8 + u * 0.6], s: 0.35 + u * 1.4, a: 0.6 * (1 - u) * Math.min(1, u * 6), rot: i + u * 2, c: '#a89880'});}
    for (let i = 0; i < 50; i++) {const u = (rnd(i, 1) + (t - 14) * (0.3 + rnd(i, 2) * 0.3)) % 1; leaves.set(i, {p: [-6 + u * 12, 0.3 + rnd(i, 3) * 2.4 + Math.sin(t * 6 + i) * 0.15, -1 + rnd(i, 4) * 8], s: 0.04 + rnd(i, 5) * 0.05, a: 0.95, rot: t * 9 + i, sy: 0.4, c: '#d0b060'});}
    birds.update(t, -3, 14.6);
    look.focus = camera.position.z - z - 1.6;
  }};
};
void pathX;
