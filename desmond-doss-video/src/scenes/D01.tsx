// 0.0–2.4 · GANCHO «Un muchacho fue a la guerra sin un arma.» Corre hacia cámara entre explosiones con las manos vacías.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Boom, Puffs, Tracers, stump, topH} from '../kit';
import {Pose, Stick, V2, frontGo, girar, rifle, run, stand} from '../stick';
import {motes} from './_lib';
import {Debris, Vec, cima, manos, punch} from './_cima';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(45, 0.5625, 0.1, 500);
  const DIR = [0, 1], V = 3.3, X0 = -0.3, Z0 = -13.6, T1 = 1.3;
  const path = (t: number): [number, number] => [X0 + DIR[0] * V * t, Z0 + DIR[1] * V * t];
  const xAt = (z: number) => X0 + ((z - Z0) / DIR[1]) * DIR[0];
  const E = cima(scene, 'tarde', {seed: 4, rubble: 0, key: [0.5, 0.55, 0.7], fillFrom: [-7, 2.5, 3], sunDir: [-0.5, 0.24, -0.83], center: [0, 0, -9], shadowR: 9, wall: false, clear: (x, z) => z > -19 && Math.abs(x - xAt(z)) < 5, mistA: 0.22});
  // primeros términos que cruzan el encuadre
  for (const [dx, z, h] of [[-1.9, -6.4, 1.1], [2.0, -4.4, 1.5], [-2.4, -9.5, 2.2], [2.3, -8.6, 2.4]]) {const s = stump(h, z); s.position.set(xAt(z) + dx, topH(xAt(z) + dx, z) - 0.1, z); scene.add(s);}
  const doss = new Stick('doss', 1, {ppm: 560, box: [-1.15, -0.12, 1.25, 2.12], glow: 0.16}); doss.rim = {color: '#ffd8a0', side: -1, k: 1}; scene.add(doss.mesh);
  // compañeros armados que corren con él: [dx, dz, fase, traje]
  const R: [number, number, number][] = [[1.45, -2.5, 0.3], [-1.6, -3.7, 0.75], [0.35, -6.2, 0.55], [3.1, -5.4, 0.1], [-3.0, -7.0, 0.9]];
  const mates = R.map((_, i) => {const s = new Stick(i % 3 === 2 ? 'recluta' : 'yanqui', 7 + i, {ppm: i < 2 ? 340 : 240}); s.rim = {color: '#ffc080', side: -1, k: 0.9}; scene.add(s.mesh); return s;});
  // dos que se cubren
  const C: Vec[] = [[xAt(-10) - 2.0, 0, -9.6], [xAt(-8) + 2.3, 0, -7.6]];
  const cover = C.map((_, i) => {const s = new Stick('yanqui', 30 + i, {ppm: 260}); s.rim = {color: '#ffc080', side: -1, k: 0.9}; scene.add(s.mesh); return s;});
  const smoke = new Puffs(scene, 140, {light: '#ffd0a0', shade: '#3c2c30', order: 6}), fire = new Puffs(scene, 140, {add: true, order: 7}), dust = new Puffs(scene, 60, {light: '#c8b0a8', shade: '#3c4056', order: 5}), ash = new Puffs(scene, 50, {add: true}), column = new Puffs(scene, 36, {light: '#b08878', shade: '#161c34', order: 4});
  for (let i = 0; i < 140; i++) {fire.hide(i); smoke.hide(i);}
  const p13 = path(T1);
  const booms = [
    new Boom(scene, smoke, fire, 0, [path(0)[0] + 1.55, 0, path(0)[1] - 4.6], -0.2, 0.85),
    new Boom(scene, smoke, fire, 34, [path(0.7)[0] - 3.2, 0, path(0.7)[1] - 5.5], 0.5, 0.8),
    new Boom(scene, smoke, fire, 68, [p13[0] - 2.0, 0, p13[1] - 3.0], T1, 0.6),
    new Boom(scene, smoke, fire, 102, [path(2)[0] + 3, 0, path(2)[1] - 6], 1.95, 1.0),
  ];
  const deb = [new Debris(scene, 60, -0.2, booms[0].at, {v: 3, up: 6, size: 0.09}), new Debris(scene, 90, T1, [p13[0] - 2.0, 0.1, p13[1] - 3.0], {v: 3.4, up: 7, size: 0.085, vz: 3, seed: 5}), new Debris(scene, 40, 0.5, booms[1].at, {v: 2.5, up: 5, seed: 9})];
  const tr = new Tracers(scene, 14, '#ffd27a', 7);
  E.key.intensity = 2.0; E.fill.intensity = 2.8; E.fill.color.set('#5a88ff'); E.back.intensity = 1.6; scene.environmentIntensity = 0.5;
  const look = {...E.P.look, sun: E.sunPos, shafts: 0.3, bloom: 0.34, threshold: 1.25, aoRadius: 0.8, focus: 4.7, focusRange: 1.3, dof: 0.75, flash: 0, exposure: 0.86, contrast: 1.22, shadows: '#173a86', highlights: '#ffdcb4', tint: 0.48, sat: 1.04};
  return {scene, camera, look, update(t) {
    const [hx, hz] = path(t), hy = topH(hx, hz), hit = punch(t, T1, 4.2), h0 = punch(t, -0.2, 5);
    const push = ramp(t, 0, 2.4, (k) => k);
    const d0 = lerp(4.9, 4.35, easeOut(push));
    const gy = (topH(hx, hz) + topH(hx, hz + 1) + topH(hx, hz - 1)) / 3;
    camera.fov = 45 - hit * 2.5; camera.updateProjectionMatrix();
    aim(camera, [hx + lerp(0.55, -0.15, push), gy + lerp(1.1, 1.25, push), hz + d0 + 0.15], [hx, gy + 0.8, hz], t, 0.035 + hit * 0.16 + h0 * 0.08 + Math.abs(Math.cos(((V * t + 1.3) * 0.46 + 0.2) / 0.95 * 2 * Math.PI)) * 0.016, -0.025 + hit * 0.04 * Math.sin(t * 38) + noise1(t * 2, 3) * 0.008);
    // protagonista: carrera con brazos abiertos y manos vacías; en 1.3 se encoge y se cubre
    // corre DE FRENTE con las manos abiertas; con la explosión gira a tres cuartos, se cubre el casco y vuelve a encarar la cámara
    const d = V * t + 1.3, r = run(d, t), f = frontGo(d * 0.46 + 0.2, t, 0.3), ph = ((d * 0.46 + 0.2) / 0.95) * 2 * Math.PI, a = Math.sin(ph);
    const up = Math.max(0, a), dn = Math.max(0, -a), bote = Math.abs(Math.cos(ph));
    const corre: Pose = {...f, hip: [a * 0.05, 0.74 + bote * 0.11], lean: a * 0.11, head: -a * 0.08, hF: [0.5 - dn * 0.18 + up * 0.04, 1.02 + dn * 0.42 - up * 0.2], hB: [-0.5 + up * 0.18 - dn * 0.04, 1.02 + up * 0.42 - dn * 0.2], fF: [0.12 + up * 0.04, up * 0.66], fB: [-0.12 - dn * 0.04, dn * 0.66], mood: t < 0.95 ? 'miedo' : 'foco', look: [0, 0], front: manos(1)};
    const duck: Pose = {...r, view: 'tres', turn: 0.4, hip: [r.hip[0], r.hip[1] - 0.13], lean: 0.46, head: 0.2, hB: [0.06, 1.58], hF: [0.57, 1.48], mood: 'dolor', talk: t < T1 + 0.3 ? 0.7 : 0, look: [-0.6, 0], front: manos(1)};
    const q = t < 1.8 ? girar(corre, duck, ramp(t, T1 - 0.04, T1 + 0.2)) : girar(duck, corre, ramp(t, 1.82, 2.08));
    doss.set(q, t).at(hx, hy + 0.01, hz, camera, 1.1);
    mates.forEach((m, i) => {
      const [dx, dz, ph] = R[i], x = hx + dx + noise1(t * 0.8 + i, 4) * 0.12, z = hz + dz + Math.sin(t * 0.9 + i * 2) * 0.2, dd = d + ph * 2.5;
      const rr = run(dd, t), b = Math.sin(((dd * 0.42) / 1.05) * 2 * Math.PI) * 0.05, dk = hit * (i < 2 ? 1 : 0.5);
      const fg = frontGo(dd * 0.46, t + i, 0.3), frente = i === 1 || i === 3;
      const p: Pose = frente ? {...fg, hip: [fg.hip[0], fg.hip[1] - 0.04 - dk * 0.12], hF: [0.16 + b, 0.96 + b], hB: [-0.22 + b, 1.2 + b], mood: i % 3 ? 'foco' : 'miedo', front: rifle()} : {...rr, turn: 0.45, lean: 0.34 + dk * 0.25, hip: [rr.hip[0], rr.hip[1] - dk * 0.12], mood: i % 2 ? 'foco' : 'miedo', hF: [0.12 + b, 0.93 + b], hB: [0.42 + b, 1.14 + b], front: rifle()};
      m.set(p, t + i).at(x, topH(x, z), z, camera, 1.04);
    });
    cover.forEach((s, i) => {
      const [x, , z] = C[i], sh = Math.sin(t * 23 + i) * 0.006 * (1 + hit * 4);
      s.set({...stand(t + i, i), face: i ? -1 : 1, hip: [-0.06, 0.42], lean: 0.55 + hit * 0.15, head: 0.3, fF: [0.3, 0], fB: [-0.4, 0.02], hF: [0.34 + sh, 1.12], hB: [0.12 + sh, 1.2], mood: 'dolor', turn: 0.4}, t + i).at(x, topH(x, z) - 0.02, z, camera);
    });
    booms.forEach((b) => b.update(t)); booms[2].light.intensity *= 0.35; booms[0].light.intensity *= 0.6; deb.forEach((x) => x.update(t));
    // polvo de las pisadas, a ras de suelo
    for (let k = 0; k < 60; k++) {const born = Math.floor((t + 2) * 14 - k) / 14 - 2, age = t - born; const [px, pz] = path(born); const who = k % 3; const side = who === 0 ? (Math.round(born * 14) % 2 ? 0.55 : -0.05) : 0; const ox = who === 0 ? 0 : R[who - 1][0], oz = who === 0 ? 0 : R[who - 1][1];
      dust.set(k, {p: [px + ox - 0.25 + side + (rnd(Math.round(born * 14), 2) - 0.5) * 0.4, topH(px + ox, pz + oz) + 0.08 + age * 0.35, pz + oz - 0.1], s: 0.25 + age * 0.9, a: 0.55 * clamp(1 - age / 1.3) * clamp(age * 8), rot: k + age, c: '#9a8880'});}
    tr.update(t, (i) => [(rnd(i, 3) - 0.5) * 16, 0.6 + rnd(i, 4) * 2.2, hz - 16], (i) => {const s = i % 2 ? 1 : -1; return [hx + s * (1.5 + rnd(i, 5) * 2.5), 0.3 + rnd(i, 6) * 2.6, hz + 8];}, {rate: 13, speed: 42, len: 1.5, w: 0.022});
    E.update(t);
    for (let c = 0; c < 4; c++) {const [bx, bz] = [[-4.6, -13], [3.8, -15], [6.5, -9], [-6.5, -6]][c]; for (let k = 0; k < 9; k++) {const u = ((k / 9 + t * 0.14 + c * 0.31) % 1); column.set(c * 9 + k, {p: [bx + (rnd(k, c) - 0.5) * 1.4 + u * 0.8, 0.2 + u * 8, bz], s: 1.6 + u * 3.2, a: 0.88 * Math.sin(Math.PI * Math.pow(u, 0.55)), rot: k * 2 + c + t * 0.3, c: k % 3 ? '#34343e' : '#1e1e2a'});}}
    motes(ash, t, [hx - 2.5, 0, hz - 3], [hx + 2.5, 3.2, hz + 2.5], '#ff9a50', 0.9, 0.028);
    look.flash = hit * 0.07 + h0 * 0.04; look.focus = camera.position.distanceTo(new THREE.Vector3(hx, hy + 1.1, hz));
  }};
};
