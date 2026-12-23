// 2.4–5.0 · «Uno de los suyos le juró que no volvería vivo.» Barracón de noche, lluvia: el burlón lo tiene agarrado de la pechera contra la litera.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, noise1, ramp} from '../engine';
import {box, cyl, mat} from '../kit';
import {Stick, V2, stand} from '../stick';
import {barracon} from './_barracon';
import {fill, ln} from './_lib';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 60);
  const bar = barracon(scene, {camera, watchers: false, back: -4.3});
  // los que miran: uno sentado en cada litera alta y otro de pie al fondo del pasillo
  const gawk = [0, 1, 2].map((i) => {const s = new Stick(i === 1 ? 'burlon' : 'recluta', 30 + i, {ppm: 300, glow: 0.07, box: [-1.05, -0.65, 1.25, 2.05]}); s.rim = {color: '#ffc27a', side: i === 0 ? 1 : -1, k: 0.45}; scene.add(s.mesh); return s;});
  // poste de litera en primer término contra el que lo aplasta
  const iron = mat('#4a4e58', 0.4, {metalness: 0.75});
  scene.add(cyl(0.035, 0.035, 2.3, iron, [-0.66, 1.15, -0.22], [0, 0, 0], 10), box(0.05, 0.08, 1.2, iron, [-0.66, 1.62, -0.8]), box(0.05, 0.08, 1.2, iron, [-0.66, 0.55, -0.8]), box(0.1, 0.16, 1.15, mat('#5f6238', 1), [-0.72, 1.72, -0.82]));
  const doss = new Stick('dossCampo', 1, {ppm: 620}), bully = new Stick('burlon', 3, {ppm: 620, box: [-0.9, -0.1, 1.3, 2.1]});
  doss.rim = {color: '#8fb0ff', side: -1, k: 0.8}; bully.rim = {color: '#ffc27a', side: -1, k: 0.9}; scene.add(doss.mesh, bully.mesh);
  fill(scene, [2.5, 1.5, 3], '#ffb070', 0.45);
  const look = {exposure: 1.12, bloom: 0.45, aoRadius: 0.5, focus: 3, focusRange: 0.9, dof: 0.75, sat: 1, contrast: 1.1, shadows: '#24386e', highlights: '#ffd2a0', tint: 0.38, vignette: 0.6, flash: 0};
  return {scene, camera, look, update(t) {
    bar.update(t);
    const k = ramp(t, 2.4, 5.2, (x) => x), e = easeOut(k);
    // sacudidas: tirón al empezar y en «juró» y «vivo»
    const jolt = [2.45, 3.35, 4.3].reduce((s, a) => s + (t > a ? Math.exp(-(t - a) * 7) * Math.sin((t - a) * 34) : 0), 0);
    const push = [2.45, 3.35, 4.3].reduce((s, a) => s + (t > a ? Math.exp(-(t - a) * 3.5) : 0), 0);
    aim(camera, [lerp(0.3, -0.01, e), lerp(1.3, 1.4, k), lerp(4.15, 3.42, e)], [-0.01, lerp(1.2, 1.3, k), -0.1], t, 0.012 + Math.abs(jolt) * 0.02, jolt * 0.008);
    const cam = camera.position; look.focus = cam.z;
    const speak = Math.max(0, Math.sin(t * 15) * 0.6 + noise1(t * 9, 4) * 0.5);
    const b = Math.sin(t * 2.3) * 0.008;
    // protagonista: espalda contra el poste, manos abajo, le aguanta la mirada
    const dx = -0.29 - push * 0.035;
    doss.set({...stand(t), hip: [-0.02, 0.83 + jolt * 0.012], lean: -0.09 - push * 0.05, head: 0.02 - push * 0.04 + ramp(t, 4.3, 4.8) * 0.07, turn: 0.9, view: 'perfil', hF: [0.02, 0.77 + b], hB: [-0.2, 0.82], fF: [0.14, 0], fB: [-0.12, 0], mood: t > 3.3 && t < 3.55 ? 'cerrado' : 'serio', look: [0.9, 0.05], helmet: false}, t).at(dx, 0, -0.1, camera);
    // burlón: agarra la pechera (mano trasera) y clava el dedo ante su cara
    const bx = 0.54 - push * 0.04 + jolt * 0.012, lean = 0.2 + push * 0.07 + noise1(t * 2.2, 8) * 0.02;
    const grab: V2 = [bx - (dx + 0.1), 1.2 + jolt * 0.02];
    const jab = Math.max(0, Math.sin(t * 7.5)) * 0.055;
    const point: V2 = [bx - (dx + 0.36) + jab, 1.37 + jab * 0.5];
    bully.set({...stand(t, 3), face: -1, hip: [0.05, 0.8], lean, head: 0.09 + Math.sin(t * 8) * 0.03, turn: 0.9, view: 'perfil', hF: point, hB: grab, fF: [0.34, 0], fB: [-0.28, 0], mood: 'dolor', look: [1, -0.05], talk: speak, helmet: false,
      mid: (c, j) => {ln(c, [[j.sh[0], j.sh[1]], j.elB, j.hB], 0.095, '#17120f'); ln(c, [[j.sh[0], j.sh[1]], j.elB, j.hB], 0.064, '#f4ead8'); ln(c, [[j.sh[0], j.sh[1]], [lerp(j.sh[0], j.elB[0], 0.45), lerp(j.sh[1], j.elB[1], 0.45)]], 0.078, '#cfc8b4'); const [x, y] = j.hB; c.fillStyle = '#a39f6e'; c.strokeStyle = '#17120f'; c.lineWidth = 0.014; c.beginPath(); for (const [i, [a, b2]] of [[-0.02, 0.085], [0.04, 0.045], [0.085, 0.04], [0.065, -0.01], [0.075, -0.055], [0.02, -0.045], [-0.01, -0.08]].entries()) c[i ? 'lineTo' : 'moveTo'](x + a, y + b2); c.closePath(); c.fill(); c.stroke(); c.fillStyle = '#17120f'; c.beginPath(); c.arc(x, y, 0.062, 0, 7); c.fill(); c.fillStyle = '#f4ead8'; c.beginPath(); c.arc(x, y, 0.046, 0, 7); c.fill(); ln(c, [[x - 0.01, y + 0.015], [x + 0.035, y + 0.02]], 0.008, '#17120f'); ln(c, [[x - 0.012, y - 0.014], [x + 0.033, y - 0.012]], 0.008, '#17120f');},
      front: (c, j) => {const [x, y] = j.hF; ln(c, [[x, y + 0.012], [x + 0.11, y + 0.085]], 0.052, '#17120f'); ln(c, [[x, y + 0.012], [x + 0.108, y + 0.083]], 0.028, '#f4ead8');}}, t).at(bx, 0, -0.05, camera);
    gawk.forEach((g, i) => {
      const br = Math.sin(t * 2 + i) * 0.008, lean = 0.3 + Math.sin(t * 1.1 + i * 2) * 0.05 + ramp(t, 3.2 + i * 0.3, 3.9 + i * 0.3) * 0.12, top = i < 2;
      g.set({...stand(t, i), face: i === 0 ? 1 : -1, hip: top ? [0, 0.12] : [0, 0.83], lean: top ? lean : 0.05, head: -0.02 + noise1(t, i) * 0.06, turn: 0.45, fF: top ? [0.36, -0.36] : [0.13, 0], fB: top ? [0.24, -0.42] : [-0.11, 0], hF: top ? [0.32, 0.3 + br] : [0.18, 0.95], hB: top ? [0.24, 0.3] : [-0.14, 0.8], mood: i === 1 ? 'sonrisa' : 'asombro', look: [0.7, -0.4], helmet: false}, t).at([-0.93, 0.93, 0.06][i], top ? 1.52 : 0, [-1.75, -1.75, -2.9][i], camera);
    });
    // relámpago en «no volvería vivo»
    const f = [3.82, 3.98].reduce((s, a) => s + (t > a ? Math.exp(-(t - a) * 16) : 0), 0);
    look.flash = f * 0.09; bar.hemi.intensity = 0.9 + f * 3.5; bar.skyM.color.setScalar(1 + f * 5);
  }};
};
