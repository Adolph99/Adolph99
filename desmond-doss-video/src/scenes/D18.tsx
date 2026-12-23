// 60.8–69.1 · CLÍMAX «Y vuelve. Uno más. Las balas silban. Uno más. Cae el sol. Uno más.» Montaje de seis planos.
import * as THREE from 'three';
import {Built, Look, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Boom, CargoNet, Puffs, Rope, Tracers, fog, point, sky, stump, topH, wallZ, wire} from '../kit';
import {Pose, Stick, V2, belay, drag, dragged, front, frontGo, lie, mix, run, wrapped} from '../stick';
import {halo, motes} from './_lib';
import {Debris, cima, cresta, muslos, punch, rodillas} from './_cima';

const T2 = 62.15, T3 = 63.45, T4 = 64.98, T5 = 66.3, T6 = 67.86;
type Shot = {scene: THREE.Scene; look: Partial<Look>; update: (t: number, camera: THREE.PerspectiveCamera) => void};
const V = new THREE.Vector3();
const fov = (c: THREE.PerspectiveCamera, base: number, t: number, a: number) => {c.fov = base * (1 - 0.09 * punch(t, a, 7)); c.updateProjectionMatrix();};

// ---------- planos 1–4: la tarde en la cima ----------
const tarde = (): Shot => {
  const scene = new THREE.Scene();
  const E = cima(scene, 'tarde', {seed: 41, w: 56, sunDir: [-0.26, 0.14, -0.955], key: [0.6, 0.45, 0.65], fillFrom: [-7, 2.5, 3], center: [0, 0, -4], shadowR: 9, valle: true, clutter: 0.9, smoke: 1, mistA: 0.17, clear: (x, z) => x > -2.4 && x < 6.5 && z > -12});
  new CargoNet(scene, 3.2, 4.5);
  scene.traverse((o) => {const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m && m.normalMap && m.normalScale) m.normalScale.multiplyScalar(0.4);});
  E.key.intensity = 2.2; E.fill.intensity = 2.5; E.fill.color.set('#5a86ff'); E.back.intensity = 2.0; scene.environmentIntensity = 0.45;
  for (const [x, z, h] of [[-2.0, -3.0, 1.0], [-3.6, -5.6, 1.7], [-2.6, -8.2, 2.3], [2.8, -10.5, 2.0]]) {const s = stump(h, z); s.position.set(x, topH(x, z) - 0.12, z); scene.add(s);}
  const mk = (o: ConstructorParameters<typeof Stick>[0], seed: number, ppm: number, box: [number, number, number, number] = [-1.15, -0.25, 1.25, 2.15]) => {const s = new Stick(o, seed, {ppm, box, glow: 0.11}); s.rim = {color: '#ffcf88', side: -1, k: 1}; scene.add(s.mesh); return s;};
  const doss = mk('doss', 1, 640), man = mk('yanqui', 22, 480), man2 = mk('recluta', 23, 460), man4 = mk('yanqui', 25, 520);
  const waits = [0, 1, 2].map((i) => mk(i % 2 ? 'recluta' : 'yanqui', 95 + i, 240));
  const smoke = new Puffs(scene, 66, {light: '#d0a488', shade: '#1c2038', order: 4}), fx = new Puffs(scene, 102, {light: '#e8c0a0', shade: '#343048', order: 6}), fire = new Puffs(scene, 102, {add: true, order: 7}), dust = new Puffs(scene, 70, {light: '#d8bca8', shade: '#484258', order: 6}), ash = new Puffs(scene, 60, {add: true});
  for (let i = 0; i < 102; i++) {fx.hide(i); fire.hide(i);}
  const booms = [new Boom(scene, fx, fire, 0, [-3.4, 0, -10], 61.35, 0.95), new Boom(scene, fx, fire, 34, [-9, 0, -8.5], 62.22, 0.8), new Boom(scene, fx, fire, 68, [2.6, 0, -9.5], 63.95, 0.9)];
  const deb = [new Debris(scene, 50, 61.35, [-3.4, 0.2, -10], {v: 3, up: 6, size: 0.1}), new Debris(scene, 70, 62.22, [-7, 0.2, -7.6], {v: 3.4, up: 7, size: 0.12, seed: 4}), new Debris(scene, 60, 63.95, [1.6, 0.1, -7], {v: 3, up: 4.5, size: 0.07, seed: 7})];
  const tr = new Tracers(scene, 22, '#ffd27a', 7);
  const rope = new Rope(scene, 30, 0.028, '#ffe2a8'), tail = new Rope(scene, 22, 0.025, '#ffe2a8');
  const look: Partial<Look> = {...E.P.look, sun: E.sunPos, shafts: 0.28, aoRadius: 0.8, focus: 5, focusRange: 1.4, dof: 0.65, exposure: 0.9, bloom: 0.42, threshold: 1.25, contrast: 1.18, shadows: '#1a3680', highlights: '#ffdab0', tint: 0.45, flash: 0, vignette: 0.62};
  look.exposure = 0.84;
  scene.children.forEach((o) => {const p = o.position; if (p.x > 2 && p.x < 5 && p.z > -9 && p.z < -4 && p.y < 0.8 && p.y > -0.5 && !(o as THREE.Light).isLight && (o.type === 'Mesh' || o.type === 'Group')) o.visible = false;});
  const all = [man, man2, man4, ...waits];
  const sol = point(scene, [-2.5, 0.6, 2.6], '#ffb060', 0, 12);
  return {scene, look, update(t, camera) {
    all.forEach((s) => (s.mesh.visible = false));
    sol.intensity = t >= T4 ? 22 : t >= T3 ? 9 : 0; if (t >= T4) sol.position.set(-2.5, 0.6, 2.6); else sol.position.set(-1.8, 0.9, -3.2);
    const shot = t < T2 ? 1 : t < T3 ? 2 : t < T4 ? 3 : 4;
    rope.set(() => [0, -50, 0]); tail.set(() => [0, -50, 0]);
    look.exposure = shot === 1 ? 0.76 : 0.84;
    let flash = 0; for (let i = 0; i < 70; i++) dust.hide(i);
    if (shot === 1) {
      // 1) se pone en pie y corre hacia el humo, de ESPALDA
      const u = Math.max(0, t - 61.12), d = u * u < 0.09 ? (u * u) / 0.6 * 3.9 : 0.58 + (u - 0.3) * 3.9, z = -1.2 - d;
      fov(camera, 44, t, 61.06);
      aim(camera, [lerp(0.55, 0.3, ramp(t, 60.8, T2)), lerp(1.15, 1.45, ramp(t, 60.8, T2)), 2.55 - d * 0.42], [0, 1.05, z - 1.2], t, 0.02 + punch(t, 61.35, 4) * 0.1, noise1(t * 2, 1) * 0.012);
      const up = ramp(t, 60.86, 61.12);
      const rodilla: Pose = {...front(t), view: 'espalda', hip: [0, 0.45], head: 0.28, hF: [0.14, 0.82], hB: [-0.14, 0.82], fF: [0.2, 0.05], fB: [-0.2, 0.05]};
      const pie: Pose = {...front(t), view: 'espalda'};
      const g = frontGo(d * 0.62, t, 0.3), ph = ((d * 0.62) / 0.95) * 2 * Math.PI, a = Math.sin(ph);
      const corre: Pose = {...g, view: 'espalda', hip: [a * 0.05, 0.74 + Math.abs(Math.cos(ph)) * 0.11], lean: a * 0.1, hF: [0.42 - Math.max(0, -a) * 0.14, 1.0 + Math.max(0, -a) * 0.36 - Math.max(0, a) * 0.16], hB: [-0.42 + Math.max(0, a) * 0.14, 1.0 + Math.max(0, a) * 0.36 - Math.max(0, -a) * 0.16], fF: [0.12, Math.max(0, a) * 0.6], fB: [-0.12, Math.max(0, -a) * 0.6], mood: 'foco'};
      const alza = {...mix(rodilla, pie, up), view: 'espalda' as const, front: up < 0.6 ? rodillas(1 - up) : undefined};
      doss.set(mix(alza, corre, ramp(t, 61.1, 61.28)), t).at(0, topH(0, z), z, camera, 1.05);
      waits.forEach((s, i) => {s.mesh.visible = true; const [x, zz] = [[-1.5, -5.4], [1.7, -7.6], [-0.9, -10.6]][i], w = Math.sin(t * 3 + i * 2); s.set({...lie(t, true, i * 2), face: i === 1 ? -1 : 1, roll: -0.95 - w * 0.05, fF: [0.42, -0.51], fB: [0.31, -0.51], hF: [0.46 + w * 0.06, 0.86], mood: i ? 'dolor' : 'miedo', talk: Math.max(0, w) * 0.5, turn: 0.25, front: wrapped(i % 2 ? 'brazo' : 'cabeza'), helmet: i === 2}, t + i).at(x, topH(x, zz) + 0.03, zz, camera);});
      for (let i = 0; i < 24; i++) {const born = Math.floor(t * 12 - i) / 12, age = t - born, du = Math.max(0, born - 61.12), dz = du < 0.3 ? du * du * 6.5 : 0.58 + (du - 0.3) * 3.9; dust.set(i, {p: [(i % 2 ? 0.2 : -0.2), 0.1 + age * 0.4, -1.1 - dz], s: 0.25 + age * 1.1, a: born > 61.12 ? 0.6 * clamp(1 - age / 1.2) * clamp(age * 8) : 0, rot: i + age, c: '#a89084'});}
      tr.update(t, (i) => [(rnd(i, 3) - 0.5) * 14, 0.8 + rnd(i, 4) * 1.6, -24], (i) => [(i % 2 ? 1 : -1) * (1.2 + rnd(i, 5) * 2), 0.6 + rnd(i, 6) * 2.4, 6], {rate: 12, speed: 40, len: 1.6, w: 0.018});
      look.focus = camera.position.distanceTo(V.set(0, 1, z)); look.focusRange = 1.6; look.dof = 0.55;
    } else if (shot === 2) {
      // 2) «uno más»: de PERFIL, arrastrando a un herido
      const d = 0.35 + (t - T2) * 1.05, hz = -7 + d;
      fov(camera, 44, t, 62.21);
      aim(camera, [lerp(4.5, 4.2, ramp(t, T2, T3)), 0.95, hz - 0.15], [0, 1.16, hz - 0.45], t, 0.03 + punch(t, 62.22, 4) * 0.13, 0.02 + noise1(t * 2.5, 9) * 0.014);
      const g = drag(d, t), k = Math.sin(d * 0.95 * 4 * Math.PI);
      doss.set({...g, view: 'tres', turn: 0.6, mood: 'dolor', talk: Math.max(0, Math.sin(t * 11)) * 0.4, look: [0.3, -0.2], head: 0.05 - k * 0.08}, t).at(0, topH(0, hz), hz, camera, 1.05);
      man.mesh.visible = true; const q = dragged(t); man.set({...q, turn: 0.3, mood: 'dolor', talk: Math.max(0, Math.sin(t * 5)) * 0.4, front: wrapped('cabeza'), helmet: false, hip: q.hip as V2}, t).at(0.1, topH(0, hz - 0.98) + 0.07, hz - 0.98, camera, 1.05);
      for (let i = 0; i < 30; i++) {const born = Math.floor(t * 14 - i) / 14, age = t - born, z = -7 + 0.35 + (born - T2) * 1.05 - (i % 2 ? 1.75 : 0.2); dust.set(i, {p: [0.15, topH(0, z) + 0.1 + age * 0.3, z], s: 0.25 + age * 0.9, a: born > T2 - 0.4 ? 0.55 * clamp(1 - age / 1.4) * clamp(age * 8) : 0, rot: i + age, c: '#a89084'});}
      [[62.45, 0.8, -6.2], [62.75, 0.6, -7.6], [63.05, 0.9, -5.4], [63.3, -0.5, -6.9]].forEach(([t0, x, z], h) => {const age = t - t0; for (let j = 0; j < 4; j++) dust.set(30 + h * 4 + j, {p: [x + (rnd(j, h) - 0.5) * 0.25 * (1 + age * 5), topH(x, z) + 0.06 + (0.15 + j * 0.13) * (1 - Math.exp(-age * 9)), z], s: 0.14 + age + j * 0.03, a: age >= 0 && age < 0.55 ? 0.9 * (1 - age / 0.55) : 0, sy: 1.6, rot: j, c: '#d0b498'});});
      tr.update(t, (i) => [-8 + rnd(i, 3) * 4, 0.7 + rnd(i, 4) * 1.8, -24], (i) => [-5 + rnd(i, 5) * 3, 1.0 + rnd(i, 6) * 2.4, 4], {rate: 13, speed: 34, len: 1.4, w: 0.018});
      flash = punch(t, 62.21, 12) * 0.12;
      look.focus = camera.position.distanceTo(V.set(0, 0.9, hz - 0.3)); look.focusRange = 1.2; look.dof = 0.7;
    } else if (shot === 3) {
      // 3) las balas silban: se tira y cubre al herido con su cuerpo, de FRENTE
      const z = -4.6, hit = punch(t, 63.98, 5);
      fov(camera, 42, t, T3);
      aim(camera, [lerp(-0.35, 0.15, ramp(t, T3, T4)), lerp(0.92, 0.78, ramp(t, 63.8, 64.05)), z + lerp(4.5, 3.9, ramp(t, T3, T4, (x) => x))], [-0.17, lerp(1.05, 0.66, ramp(t, 63.76, 64.02)), z], t, 0.018 + hit * 0.12, -0.04 + hit * 0.04 * Math.sin(t * 40));
      const cae = ramp(t, 63.78, 63.98, easeOut), bote = punch(t, 63.98, 9) * 0.05, br = Math.sin(t * 9) * 0.008;
      const alerta: Pose = {...front(t), hip: [0, 0.72], head: 0.12 * Math.sin(t * 9), lean: 0.05, hF: [0.42, 1.0], hB: [-0.42, 1.0], fF: [0.24, 0], fB: [-0.24, 0], mood: 'miedo', look: [t < 63.62 ? -0.9 : 0.9, 0.2]};
      const cubre: Pose = {...front(t), hip: [0.2, 0.25 - bote + br], head: -0.35 + ramp(t, 64.55, 64.85) * 0.3, lean: -0.85, hF: [0.42, 0.2 + br], hB: [-0.06, 0.14 + br], fF: [0.36, 0.04], fB: [-0.36, 0.04], mood: t < 64.62 ? 'dolor' : 'foco', look: [-0.3, -0.5]};
      doss.set({...mix(alerta, cubre, cae), view: 'frente', front: cae > 0.6 ? muslos(cae) : undefined}, t).at(0.05, 0, z, camera, 1.08);
      man2.mesh.visible = true; man2.set({...lie(t), roll: -1.45 + Math.sin(t * 7) * 0.02 * cae, turn: 0.2, mood: cae > 0.5 ? 'miedo' : 'dolor', talk: Math.max(0, Math.sin(t * 8)) * 0.5, hF: [0.3, 0.55 + Math.sin(t * 6) * 0.05], look: [0.5, 0.4], front: wrapped('brazo'), helmet: false}, t).at(0.29, 0.03, z - 0.75, camera, 1.14); man2.mesh.material.emissiveIntensity = 0.42;
      // trazadoras pegadas, cruzando de lado a lado
      tr.update(t, (i) => {const s = i % 3 ? -1 : 1; return [s * 13, 1.0 + rnd(i, 4) * 1.5, z - 0.6 - rnd(i, 7) * 3.5];}, (i) => {const s = i % 3 ? -1 : 1; return [-s * 13, 0.85 + rnd(i, 6) * 1.7, z - 0.6 - rnd(i, 8) * 3];}, {rate: 17, speed: 30, len: 1.5, w: 0.02});
      [[63.62, -0.9, z + 0.7], [63.82, 0.95, z + 0.4], [64.05, -0.7, z + 0.9], [64.25, 0.75, z + 1.0], [64.45, -1.0, z + 0.2], [64.6, 0.9, z - 0.2]].forEach(([t0, x, zz], h) => {const age = t - t0; for (let j = 0; j < 5; j++) dust.set(h * 5 + j, {p: [x + (rnd(j, h) - 0.5) * 0.25 * (1 + age * 5), 0.05 + (0.12 + j * 0.11) * (1 - Math.exp(-age * 9)), zz], s: 0.1 + age * 0.8 + j * 0.025, a: age >= 0 && age < 0.55 ? 0.9 * (1 - age / 0.55) : 0, sy: 1.6, rot: j, c: '#d8bca0'});});
      for (let j = 0; j < 30; j++) {const age = t - 63.98, a = rnd(j, 31) * 6.283; dust.set(30 + j, {p: [Math.cos(a) * (0.3 + age * 1.6), 0.08 + rnd(j, 32) * 0.25 + age * 0.3, z + 0.3 + Math.sin(a) * (0.2 + age * 0.5)], s: 0.3 + age * 1.1, a: age >= 0 ? 0.5 * clamp(1 - age / 1.1) * clamp(age * 10) : 0, rot: j, c: '#a89084'});}
      look.focus = camera.position.distanceTo(V.set(0, 0.6, z + 0.2)); look.focusRange = 0.7; look.dof = 0.65;
    } else {
      // 4) «uno más»: lo baja por la cuerda
      const d = 0.1 + (t - T4) * 0.55, k = ramp(t, T4, T5, (x) => x), dz = -0.95;
      fov(camera, 44, t, 65.06);
      aim(camera, [lerp(-2.5, -2.2, k), lerp(1.3, 0.95, k), lerp(4.6, 4.2, k)], [-0.2, lerp(0.25, -0.02, smooth(k)), -0.3], t, 0.016 + punch(t, 65.06, 5) * 0.08, -0.015);
      const strain = Math.sin(d * 5) * 0.5 + 0.5;
      doss.set({...belay(t, d), view: 'tres', turn: 0.55, head: -0.02 + strain * 0.12, look: [0.4, -0.7], mood: strain > 0.4 ? 'dolor' : 'foco', talk: Math.max(0, Math.sin(t * 10)) * 0.3}, t).at(0, topH(0, dz), dz, camera, 1.14);
      const my = -0.92 - d * 0.55, sw = noise1(t * 0.9, 7) * 0.08, mz = Math.max(wallZ(0, my), wallZ(0, my + 0.7), wallZ(0.5, my + 0.4), wallZ(-0.5, my + 0.9)) + 0.72 + sw;
      man4.mesh.visible = true; man4.set({...dragged(t), roll: -0.4 + sw, hip: [0, 0.2], hF: [0.16, 0.72], hB: [0.1, 0.62], front: wrapped('cabeza'), helmet: false, mood: 'dolor', talk: Math.max(0, Math.sin(t * 6)) * 0.3, look: [0, 0.6]}, t).at(0, my, mz, camera, 1.12);
      const hand: [number, number, number] = [-0.03, topH(0, dz) + 0.72, dz + 0.4], lip: [number, number, number] = [-0.03, 0.04, 0.1], knot: [number, number, number] = [-0.03, my + 0.88, mz - 0.18];
      rope.set((u) => {const a = 0.24; if (u < a) {const q = u / a; return [lerp(hand[0], lip[0], q), lerp(hand[1], lip[1], q), lerp(hand[2], lip[2], q)];} const q = (u - a) / (1 - a); return [lerp(lip[0], knot[0], q), lerp(lip[1], knot[1], q), lerp(lip[2], knot[2], q) + Math.sin(q * Math.PI) * 0.03];});
      tail.set((u) => {const z = lerp(hand[2] - 0.12, -2.6, Math.pow(u, 0.7)); return [-0.05 + u * 0.6 + Math.sin(u * 11 + d * 3) * 0.1 * u, topH(0, z) + 0.03 + 0.68 * Math.pow(1 - Math.min(1, u * 2.2), 2), z];});
      // otros dos esperando en el borde
      [0, 1].forEach((i) => {const s = waits[i]; s.mesh.visible = true; const x = [1.6, 3.0][i], z = [-1.5, -2.2][i]; s.set({...lie(t, true, i * 2), front: wrapped(i ? 'pierna' : 'brazo'), helmet: i === 0, hF: i ? [0.45, 0.8 + Math.sin(t * 4) * 0.05] : [0.2, 0.5], talk: Math.max(0, Math.sin(t * 4 + i)) * 0.4}, t).at(x, topH(x, z), z, camera);});
      for (let i = 0; i < 20; i++) {const age = (t * 1.1 + rnd(i, 4)) % 1; dust.set(i, {p: [-0.1 + (rnd(i, 5) - 0.5) * 0.6, 0.05 - age * age * 2.4, 0.2 + age * 0.3], s: 0.08 + age * 0.25, a: 0.6 * Math.sin(Math.PI * age), rot: i, sy: 1.5, c: '#d0b498'});}
      tr.update(t, (i) => [-6 + rnd(i, 3) * 10, 1.5 + rnd(i, 4) * 2, -20], (i) => [-1 + rnd(i, 5) * 9, 0.8 + rnd(i, 6) * 3, 10], {rate: 9, speed: 30, len: 1.4, w: 0.018});
      look.focus = camera.position.distanceTo(V.set(0, -0.6, 0)); look.focusRange = 1.8; look.dof = 0.5;
    }
    booms.forEach((b) => b.update(t)); booms.forEach((b) => (b.light.intensity *= 0.4)); deb.forEach((x) => x.update(t));
    for (let i = 0; i < 66; i++) {const c = i % 6, u = ((i / 66) * 6 + t * 0.09 + c * 0.23) % 1; const [bx, bz, sz] = [[-1.5, -16, 3], [2.5, -18, 3.6], [-7, -13, 3.2], [-9, -5, 3], [6, -13, 3], [0.5, -25, 4.5]][c]; smoke.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 1.8, 0.1 + u * sz * 2, bz + (rnd(i, 4) - 0.5) * 1.5 + u], s: sz * (0.5 + u), a: 0.8 * Math.sin(Math.PI * Math.pow(u, 0.6)), rot: i * 1.7 + t * 0.25, c: i % 3 ? '#4e4048' : '#2e2836'});}
    E.update(t);
    motes(ash, t, [-2.5, 0, camera.position.z - 7], [2.5, 3, camera.position.z - 1.5], '#ffb060', 0.8, 0.022);
    look.flash = flash + punch(t, 61.35, 7) * 0.04;
  }};
};

// ---------- plano 5: silueta contra el sol que se hunde ----------
const ocaso = (): Shot => {
  const scene = new THREE.Scene();
  sky(scene, {top: '#170e34', mid: '#6e1f3a', horizon: '#ff6a24', ground: '#1a0c10', sunDir: [0, 0.02, -1], sunColor: '#ff7a28', sunPower: 0, glow: 0.3, clouds: 0.62, cloudLight: '#ff8038', cloudDark: '#2a1238', envK: 0.25, seed: 9});
  fog(scene, '#8a2c20', 0.006);
  // el sol: disco enorme con degradado
  const disc = new THREE.Mesh(new THREE.CircleGeometry(1, 64), new THREE.ShaderMaterial({transparent: true, depthWrite: false, fog: false, vertexShader: 'varying vec2 u; void main(){u=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; void main(){float r=length(u); float band=1.-.55*smoothstep(.0,.06,sin((u.y+.1)*34.))*step(u.y,-.18); vec3 c=mix(vec3(1.0,.2,.04),vec3(1.35,.9,.36),smoothstep(-.8,.9,u.y)); gl_FragColor=vec4(c*band,smoothstep(1.,.975,r));}'}));
  disc.scale.setScalar(6.0); disc.position.set(0, 3, -50); scene.add(disc);
  const glow = halo(scene, '#ff5a18', 24, 0.25, [0, 2, -51]);
  const black = new THREE.MeshBasicMaterial({color: '#0c0508', side: THREE.DoubleSide, fog: false});
  // cresta en primer plano, tocones y alambrada en negro
  const crest = (x: number) => -0.28 + 0.34 * Math.exp(-((x * x) / 30)) + noise1(x * 0.9, 4) * 0.09 + noise1(x * 3.1, 6) * 0.025;
  const sh = new THREE.Shape(); sh.moveTo(-14, -8); for (let i = 0; i <= 200; i++) {const x = -14 + i * 0.14; sh.lineTo(x, crest(x));} sh.lineTo(14, -8); sh.closePath();
  scene.add(new THREE.Mesh(new THREE.ShapeGeometry(sh), black));
  const dark = (o: THREE.Object3D) => o.traverse((m) => {if ((m as THREE.Mesh).isMesh) (m as THREE.Mesh).material = black;});
  for (const [x, h] of [[-2.9, 2.2], [-1.9, 0.7], [2.5, 1.5], [3.4, 3.1], [-5, 1.6], [6, 2.4]]) {const s = stump(h, x * 3); dark(s); s.position.set(x, crest(x) - 0.1, -0.3); scene.add(s);}
  for (const x of [-4.2, 4.6]) {const w = wire(3.4, 0.3); dark(w); w.position.set(x, crest(x) - 0.06, 0.15); scene.add(w);}
  for (let i = 0; i < 70; i++) {const x = -5 + rnd(i, 2) * 10, r = 0.02 + rnd(i, 3) ** 3 * 0.12; const m = new THREE.Mesh(new THREE.DodecahedronGeometry(r, 0), black); m.position.set(x, crest(x) + r * 0.3, 0.02); scene.add(m);}
  for (let i = 0; i < 4; i++) {const x = -3 + i * 1.9, m = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.06), black); m.position.set(x, crest(x) + 0.12, 0.1); m.rotation.z = (rnd(i, 9) - 0.5) * 1.4; scene.add(m);}
  cresta(scene, -30, 70, -0.6, 2.2, '#3a1018', 51, -1.2); cresta(scene, -44, 120, 1, 4.5, '#7a2a20', 57, -2);
  const doss = new Stick('doss', 1, {ppm: 520, box: [-1.15, -0.2, 1.25, 2.15], glow: 0}); doss.rim = {color: '#ffb050', side: -1, k: 1}; doss.mesh.material.color.set('#000000'); doss.mesh.material.emissive.set('#ffffff'); doss.mesh.material.emissiveIntensity = 0.035; doss.mesh.material.envMapIntensity = 0; scene.add(doss.mesh);
  const smoke = new Puffs(scene, 56, {light: '#3a1420', shade: '#0e0610', order: 4}), dust = new Puffs(scene, 30, {light: '#6a2a18', shade: '#14080c', order: 6}), ember = new Puffs(scene, 90, {add: true, order: 8});
  const tr = new Tracers(scene, 14, '#ffc060', 6);
  const sunPos = new THREE.Vector3(0, 3, -50);
  const look: Partial<Look> = {exposure: 0.95, bloom: 0.2, threshold: 1.4, sun: sunPos, shafts: 0.07, shaftColor: '#ff7a30', ao: 0, dof: 0, sat: 1.05, contrast: 1.16, vignette: 0.7, shadows: '#20164a', highlights: '#ffc48a', tint: 0.35, flash: 0, grain: 0.05};
  return {scene, look, update(t, camera) {
    const k = ramp(t, T5, T6, (x) => x), x = -1.35 + (t - T5) * 1.75;
    camera.fov = lerp(31, 29, k); camera.updateProjectionMatrix();
    aim(camera, [x * 0.75 - 0.15, 0.5, 7.3], [x * 0.85 + 0.05, 0.95, 0], t, 0.012);
    const sy = lerp(3.6, 0.2, smooth(k)); const sx = x * 2.2; disc.position.set(sx, sy, -50); glow.position.set(sx, sy - 0.6, -51); sunPos.set(sx, sy, -50);
    const d = (t - T5) * 1.75, r = run(d + 0.6, t), a = Math.sin((((d + 0.6) * 0.42) / 1.05) * 2 * Math.PI);
    doss.set({...r, view: 'perfil', turn: 0.85, lean: 0.4, hF: [0.24 - a * 0.4, 1.05 - a * 0.18], hB: [0.2 + a * 0.4, 1.05 + a * 0.16]}, t).at(x, crest(x) - 0.01, 0.05, undefined, 1.02);
    for (let i = 0; i < 30; i++) {const born = Math.floor(t * 12 - i) / 12, age = t - born, px = -1.35 + (born - T5) * 1.75; dust.set(i, {p: [px - 0.2 - age * 0.2, crest(px) + 0.06 + age * 0.3, 0.1], s: 0.2 + age * 0.8, a: born > T5 - 0.3 ? 0.8 * clamp(1 - age / 1.2) * clamp(age * 8) : 0, rot: i + age, c: '#ffffff'});}
    for (let i = 0; i < 56; i++) {const c = i % 4, u = ((i / 56) * 4 + t * 0.09 + c * 0.27) % 1; const [bx, bz, sz] = [[-6.5, -20, 3], [7, -24, 4], [-9, -34, 5], [11, -18, 3]][c]; smoke.set(i, {p: [bx + u * 1.5 + (rnd(i, 3) - 0.5) * 1.5, -0.5 + u * sz * 2.4, bz], s: sz * (0.5 + u), a: 0.85 * Math.sin(Math.PI * Math.pow(u, 0.6)), rot: i * 1.7 + t * 0.2, c: '#ffffff'});}
    for (let i = 0; i < 90; i++) {const v = 0.15 + rnd(i, 7) * 0.4, u = (t * v + rnd(i, 8)) % 1; ember.set(i, {p: [-4 + rnd(i, 9) * 8 + Math.sin(t * 2 + i) * 0.1 - u, -0.3 + u * 4.5, -3 + rnd(i, 10) * 4.5], s: 0.012 + rnd(i, 11) * 0.028, a: Math.sin(Math.PI * u), c: '#ff8a30', e: 3});}
    tr.update(t, (i) => [-14 - rnd(i, 3) * 4, 1.0 + rnd(i, 4) * 3.5, -9], (i) => [14, 0.6 + rnd(i, 6) * 4.5, -7], {rate: 7, speed: 26, len: 1.3, w: 0.018});
  }};
};

// ---------- plano 6: de noche, con bengalas ----------
const noche = (): Shot => {
  const scene = new THREE.Scene();
  const E = cima(scene, 'noche', {seed: 43, w: 56, key: [0.55, 0.55, 0.65], fillFrom: [-6, 2, -3], center: [0, 0, -5], shadowR: 8, wall: false, clutter: 0.9, smoke: 0.8, mistA: 0.2, mistY: 1.4, sunDir: [-0.52, 0.2, -0.83], clear: (x, z) => x > -2.2 && x < 4.5 && z > -10 && z < 0});
  E.key.intensity = 1.9; E.fill.intensity = 0.9; E.back.intensity = 1.3; scene.backgroundIntensity = 0.34; fog(scene, '#122140', 0.028);
  for (const [x, z, h] of [[-2.1, -6.6, 2.0], [-1.4, -9.5, 2.6], [2.4, -10.5, 2.2], [-3.2, -4.6, 1.4]]) {const s = stump(h, z); s.position.set(x, topH(x, z) - 0.12, z); scene.add(s);}
  const moon = halo(scene, '#cfe0ff', 6, 1.5, [-13, 7.6, -40]); const moon2 = halo(scene, '#ffffff', 1.7, 3, [-13, 7.6, -39.5]);
  const doss = new Stick('doss', 1, {ppm: 660, box: [-1.1, -0.2, 1.2, 2.15], glow: 0.13}); doss.rim = {color: '#d8f4e8', side: -1, k: 1}; scene.add(doss.mesh);
  const man = new Stick('yanqui', 27, {ppm: 520, box: [-1.15, -0.25, 1.25, 1.75], glow: 0.13}); man.rim = {color: '#c8ecff', side: 1, k: 1}; scene.add(man.mesh);
  // bengalas con paracaídas: estrella, halo, luz y estela
  const F: [number, number, number, string][] = [[-2.4, 4.2, -9, '#d8ffd8'], [1.5, 5.4, -13, '#ffffff'], [5, 3.6, -20, '#c8ffc8']];
  const fl = F.map(([, , , c], i) => ({h: halo(scene, c, 1.8 - i * 0.3, 0.8), core: halo(scene, '#ffffff', 0.35, 4), l: point(scene, [0, 5, 0], c, i < 2 ? 40 : 0, 30)}));
  const trail = new Puffs(scene, 54, {light: '#b8d8c8', shade: '#35485a', order: 4}), smoke = new Puffs(scene, 40, {light: '#6a8ab0', shade: '#0c1226', order: 4}), dust = new Puffs(scene, 30, {light: '#98b0d0', shade: '#202c48', order: 6}), spark = new Puffs(scene, 50, {add: true, order: 8});
  const tr = new Tracers(scene, 12, '#ff8a5a', 6);
  const warm = point(scene, [-2.6, 0.7, -5.4], '#ff8a30', 9, 9), flame = new Puffs(scene, 14, {add: true});
  const look: Partial<Look> = {...E.P.look, sun: null, shafts: 0, aoRadius: 0.8, focus: 4.6, focusRange: 1.1, dof: 0.6, exposure: 0.82, bloom: 0.32, threshold: 1.25, contrast: 1.16, vignette: 0.68, flash: 0};
  return {scene, look, update(t, camera) {
    const u = t - T6, d = 0.2 + u * 0.55 + Math.sin(u * 5.2) * 0.05, hz = -5 + d, k = ramp(t, T6, 69.3, (x) => x);
    fov(camera, 42, t, 67.92);
    aim(camera, [lerp(3.0, 2.6, k), lerp(0.95, 1.1, k), hz + lerp(4.0, 3.5, k)], [-0.02, 1.08, hz - 0.3], t, 0.022 + punch(t, 67.92, 5) * 0.09, noise1(t * 1.6, 2) * 0.03);
    const stumble = Math.max(0, Math.sin((u - 0.45) * 4.4)) * (u > 0.45 && u < 1.16 ? 1 : 0);
    const g = drag(d, t), w = noise1(t * 2.6, 8);
    doss.set({...g, view: 'tres', turn: 0.28, hip: [g.hip[0] + w * 0.05, g.hip[1] - stumble * 0.13], lean: g.lean + w * 0.09 + stumble * 0.14, head: 0.12 + stumble * 0.2 + w * 0.08, mood: stumble > 0.6 ? 'cerrado' : 'dolor', talk: 0.2 + Math.max(0, Math.sin(t * 8)) * 0.45, look: [0.1, -0.4]}, t).at(0, topH(0, hz), hz, camera, 1.08);
    const q = dragged(t); man.set({...q, turn: 0.3, mood: 'dolor', talk: Math.max(0, Math.sin(t * 4)) * 0.35, front: wrapped('pierna'), helmet: false, hip: q.hip as V2}, t).at(0.36, topH(0, hz - 1.0) + 0.07, hz - 1.0, camera, 1.08);
    fl.forEach((f, i) => {const [x, y, z] = F[i], px = x + Math.sin(t * 1.3 + i * 2) * 0.25, py = y - (t - T6) * 0.3; const fk = 0.85 + noise1(t * 11, i) * 0.15; f.h.position.set(px, py, z); f.core.position.set(px, py, z + 0.1); f.h.material.opacity = fk; f.l.position.set(px, py - 0.3, z); f.l.intensity = (i === 0 ? 34 : i === 1 ? 28 : 0) * fk;
      for (let j = 0; j < 18; j++) {const a = j / 18; trail.set(i * 18 + j, {p: [px - a * a * 0.9 + noise1(j * 0.7 + t, i) * 0.12 * a, py + a * 2.6, z - 0.05], s: 0.08 + a * 0.45, a: 0.3 * (1 - a), rot: j + t * 0.3, c: '#ffffff'});}});
    for (let i = 0; i < 40; i++) {const c = i % 4, v = ((i / 40) * 4 + t * 0.08 + c * 0.27) % 1; const [bx, bz, sz] = [[-6, -13, 2.6], [3, -17, 3.4], [-1, -23, 4], [-8, -6, 2.4]][c]; smoke.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 2 + v, v * sz * 1.8, bz], s: sz * (0.5 + v), a: 0.7 * Math.sin(Math.PI * Math.pow(v, 0.6)), rot: i * 1.7 + t * 0.2, c: '#9ab0d0'});}
    for (let i = 0; i < 30; i++) {const born = Math.floor(t * 12 - i) / 12, age = t - born, z = -5 + 0.2 + (born - T6) * 0.55 - (i % 2 ? 1.9 : 0.3); dust.set(i, {p: [0.15, topH(0, z) + 0.08 + age * 0.25, z], s: 0.22 + age * 0.8, a: born > T6 - 0.4 ? 0.45 * clamp(1 - age / 1.3) * clamp(age * 8) : 0, rot: i + age, c: '#8c9cb8'});}
    warm.intensity = 8 + noise1(t * 9, 3) * 3; for (let i = 0; i < 14; i++) {const v = (t * 1.3 + i / 14) % 1; flame.set(i, {p: [-2.6 + (rnd(i, 2) - 0.5) * 0.5 * (1 - v * 0.5), topH(-2.6, -5.4) + 0.1 + v * 0.8, -5.4], s: 0.45 * (1 - v * 0.7), a: 0.7 * Math.sin(Math.PI * Math.sqrt(v)), rot: i + t * 2, c: v > 0.5 ? '#ff5a18' : '#ffb040', e: 2});}
    motes(spark, t, [-2, 0, hz - 3], [2.5, 3, hz + 2], '#b8e8d8', 0.6, 0.018);
    tr.update(t, (i) => [-16, 1 + rnd(i, 4) * 3, -18], (i) => [12, 2 + rnd(i, 6) * 4, -8], {rate: 6, speed: 30, len: 1.4, w: 0.02});
    E.update(t); moon.material.opacity = 0.9; moon2.material.opacity = 1;
    look.focus = camera.position.distanceTo(V.set(0, 0.9, hz - 0.3)); look.flash = punch(t, 67.92, 12) * 0.1;
  }};
};

export const build = (): Built => {
  const camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 500), made: (Shot | null)[] = [null, null, null], F = [tarde, ocaso, noche];
  const b: Built = {scene: new THREE.Scene(), camera, look: {}, update(t) {
    const i = t < T5 ? 0 : t < T6 ? 1 : 2, s = (made[i] ??= F[i]());
    b.scene = s.scene; s.update(t, camera); b.look = s.look;
  }};
  return b;
};
