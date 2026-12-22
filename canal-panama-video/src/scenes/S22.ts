// «Así que dime, ¿tú creías que pasaban directo?» Cierre mirando al espectador.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, ramp} from '../engine';
import {Draw, Pose, Stick, mix, stand} from '../stick';
import {S, T, word} from '../timing';
import {Canal, DIA, dia} from './_canal';
import {Birds, onShip} from './_lib';
/** Mano señalando a cámara (dedo en escorzo). */
const dedo = (k: number): Draw => (c, j) => {if (k < 0.05) return; const [x, y] = j.hF, s = 0.6 + 0.4 * k; c.lineWidth = 0.02; c.strokeStyle = '#17120f'; c.fillStyle = '#f4ead8'; c.beginPath(); c.ellipse(x, y, 0.105 * s, 0.1 * s, 0, 0, 7); c.fill(); c.stroke(); for (let i = 0; i < 3; i++) {c.beginPath(); c.ellipse(x - 0.035 * s + i * 0.045 * s, y - 0.055 * s, 0.026 * s, 0.036 * s, 0, 0, 7); c.fill(); c.stroke();} c.beginPath(); c.ellipse(x - 0.03 * s, y + 0.02 * s, 0.055 * s, 0.058 * s, 0, 0, 7); c.fill(); c.stroke(); c.strokeStyle = 'rgba(23,18,15,.4)'; c.lineWidth = 0.009; c.beginPath(); c.arc(x - 0.03 * s, y + 0.02 * s, 0.03 * s, 0.6, 2.5); c.stroke();};
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.05, 600); dia(scene, [0.5, 0.65, -0.75], 14, [0, 9, -44], {clouds: 0.48, seed: 19}); const c = new Canal(scene, {trees: 460}), tu = new Stick('tu', 1, {ppm: 900}); tu.rim = {color: '#fff3d0', side: 1, k: 0.5}; scene.add(tu.mesh); const birds = new Birds(scene, 7, [-7, 17, -36], 12, 0.7); const {from} = S('S22'), d = word('c5', 'dime') - 0.15, q = T('c6'), dr = word('c6', 'directo'), look: Built['look'] = {...DIA, dof: 0.75, focusRange: 1.5};
  return {scene, camera, look, update(t) {
    birds.update(t, 1.4); c.update(t, 2.93); c.ship.updateMatrixWorld(); const g = (x: number, y: number, z: number) => c.ship.localToWorld(new THREE.Vector3(x, y, z)).toArray() as [number, number, number]; const k = ramp(t, from - 0.1, q.a), e = ramp(t, q.b, q.b + 1.4);
    const a: Pose = {...stand(t), turn: 0.1, hF: [0.26, 0.92], hB: [-0.24, 0.86]}, b: Pose = {...stand(t), turn: 0, lean: 0.03, look: [0, 0.05], hF: [0.17, 1.2], hB: [-0.28, 0.98]}, z: Pose = {...stand(t), turn: 0, head: 0.13, look: [0, 0.1], hF: [0.5, 1.2], hB: [-0.5, 1.2]}; const p1 = ramp(t, d, d + 0.2, easeOut) * (1 - ramp(t, dr - 0.1, dr + 0.1)), sh = ramp(t, dr - 0.05, dr + 0.2, easeOut); const talk = (t > T('c5').a && t < T('c5').b) || (t > q.a && t < q.b) ? 0.3 + 0.7 * Math.abs(Math.sin(t * 13) * Math.sin(t * 7.3)) : 0;
    tu.set({...mix(mix(a, b, p1), z, sh), talk, mood: 'sonrisa', front: dedo(p1)}, t); const v = onShip(c.ship, tu, [0, 1.86 + sh * 0.03, -6.25], camera, 0.62); aim(camera, g(lerp(1.0, 0.25, k), lerp(3.3, 3.05, k) + e * 0.25, lerp(-9.9, -8.75, k) - e * 1.1), g(0, lerp(2.72, 2.84, k) + e * 0.12, -6.2), t, 0.01); look.focus = camera.position.distanceTo(v);
  }};
};
