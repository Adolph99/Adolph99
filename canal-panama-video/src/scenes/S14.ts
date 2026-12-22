// «El agua baja sola del lago, por pura gravedad.» Radiografía del túnel que une el lago con la esclusa.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, ramp, rnd} from '../engine';
import {Puffs} from '../kit';
import {Stick, stand} from '../stick';
import {S, T, word} from '../timing';
import {Canal, DIA, V3, W, dia, mat} from './_canal';
import {drawTube, onShip} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 700); dia(scene, [0.85, 0.7, 0.3], 30, [0, 6, -46]); const c = new Canal(scene, {cut: true, trees: 460}), tu = new Stick('tu', 1, {ppm: 480}); scene.add(tu.mesh);
  const X = W / 2 + 0.3, main: V3[] = [[X, 7.4, -57], [X, 5.4, -56.6], [X, 3.0, -55], [X, 2.3, -52.5], [X, 2.25, -48], [X, 2.25, -42], [X, 2.25, -37.4]]; const ris = [-48, -44.5, -41, -37.5].map((z) => [[X, 2.25, z - 0.05], [X, 3.3, z], [X, 4.7, z]] as V3[]);
  const shell = mat('#5d6a72', 0.7), fl = new THREE.MeshBasicMaterial({color: '#35c8e6'}); scene.add(drawTube(main, 0.78, shell).me, ...ris.map((r) => drawTube(r, 0.5, shell, 20).me)); const f0 = drawTube(main.map(([x, y, z]) => [x + 0.35, y, z] as V3), 0.6, fl), fr = ris.map((r) => drawTube(r.map(([x, y, z]) => [x + 0.35, y, z] as V3), 0.34, fl, 48)); scene.add(f0.me, ...fr.map((r) => r.me));
  const drops = new Puffs(scene, 170, {light: '#ffffff', shade: '#d8fbff', order: 9}); const yl = new THREE.MeshBasicMaterial({color: '#ffd34a'}), chev = Array.from({length: 7}, () => {const m = new THREE.Mesh(new THREE.ConeGeometry(0.34, 0.75, 3), yl); m.scale.x = 0.3; m.renderOrder = 10; scene.add(m); return m;});
  const {from, to} = S('S14'), so = word('b3', 'baja') - 0.1, end = T('b4').b + 0.25;
  return {scene, camera, look: {...DIA}, update(t) {
    const p = lerp(2.46, 2.85, ramp(t, so + 0.55, end, (x) => x)), s = c.update(t, p), a = ramp(t, so, so + 0.6, (x) => x); f0.set(a); fr.forEach((r, i) => r.set(ramp(t, so + 0.42 + i * 0.07, so + 0.62 + i * 0.07, (x) => x)));
    for (let i = 0; i < 170; i++) {if (i < 110) {const u = (t * 0.75 + i / 110) % 1, on = u < a && t < end ? 1 : 0, q = f0.curve.getPointAt(u); drops.set(i, {p: [q.x + 0.62, q.y + (rnd(i) - 0.5) * 0.75, q.z], s: 0.2 + rnd(i, 1) * 0.3, a: on * 0.75});} else {const r = i % 4, u = (t * 1.5 + rnd(i, 2)) % 1, on = t > so + 0.6 && t < end ? 1 : 0; drops.set(i, {p: [X + 0.3, lerp(4.6, Math.min(s.y, 8.5), u), ris[r][0][2] + (rnd(i, 3) - 0.5) * (0.4 + u * 2)], s: 0.3 + u * 0.9, a: on * 0.8 * (1 - u)});}}
    chev.forEach((m, i) => {const u = ((t * 0.4 + i / 7) % 1) * 0.92 + 0.02, q = f0.curve.getPointAt(u), d = f0.curve.getTangentAt(u); m.position.set(q.x + 1.05, q.y, q.z); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); m.visible = u < a && t < end + 0.2;});
    const k = ramp(t, from - 0.1, to + 0.1); aim(camera, [lerp(30, 34, k), lerp(11, 9, k), lerp(-58, -50, k)], [0, lerp(7.6, 6.4, k), lerp(-54, -47, k)], t, 0.015); tu.set({...stand(t), turn: 0.4, mood: 'asombro', look: [0.3, -1], hF: [0.34, 1.1], hB: [-0.3, 1.1]}, t); onShip(c.ship, tu, [0, 2.0, -6.2], camera, 0.85); void clamp;
  }};
};
