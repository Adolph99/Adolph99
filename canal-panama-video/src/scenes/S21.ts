// «La otra opción es rodear toda Sudamérica: hasta 13 mil kilómetros más.» Mapa real de América con las dos rutas.
import * as THREE from 'three';
import {Built, aim, lerp, ramp} from '../engine';
import {S, T, word} from '../timing';
import {DIA, dia, makeShip} from './_canal';
import {drawTube, halo, label, relief} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 600); dia(scene, [-0.6, 0.65, 0.4], 26, [0, 0, 0]); (scene.fog as THREE.FogExp2).density = 0.002; const m = relief(scene, 'america', [-134, -24, -62, 54], 34, {hill: 1.5, blur: 1.2, seg: 320});
  const pt = (l: [number, number][]) => l.map(([a, b]) => m.at(a, b, 0.42)); const corta = drawTube(pt([[-73.6, 40.2], [-73, 32], [-74, 20], [-79.7, 9.4], [-80, 7], [-90, 9], [-106, 17.5], [-116, 28], [-123, 37.5]]), 0.17, new THREE.MeshBasicMaterial({color: '#7dffb0'}), 220);
  const larga = drawTube(pt([[-73.6, 40.2], [-62, 28], [-46, 10], [-32.5, -3], [-32.5, -11], [-38, -24], [-50, -38], [-61, -51], [-65, -57], [-73, -56.5], [-78, -48], [-76.5, -33], [-74, -20], [-84, -6], [-90, 4], [-106, 15.5], [-117, 27], [-123.4, 37.2]]), 0.2, new THREE.MeshBasicMaterial({color: '#ff4a36'}), 420); scene.add(corta.me, larga.me);
  const dot = (lo: number, la: number, s: string, dx: number, dz: number, c = '#fffbe8', h = 0.9) => {const p = m.at(lo, la, 0.5), b = new THREE.Mesh(new THREE.SphereGeometry(0.32, 20, 14), new THREE.MeshBasicMaterial({color: c})); b.position.set(...p); const l = label(s, h, c, {stroke: 'rgba(15,40,60,.8)'}); l.position.set(p[0] + dx, 1.4, p[2] + dz); l.rotation.x = -1.25; scene.add(b, l); return {b, l};}; const ny = dot(-73.6, 40.2, 'Nueva York', 2.6, -1.2), sf = dot(-123, 37.5, 'San Francisco', 1.6, -1.6), pa = dot(-79.7, 9, 'Panamá', 3.4, 0.2, '#7dffb0');
  const sud = label('SUDAMÉRICA', 1.15, '#fffbe8', {stroke: 'rgba(30,60,30,.5)'}); sud.position.set(...m.at(-59, -12, 2.4)); sud.rotation.x = -1.35; scene.add(sud); const ship = makeShip({name: ''}); ship.scale.setScalar(0.16); scene.add(ship); const gl = halo(scene, '#ff8a70', 3, 1); const {from, to} = S('S21'), ro = word('c3', 'rodear') - 0.05, fin = word('c4', 'kilómetros') + 0.3;
  return {scene, camera, look: {...DIA, ao: 0.7}, update(t) {
    m.update(t); corta.set(ramp(t, from, ro - 0.1)); const k = ramp(t, ro, fin, (x) => x * 0.75 + (x * x * (3 - 2 * x)) * 0.25); larga.set(k); const p = larga.curve.getPointAt(Math.max(0.001, k)), q = larga.curve.getPointAt(Math.min(1, k + 0.012)), q0 = larga.curve.getPointAt(Math.max(0, k - 0.012)); ship.position.copy(p).setY(0.62 + Math.sin(t * 5) * 0.04); ship.rotation.y = Math.atan2(-(q.x - q0.x), -(q.z - q0.z)); gl.position.copy(p).setY(0.7); gl.material.opacity = 0.35;
    const a = ramp(t, ro - 0.2, word('c3', 'Sudamérica') + 0.2), b = ramp(t, T('c4').a - 0.1, fin + 0.2); aim(camera, [lerp(-1.5, 2, a) - b * 1.6, lerp(38, 44, a) + b * 23, lerp(8, 28, a) - b * 6], [lerp(-2, 1.5, a) - b * 1.2, 0, lerp(-12, 7, a) - b * 6.2], t, 0.02); void ny; void sf; void pa; void to;
  }};
};
