// «Imagínate que tú vas en el barco.»
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, ramp} from '../engine';
import {Stick, stand, mix} from '../stick';
import {S, word} from '../timing';
import {Canal, DIA, dia} from './_canal';
import {Birds, onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.05, 600); dia(scene, [0.5, 0.6, -0.7], 14, [0, 2, 8], {clouds: 0.45}); const c = new Canal(scene, {trees: 260}); const tu = new Stick('tu', 1, {ppm: 760}); tu.rim = {color: '#fff3d0', side: 1, k: 0.5}; scene.add(tu.mesh); const birds = new Birds(scene, 7, [-5, 9, 24], 10, 0.6);
  const {from, to} = S('S06'), w = word('e1', 'tú') - 0.08; const look: Built['look'] = {...DIA, dof: 0.7, focusRange: 1.6};
  return {scene, camera, look, update(t) {
    birds.update(t, 1.4); c.update(t, lerp(0.0, 0.05, (t - from) / (to - from))); const k = ramp(t, from - 0.2, w + 0.25), k2 = ramp(t, w, to + 0.3, (x) => x); c.ship.updateMatrixWorld();
    const g = (x: number, y: number, z: number) => c.ship.localToWorld(new THREE.Vector3(x, y, z)).toArray() as [number, number, number];
    aim(camera, g(lerp(5.5, 0.9, k), lerp(5.4, 3.15, k), lerp(-15.5, -9.6, k) + k2 * 0.35), g(0, lerp(2.4, 2.72, k), -6.2), t, 0.012);
    const s = ramp(t, w, w + 0.22, easeOut), base = {...stand(t), turn: 0.9, look: [0.6, 0.1] as [number, number], hF: [0.3, 0.98] as [number, number], hB: [-0.24, 0.84] as [number, number]}; const me = {...stand(t), turn: -0.05, look: [0, 0.05] as [number, number], hF: [0.06, 1.18] as [number, number], hB: [-0.3, 0.9 + s * 0.05] as [number, number]};
    tu.set({...mix(base, me, s), mood: t < w ? 'neutral' : t < w + 0.55 ? 'asombro' : 'sonrisa'}, t); const v = onShip(c.ship, tu, [0, 1.92 + Math.sin(Math.min(1, (t - w) / 0.3) * Math.PI) * 0.09 * (t > w ? 1 : 0), -6.25], camera, 0.62); look.focus = camera.position.distanceTo(v);
  }};
};
