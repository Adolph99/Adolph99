// Lote C — el pie del risco: tiendas de sanidad con cruz roja, cajas, camillas, camión y sacos. Coordenadas de kit.risco.
import * as THREE from 'three';
import {rnd} from '../engine';
import {box, concrete, cyl, footH, mat, paint, sandbags, stretcher, wood} from '../kit';

const crossTex = () => paint(128, 128, (c) => {c.fillStyle = '#e9e4d6'; c.beginPath(); c.arc(64, 64, 62, 0, 7); c.fill(); c.fillStyle = '#b8352a'; c.fillRect(50, 18, 28, 92); c.fillRect(18, 50, 92, 28);});
export const redCross = (size: number, p: [number, number, number], ry = 0, glow = 0.25) => {const t = crossTex(); const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({map: t, transparent: true, alphaTest: 0.4, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: glow, roughness: 0.9})); m.position.set(...p); m.rotation.y = ry; return m;};
/** Tienda de lona (frente a +z, ancho 2w). lit = luz interior 0..1. */
export const tent = (w = 1.8, h = 2.2, d = 3, lit = 0.6, color = '#77744e') => {
  const g = new THREE.Group(), cv = mat(color, 0.95, {side: THREE.DoubleSide}), dk = mat('#4c4a32', 0.95);
  const slope = Math.hypot(w, h), a = Math.atan2(h, w);
  for (const s of [-1, 1]) g.add(box(slope + 0.08, 0.05, d, cv, [(s * w) / 2, h / 2, -d / 2], [0, 0, -s * a]));
  const tri = (z: number, m: THREE.Material) => {const sh = new THREE.Shape(); sh.moveTo(-w, 0); sh.lineTo(w, 0); sh.lineTo(0, h); const x = new THREE.Mesh(new THREE.ShapeGeometry(sh), m); x.position.z = z; x.receiveShadow = true; return x;};
  g.add(tri(-d, dk), tri(-0.25, new THREE.MeshStandardMaterial({color: '#6a4a24', emissive: '#ffa347', emissiveIntensity: lit * 0.9, side: THREE.DoubleSide})));
  for (const s of [-1, 1]) {const sh = new THREE.Shape(); sh.moveTo(s * w, 0); sh.lineTo(0, h); sh.lineTo(s * w * 0.42, 0); const x = new THREE.Mesh(new THREE.ShapeGeometry(sh), cv); x.position.z = 0.01; x.castShadow = x.receiveShadow = true; g.add(x);}
  g.add(redCross(w * 0.42, [-w * 0.55, h * 0.3, 0.06], 0, 0.12), cyl(0.03, 0.03, h + 0.25, wood('#4a3520'), [0, (h + 0.25) / 2, 0.03]));
  return g;
};
/** Camión de sanidad visto de lado (frente a +x). */
export const truck = (color = '#4f5236') => {
  const g = new THREE.Group(), m = mat(color, 0.7, {metalness: 0.15}), dk = mat('#161614', 0.9), cv = mat('#6e6b48', 0.95);
  g.add(box(3.4, 0.25, 1.7, m, [-0.4, 0.75, 0]), box(3, 1.35, 1.75, cv, [-0.6, 1.55, 0]), box(1.15, 1.05, 1.65, m, [1.65, 1.35, 0]), box(0.75, 0.55, 1.4, m, [2.55, 1.05, 0]), box(0.6, 0.45, 0.04, mat('#1a2434', 0.1, {metalness: 0.6}), [1.75, 1.58, 0.83]), cyl(0.88, 0.88, 3, cv, [-0.6, 2.05, 0], [0, 0, Math.PI / 2]));
  for (const x of [-1.6, -0.6, 2.3]) for (const z of [-0.85, 0.85]) g.add(cyl(0.42, 0.42, 0.28, dk, [x, 0.42, z], [Math.PI / 2, 0, 0], 18), cyl(0.18, 0.18, 0.3, m, [x, 0.42, z], [Math.PI / 2, 0, 0], 10));
  g.add(redCross(1.05, [-0.6, 1.6, 0.9])); return g;
};
export const crate = (s = 0.6, cross = false) => {const g = new THREE.Group(), w = wood('#7a5c38'); g.add(box(s * 1.35, s * 0.8, s, w, [0, s * 0.4, 0]), box(s * 1.4, s * 0.09, s * 1.04, wood('#54401f'), [0, s * 0.62, 0]), box(s * 1.4, s * 0.09, s * 1.04, wood('#54401f'), [0, s * 0.18, 0])); if (cross) g.add(redCross(s * 0.55, [0, s * 0.4, s * 0.54])); return g;};
export const barrel = () => cyl(0.3, 0.3, 0.85, concrete('#4a5040', 1), [0, 0.42, 0]);
/** Mesa de curas con frascos y vendas. */
export const table = () => {const g = new THREE.Group(), w = wood('#6a4e30'); g.add(box(1.5, 0.07, 0.7, w, [0, 0.8, 0])); for (const x of [-0.65, 0.65]) g.add(box(0.07, 0.8, 0.6, w, [x, 0.4, 0])); for (let i = 0; i < 7; i++) g.add(cyl(0.035, 0.045, 0.1 + rnd(i) * 0.14, mat(i % 3 ? '#6f8a72' : '#8a5a30', 0.15, {metalness: 0.3}), [-0.55 + i * 0.16, 0.9, (rnd(i, 2) - 0.5) * 0.3])); for (let i = 0; i < 3; i++) g.add(cyl(0.07, 0.07, 0.12, mat('#eee8d8', 0.9), [0.35 + i * 0.13, 0.9, 0.2], [Math.PI / 2, 0, 0])); return g;};
/** Coloca un objeto sobre el terreno del pie del risco (y0 = desplazamiento vertical del decorado). */
export const onFoot = <T extends THREE.Object3D>(scene: THREE.Object3D, o: T, x: number, z: number, ry = 0, dy = 0) => {o.position.set(x, footH(x, z) + dy, z); o.rotation.y = ry; scene.add(o); return o;};
/** Enseres repartidos al pie (tiendas al fondo, cajas, sacos, camión). */
export const camp = (scene: THREE.Object3D, o: {tents?: [number, number, number][]; truckAt?: [number, number, number] | null; lit?: number} = {}) => {
  for (const [x, z, ry] of o.tents ?? [[-7.5, 4.2, 0.45], [7.8, 3.8, -0.5]]) onFoot(scene, tent(1.8, 2.2, 2.6, o.lit ?? 0.7), x, z, ry, -0.05);
  if (o.truckAt !== null) {const [x, z, ry] = o.truckAt ?? [9.5, 9, -0.35]; onFoot(scene, truck(), x, z, ry);}
  for (const [x, z, s, c] of [[-4.6, 3.2, 0.7, 1], [-5.3, 3.9, 0.55, 0], [-4.7, 3.3, 0.45, 0], [5.6, 4.4, 0.65, 1], [6.3, 4.9, 0.5, 0], [-8, 9, 0.7, 0], [7.4, 13, 0.6, 1]] as const) onFoot(scene, crate(s, !!c), x, z, rnd(x * 3) - 0.5, z === 3.3 ? 0.56 : 0);
  for (const [x, z] of [[-6.2, 4.6], [6.9, 6], [-7, 12]]) onFoot(scene, barrel(), x, z, 0, 0.42);
  onFoot(scene, sandbags(3.4, 3, '#8a7a55', 3), -6.6, 6.5, 0.5); onFoot(scene, sandbags(2.6, 3, '#8a7a55', 7), 6.4, 8, -0.6);
  for (let i = 0; i < 4; i++) onFoot(scene, stretcher(), -5.4 + i * 0.05, 7.6, 1.2, 0.05 + i * 0.07);
};
