// 46.4–50.65 · «Corre hacia el humo. Encuentra a un herido. Lo arrastra hasta el borde.» Tres planos de perfil: carrera, de rodillas, arrastre.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Boom, Puffs, Tracers, sandbags, stump, topH} from '../kit';
import {Pose, Stick, V2, drag, dragged, lie, mix, run, treat, wrapped} from '../stick';
import {motes} from './_lib';
import {Debris, caja, cima, crestaX, punch} from './_cima';

const A = 46.4, B = 48.2, C = 49.2, Z0 = -2.9, ZK = -9.0;
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 500);
  const E = cima(scene, 'tarde', {seed: 29, w: 56, sunDir: [-0.9, 0.14, -0.42], key: [0.75, 0.42, 0.25], fillFrom: [3, 2, 8], center: [0, 0, -7], shadowR: 9, wall: false, clutter: 0.9, smoke: 0.9, mistA: 0.16, clear: (x, z) => x > -2.2 && x < 7 && z > -13.5});
  E.key.intensity = 2.2; E.fill.intensity = 2.5; E.fill.color.set('#5a86ff'); E.back.intensity = 2.0; scene.environmentIntensity = 0.45;
  crestaX(scene, -32, 160, 1, 5, '#2c2a44', 4); crestaX(scene, -75, 260, 4, 11, '#5c4a5c', 9);
  // primeros términos entre la cámara y su carrera
  for (const [x, z, h] of [[2.3, -4.9, 0.6], [2.7, -7.2, 0.5], [2.1, -11.4, 1.2], [2.6, -2.2, 0.8]]) {const s = stump(h, z); s.position.set(x, topH(x, z) - 0.15, z); scene.add(s);}
  for (const [x, z, n] of [[2.2, -6.0, 1], [-2.0, -10.6, 3], [-2.4, -5.4, 2], [2.0, -10.2, 1]]) {const s = sandbags(1.5, n, '#8e7c58', -z); s.position.set(x, topH(x, z) - 0.1, z); s.rotation.y = Math.PI / 2 + 0.2; scene.add(s);}
  for (const [x, z] of [[-1.6, -7.4], [1.9, -8.5]]) {const c = caja(); c.position.set(x, topH(x, z) - 0.05, z); c.rotation.y = x; scene.add(c);}
  const doss = new Stick('doss', 1, {ppm: 620, box: [-1.1, -0.2, 1.2, 2.15], glow: 0.1}); doss.rim = {color: '#ffcf88', side: 1, k: 1}; scene.add(doss.mesh);
  const man = new Stick('yanqui', 21, {ppm: 520, box: [-1.15, -0.25, 1.25, 1.75], glow: 0.14}); man.rim = {color: '#ffcf88', side: 1, k: 1}; scene.add(man.mesh);
  const others: [number, number][] = [[-2.6, -6.4], [-3.4, -9.4], [-2.2, -12.3]];
  const os = others.map((_, i) => {const s = new Stick(i % 2 ? 'recluta' : 'yanqui', 80 + i, {ppm: 240, box: [-1.15, -0.25, 1.25, 1.75], glow: 0.12}); s.rim = {color: '#ffc880', side: 1, k: 0.9}; scene.add(s.mesh); return s;});
  const smoke = new Puffs(scene, 70, {light: '#d0a488', shade: '#1c2038', order: 4}), fx = new Puffs(scene, 70, {light: '#e8c0a0', shade: '#343048', order: 6}), fire = new Puffs(scene, 70, {add: true, order: 7}), dust = new Puffs(scene, 60, {light: '#d0b4a0', shade: '#484258', order: 6}), ash = new Puffs(scene, 50, {add: true});
  for (let i = 0; i < 70; i++) {fx.hide(i); fire.hide(i);}
  const booms = [new Boom(scene, fx, fire, 0, [-7, 0, -8.5], 46.9, 1.15), new Boom(scene, fx, fire, 34, [-6, 0, -11], 49.75, 1.1)];
  const deb = [new Debris(scene, 50, 46.9, [-7, 0.2, -8.5], {v: 3, up: 6, size: 0.11}), new Debris(scene, 50, 49.75, [-6, 0.2, -11], {v: 3, up: 6, size: 0.11, seed: 6})];
  const tr = new Tracers(scene, 18, '#ffd080', 6);
  const look = {...E.P.look, sun: E.sunPos, shafts: 0.22, aoRadius: 0.8, focus: 5, focusRange: 1.2, dof: 0.75, exposure: 0.9, bloom: 0.4, threshold: 1.25, contrast: 1.18, shadows: '#1a3680', highlights: '#ffdab0', tint: 0.45};
  // impactos de bala: [instante, x, z]
  const hits: [number, number, number][] = [[47.2, 0.7, -5.2], [47.65, 0.5, -7.1], [48.55, 0.8, -10.3], [49.45, 0.7, -9.9], [49.72, 0.9, -8.0], [49.95, -0.5, -9.6], [50.2, 0.6, -9.2], [50.4, 0.5, -7.3]];
  const V = new THREE.Vector3();
  return {scene, camera, look, update(t) {
    const phase = t < B ? 0 : t < C ? 1 : 2;
    // recorrido del protagonista
    const zr = lerp(Z0, ZK + 0.25, clamp((t - A) / (B - A)));
    const dg = Math.max(0, t - C) * 0.78 + ramp(t, C, C + 0.3) * 0.06;
    const hz = phase === 0 ? zr : phase === 1 ? lerp(ZK + 0.25, ZK, ramp(t, B, B + 0.3)) : ZK + dg;
    const hy = topH(0, hz), shake = punch(t, 46.9, 4) + punch(t, 49.75, 4);
    camera.fov = phase === 1 ? 40 - ramp(t, B, C) * 3 : 42; camera.updateProjectionMatrix();
    if (phase === 0) aim(camera, [4.9, hy + 1.15, hz - 0.1], [0, hy + 0.95, hz - 0.45], t, 0.035 + shake * 0.1 + Math.abs(Math.sin(t * 9)) * 0.012, noise1(t * 2, 5) * 0.012);
    else if (phase === 1) {const k = ramp(t, B, C, (x) => x); aim(camera, [lerp(4.4, 3.9, k), 1.25, lerp(-8.9, -9.2, k)], [0, lerp(0.62, 0.55, k), -9.5], t, 0.016);}
    else aim(camera, [lerp(4.6, 4.9, ramp(t, C, 50.7)), 1.2, hz - 0.2], [0, 0.72, hz - 0.45], t, 0.03 + shake * 0.12, noise1(t * 2.5, 9) * 0.015);
    // protagonista
    let p: Pose;
    const d = Z0 - zr, r = run(d, t), a = Math.sin(((d * 0.42) / 1.05) * 2 * Math.PI);
    const corre: Pose = {...r, view: 'perfil', turn: 0.85, mood: 'foco', lean: 0.38, hF: [0.24 - a * 0.36, 1.05 - a * 0.16], hB: [0.2 + a * 0.36, 1.05 + a * 0.14]};
    const cura: Pose = {...treat(t), view: 'tres', turn: 0.62, hF: [0.42, 0.47 + Math.sin(t * 6) * 0.015], hB: [0.5, 0.33], mood: 'foco', talk: t > 48.5 && t < 49.1 ? Math.max(0, Math.sin(t * 17)) * 0.6 : 0, look: [0.4, -0.6]};
    if (phase === 0) p = corre;
    else if (phase === 1) p = mix(corre, cura, ramp(t, B, B + 0.28));
    else {const g = drag(dg, t); p = mix(cura, {...g, view: 'tres', turn: 0.6, mood: 'dolor', look: [0.3, -0.3]}, ramp(t, C, C + 0.22));}
    doss.set(p, t).at(0, hy, hz, camera, 1.05);
    // el herido: espera, se agarra a su brazo y es arrastrado
    const mz = phase === 2 ? hz - lerp(1.2, 0.98, ramp(t, C, C + 0.25)) : ZK - 1.2, br = Math.sin(t * 2.6) * 0.015;
    let m: Pose;
    if (phase < 2) {
      const grab = ramp(t, B + 0.18, B + 0.4), wave = (1 - grab) * ramp(t, 47.0, 47.6);
      m = {...lie(t), roll: -1.45 + br + grab * 0.14, turn: 0.3, hF: [lerp(lerp(0.2, 0.5 + Math.sin(t * 5) * 0.06, wave), 0.23, grab), lerp(lerp(0.5, 0.72, wave), 0.98, grab)], hB: [0.14, 0.42 + br], head: -0.1 * grab, mood: grab > 0.5 ? 'miedo' : 'dolor', talk: Math.max(0, Math.sin(t * 5.3)) * 0.5, look: [-0.5, 0.3], front: wrapped('pierna'), helmet: false};
    } else {const q = dragged(t); m = {...q, turn: 0.3, mood: 'dolor', talk: Math.max(0, Math.sin(t * 4)) * 0.4, front: wrapped('pierna'), helmet: false, hip: q.hip as V2};}
    man.set(m, t).at(phase < 2 ? 0.3 : lerp(0.3, 0.1, ramp(t, C, C + 0.25)), topH(0, mz) + 0.07, mz, camera, 1.05);
    os.forEach((s, i) => {const [x, z] = others[i], w = Math.sin(t * 3 + i * 2); s.set({...lie(t, true, i * 2), roll: -1.0 - w * 0.04, fF: [0.4, -0.52], fB: [0.3, -0.5], hF: i === 1 ? [0.45, 0.8 + w * 0.06] : [0.2, 0.45 + w * 0.03], mood: i ? 'dolor' : 'miedo', talk: Math.max(0, w) * 0.4, turn: 0.3, front: wrapped(i % 2 ? 'brazo' : 'cabeza'), helmet: i === 2}, t + i).at(x, topH(x, z) + 0.02, z, camera);});
    // polvo: pisadas, derrape, surco del arrastre e impactos
    for (let i = 0; i < 24; i++) {
      const born = Math.floor(t * 12 - i) / 12, age = t - born; let z: number, a2 = 0;
      if (born >= C) {z = ZK + (born - C) * 0.78 - (i % 2 ? 1.75 : 0.15); a2 = 0.45;} else {z = lerp(Z0, ZK + 0.25, clamp((born - A) / (B - A))) + 0.2; a2 = born < B && born > A ? 0.55 : born >= B && born < B + 0.2 ? 0.8 : 0;}
      dust.set(i, {p: [0.05 + (rnd(Math.round(born * 12), 2) - 0.5) * 0.3, topH(0, z) + 0.08 + age * 0.3, z], s: 0.22 + age * 0.8, a: a2 * clamp(1 - age / 1.5) * clamp(age * 8), rot: i + age, c: '#a89084'});
    }
    hits.forEach(([t0, x, z], h) => {const age = t - t0; for (let k = 0; k < 4; k++) {const i = 24 + h * 4 + k; dust.set(i, {p: [x + (rnd(k, h) - 0.5) * 0.2 * (1 + age * 5), topH(x, z) + 0.06 + (0.15 + k * 0.12) * (1 - Math.exp(-age * 9)), z + (rnd(k, h + 3) - 0.5) * 0.2], s: 0.12 + age * 0.9 + k * 0.03, a: age >= 0 && age < 0.55 ? 0.9 * (1 - age / 0.55) : 0, sy: 1.6, rot: k, c: '#c0a890'});}});
    booms.forEach((x) => x.update(t)); booms.forEach((x) => (x.light.intensity *= 0.5)); deb.forEach((x) => x.update(t));
    // muro de humo hacia donde corre
    for (let i = 0; i < 70; i++) {const c = i % 5, u = ((i / 70) * 5 + t * 0.09 + c * 0.23) % 1; const [bx, bz, sz] = [[-1.5, -15, 2.6], [-6, -14, 3.6], [1, -18, 3.4], [-10, -9, 4], [-9, -3, 3]][c]; smoke.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 1.8, 0.1 + u * sz * 2, bz + (rnd(i, 4) - 0.5) * 1.5 + u], s: sz * (0.5 + u), a: 0.8 * Math.sin(Math.PI * Math.pow(u, 0.6)), rot: i * 1.7 + t * 0.25, c: i % 3 ? '#4e4048' : '#2e2836'});}
    tr.update(t, (i) => [-6 + rnd(i, 3) * 6, 0.9 + rnd(i, 4) * 1.6, -26], (i) => [-5 + rnd(i, 5) * 3, 1.3 + rnd(i, 6) * 2.4, 4], {rate: phase === 1 ? 6 : 14, speed: 36, len: 1.4, w: 0.016});
    E.update(t);
    motes(ash, t, [-2, 0, hz - 3], [3, 3, hz + 2], '#ffb060', 0.8, 0.022);
    look.focus = camera.position.distanceTo(V.set(0, 0.9, hz - 0.3)); look.focusRange = phase === 1 ? 1.0 : 1.3;
  }};
};
void smooth;
