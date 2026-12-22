// «Tres escalones y ya estás arriba.» Corte completo con los escalones numerados.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp} from '../engine';
import {Stick, stand} from '../stick';
import {S, T, word} from '../timing';
import {Canal, DIA, D, H, L, LAKE, W, dia, zc} from './_canal';
import {Birds, label, onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(44, 0.5625, 0.1, 700); dia(scene, [0.85, 0.75, 0.25], 40, [0, 4, -26]); (scene.fog as THREE.FogExp2).density = 0.0018; const c = new Canal(scene, {cut: true, trees: 520}), tu = new Stick('tu', 1, {ppm: 420}), birds = new Birds(scene, 9, [-12, 19, -24], 18, 1); scene.add(tu.mesh);
  const nums = [1, 2, 3].map((n, k) => {const l = label(String(n), 5, '#ffd34a', {stroke: 'rgba(40,30,15,.85)'}); l.rotation.y = Math.PI / 2; l.position.set(W / 2 + 0.35, H * k - D - 3.1, zc(k)); scene.add(l); return l;}); const {from, to} = S('S12'), a = T('e10').a, st = (word('e10', 'escalones') - a) * 0.95, arr = word('e10', 'arriba');
  return {scene, camera, look: {...DIA}, update(t) {
    birds.update(t, 2); const p = t < arr - 0.45 ? lerp(1.95, 2.86, ramp(t, from, arr - 0.45, (x) => x)) : lerp(2.86, 3.32, ramp(t, arr - 0.45, to + 0.1, (x) => 1 - (1 - x) ** 1.6)); c.update(t, p);
    nums.forEach((n, k) => {const u = clamp((t - a - k * Math.max(0.2, st * 0.55)) / 0.35), e = easeOut(u); n.scale.setScalar(Math.max(0.001, e * (1 + 0.5 * Math.sin(Math.PI * u))));});
    const k = ramp(t, from - 0.1, to + 0.2); aim(camera, [lerp(46, 48, k), lerp(22, 26, k), lerp(37, 26, k)], [0, lerp(-4.5, -2.5, k), lerp(-23, -30, k)], t, 0.02); tu.set({...stand(t), turn: 0.3, mood: 'sonrisa', hF: [0.4, 1.72 + Math.sin(t * 12) * 0.06], hB: [-0.4, 1.72]}, t); onShip(c.ship, tu, [0, 2.0, -6.2], camera, 0.95); void L; void LAKE;
  }};
};
