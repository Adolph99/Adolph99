import * as THREE from 'three';
import {Built, clamp, lerp, ramp} from '../engine';
import {cintas} from '../cintas';
import {FONDO, H, LAGO, W, zc} from '../esclusas';
import {S, T} from '../timing';
export type V3 = [number, number, number];
export const mix = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
/** Interpola una magnitud por tramos: [[t,valor],…]. */
export const pista = (t: number, q: [number, number][], e?: (k: number) => number) => {let v = q[0][1]; for (let i = 1; i < q.length; i++) v = lerp(v, q[i][1], ramp(t, q[i - 1][0], q[i][0], e)); return v;};
/** Dos decorados en una escena: cambia de uno a otro en t0. */
export const doble = (a: Built, b: Built, t0: number): Built => {const o: Built = {scene: a.scene, camera: a.camera, look: a.look, update: (t) => {const q = t < t0 ? a : b; q.update(t); o.scene = q.scene; o.camera = q.camera; o.look = q.look; o.pre = q.pre; o.hud = q.hud;}}; return o;};
export const av = (id: string, t: number) => {const s = S(id); return clamp((t - s.from) / (s.to - s.from));};
export const CIAN = '#7fe3ff';
/** Chorros que entran por el fondo de la cámara k. */
export const chorros = (k: number, n = 40) => cintas(Array.from({length: n}, (_, i) => {const z = lerp(zc(k) - 14, zc(k + 1) + 14, (i + 0.5) / n), x = W / 2 + 0.6, y = k * H - FONDO; return [0, 1, 2, 3, 4, 5].map((j) => new THREE.Vector3(x, y + (j / 5) * (FONDO + 1.5), z + Math.sin(j * 0.6 + i * 2.1) * 0.5 * (j / 5)));}), {w: 7, color: '#c9fbff', hdr: 1.3, flow: true, speed: 0.95, tail: 0.95, n: 24, depth: false});
/** Galería enterrada: del lago a la cámara superior, y salidas hacia arriba. */
export const galeria = () => {
  const g = new THREE.Group(), x = W / 2 + 1.2, yb = 2 * H - FONDO - 5, z3 = zc(3), z2 = zc(2); const eje = [[x, LAGO - 4, z3 - 74], [x, LAGO - 16, z3 - 50], [x, yb + 6, z3 - 30], [x, yb, z3 - 12], [x, yb, z3 + 20], [x, yb, (z3 + z2) / 2], [x, yb, z2 - 20]].map((p) => new THREE.Vector3(...(p as V3)));
  const c = new THREE.CatmullRomCurve3(eje, false, 'centripetal'); const tubo = new THREE.Mesh(new THREE.TubeGeometry(c, 90, 3, 16), new THREE.MeshBasicMaterial({color: '#0b2f42', transparent: true, opacity: 0.82, depthTest: false})); tubo.renderOrder = 12; g.add(tubo); const borde = new THREE.Mesh(new THREE.TubeGeometry(c, 90, 3.35, 16), new THREE.MeshBasicMaterial({color: '#bfe9f5', transparent: true, opacity: 0.35, depthTest: false})); borde.renderOrder = 11; g.add(borde);
  const N = 9, sal: THREE.Vector3[][] = []; for (let i = 0; i < N; i++) {const z = lerp(z3 + 14, z2 - 22, i / (N - 1)); const p = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 6, 12), tubo.material as THREE.Material); p.position.set(x, yb + 4, z); p.renderOrder = 12; g.add(p); for (const q of [-0.4, 0.4]) sal.push([0, 1, 2, 3, 4, 5].map((j) => new THREE.Vector3(x, yb + j * 3.4, z + q * (1 + j * 0.5))));}
  const flu = Array.from({length: 9}, (_, i) => {const a = (i / 9) * 6.28, r = i % 3 === 0 ? 0.4 : 1.7; return eje.map((p) => new THREE.Vector3(p.x, p.y + Math.sin(a) * r, p.z + (p.y > yb + 1 ? Math.cos(a) * r : 0)));});
  const f1 = cintas(flu, {w: 7, color: CIAN, hdr: 1.9, flow: true, speed: 0.55, tail: 0.6, n: 90, depth: false, base: 0.12}), f2 = cintas(sal, {w: 8, color: '#c9fbff', hdr: 1.6, flow: true, speed: 0.9, tail: 0.7, n: 20, depth: false}); g.add(f1, f2); return {g, f1, f2, eje, yb};
};
export const aparece = (t: number, id: string, d = 0.25) => ramp(t, T(id).a, T(id).a + d);
