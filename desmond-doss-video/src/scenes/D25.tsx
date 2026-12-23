// 103.8–107.55 · «Octubre de 1945. La Casa Blanca.» Grúa sobre el jardín de otoño; él, de espaldas, avanza hacia el pórtico.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, ramp, rnd} from '../engine';
import {Puffs} from '../kit';
import {Pose, Stick, front, frontGo, stand} from '../stick';
import {car, casaBlanca} from './_casablanca';
import {Birds, fill, motes} from './_lib';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  const wh = casaBlanca(scene); fill(scene, [4, 3, 6], '#a8c0ff', 0.5);
  for (const [x, z, ry] of [[-3.45, -7.4, -Math.PI / 2 + 0.07], [3.5, -8.6, Math.PI / 2 - 0.05], [-4.4, -23.0, 0.04], [4.6, -23.4, Math.PI - 0.05]]) {const c = car(); c.position.set(x, 0, z); c.rotation.y = ry; scene.add(c);}
  const doss = new Stick('dossGala', 1, {ppm: 620}); doss.rim = {color: '#ffdca0', side: -1, k: 0.95}; scene.add(doss.mesh);
  // formación a ambos lados del camino: unas pocas láminas repetidas
  const kinds = [0, 1, 2, 3].map((i) => new Stick('dossGala', 40 + i, {ppm: 170, glow: 0.18}));
  const civ = [0, 1].map((i) => new Stick('presidente', 50 + i, {ppm: 170, glow: 0.18}));
  const guard = [0, 1].map((i) => new Stick('dossGala', 60 + i, {ppm: 170, glow: 0.18}));
  const clone = (s: Stick, x: number, z: number, k = 1) => {const m = s.mesh.clone(); m.position.set(x, 0, z); m.scale.setScalar(k); scene.add(m); return m;};
  const crowd: THREE.Mesh[] = [];
  for (let i = 0; i < 6; i++) for (const side of [-1, 1]) for (let r = 0; r < 2; r++) crowd.push(clone(side < 0 ? kinds[(i + r) % 2] : kinds[2 + ((i + r) % 2)], side * (2.35 + r * 0.75), -11 - i * 1.55 - r * 0.6, 0.98 + rnd(i * 7 + r, side + 2) * 0.06));
  for (let i = 0; i < 18; i++) crowd.push(clone(civ[i % 2], (i % 2 ? 1 : -1) * (3.1 + rnd(i, 3) * 4.5), -20.2 - rnd(i, 4) * 1.6, 0.95 + rnd(i, 5) * 0.1));
  for (const s of [-1, 1]) {crowd.push(clone(guard[0], s * 1.45, -26.0), clone(guard[0], s * 2.5, -26.0));}
  const birds = new Birds(scene, 10, [-9, 13, -34], 8, 0.7, '#3a3a48'), air = new Puffs(scene, 40, {add: true});
  const look = {exposure: 0.9, sun: wh.sunPos, shafts: 0.1, shaftColor: '#ffdca0', bloom: 0.3, aoRadius: 0.7, focus: 7, focusRange: 6, dof: 0.35, sat: 1.06, contrast: 1.1, shadows: '#34508c', highlights: '#ffe4b8', tint: 0.3, vignette: 0.5};
  return {scene, camera, look, update(t) {
    wh.update(t); birds.update(t, 1.2, 103.8);
    const e = easeOut(ramp(t, 103.8, 107.4, (x) => x));
    const d = (t - 103.8) * 0.66, z = -1.0 - d;
    aim(camera, [lerp(1.6, 0.05, e), lerp(5.8, 2.35, e), lerp(9.5, 4.5, e)], [0, lerp(3.55, 3.85, e), -20], t, 0.008);
    look.focus = lerp(12, 8, e); look.focusRange = lerp(8, 5, e);
    doss.set({...frontGo(d, t), view: 'espalda'}, t).at(0, 0, z, camera);
    // en posición de firmes, mirando al camino; saludan cuando él se acerca
    kinds.forEach((s, i) => {const left = i < 2, sal = ramp(t, 105.2 + i * 0.3, 105.55 + i * 0.3); const p: Pose = {...stand(t, i * 3), face: left ? 1 : -1, turn: 0.72, fF: [0.09, 0], fB: [-0.09, 0], hF: [lerp(0.1, 0.2, sal), lerp(0.8, 1.62, sal)], hB: [-0.1, 0.8], helmet: true, mood: 'neutral', look: [0.7, 0], head: (i % 2) * 0.03}; s.set(p, t);});
    civ.forEach((s, i) => s.set({...front(t, i * 5), mood: 'sonrisa', hF: i ? [0.16, 1.2 + Math.sin(t * 11) * 0.02] : [0.27, 0.8], hB: i ? [-0.02 - Math.max(0, Math.sin(t * 11)) * 0.12, 1.2] : [-0.27, 0.8]}, t));
    guard.forEach((s, i) => s.set({...front(t, i), mood: 'neutral', fF: [0.08, 0], fB: [-0.08, 0]}, t));
    for (const m of crowd) m.rotation.y = Math.atan2(camera.position.x - m.position.x, camera.position.z - m.position.z);
    motes(air, t, [-3, 0.2, -10], [3, 4, 2], '#ffe0a0', 0.35, 0.025);

  }};
};
