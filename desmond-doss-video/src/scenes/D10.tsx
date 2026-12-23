// 32.6–35.6 · «Los hombres trepan. Y la cima estalla.» Contrapicado pegado a la pared; en 34.06 estalla el borde.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp, rnd} from '../engine';
import {Boom, CargoNet, Puffs, Tracers, footH, ground, wallZ} from '../kit';
import {Pose, Stick, climb, front} from '../stick';
import {motes} from './_lib';
import {Debris, cima, punch} from './_cima';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, 0.5625, 0.1, 500);
  const T = 34.06;
  const E = cima(scene, 'mediodia', {seed: 7, key: [0.55, 0.35, 0.75], fillFrom: [3, -2, 8], center: [0, -5, 0], shadowR: 7, lejos: true, clutter: 0.4, rubble: 40, smoke: 1.1, mistA: 0.18});
  ground(scene, 44, 40, 60, footH, '#6a6052', {color2: '#44483c', at: [0, 0, 20.9], rep: 14});
  new CargoNet(scene, -0.6, 7.2, 0.42);
  E.key.intensity = 2.5; E.fill.intensity = 1.8; E.fill.color.set('#7a9cec'); E.back.intensity = 1.4; scene.environmentIntensity = 0.55;
  // [x, altura inicial, fase, traje]  (el primero es el protagonista)
  const M: [number, number, number, 'doss' | 'yanqui' | 'recluta'][] = [[1.35, -6.55, 0, 'doss'], [-0.05, -5.35, 0.4, 'yanqui'], [1.0, -3.0, 0.15, 'recluta'], [-1.6, -6.3, 0.7, 'yanqui'], [-1.3, -3.7, 0.55, 'yanqui'], [-2.8, -4.6, 0.3, 'recluta'], [-1.5, -1.9, 0.85, 'yanqui'], [1.3, -8.9, 0.6, 'recluta']];
  const men = M.map(([, , , o], i) => {const s = new Stick(o, i === 0 ? 1 : 40 + i, {ppm: i === 0 ? 640 : i < 3 ? 380 : 260, box: [-0.8, -0.1, 1.0, 2.15], glow: 0.12}); s.rim = {color: '#ffe2b0', side: -1, k: i === 0 ? 1 : 0.8}; scene.add(s.mesh); return s;});
  const smoke = new Puffs(scene, 110, {light: '#e6d2b0', shade: '#3a3640', order: 6}), fire = new Puffs(scene, 110, {add: true, order: 7}), grit = new Puffs(scene, 90, {light: '#e8d4b0', shade: '#5a5044', order: 6}), ash = new Puffs(scene, 40, {add: true}), pall = new Puffs(scene, 14, {light: '#b8a898', shade: '#20222e', order: 4});
  for (let i = 0; i < 110; i++) {fire.hide(i); smoke.hide(i);}
  const booms = [new Boom(scene, smoke, fire, 0, [-0.9, 0.5, 0.1], T, 1.15), new Boom(scene, smoke, fire, 34, [-3.4, 0.6, -0.2], T + 0.22, 1.35), new Boom(scene, smoke, fire, 68, [0.2, 0.4, -0.3], T + 0.55, 1.0)];
  const deb = [new Debris(scene, 110, T, [-0.8, 0.35, 0.45], {v: 1.9, up: 3.2, spread: 4, size: 0.085, vz: 1.2, seed: 3}), new Debris(scene, 70, T + 0.3, [-1.2, 0.3, 0.2], {v: 1.6, up: 2.4, spread: 5, size: 0.07, vz: 1.4, seed: 8, dt: 0.6})];
  const tr = new Tracers(scene, 12, '#ffd080', 6);
  const look = {...E.P.look, aoRadius: 0.7, focus: 4, focusRange: 1.6, dof: 0.5, flash: 0, exposure: 0.8, bloom: 0.5, contrast: 1.2, sat: 1.05, shadows: '#22385e', highlights: '#ffe2b8', tint: 0.4};
  const V = new THREE.Vector3();
  return {scene, camera, look, update(t) {
    const k = ramp(t, 32.6, 35.7, (x) => x), hit = punch(t, T, 3.2), after = clamp((t - T) / 0.2);
    // los hombres trepan; al estallar se quedan clavados y luego siguen despacio
    const climbed = (tt: number) => 0.52 * (Math.min(tt, T) - 32.6) + 0.14 * Math.max(0, tt - T - 0.55);
    const d = climbed(t);
    camera.fov = 48 - punch(t, T, 6) * 3; camera.updateProjectionMatrix();
    aim(camera, [lerp(4.55, 4.0, k), -7.35 + d * 0.95, lerp(3.75, 3.3, k)], [0.25, lerp(-4.3, -3.6, k) + d * 0.6 + 0.25 * ramp(t, T - 0.2, T + 0.3), 0.18], t, 0.022 + hit * 0.15, -0.05 + hit * 0.035 * Math.sin(t * 34));
    men.forEach((s, i) => {
      const [x, y0, ph, o] = M[i], y = y0 + d * (i === 0 ? 1 : 0.85 + rnd(i, 3) * 0.3);
      const dist = d * (i === 0 ? 1 : 0.9 + rnd(i, 4) * 0.3) + ph * 0.7;
      let z = 0; for (const dy of [0.3, 0.9, 1.6, 2.0]) for (const dx of [-0.2, 0.25]) z = Math.max(z, wallZ(x + dx, Math.min(0, y + dy)));
      const sway = noise1(t * 1.1 + i * 3, 2) * 0.03, c = climb(dist, t + i);
      const duck = after * (1 - ramp(t, T + 1.0, T + 1.5) * 0.45) * (0.8 + rnd(i, 5) * 0.2);
      const p = {...c, lean: c.lean + duck * 0.26, head: lerp(c.head, 0.42, duck), turn: lerp(i === 0 ? 0.4 : 0.6, 0.25, duck), hip: [c.hip[0] + duck * 0.05, c.hip[1] - duck * 0.08] as [number, number], mood: duck > 0.3 ? 'dolor' as const : (i === 0 ? 'foco' as const : i % 2 ? 'serio' as const : 'foco' as const), talk: i === 2 && t > T + 0.25 && t < T + 0.9 ? 0.6 + 0.4 * Math.sin(t * 22) : 0, look: duck > 0.3 ? [-0.3, -0.5] as [number, number] : c.look};
      // los de atrás se ven de espalda, pegados a la red
      const u = (k: number) => Math.sin((dist / 0.7 + k) * 2 * Math.PI) * 0.16;
      const espalda: Pose = {...front(t + i), view: 'espalda', hip: [u(0) * 0.12, 0.84 - duck * 0.1], head: duck * 0.3 + u(0.2) * 0.3, hF: [lerp(0.27, 0.13, duck), lerp(1.64 + u(0), 1.55, duck)], hB: [lerp(-0.27, -0.13, duck), lerp(1.64 + u(0.5), 1.58, duck)], fF: [0.17, 0.28 + u(0.5)], fB: [-0.17, 0.28 + u(0)]};
      const atras = i === 1 || i === 3 || i === 5 || i === 7;
      void o; s.set(atras ? espalda : p, t + i).at(x + sway * 0.3, y, z + (atras ? 0.62 : 0.52), camera, i === 0 ? 1.04 : 1);
    });
    booms.forEach((b) => b.update(t)); deb.forEach((x) => x.update(t));
    // cascada de tierra por la pared y polvo que sale de los pies
    for (let i = 0; i < 90; i++) {
      const after2 = i >= 25, born = after2 ? T + rnd(i, 11) * 0.9 : 0; const age = after2 ? t - born : ((t * 0.7 + rnd(i, 12)) % 1) * 1.4;
      const x = after2 ? (rnd(i, 13) - 0.5) * 6 - 0.4 : M[i % 6][0] + (rnd(i, 13) - 0.5) * 0.4;
      const y = after2 ? 0.2 - age * age * 2.6 - rnd(i, 14) * age : M[i % 6][1] + d + 0.15 - age * 0.9;
      const a = after2 ? (age > 0 ? 0.75 * clamp(age * 8) * clamp(1.5 - age) : 0) : 0.3 * Math.sin(Math.PI * age / 1.4);
      grit.set(i, {p: [x, y, wallZ(x, Math.min(0, y)) + 0.35 + age * 0.3], s: after2 ? 0.35 + age * 0.9 : 0.15 + age * 0.3, a, rot: i + age * 2, sy: after2 ? 1.6 : 1.2, c: i % 3 ? '#8a7860' : '#5c5042'});
    }
    tr.update(t, (i) => [-12 + rnd(i, 3) * 6, 1.2 + rnd(i, 4) * 2, -6], (i) => [6 + rnd(i, 5) * 6, 0.6 + rnd(i, 6) * 3, 2 + rnd(i, 7) * 3], {rate: t > T ? 16 : 5, speed: 38, len: 1.6, w: 0.026});
    E.update(t);
    for (let i = 0; i < 14; i++) {const u = (i / 14 + t * 0.12) % 1; pall.set(i, {p: [-5.5 + u * 1.5 + (rnd(i, 21) - 0.5) * 1.6, -0.4 + u * 6, -2.5 - rnd(i, 22) * 2], s: 1.4 + u * 2.8, a: 0.9 * Math.sin(Math.PI * Math.sqrt(u)), rot: i * 2 + t * 0.3, c: i % 3 ? '#4a4650' : '#2a2830'});}
    motes(ash, t, [-3, -8, 1], [4, 1, 4], '#ffc070', 0.7, 0.03);
    look.flash = hit * 0.08; look.focus = camera.position.distanceTo(V.set(1.35, M[0][1] + d + 1.3, 1.3));
  }};
};
