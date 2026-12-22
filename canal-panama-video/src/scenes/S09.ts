// «Empieza a entrar agua y tú vas subiendo.» Corte lateral de la cámara llenándose.
import * as THREE from 'three';
import {Built, aim, lerp, ramp, rnd} from '../engine';
import {Puffs} from '../kit';
import {Stick, stand, mix} from '../stick';
import {S, T, word} from '../timing';
import {Canal, DIA, H, L, W, D, cyl, dia, mat} from './_canal';
import {onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 600); dia(scene, [0.85, 0.7, 0.35], 26, [0, 3, -8]); const c = new Canal(scene, {cut: true, trees: 300}); const tu = new Stick('tu', 1, {ppm: 620}); scene.add(tu.mesh); const jet = new Puffs(scene, 120, {light: '#ffffff', shade: '#8fdfe8', order: 7});
  const yl = new THREE.MeshBasicMaterial({color: '#ffd34a'}), arr = [0, 1, 2].map(() => {const g = new THREE.Group(), a = cyl(0.13, 0.13, 1.1, yl), b = new THREE.Mesh(new THREE.ConeGeometry(0.36, 0.62, 18), yl); b.position.y = 0.8; g.add(a, b); scene.add(g); return g;}); void mat;
  const {from, to} = S('S09'), ag = word('e5', 'entrar') - 0.1, su = word('e6', 'subiendo');
  return {scene, camera, look: {...DIA}, update(t) {
    const p = lerp(0.46, 0.85, ramp(t, ag, to + 0.1, (x) => x)), s = c.update(t, p), k = ramp(t, from, T('e6').b);
    aim(camera, [lerp(27, 21, k), s.y + lerp(5, 3.6, k), s.z - lerp(7, 11, k)], [0, s.y + lerp(0.5, 1.4, k), s.z - lerp(3.2, 4.6, k)], t, 0.015);
    const u2 = ramp(t, su - 0.15, su + 0.2), w = Math.sin(t * 10) * 0.05; tu.set({...mix({...stand(t), look: [0.4, -1], turn: 0.7, hF: [0.3, 0.95], hB: [-0.2, 0.85]}, {...stand(t), turn: 0.25, hF: [0.42, 1.72 + w], hB: [-0.42, 1.72 - w]}, u2), mood: t < su - 0.15 ? 'asombro' : 'sonrisa'}, t); onShip(c.ship, tu, [0, 2.0, -6.2], camera, 0.7);
    for (let i = 0; i < 120; i++) {const q = i % 6, u = (t * (1.3 + rnd(i) * 0.6) + rnd(i, 1)) % 1, z = -2.2 - q * 2.5, top = s.y; jet.set(i, {p: [W / 2 - 0.1 + 0.15, lerp(-D + 0.05, Math.min(top - 0.1, -D + 2.4), u), z + (rnd(i, 2) - 0.5) * (0.3 + u * 1.7)], s: 0.25 + u * 0.75, a: s.boil[0] > 0.02 ? 0.75 * (1 - u) : 0});}
    arr.forEach((a, i) => {const u = ((t * 0.9 + i / 3) % 1), on = ramp(t, ag + 0.2, ag + 0.5); a.position.set(W / 2 + 0.3, s.y - 2.0 + u * 2.4, s.z - 3.2 + (i - 1) * 2.6); a.scale.setScalar(Math.max(0.001, on * Math.sin(Math.PI * u) * 1.25));}); void H; void L;
  }};
};
