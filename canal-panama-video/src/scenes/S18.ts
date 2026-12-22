// «Pero fíjate en las mareas: en el Atlántico el agua se mueve menos de medio metro.»
import * as THREE from 'three';
import {Built, aim, lerp, ramp, rnd} from '../engine';
import {Puffs} from '../kit';
import {stand, mix} from '../stick';
import {S, T, word} from '../timing';
import {DIA} from './_canal';
import {playa} from './_playa';
export const build = (): Built => {
  const w = playa('atl'), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 500), {from, to} = S('S18'), up = word('o4', 'el agua'), me = word('o4', 'menos'); const f = new Puffs(w.scene, 24, {light: '#fff', shade: '#c4ecef'});
  return {scene: w.scene, camera, look: {...DIA, exposure: 0.98}, update(t) {
    const y = lerp(-0.12, 0.42, ramp(t, up - 0.2, me + 0.5)); w.sea.mesh.position.y = y; w.sea.update(t); w.birds.update(t, 1.1); w.foam.update(t); const wy = w.sea.h(-0.2, 0, t);
    const k = ramp(t, me + 0.35, me + 0.65), look = {...stand(t), turn: 0.4, look: [0.3, -1] as [number, number], head: 0.1, hF: [0.24, 0.92] as [number, number], hB: [-0.24, 0.92] as [number, number]}, sh = {...stand(t), turn: 0, hF: [0.5, 1.14] as [number, number], hB: [-0.5, 1.14] as [number, number], look: [0, 0] as [number, number], head: 0.12}; w.tu.set({...mix(look, sh, k), mood: t < T('o4').a ? 'neutral' : k > 0.5 ? 'sonrisa' : 'serio'}, t).at(-0.2, w.h(-0.2, 0), 0, camera, 1);
    for (let i = 0; i < 24; i++) {const a = i * 0.262, q = 0.3 + ((t * 0.5 + rnd(i)) % 1) * 0.35; f.set(i, {p: [-0.2 + Math.cos(a) * q, wy + 0.02, Math.sin(a) * q * 0.7 + 0.05], s: 0.14, a: wy > 0.02 ? 0.5 * (1 - (q - 0.3) / 0.35) : 0, sy: 0.4});}
    const z = ramp(t, from - 0.1, up + 0.4); aim(camera, [lerp(-1.6, 0.6, z), lerp(2.7, 1.85, z), lerp(9.4, 6.6, z)], [lerp(0.4, 0.6, z), lerp(1.9, 1.15, z), 0], t, 0.012); void to;
  }};
};
