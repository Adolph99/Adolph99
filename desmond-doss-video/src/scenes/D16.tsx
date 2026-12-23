// 53.4–57.3 · «Ya podía salvarse. Pero mira atrás. Y reza.» De espaldas ante la red → la cámara orbita, él mira atrás (perfil) → cae de rodillas de frente.
import * as THREE from 'three';
import {Built, aim, lerp, noise1, ramp, rnd} from '../engine';
import {CargoNet, Puffs, Rope, Tracers, cyl, point, topH, wood} from '../kit';
import {Pose, Stick, front, girar, lie, mix, prayFront, stand, wrapped} from '../stick';
import {halo, motes} from './_lib';
import {cima, crestaX, muslos} from './_cima';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  const E = cima(scene, 'tarde', {seed: 31, w: 56, sunDir: [0.48, 0.12, 0.87], key: [-0.7, 0.45, -0.45], fillFrom: [-5, 1.5, 4], center: [1, 0, -2], shadowR: 7, valle: true, clutter: 0.8, smoke: 0.9, mistA: 0.14, clear: (x, z) => x > -6 && x < 6 && z > -5});
  E.key.intensity = 2.0; E.fill.intensity = 2.3; E.fill.color.set('#5a86ff'); E.back.intensity = 1.8; E.key.color.set('#ffd8b4'); scene.environmentIntensity = 0.4;
  crestaX(scene, 34, 160, 1, 5, '#2a2a44', 13); crestaX(scene, 75, 260, 4, 10, '#5a4e60', 18);
  new CargoNet(scene, 1.0, 7, 0.4);
  // estacas y red amarrada en el borde
  const red = Array.from({length: 24}, () => new Rope(scene, 6, 0.017, '#d8b470'));
  for (let i = 0; i < 16; i++) {const x = -1.2 + i * 0.3; red[i].sag([x, 0.42, -0.34], [x + 0.04, 0.02, 0.14], -0.05);}
  for (let j = 0; j < 3; j++) {const y = 0.34 - j * 0.12, z = -0.25 + j * 0.13; red[16 + j].sag([-1.2, y, z], [1.2, y, z], 0.05); red[19 + j].sag([1.2, y, z], [3.6, y, z], 0.05);}
  for (let j = 0; j < 2; j++) red[22 + j].sag([-3.6 + j * 1.2, 0.42, -0.34], [-2.4 + j * 1.2, 0.42, -0.34], 0.12);
  for (let i = 0; i < 5; i++) {const x = -2.4 + i * 1.2; scene.add(cyl(0.05, 0.07, 0.62, wood('#5a442e'), [x, 0.2, -0.3], [-0.3, 0, (rnd(i) - 0.5) * 0.2], 7));}
  // la salvación: luz clara que sube desde abajo
  point(scene, [0.3, -1.6, 1.8], '#fff0c8', 40, 14);
  const g1 = halo(scene, '#ffe6b0', 7, 0.55, [2.5, -2.2, 5]), g2 = halo(scene, '#fff4d8', 3.5, 0.45, [0.6, -1.4, 3]);
  const up = new Puffs(scene, 30, {light: '#fff2d0', shade: '#b89878', order: 5});
  const doss = new Stick('doss', 1, {ppm: 640, box: [-1.0, -0.12, 1.0, 2.15], glow: 0.09}); doss.rim = {color: '#ffd490', side: 1, k: 1}; scene.add(doss.mesh);
  const W: [number, number][] = [[1.5, -1.65], [4.6, -1.5], [7.4, -2.7], [3.4, -3.4]];
  const men = W.map((_, i) => {const s = new Stick(i % 2 ? 'recluta' : 'yanqui', 90 + i, {ppm: i < 2 ? 340 : 240, box: [-1.15, -0.25, 1.25, 1.75], glow: 0.13}); s.rim = {color: '#ffc880', side: 1, k: 0.9}; scene.add(s.mesh); return s;});
  const smoke = new Puffs(scene, 56, {light: '#c89c88', shade: '#1a1e36', order: 4}), mote = new Puffs(scene, 70, {add: true});
  const tr = new Tracers(scene, 12, '#ffd080', 5);
  const look = {...E.P.look, sun: E.sunPos, shafts: 0.22, aoRadius: 0.7, focus: 4.4, focusRange: 1.2, dof: 0.6, exposure: 0.88, bloom: 0.34, threshold: 1.3, contrast: 1.18, shadows: '#1a3680', highlights: '#ffdab0', tint: 0.45};
  const V = new THREE.Vector3(), H: [number, number] = [0, -0.75];
  return {scene, camera, look, update(t) {
    const orbit = ramp(t, 54.9, 56.0), kn = ramp(t, 56.62, 57.05), k = ramp(t, 53.4, 57.4, (x) => x);
    const phi = lerp(0.24, 1.36, orbit) + k * 0.06, dist = lerp(4.6, 4.3, k) - ramp(t, 56.5, 57.4) * 0.8;
    aim(camera, [H[0] - Math.sin(phi) * dist, lerp(1.75, 1.6, orbit) - kn * 0.22, H[1] - Math.cos(phi) * dist], [0, lerp(0.92, 0.82, k) - kn * 0.14, H[1] + (1 - orbit) * 0.15 - orbit * (0.48 - kn * 0.22)], t, 0.012);
    const br = Math.sin(t * 2.2) * 0.008;
    // 1) de espaldas ante la red: la mira y alarga la mano hacia ella
    const reach = ramp(t, 53.74, 54.35) * (1 - ramp(t, 54.85, 55.25) * 0.75);
    const esp: Pose = {...front(t), view: 'espalda', hip: [reach * 0.05, 0.83 + br * 0.4], lean: reach * 0.14, head: reach * 0.16, hF: [lerp(0.27, 0.6, reach), lerp(0.8, 1.06, reach) + Math.sin(t * 9) * 0.008 * reach], hB: [-0.27, 0.8 + br]};
    // 2) mira atrás, de perfil, hacia el humo
    const per: Pose = {...stand(t), view: 'perfil', face: -1, turn: 0.85, lean: 0.04, head: -0.03, fF: [0.18, 0], fB: [-0.18, 0], hF: [0.16, 0.84 + br], hB: [-0.16, 0.82], mood: t < 55.8 ? 'asombro' : 'triste', look: [0.7, 0]};
    // 3) de frente, cae de rodillas y junta las manos
    const fr: Pose = {...front(t), mood: 'triste', look: [0, -0.2], head: 0};
    const pr = prayFront(t);
    const rod: Pose = {...mix(fr, pr, kn), view: 'frente', mood: t < 56.9 ? 'triste' : 'cerrado', talk: 0, front: muslos(kn)};
    let p = girar(esp, per, ramp(t, 55.22, 55.55));
    if (t >= 56.4) p = girar(per, rod, ramp(t, 56.45, 56.72));
    doss.set(p, t).at(H[0], 0, H[1], camera);
    men.forEach((s, i) => {const [x, z] = W[i], w = Math.sin(t * 2.7 + i * 2.2), pide = i === 0 ? ramp(t, 55.3, 56) : i === 1 ? 0.7 : 0;
      s.set({...lie(t, true, i * 2), face: -1, roll: -0.95 - w * 0.05, fF: [0.42, -0.51], fB: [0.31, -0.51], hF: [lerp(0.22, 0.48 + w * 0.06, pide), lerp(0.45 + w * 0.03, 0.9, pide)], mood: i % 2 ? 'dolor' : 'miedo', talk: Math.max(0, w) * 0.5, turn: 0.25, head: w * 0.08, front: wrapped(i % 2 ? 'brazo' : 'cabeza'), helmet: i === 3}, t + i).at(x, topH(x, z) + 0.03, z, camera);});
    for (let i = 0; i < 56; i++) {const c = i % 4, u = ((i / 56) * 4 + t * 0.08 + c * 0.27) % 1; const [bx, bz, sz] = [[6.5, -3.5, 2.6], [12, -4, 4], [4, -7, 2.8], [18, -2, 4.5]][c]; smoke.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 2, u * sz * 1.8, bz + (rnd(i, 4) - 0.5) - u], s: sz * (0.5 + u), a: 0.8 * Math.sin(Math.PI * Math.pow(u, 0.6)), rot: i * 1.7 + t * 0.2, c: i % 3 ? '#54424a' : '#302838'});}
    for (let i = 0; i < 30; i++) {const u = (t * 0.1 + rnd(i, 7)) % 1; up.set(i, {p: [-2 + rnd(i, 8) * 7 + noise1(t * 0.3 + i, 2) * 0.3, -2.6 + u * 2.6, 2 + rnd(i, 9) * 4], s: 1.2 + rnd(i, 10) * 1.6, a: 0.3 * Math.sin(Math.PI * u), rot: i + t * 0.1, c: '#ffedcc'});}
    tr.update(t, (i) => [20 + rnd(i, 3) * 8, 1 + rnd(i, 4) * 2, -16], (i) => [2 + rnd(i, 5) * 8, 2 + rnd(i, 6) * 3, 8], {rate: 7, speed: 30, len: 1.4, w: 0.016});
    motes(mote, t, [-1.5, 0, -2], [2.5, 2.6, 0.6], '#ffc070', 0.75, 0.018);
    E.update(t); g1.material.opacity = 0.85 + noise1(t, 3) * 0.15; g2.material.opacity = 1 - kn * 0.5;
    look.focus = camera.position.distanceTo(V.set(H[0], 1.0 - kn * 0.2, H[1])); look.focusRange = 1.2;
  }};
};
