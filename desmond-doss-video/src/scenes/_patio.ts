// Patio de instrucción (D04 y D07): tierra, barracones de madera, bandera de 48 estrellas, montes, torre de agua, tiendas y polvo.
import * as THREE from 'three';
import {rnd} from '../engine';
import {box, cyl, fbm, grimeTex, ground, mat, normalTex, paint, rifle3d, sandbags, tree, wood} from '../kit';

const G = (...m: THREE.Object3D[]) => {const g = new THREE.Group(); g.add(...m); return g;};
/** Barracón de tablas visto por fuera; fachada larga a +z. */
export const barrackHouse = (len = 7, color = '#b59a72', seed = 0) => {
  const wall = mat(color, 0.9, {map: grimeTex('madera', 2, 0.6), normalMap: normalTex('madera', 2, 3)}), roof = mat('#4a3f3a', 0.85, {map: grimeTex('cemento', 2, 0.6)}), trim = mat('#e8dfc8', 0.8), glass = mat('#283848', 0.15, {metalness: 0.4});
  const g = G(box(len, 2.5, 3.4, wall, [0, 1.45, 0]));
  const s = new THREE.Shape(); s.moveTo(-1.85, 0); s.lineTo(1.85, 0); s.lineTo(0, 1.1); const e = new THREE.ExtrudeGeometry(s, {depth: len, bevelEnabled: false}); e.rotateY(Math.PI / 2); e.translate(-len / 2, 2.7, 0); const gb = new THREE.Mesh(e, wall); gb.castShadow = true; g.add(gb);
  for (const k of [-1, 1]) g.add(box(len + 0.5, 0.09, 2.25, roof, [0, 3.27, k * 0.98], [k * 0.54, 0, 0]));
  for (let y = 0.45; y < 2.6; y += 0.24) g.add(box(len + 0.02, 0.02, 0.03, wood('#7a6248'), [0, y, 1.71]));
  for (let x = -len / 2 + 0.8; x < len / 2 - 0.5; x += 1.45) g.add(box(0.72, 0.86, 0.06, trim, [x, 1.6, 1.72]), box(0.6, 0.74, 0.04, glass, [x, 1.6, 1.75]), box(0.04, 0.74, 0.03, trim, [x, 1.6, 1.78]), box(0.6, 0.04, 0.03, trim, [x, 1.6, 1.78]));
  g.add(box(0.7, 1.7, 0.06, wood('#5a3c26'), [len / 2 - 0.55 - (seed % 2), 1.05, 1.73]), box(1.1, 0.14, 0.6, wood('#8a6a4a'), [len / 2 - 0.55 - (seed % 2), 0.12, 2.0]), cyl(0.1, 0.1, 0.8, mat('#2b2a2a', 0.5, {metalness: 0.6}), [-len / 4, 3.9, -0.3]));
  for (let x = -len / 2 + 0.3; x <= len / 2; x += 1.6) g.add(box(0.18, 0.25, 0.18, mat('#6a5e50', 1), [x, 0.12, 1.55]));
  return g;
};
/** Bandera de 48 estrellas que ondea en su mástil; update(t). */
export const flag48 = (scene: THREE.Object3D, p: [number, number, number], h = 6, w = 1.9) => {
  const t = paint(760, 400, (c, W, H) => {for (let i = 0; i < 13; i++) {c.fillStyle = i % 2 ? '#f1ece0' : '#b3232c'; c.fillRect(0, (i * H) / 13, W, H / 13 + 1);} c.fillStyle = '#22345e'; c.fillRect(0, 0, W * 0.42, (H * 7) / 13); c.fillStyle = '#f4f1e8'; for (let r = 0; r < 6; r++) for (let k = 0; k < 8; k++) {const x = 22 + k * 39.5, y = 19 + r * 34.5; c.beginPath(); for (let i = 0; i < 10; i++) {const q = i % 2 ? 4.5 : 11, a = -Math.PI / 2 + (i * Math.PI) / 5; c[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q);} c.fill();}});
  const geo = new THREE.PlaneGeometry(w, w * 0.54, 30, 12); geo.translate(w / 2, 0, 0); const base = (geo.attributes.position.array as Float32Array).slice();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({map: t, side: THREE.DoubleSide, roughness: 0.8, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 0.16})); m.castShadow = true; m.position.set(p[0] + 0.04, p[1] + h - w * 0.3, p[2]); scene.add(m);
  scene.add(cyl(0.035, 0.055, h, mat('#d8d4c8', 0.4, {metalness: 0.5}), [p[0], p[1] + h / 2, p[2]]), (() => {const b = new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 8), mat('#d4a44c', 0.25, {metalness: 0.9})); b.position.set(p[0], p[1] + h + 0.06, p[2]); return b;})());
  return (ti: number) => {const P = geo.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) {const x = base[i * 3], y = base[i * 3 + 1], u = x / w; P.setZ(i, Math.sin(x * 5 - ti * 6 + y * 1.6) * 0.14 * u + Math.sin(x * 9 - ti * 9.5) * 0.04 * u); P.setY(i, y - u * u * 0.1 + Math.sin(x * 3.4 - ti * 4.3) * 0.04 * u);} P.needsUpdate = true; geo.computeVertexNormals();};
};
/** Tienda de lona a dos aguas (abertura a +z). */
export const tent = (s = 1, color = '#8a8660') => {const m = mat(color, 0.95, {map: grimeTex('tela', 2, 0.65), normalMap: normalTex('tela', 4, 4), side: THREE.DoubleSide}); const g = G(); for (const k of [-1, 1]) g.add(box(0.04, 2.1, 2.4, m, [k * 0.68, 0.82, 0], [0, 0, k * 0.72])); const sh = new THREE.Shape(); sh.moveTo(-1.35, 0); sh.lineTo(1.35, 0); sh.lineTo(0, 1.6); const back = new THREE.Mesh(new THREE.ShapeGeometry(sh), m); back.position.z = -1.15; g.add(back, cyl(0.03, 0.03, 1.75, wood('#6a4a30'), [0, 0.87, 1.2], [0, 0, 0], 6)); g.scale.setScalar(s); return g;};
/** Astillero: fusiles apoyados en una barra. */
export const rack = (n = 6) => {const w = wood('#6a4a30'); const g = G(box(n * 0.2 + 0.2, 0.07, 0.09, w, [0, 0.86, 0]), box(n * 0.2 + 0.2, 0.1, 0.35, w, [0, 0.05, 0.08])); for (const s of [-1, 1]) g.add(box(0.07, 0.95, 0.09, w, [s * (n * 0.1 + 0.08), 0.47, 0])); for (let i = 0; i < n; i++) {const r = rifle3d(); r.rotation.set(-0.12, 0, Math.PI / 2 + (rnd(i, 3) - 0.5) * 0.04); r.rotation.order = 'XYZ'; r.position.set((i - (n - 1) / 2) * 0.2, 0.68, 0.11); r.traverse((o) => {o.castShadow = true;}); g.add(r);} return g;};
/** Caja de munición/armas de madera con letras. */
export const crate = (w = 0.8, h = 0.42, d = 0.45, open = false) => {const t = paint(256, 160, (c) => {c.fillStyle = '#7d6a44'; c.fillRect(0, 0, 256, 160); c.strokeStyle = 'rgba(30,18,6,.7)'; c.lineWidth = 6; c.strokeRect(4, 4, 248, 152); for (const y of [54, 106]) {c.beginPath(); c.moveTo(0, y); c.lineTo(256, y); c.stroke();} c.fillStyle = '#2a2414'; c.font = 'bold 40px sans-serif'; c.textAlign = 'center'; c.fillText('U.S.', 128, 46); c.fillText('CAL .30', 128, 98);}); const m = mat('#ffffff', 0.85, {map: t}); const g = G(box(w, h, d, m, [0, h / 2, 0])); if (open) g.add(box(w, 0.05, d, m, [0, h + 0.2, -d / 2 - 0.05], [-1.1, 0, 0])); for (const s of [-1, 1]) g.add(box(0.05, h + 0.02, d + 0.02, wood('#4a3a22'), [s * (w / 2 - 0.07), h / 2, 0])); return g;};

export const patio = (scene: THREE.Scene, {flagAt = [3.2, 0, -7] as [number, number, number], flagH = 6, dirt = '#b48a5c', dirt2 = '#8a6a45'} = {}) => {
  ground(scene, 90, 90, 90, (x, z) => (fbm(x * 0.25, z * 0.25, 2, 4) - 0.5) * 0.12 * Math.min(1, Math.hypot(x, z) / 8), dirt, {color2: dirt2, rep: 26});
  for (const [x, z, ry, len, col] of [[-9, -13, 0.25, 8, '#b59a72'], [0.5, -17, 0, 9, '#a98e6a'], [10.5, -14, -0.3, 8, '#b59a72'], [-11, -4, 1.45, 7, '#a2865f'], [12, -3, -1.45, 7, '#a2865f']] as const) {const h = barrackHouse(len, col, Math.abs(x) | 0); h.position.set(x, 0, z); h.rotation.y = ry; scene.add(h);}
  // torre de agua
  const tw = wood('#6a5038'), tank = mat('#8c8478', 0.6, {metalness: 0.3, map: grimeTex('cemento', 2, 0.6)}); const tower = G(cyl(1.5, 1.5, 2, tank, [0, 7.2, 0], [0, 0, 0], 20), cyl(0.05, 1.6, 0.8, mat('#5a4a40', 0.8), [0, 8.6, 0], [0, 0, 0], 20)); for (const x of [-1, 1]) for (const z of [-1, 1]) tower.add(cyl(0.09, 0.11, 6.4, tw, [x * 1.05, 3.1, z * 1.05], [-z * 0.05, 0, x * 0.05], 8)); for (const y of [1.8, 3.8]) tower.add(box(2.3, 0.08, 0.08, tw, [0, y, 1.1]), box(2.3, 0.08, 0.08, tw, [0, y, -1.1]), box(0.08, 0.08, 2.3, tw, [1.1, y, 0]), box(0.08, 0.08, 2.3, tw, [-1.1, y, 0])); tower.position.set(-7, 0, -23); scene.add(tower);
  // montes y arboleda
  const hill = mat('#6f7a5a', 1); for (let i = 0; i < 9; i++) {const h = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, 7, 0, 1.57), hill); h.scale.set(14 + rnd(i) * 10, 4 + rnd(i, 2) * 5, 6); h.position.set(-52 + i * 13 + rnd(i, 3) * 6, -0.5, -48 - rnd(i, 4) * 10); scene.add(h);}
  for (let i = 0; i < 14; i++) {const tr = tree(3.2 + rnd(i) * 2, i % 3 ? '#5d7a3a' : '#7a8a44', i); tr.position.set(-24 + i * 3.7 + rnd(i, 5) * 2, 0, -24 - rnd(i, 6) * 5); scene.add(tr);}
  // cerca de postes
  const post = wood('#7a5c40'); for (let x = -16; x <= 16; x += 1.6) scene.add(box(0.1, 1, 0.1, post, [x, 0.5, -20.5])); for (const y of [0.45, 0.82]) scene.add(box(32, 0.06, 0.05, post, [0, y, -20.5]));
  for (const [x, z] of [[-6.4, -10], [7.2, -10.5]]) {const s = sandbags(2.4, 3); s.position.set(x, 0, z); scene.add(s);}
  const flag = flag48(scene, flagAt, flagH);
  return {update: flag};
};

