// 39.6–43.9 · «Arriba quedan decenas de heridos. Y nadie va a volver por ellos.» Travelling triste a ras de suelo y grúa final.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Puffs, Tracers, point, sandbags, stretcher, topH} from '../kit';
import {Pose, Stick, V2, bandage, crawl, lie, wrapped} from '../stick';
import {motes} from './_lib';
import {caja, cima, dibujos, manos} from './_cima';

type W = {x: number; z: number; k: 'mano' | 'boca' | 'medio' | 'repta' | 'abajo'; v: 'cabeza' | 'brazo' | 'pierna'; flip?: boolean};
const H: W[] = [
  {x: 0.05, z: -3.75, k: 'mano', v: 'cabeza'}, {x: -1.75, z: -5.9, k: 'boca', v: 'pierna', flip: true}, {x: 1.25, z: -5.7, k: 'medio', v: 'brazo', flip: true},
  {x: -0.25, z: -7.1, k: 'repta', v: 'cabeza'}, {x: -2.3, z: -7.6, k: 'medio', v: 'cabeza'}, {x: 1.9, z: -8.3, k: 'boca', v: 'brazo'},
  {x: 0.3, z: -9.6, k: 'mano', v: 'pierna', flip: true}, {x: -1.7, z: -10.4, k: 'boca', v: 'cabeza'}, {x: 2.9, z: -10.9, k: 'medio', v: 'pierna', flip: true},
  {x: -3.3, z: -11.8, k: 'abajo', v: 'brazo'}, {x: 0.6, z: -12.6, k: 'boca', v: 'brazo', flip: true}, {x: -0.9, z: -14.1, k: 'medio', v: 'cabeza'},
  {x: 2.3, z: -14.4, k: 'mano', v: 'brazo'}, {x: -3.0, z: -15.4, k: 'boca', v: 'pierna'}, {x: 1.0, z: -16.8, k: 'repta', v: 'cabeza', flip: true},
  {x: -4.4, z: -8.9, k: 'boca', v: 'cabeza'}, {x: 4.3, z: -13.2, k: 'abajo', v: 'pierna'},
];

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, 0.5625, 0.1, 500);
  const near = (x: number, z: number) => [[-1.9, -6.6], [3.0, -12], [-3.6, -15]].some(([a, b]) => Math.hypot(a - x, b - z) < 1.2) || H.some((h) => Math.hypot(h.x - x, (h.z - z) * 1.2) < 1.5) || (Math.abs(x) < 1.8 && z > -4);
  const E = cima(scene, 'mediodia', {seed: 17, key: [-0.55, 0.6, 0.55], fillFrom: [6, 2.5, 3], center: [0, 0, -9], shadowR: 11, wall: false, clutter: 1.1, smoke: 1, mistA: 0.17, mistY: 1.6, clear: near});
  E.key.intensity = 2.2; E.fill.intensity = 3.0; E.fill.color.set('#5a88f0'); E.back.intensity = 1.8;
  // cajas y camión de munición que arden: el único calor de la escena
  const fires: [number, number][] = [[-1.9, -6.6], [3.0, -12], [-3.6, -15]];
  const lamps = fires.map(([x, z]) => {const c = caja(0.6, 0.34, 0.4, '#3a3024'); c.position.set(x, topH(x, z) - 0.04, z); c.rotation.set(0.1, 0.6, 0.12); scene.add(c); return point(scene, [x, topH(x, z) + 0.7, z], '#ff8a30', 6, 9);});
  const flame = new Puffs(scene, 36, {add: true}), ember = new Puffs(scene, 30, {add: true});
  for (const [x, z, ry, n] of [[-0.9, -6.2, 0.3, 2], [1.7, -9.4, -0.4, 3], [-2.6, -9.6, 0.2, 2], [0.0, -15.6, 0.1, 2], [3.4, -6.6, -0.2, 2]]) {const s = sandbags(1.7, n, '#8e7c58', x + 9); s.position.set(x, topH(x, z) - 0.06, z); s.rotation.y = ry; scene.add(s);}
  const cam1 = stretcher(); cam1.position.set(1.5, topH(1.5, -4.2) + 0.06, -4.4); cam1.rotation.y = 0.7; scene.add(cam1);
  for (const [x, z] of [[-1.7, -4.0], [-1.45, -4.35], [2.5, -7.0], [-0.6, -11.3]]) {const c = caja(0.5, 0.3, 0.34); c.position.set(x, topH(x, z) - 0.02, z); c.rotation.y = x * 2; scene.add(c);}
  const men = H.map((h, i) => {const s = new Stick(i % 3 === 1 ? 'recluta' : 'yanqui', 70 + i, {ppm: i < 3 ? 520 : i < 9 ? 300 : 220, box: [-1.15, -0.25, 1.25, 1.75], glow: 0.15}); s.rim = {color: '#ffdca8', side: h.flip ? 1 : -1, k: 0.9}; scene.add(s.mesh); return s;});
  const smoke = new Puffs(scene, 60, {light: '#b8aa98', shade: '#20222e', order: 4}), ash = new Puffs(scene, 70, {add: true}), dust = new Puffs(scene, 20, {light: '#d0c4ac', shade: '#484650'});
  const tr = new Tracers(scene, 10, '#ffd080', 5);
  const look = {...E.P.look, sun: E.sunPos, aoRadius: 0.8, focus: 3.2, focusRange: 1.8, dof: 0.55, exposure: 0.9, sat: 0.88, contrast: 1.16, vignette: 0.65};
  const V = new THREE.Vector3();
  return {scene, camera, look, update(t) {
    const k = ramp(t, 39.6, 41.9, (x) => x * x * (3 - 2 * x) * 0.3 + x * 0.7), up = ramp(t, 41.75, 43.9);
    const px = lerp(0.85, -0.3, k) + up * 0.3, py = lerp(1.25, 1.5, k) + up * 4.7, pz = lerp(0.8, 0.0, k) + up * 0.2;
    aim(camera, [px, py, pz], [lerp(0.2, -0.15, k), lerp(0.15, 0.2, k) - up * 0.5, lerp(-4.4, -5.4, k) - up * 5.6], t, 0.012, noise1(t * 0.4, 8) * 0.01);
    men.forEach((s, i) => {
      const h = H[i], ph = i * 1.9, br = Math.sin(t * 2.4 + ph) * 0.018, moan = Math.max(0, Math.sin(t * 2.1 + ph * 2)) * (rnd(i, 4) > 0.4 ? 0.5 : 0), turn = noise1(t * 0.7 + ph, 3);
      let p: Pose; let y = topH(h.x, h.z);
      for (const dx of [-0.6, 0.6]) y = Math.max(y, topH(h.x + dx, h.z) - 0.1);
      if (h.k === 'mano') { // medio incorporado, pide ayuda con la mano
        const r = i === 0 ? ramp(t, 39.9, 40.6) * (1 - ramp(t, 43.0, 43.9) * 0.55) : 0.6 + 0.4 * noise1(t * 0.9, i), wv = Math.sin(t * 4.2 + ph) * 0.07 * r;
        p = {...lie(t, true, ph), roll: -0.82 - r * 0.1 + br, fF: [0.45, -0.5], fB: [0.34, -0.52], hF: [lerp(0.3, 0.52, r) + wv, lerp(0.38, 0.88, r) + wv * 0.5], hB: [0.14, 0.34], head: -0.22 * r + turn * 0.06, turn: 0.3 + turn * 0.12, mood: i === 0 && t > 41.9 ? 'triste' : 'dolor', talk: i === 0 ? Math.max(0, Math.sin(t * 6)) * 0.55 * r : moan, look: [0.5, 0.3]};
        if (i === 0) p.front = dibujos(wrapped(h.v), manos(0.9, false)); else p.front = wrapped(h.v);
      } else if (h.k === 'medio') { // recostado, sujetándose la herida
        p = {...lie(t, true, ph), roll: -0.85 + br * 1.5 + turn * 0.04, fF: [0.43, -0.5 + Math.max(0, noise1(t * 0.6, i)) * 0.18], fB: [0.3, -0.52], hF: [0.16 + br, 0.42 + br], hB: [0.2, 0.36], head: 0.1 + turn * 0.18, turn: 0.3 + turn * 0.25, mood: rnd(i, 2) > 0.5 ? 'dolor' : 'triste', talk: moan, front: dibujos(wrapped(h.v), i % 2 ? bandage() : undefined)};
      } else if (h.k === 'repta') {
        const d = (t - 39.6) * 0.09; p = {...crawl(d, t), head: -0.55 + turn * 0.15, talk: moan, front: wrapped(h.v)};
      } else if (h.k === 'abajo') {
        p = {...lie(t, false, ph), hF: [0.3 + br, 0.85 + turn * 0.1], hB: [0.2, 0.7], head: -0.3 + turn * 0.2, mood: 'dolor', talk: moan, front: wrapped(h.v)};
      } else {
        const knee = Math.max(0, noise1(t * 0.5 + i, 6)) * 0.2;
        p = {...lie(t, true, ph), fF: [0.1 + knee, -0.66 + knee], hF: [0.18 + br + turn * 0.08, 0.52 + br * 2], hB: [0.12, 0.42], head: turn * 0.22, turn: 0.2 + turn * 0.3, mood: rnd(i, 5) > 0.6 ? 'miedo' : 'dolor', talk: moan, look: [turn, 0.2], front: wrapped(h.v)};
      }
      const face = h.flip ? -1 : 1, hp = p.hip as V2;
      s.set({...p, face: face as 1 | -1, hip: [hp[0], hp[1] + br * 0.4], helmet: i % 4 !== 1 && h.v !== 'cabeza'}, t + i).at((h.k === 'repta' ? h.x + face * (t - 39.6) * 0.09 : h.x), y + 0.02, h.z, camera, 1.05);
    });
    for (let i = 0; i < 60; i++) {const c = i % 5, u = ((i / 60) * 5 + t * 0.085 + c * 0.21) % 1; const [bx, bz, sz] = [[-6, -20, 4], [3.5, -22, 5], [7, -14, 3], [-7, -12, 2.6], [0, -24, 4.5]][c]; smoke.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 2 + u * 1.5, u * sz * 1.9, bz + (rnd(i, 4) - 0.5) * 2], s: sz * (0.5 + u), a: 0.75 * Math.sin(Math.PI * Math.pow(u, 0.6)), rot: i * 1.7 + t * 0.2, c: i % 3 ? '#4c4850' : '#302e38'});}
    for (let i = 0; i < 20; i++) {const u = (t * 0.18 + rnd(i, 1)) % 1; dust.set(i, {p: [-5 + rnd(i, 2) * 10 + u * 2, 0.1 + u * 0.3, -3 - rnd(i, 3) * 13], s: 0.5 + u * 1.2, a: 0.22 * Math.sin(Math.PI * u), rot: i, c: '#a89c88'});}
    tr.update(t, (i) => [(rnd(i, 3) - 0.5) * 30, 1 + rnd(i, 4) * 2, -34], (i) => [(rnd(i, 5) - 0.5) * 20, 9 + rnd(i, 6) * 5, 4], {rate: 4, speed: 40, len: 1.8, w: 0.025});
    E.update(t);
    fires.forEach(([x, z], f) => {const y = topH(x, z) + 0.25; lamps[f].intensity = 7 + noise1(t * 9, f) * 2.5;
      for (let i = 0; i < 12; i++) {const u = (t * 1.3 + i / 12 + f * 0.3) % 1; flame.set(f * 12 + i, {p: [x + (rnd(i, f + 2) - 0.5) * 0.45 * (1 - u * 0.5), y + u * 0.75, z + (rnd(i, f + 5) - 0.5) * 0.2], s: 0.42 * (1 - u * 0.7), a: 0.75 * Math.sin(Math.PI * Math.sqrt(u)), rot: i + t * 2, c: u > 0.5 ? '#ff5a18' : '#ffb040', e: 2});}
      for (let i = 0; i < 10; i++) {const u = (t * 0.45 + rnd(i, f + 9)) % 1; ember.set(f * 10 + i, {p: [x + noise1(t + i, f) * 0.5 * u, y + u * 2.6, z], s: 0.03, a: 1 - u, c: '#ffa040', e: 3});}});
    motes(ash, t, [-3, 0, -9], [3, 3, -1], '#d8c8b0', 0.55, 0.022);
    look.focus = camera.position.distanceTo(V.set(H[0].x, 0.5, lerp(H[0].z, -8.5, up))); look.focusRange = 1.8 + up * 8;
  }};
};
void clamp; void smooth;
