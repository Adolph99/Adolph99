// 57.3–60.8 · «Señor, ayúdame a salvar a uno más.» Primerísimo plano DE FRENTE rezando; en 60.2 abre los ojos, decididos.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Boom, Puffs, Tracers} from '../kit';
import {Draw, Pose, Stick, prayFront} from '../stick';
import {halo, ln, motes} from './_lib';
import {cima, crestaX, dibujos, rodillas} from './_cima';

/** Manos juntas en oración: dos palmas en punta con los dedos hacia arriba. */
const manosJuntas = (y: number): Draw => (c) => {
  for (const s of [-1, 1]) {c.beginPath(); c.moveTo(s * 0.092, y - 0.052); c.quadraticCurveTo(s * 0.088, y + 0.045, s * 0.02, y + 0.135); c.quadraticCurveTo(s * 0.002, y + 0.15, 0, y + 0.12); c.lineTo(0, y - 0.06); c.quadraticCurveTo(s * 0.05, y - 0.075, s * 0.092, y - 0.052); c.closePath(); c.fillStyle = s < 0 ? '#e2d2bc' : '#f4ead8'; c.fill(); c.strokeStyle = '#17120f'; c.lineWidth = 0.014; c.stroke();
    for (let i = 0; i < 2; i++) ln(c, [[s * (0.022 + i * 0.024), y + 0.092 - i * 0.034], [s * (0.008 + i * 0.012), y + 0.018 - i * 0.022]], 0.0065, 'rgba(90,55,35,.6)');
  }
  ln(c, [[0, y - 0.055], [0, y + 0.118]], 0.008, '#17120f');
};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 0.5625, 0.1, 500);
  const E = cima(scene, 'tarde', {seed: 37, w: 56, sunDir: [0.975, 0.15, 0.15], key: [-0.62, 0.4, -0.66], fillFrom: [-2, 1, 4], center: [1, 0, -1], shadowR: 3, valle: true, clutter: 0.8, smoke: 1, mistA: 0.16, clear: (x, z) => x > -5 && x < 3 && z > -4});
  E.key.intensity = 2.1; E.fill.intensity = 2.4; E.fill.color.set('#5a86ff'); E.back.intensity = 2.2; E.key.color.set('#ffd6b0'); scene.environmentIntensity = 0.4;
  crestaX(scene, 30, 160, 0.6, 3.6, '#2a2a44', 23); crestaX(scene, 75, 260, 3, 8, '#584c60', 28);
  const doss = new Stick('doss', 1, {ppm: 1150, box: [-0.56, 0.0, 0.56, 1.72], glow: 0.1}); doss.rim = {color: '#ffd490', side: 1, k: 1}; scene.add(doss.mesh);
  const far = new Puffs(scene, 70, {light: '#e8b490', shade: '#1a1e36', order: 4}), fx = new Puffs(scene, 68, {light: '#e8c0a0', shade: '#2c2840', order: 6}), fire = new Puffs(scene, 68, {add: true, order: 7}), ash = new Puffs(scene, 46, {light: '#d8d0cc', shade: '#7a727c', order: 8}), mote = new Puffs(scene, 90, {add: true, order: 9}), beam = new Puffs(scene, 7, {add: true, order: 3});
  for (let i = 0; i < 68; i++) {fx.hide(i); fire.hide(i);}
  const booms = [new Boom(scene, fx, fire, 0, [13, 0, 0.0], 58.25, 0.9), new Boom(scene, fx, fire, 34, [11, 0, -3.2], 59.55, 0.8)];
  const lamps = [halo(scene, '#ff8a30', 3.2, 1.4, [9, 0.6, -1.5]), halo(scene, '#ffb050', 2.4, 0.8, [12, 0.5, 2.2])];
  const tr = new Tracers(scene, 14, '#ffd080', 5);
  const look = {...E.P.look, sun: E.sunPos, shafts: 0.35, aoRadius: 0.35, focus: 2.2, focusRange: 0.3, dof: 1, exposure: 0.86, bloom: 0.42, threshold: 1.25, contrast: 1.16, vignette: 0.75, shadows: '#1a3680', highlights: '#ffdab0', tint: 0.45, flash: 0};
  const V = new THREE.Vector3();
  return {scene, camera, look, update(t) {
    const k = ramp(t, 57.3, 61, (x) => x), ojos = t >= 60.2, fuerza = ramp(t, 60.2, 60.5);
    aim(camera, [lerp(-2.75, -2.3, smooth(k * 0.9)), lerp(1.04, 1.08, k), lerp(-0.62, -0.72, k)], [0, lerp(1.0, 1.04, k), -0.75], t, 0.0035);
    // labios: sílabas entre 57.62 y 60.07
    const habla = t > 57.62 && t < 60.07 && !(t > 57.98 && t < 58.14) ? clamp(Math.abs(Math.sin(t * 13.5)) * 1.15 - 0.3 + noise1(t * 9, 3) * 0.2) : 0;
    const p = prayFront(t), br = Math.sin(t * 2.1) * 0.006;
    const alza = ramp(t, 60.12, 60.45);
    const pose: Pose = {...p, hip: [noise1(t * 0.4, 2) * 0.008, 0.42 + br + alza * 0.012], lean: noise1(t * 0.5, 4) * 0.02, head: lerp(0.07 + noise1(t * 0.7, 6) * 0.035 + habla * 0.012, -0.015, alza), mood: ojos ? (fuerza > 0.5 ? 'foco' : 'serio') : 'cerrado', talk: habla * 0.75, look: [0, ojos ? 0.1 : -0.4], hF: [0.052, 0.8 + br], hB: [-0.052, 0.8 + br]};
    // el casco tapa las cejas del núcleo: ceño decidido dibujado bajo el ala al abrir los ojos
    const ceno: Draw = (c, j) => {if (!ojos) return; const [x, y] = j.headC; for (const e of [-1, 1]) ln(c, [[x + e * 0.11, y + 0.052 + 0.012 * fuerza], [x + e * 0.035, y + 0.05 - 0.014 * fuerza]], 0.019, '#17120f');};
    pose.front = dibujos(rodillas(1), manosJuntas(0.87 + br), ceno);
    doss.set(pose, t).at(0, 0, -0.75, camera);
    // fragor desenfocado detrás
    for (let i = 0; i < 70; i++) {const c = i % 5, u = ((i / 70) * 5 + t * 0.09 + c * 0.23) % 1; const [bx, bz, sz] = [[7, -2.6, 1.8], [11, 1.8, 2.6], [15, -5, 4], [9, 3.6, 2], [20, 0, 5]][c]; far.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 1.5, -0.2 + u * sz * 1.9, bz + (rnd(i, 4) - 0.5) - u * 0.8], s: sz * (0.45 + u * 0.9), a: 0.72 * Math.sin(Math.PI * Math.pow(u, 0.6)), rot: i * 1.7 + t * 0.2, c: i % 3 ? '#5a4650' : '#2e2838'});}
    booms.forEach((x) => x.update(t)); booms.forEach((x) => (x.light.intensity *= 0.3));
    lamps.forEach((l, i) => {l.material.opacity = 0.7 + noise1(t * 7, i) * 0.3;});
    tr.update(t, (i) => [18 + rnd(i, 3) * 8, 0.6 + rnd(i, 4) * 1.6, -9], (i) => [6 + rnd(i, 5) * 8, 1 + rnd(i, 6) * 2.6, 9], {rate: 8, speed: 26, len: 1.1, w: 0.018});
    // haz de sol, polvo en el haz y ceniza que cae
    for (let i = 0; i < 7; i++) beam.set(i, {p: [0.5 + i * 0.05, 1.5 + (rnd(i, 1) - 0.5) * 0.25, -0.75 + 0.55 - i * 0.14], s: 0.09 + rnd(i, 2) * 0.13, sy: 12, rot: -0.78, a: (0.11 + 0.04 * noise1(t * 0.8, i)) * (1 + fuerza * 0.4), c: '#ffc878'});
    motes(mote, t, [-0.55, 0.55, -1.25], [0.6, 1.75, -0.25], '#ffcc80', 0.85, 0.008);
    for (let i = 0; i < 46; i++) {const v = 0.1 + rnd(i, 7) * 0.09, u = (t * v + rnd(i, 8)) % 1; ash.set(i, {p: [-0.7 + rnd(i, 9) * 2.6 + Math.sin(t * 1.3 + i) * 0.035, 2.2 - u * 1.9, -0.75 + (rnd(i, 10) - 0.55) * 1.3 + Math.cos(t + i) * 0.02], s: 0.008 + rnd(i, 11) * 0.02, a: 0.85 * Math.sin(Math.PI * u), rot: i + t, c: '#c8c0c0'});}
    E.update(t);
    look.focus = camera.position.distanceTo(V.set(0, 1.1, -0.75)); look.shafts = 0.3 + fuerza * 0.2;
  }};
};
