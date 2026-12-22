// «Se abre la de adelante, pasas a la siguiente, y otra vez.» Proa → vista aérea acelerada.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, ramp} from '../engine';
import {Stick, stand} from '../stick';
import {S, T, word} from '../timing';
import {Canal, DIA, dia} from './_canal';
import {Birds, onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(60, 0.5625, 0.05, 600); dia(scene, [0.6, 0.75, 0.4], 34, [0, 4, -20]); const c = new Canal(scene, {trees: 460}), tu = new Stick('tu', 1, {ppm: 800}), birds = new Birds(scene, 7, [-6, 16, -14], 12, 0.8); scene.add(tu.mesh);
  const {from, to} = S('S11'), ab = word('e8', 'abre') - 0.1, cut = T('e9').a - 0.1, ov = word('e9', 'otra');
  return {scene, camera, look: {...DIA}, update(t) {
    birds.update(t, 1.5); if (t < cut) {
      const p = t < ab + 0.75 ? lerp(0.87, 1.0, ramp(t, ab, ab + 0.75)) : 1 + 0.08 * ramp(t, ab + 0.6, cut + 0.4, (x) => x * x); c.update(t, p); c.ship.updateMatrixWorld(); const g = (x: number, y: number, z: number) => c.ship.localToWorld(new THREE.Vector3(x, y, z)).toArray() as [number, number, number]; const k = ramp(t, from, cut);
      camera.fov = 60; aim(camera, g(-0.35, lerp(3.3, 3.55, k), -4.85), g(-0.1, lerp(3.3, 3.6, k), -12), t, 0.012); tu.mesh.visible = true; tu.set({...stand(t), back: true, head: 0.04, hF: [0.3 + 0.2 * ramp(t, ab, ab + 0.4), lerp(0.86, 1.6, ramp(t, ab, ab + 0.4))], hB: [-0.26, 0.86]}, t); onShip(c.ship, tu, [0.2, 1.98, -6.85], camera, 0.62);
    } else {
      const a = ramp(t, cut, ov + 0.1, (x) => x), b = ramp(t, ov, to + 0.1, (x) => x), s = c.update(t, 1.06 + 0.36 * a + 0.46 * b), k = clamp((t - cut) / (to - cut)); tu.mesh.visible = true; tu.set({...stand(t), turn: 0.3, mood: 'sonrisa', hF: [0.4, 1.7], hB: [-0.3, 0.9]}, t); onShip(c.ship, tu, [0, 2.0, -6.2], camera, 0.7);
      camera.fov = 46; aim(camera, [lerp(7, 8.5, k), s.y + lerp(14, 12.5, k), s.z - lerp(17, 14.5, k)], [0, s.y + 0.6, s.z - lerp(1, 0.5, k)], t, 0.02);}
  }};
};
