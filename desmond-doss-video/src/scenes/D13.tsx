// 43.9–46.4 · «Nadie... menos uno.» Agachado en el borde, de perfil mirando al humo; en «menos uno» gira de frente, se ajusta el casco y se pone en pie contra el sol bajo.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {CargoNet, Puffs, Rope, cyl, topH, wood} from '../kit';
import {Pose, Stick, front, girar, mix, stand} from '../stick';
import {halo, motes} from './_lib';
import {cima, crestaX} from './_cima';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, 0.5625, 0.1, 500);
  const E = cima(scene, 'tarde', {seed: 23, w: 56, sunDir: [0.84, 0.12, 0.54], key: [-0.75, 0.45, -0.35], fillFrom: [-3, 1.5, 6], center: [1, 0, -2], shadowR: 6, valle: true, clutter: 0.8, smoke: 0.9, mistA: 0.14, clear: (x, z) => x > -5 && x < 3.5 && z > -4.5});
  E.key.intensity = 2.0; E.fill.intensity = 2.3; E.fill.color.set('#5a86ff'); E.back.intensity = 1.8; E.key.color.set('#ffd8b8'); scene.environmentIntensity = 0.35;
  crestaX(scene, 34, 160, 1, 5, '#2a2a44', 3); crestaX(scene, 75, 260, 4, 10, '#5a4e60', 8);
  new CargoNet(scene, 1.2, 7, 0.4);
  const rope = [0, 1, 2].map(() => new Rope(scene, 10, 0.022, '#d2b070'));
  for (let i = 0; i < 4; i++) {const x = -0.7 + i * 1.25; scene.add(cyl(0.05, 0.07, 0.6, wood('#5a442e'), [x, 0.2, -0.3], [-0.3, 0, (rnd(i) - 0.5) * 0.2], 7)); if (i < 3) rope[i].sag([x, 0.42, -0.38], [x + 1.25, 0.42, -0.38], 0.12);}
  const doss = new Stick('doss', 1, {ppm: 820, box: [-0.85, -0.1, 0.9, 2.15], glow: 0.08}); doss.rim = {color: '#ffcf80', side: 1, k: 1}; scene.add(doss.mesh);
  const smoke = new Puffs(scene, 50, {light: '#d8a888', shade: '#1c2038', order: 4}), mote = new Puffs(scene, 80, {add: true}), ash = new Puffs(scene, 40, {light: '#b8b0b0', shade: '#585460'});
  const sunGlow = halo(scene, '#ff8a38', 7, 0.45, [28, 2.6, 13]);
  // la red amarrada a las estacas, cayendo por el borde
  const red = Array.from({length: 22}, () => new Rope(scene, 6, 0.016, '#c2a064'));
  for (let i = 0; i < 16; i++) {const x = -0.9 + i * 0.3; red[i].sag([x, 0.4, -0.36], [x + 0.04, 0.02, 0.12], -0.05);}
  for (let j = 0; j < 3; j++) {const y = 0.32 - j * 0.12, z = -0.27 + j * 0.13; red[16 + j].sag([-0.9, y, z], [1.2, y, z], 0.05); red[19 + j].sag([1.2, y, z], [3.6, y, z], 0.05);}
  const look = {...E.P.look, sun: E.sunPos, shafts: 0.18, aoRadius: 0.6, focus: 3, focusRange: 0.8, dof: 0.85, exposure: 0.84, bloom: 0.28, threshold: 1.4, contrast: 1.2, shadows: '#1a3680', highlights: '#ffd8ae', tint: 0.45};
  const V = new THREE.Vector3();
  return {scene, camera, look, update(t) {
    const k = ramp(t, 43.9, 46.5, (x) => x), rise = ramp(t, 45.4, 46.0);
    aim(camera, [lerp(-3.8, -3.15, easeOut(k)), lerp(1.12, 0.98, k) + rise * 0.1, lerp(-1.25, -1.05, k)], [0, lerp(0.76, 0.78, k) + rise * 0.24, lerp(-0.82, -0.8, k)], t, 0.008);
    const br = Math.sin(t * 2.4) * 0.008;
    // 1) agachado, de perfil, mirando al humo (a la izquierda)
    const sad = ramp(t, 44.3, 44.7) * (1 - ramp(t, 44.9, 45.1));
    const perfil: Pose = {...stand(t), view: 'perfil', face: -1, turn: 0.85, hip: [-0.06, 0.46 + br * 0.5], lean: 0.3 + br + sad * 0.06, head: -0.1 + sad * 0.3, fF: [0.26, 0], fB: [-0.34, 0.02], hF: [0.33, 0.62 + br], hB: [0.36, 0.14], mood: sad > 0.5 ? 'triste' : 'serio', look: [0.7 - sad * 0.3, -sad * 0.5]};
    // 2) gira de frente, aún agachado
    const bajo: Pose = {...front(t), hip: [0, 0.48], head: 0, fF: [0.2, 0], fB: [-0.2, 0], hF: [0.24, 0.55], hB: [-0.24, 0.55], mood: 'foco'};
    // 3) se ajusta el casco y la correa mientras se levanta
    const pie: Pose = {...front(t), fF: [0.18, 0], fB: [-0.18, 0], hip: [0, 0.82 + br * 0.4], head: -0.03, hF: [0.27, 0.8], hB: [-0.27, 0.8], mood: 'foco', lean: 0};
    const casco = ramp(t, 45.42, 45.66) * (1 - ramp(t, 45.98, 46.2));
    const alza = mix(bajo, pie, rise);
    const tug = Math.sin(ramp(t, 45.68, 45.95) * Math.PI) * 0.05;
    const firme: Pose = {...alza, head: casco * (-0.06 + tug), hF: [lerp(alza.hF[0], 0.24, casco), lerp(alza.hF[1], alza.hip[1] + 0.9 - tug, casco)], hB: [lerp(alza.hB[0], -0.1, casco), lerp(alza.hB[1], alza.hip[1] + 0.3 - tug, casco)], look: [0, ramp(t, 46.0, 46.2) * 0.25]};
    doss.set(girar(perfil, firme, ramp(t, 45.1, 45.38)), t).at(0, 0, -0.85, camera);
    // humo que pasa despacio, hacia la izquierda del cuadro
    for (let i = 0; i < 50; i++) {const c = i % 3, u = ((i / 50) * 3 + t * 0.07 + c * 0.3) % 1; const [bx, bz, sz] = [[7, -4.5, 2.6], [14, -5, 4], [10, 5, 3]][c]; smoke.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 2, -0.3 + u * sz * 1.7, bz + (rnd(i, 4) - 0.5) - u * 1.5], s: sz * (0.5 + u), a: 0.7 * Math.sin(Math.PI * Math.pow(u, 0.6)), rot: i * 1.7 + t * 0.2, c: i % 3 ? '#5a4650' : '#342c40'});}
    for (let i = 0; i < 40; i++) {const u = (t * 0.12 + rnd(i, 7)) % 1; ash.set(i, {p: [-1.5 + rnd(i, 8) * 4 + noise1(t * 0.6 + i, 3) * 0.2, 2.6 - u * 2.6, -2.2 + rnd(i, 9) * 2.4 - u * 0.5], s: 0.018 + rnd(i, 10) * 0.022, a: 0.8 * Math.sin(Math.PI * u), c: '#d0c8c4'});}
    motes(mote, t, [-1.2, 0, -2], [2.5, 2.4, 0.4], '#ffb860', 0.8, 0.018);
    E.update(t); sunGlow.material.opacity = 0.6 + rise * 0.4;
    look.shafts = 0.14 + rise * 0.1; look.focus = camera.position.distanceTo(V.set(0, 1.1, -0.85));
  }};
};
void topH;
