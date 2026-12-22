// «En el Pacífico, ¡hasta seis!» La marea sube seis metros y se lo lleva flotando en el patito.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, ramp, rnd} from '../engine';
import {Puffs} from '../kit';
import {stand, mix} from '../stick';
import {S, word} from '../timing';
import {DIA} from './_canal';
import {playa} from './_playa';
import {patito} from './S10';
export const build = (): Built => {
  const w = playa('pac'), camera = new THREE.PerspectiveCamera(44, 0.5625, 0.1, 500), {from, to} = S('S19'), up = word('o5', 'Pacífico') + 0.1, six = word('o5', 'seis') + 0.12; const f = new Puffs(w.scene, 110, {light: '#fff', shade: '#b9dbe6'}); const d = patito(); d.scale.setScalar(1.35); w.scene.add(d);
  return {scene: w.scene, camera, look: {...DIA}, update(t) {
    const k = ramp(t, up, six + 0.15, (x) => 1 - (1 - x) ** 1.7), y = lerp(-0.2, 6, k), v = t > up && t < six ? 1 : 0; w.sea.mesh.position.y = y; w.sea.update(t); w.birds.update(t, 1.4); w.foam.update(t); const x = -0.55, wy = w.sea.h(x, 0, t), fl = Math.max(0.52, wy + 0.1), up2 = clamp((wy - 0.4) * 2);
    d.position.set(x, fl, 0.05); d.rotation.set(Math.sin(t * 3) * 0.05 * up2, -0.42, Math.sin(t * 4) * 0.07 * up2);
    const a = {...stand(t), turn: 0.5, look: [0.5, -0.7] as [number, number], hF: [0.3, 0.98] as [number, number]}, b = {...stand(t), turn: 0.15, look: [0.4, 0.8] as [number, number], hF: [0.48, 1.62 + Math.sin(t * 16) * 0.05] as [number, number], hB: [-0.48, 1.62 - Math.sin(t * 16) * 0.05] as [number, number]}; w.tu.set({...mix(a, b, clamp((t - up) / 0.25)), mood: t < up ? 'neutral' : t > six + 0.5 ? 'sonrisa' : 'miedo'}, t).at(x - 0.42, fl - 0.2, 0.0, camera, 1.0);
    for (let i = 0; i < 110; i++) {const u = (t * (1.1 + rnd(i) * 0.6) + rnd(i, 1)) % 1; f.set(i, {p: [(rnd(i, 2) - 0.5) * 7, wy + 0.05 + Math.sin(u * Math.PI) * 0.3 * rnd(i, 4), 1.4 - rnd(i, 3) * 6], s: 0.35 + u * 0.9, a: v * 0.7 * Math.sin(Math.PI * u), sy: 0.5});}
    const z = ramp(t, six - 0.3, to + 0.2); aim(camera, [lerp(0.9, 1.5, z), Math.max(1.7, y + lerp(1.6, 1.25, z)), lerp(8.3, 7.2, z)], [0.3, lerp(1.6, y + 0.75, clamp(k * 1.4)), 0], t, 0.02 + v * 0.03);
  }};
};
