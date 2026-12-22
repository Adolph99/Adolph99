// «Se cierra la compuerta detrás de ti.» Desde fuera, las hojas de acero tapan la popa.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, ramp, rnd} from '../engine';
import {Puffs} from '../kit';
import {Stick, stand} from '../stick';
import {S, T, word} from '../timing';
import {Canal, DIA, W, dia} from './_canal';
import {onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.05, 600); dia(scene, [0.45, 0.7, 0.75], 18, [0, 2, -2]); const c = new Canal(scene, {trees: 300}); const tu = new Stick('tu', 1, {ppm: 620}); scene.add(tu.mesh); const foam = new Puffs(scene, 50, {light: '#fff', shade: '#a8d8dc'});
  const {from} = S('S08'), shut = Math.min(T('e4').b - 0.25, word('e4', 'de ti') + 0.05);
  return {scene, camera, look: {...DIA}, update(t) {
    const k = ramp(t, from - 0.1, shut, (x) => x ** 1.5), d = t - shut, hit = d > 0 ? Math.exp(-d * 6) : 0; c.update(t, 0.35 + 0.1 * k);
    aim(camera, [lerp(1.6, 0.5, k), lerp(3.7, 2.7, k), lerp(9.6, 7.4, k)], [0, lerp(2.3, 2.0, k), -1.5], t, 0.015 + hit * 0.12);
    tu.set({...stand(t), turn: 0.1 * Math.sin(t * 6), mood: k > 0.35 ? 'miedo' : 'neutral', hF: [0.3, k > 0.35 ? 1.35 : 0.9], hB: [-0.3, k > 0.35 ? 1.35 : 0.9], look: [Math.sin(t * 7) * 0.8, 0]}, t); onShip(c.ship, tu, [0, 1.72, 6.72], camera, 0.72);
    for (let i = 0; i < 50; i++) {const s = i % 2 ? 1 : -1, u = (t * 1.6 + rnd(i)) % 1; if (i < 26) foam.set(i, {p: [s * (W / 2) * lerp(0.95, 0.1, k) * (0.4 + rnd(i, 1) * 0.6), 0.1, 0.2 + u * 1.2], s: 0.4 + u * 0.8, a: d < 0 ? 0.6 * Math.sin(Math.PI * u) : 0, sy: 0.4}); else foam.set(i, {p: [(rnd(i, 2) - 0.5) * 0.7 * (1 + d * 3), 0.2 + rnd(i, 3) * 3 * clamp(d * 5), 0.4 + d * 1.4], s: 0.4 + d * 1.5, a: d > 0 && d < 0.6 ? 0.7 * (1 - d / 0.6) : 0});}
  }};
};
