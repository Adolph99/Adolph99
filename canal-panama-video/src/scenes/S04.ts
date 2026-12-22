// «Resulta que en medio del canal hay un lago artificial, el Gatún.» Mapa en relieve de Panamá con su costa real.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, ramp} from '../engine';
import {T, S, word} from '../timing';
import {DIA, dia, makeShip} from './_canal';
import {drawTube, halo, label, relief, GATUN} from './_lib';
const WAY: [number, number][] = [[-79.915, 9.42], [-79.92, 9.3], [-79.9, 9.2], [-79.82, 9.15], [-79.7, 9.12], [-79.64, 9.04], [-79.58, 8.97], [-79.52, 8.86]];
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 600); dia(scene, [-0.6, 0.6, 0.35], 24, [0, 0, 0]); (scene.fog as THREE.FogExp2).density = 0.004;
  const m = relief(scene, 'panama', [-81.2, -78.4, 7.7, 10.5], 40, {lake: true, hill: 2.6, carve: WAY});
  const lake = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(GATUN.map(([a, b]) => {const p = m.at(a, b); return new THREE.Vector2(p[0], -p[2]);}))).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({color: '#4fe3f0', transparent: true, opacity: 0})); lake.position.y = 0.14; scene.add(lake);
  const way = drawTube(WAY.map(([a, b]) => m.at(a, b, 0.55)), 0.09, new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd34a').multiplyScalar(1.5)})); scene.add(way.me);
  const tx = (s: string, h: number, lo: number, la: number, r = 0) => {const l = label(s, h, '#e9fbff', {font: 'italic 600 200px FrauncesV'}); l.position.set(...m.at(lo, la, 0.3)); l.rotation.set(-Math.PI / 2, 0, r); (l.material as THREE.MeshBasicMaterial).opacity = 0.9; scene.add(l); return l;}; tx('Océano Atlántico', 1.35, -79.8, 9.86, 0.06); tx('Océano Pacífico', 0.85, -79.46, 8.6, -0.05);
  const pan = label('PANAMÁ', 1.1, '#fffbe8', {stroke: 'rgba(30,60,30,.55)'}); pan.position.set(...m.at(-80.55, 8.62, 2.2)); pan.rotation.x = -1.1; scene.add(pan);
  const ship = makeShip({name: ''}); ship.scale.setScalar(0.085); scene.add(ship); const gl = halo(scene, '#7ff2ff', 7, 0);
  const c = m.at(-79.87, 9.15, 0), a = S('S04').from, tl = word('l1', 'lago'), tg = T('l2').a;
  return {scene, camera, look: {...DIA, ao: 0.7}, update(t) {
    m.update(t); const k = ramp(t, a - 0.2, tg + 0.9), g = ramp(t, tl, tl + 0.35, easeOut); way.set(ramp(t, a + 0.35, tl)); const w = ramp(t, a + 0.35, tl) * 0.42, p = way.curve.getPointAt(w), q = way.curve.getPointAt(Math.min(1, w + 0.02)); ship.position.copy(p).setY(0.55); ship.rotation.y = Math.atan2(-(q.x - p.x), -(q.z - p.z));
    (lake.material as THREE.MeshBasicMaterial).opacity = g * (0.62 + 0.25 * Math.sin((t - tl) * 7)); gl.position.set(c[0], 0.6, c[2]); gl.scale.setScalar(8); (gl.material as THREE.SpriteMaterial).opacity = g * 0.35; (gl.material as THREE.SpriteMaterial).color.set('#7ff2ff');
    aim(camera, [lerp(3, c[0] + 0.8, k), lerp(36, 14.5, k), lerp(25, c[2] + 10.5, k)], [lerp(0, c[0], k), 0, lerp(1, c[2] + 1.2, k)], t, 0.02, lerp(-0.06, 0.02, k));
  }};
};
