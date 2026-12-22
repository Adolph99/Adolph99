// «Entras a una caja gigante de concreto, que se llama esclusa.» Desde la proa, por encima del hombro.
import * as THREE from 'three';
import {Built, aim, lerp, ramp} from '../engine';
import {Stick, stand} from '../stick';
import {S, word} from '../timing';
import {Canal, DIA, dia} from './_canal';
import {onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(62, 0.5625, 0.05, 600); dia(scene, [0.55, 0.8, 0.45], 24, [0, 3, -8]); const c = new Canal(scene, {trees: 380}); const tu = new Stick('tu', 1, {ppm: 900}); scene.add(tu.mesh); const {from} = S('S07'), e = word('e3', 'esclusa');
  return {scene, camera, look: {...DIA, exposure: 1.05}, update(t) {
    c.update(t, lerp(0.1, 0.35, ramp(t, from - 0.6, e + 0.5, (k) => k * 0.6 + (1 - (1 - k) ** 2) * 0.4))); c.ship.updateMatrixWorld(); const g = (x: number, y: number, z: number) => c.ship.localToWorld(new THREE.Vector3(x, y, z)).toArray() as [number, number, number]; const k = ramp(t, from, e);
    aim(camera, g(0.5, lerp(3.45, 3.2, k), lerp(-4.8, -4.88, k)), g(lerp(0.2, 0.1, k), lerp(3.0, 4.0, k), -12), t, 0.012);
    tu.set({...stand(t), back: true, head: Math.sin(t * 1.4) * 0.1 - 0.05, hF: [0.26, 0.86], hB: [-0.26, 0.86]}, t); onShip(c.ship, tu, [0.04, 1.98, -6.75], camera, 0.62);
  }};
};
