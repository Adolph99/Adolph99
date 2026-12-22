// 20.7–25.25 · «Heinrich mira al mar desde su búnker. Y el mar está lleno de barcos.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, ramp, rnd} from '../engine';
import {Puffs, Tracers, fog, point, sky, sun} from '../kit';
import {Stick, helmetTexture, mix, stand, walk} from '../stick';
import {Y0, makeCoast, seaFog} from './_costa';
import {makeBunker} from './_bunkerInt';
import {helmetUp, makeMG, holdMG} from './_arma';

const C1 = 23.02, C2 = 23.72;
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.05, 1200);
  const s = sky(scene, {top: '#3f566c', mid: '#8a979c', horizon: '#eacb9c', ground: '#4b5258', sunDir: [0.25, 0.2, -1], sunColor: '#ffd098', clouds: 0.7, cloudLight: '#f2dcbc', cloudDark: '#55606a', sunPower: 7, glow: 0.55, envK: 0.32, seed: 3});
  fog(scene, '#b3a795', 0.0028);
  sun(scene, [0.22, 0.4, -1], '#ffd6a4', 3.6, 5, [0, Y0 + 1, 1], 1024);
  const coast = makeCoast(scene, {ships: 49, balloons: 12, men: 0, craft: 16, obstacles: 46, grass: 500});
  const bk = makeBunker(scene);
  coast.fleet.children.forEach((c) => c.scale.multiplyScalar(1.35));
  bk.floorCas.mesh.visible = false;
  const mg = makeMG(); scene.add(mg.g); holdMG(mg.g, new THREE.Vector3(0.78, Y0 + 1.24, 0.38), new THREE.Vector3(-0.08, 0, -1));
  const hein = new Stick('soldado', 1, {ppm: 520, box: [-0.85, -0.1, 1.05, 2.05], glow: 0.2}); scene.add(hein.mesh);
  const close = new Stick('soldado', 1, {ppm: 1000, box: [-0.5, 0.85, 0.75, 2.05], glow: 0.2}); scene.add(close.mesh);
  const eye = point(scene, [0, Y0 + 1.6, 0], '#ffe2b8', 0, 3), rimL = point(scene, [-0.9, Y0 + 2, 1.6], '#7fa6d8', 0, 3);
  const smoke = new Puffs(scene, 120, {light: '#f4dcc0', shade: '#57545a'}), glowP = new Puffs(scene, 40, {add: true});
  const tr = new Tracers(scene, 10, '#ffe2a0', 6);
  const helm = helmetTexture('de').image as HTMLCanvasElement;
  const look: Built['look'] = {exposure: 1, sun: null, shafts: 0, shaftColor: '#ffd8a0', bloom: 0.45, ao: 1, aoRadius: 0.55, sat: 0.92, contrast: 1.1, shadows: '#22405a', highlights: '#ffdcaa', tint: 0.4};
  return {scene, camera, look, update(t) {
    const cut = t < C1 ? 0 : t < C2 ? 1 : 2;
    hein.mesh.visible = cut === 0; close.mesh.visible = cut === 1; mg.g.visible = cut !== 1; eye.intensity = 0; rimL.intensity = 0;
    if (cut === 0) {
      const d = ramp(t, 20.6, 22.2, (k) => k) * 1.55, k = d / 1.55;
      const pos = new THREE.Vector3(lerp(0.75, 0.15, k), Y0, lerp(1.95, 0.55, k));
      const push = ramp(t, 20.7, 23.1);
      camera.fov = 46; aim(camera, [lerp(2.75, 2.15, push), Y0 + lerp(1.95, 1.72, push), lerp(4.35, 3.55, push)], [lerp(0.1, 0.02, push), Y0 + lerp(1.05, 1.22, push), lerp(0.55, 0.3, push)], t, 0.012);
      const lean = ramp(t, 22.0, 22.65);
      const w = walk(d, t), rest = {...stand(t), hF: [0.42, 1.1] as [number, number], hB: [0.52, 1.11] as [number, number], lean: 0.2, hip: [-0.02, 0.8] as [number, number], fF: [0.14, 0] as [number, number], fB: [-0.2, 0] as [number, number], head: 0.02};
      const p = mix(w, rest, lean);
      hein.set({...p, face: 1, turn: lerp(0.8, 0.65, lean), mood: t < 22.45 ? 'serio' : 'neutral', look: [lerp(0.2, 0.9, lean), 0.05]}, t).at(pos.x, pos.y, pos.z, camera);
      hein.rim = {color: '#ffe0b4', side: 1, k: 0.9};
      eye.position.set(0.9, Y0 + 1.75, 0.35); eye.intensity = 2.2; rimL.position.set(-1.2, Y0 + 2.1, 2.2); rimL.intensity = 2;
      Object.assign(look, {exposure: 1.06, shafts: 0.5, sun: new THREE.Vector3(0.3, Y0 + 1.85, -2.5), focus: camera.position.distanceTo(pos), focusRange: 1.6, dof: 0.5, vignette: 0.66, flash: 0, bloom: 0.45});
    } else if (cut === 1) {
      const u = (t - C1) / (C2 - C1), F = new THREE.Vector3(0.1, Y0, 0.6);
      camera.fov = 34; aim(camera, [lerp(2.05, 1.8, u), Y0 + 1.48, lerp(-0.05, 0.08, u)], [0.12, Y0 + 1.47, 0.58], t, 0.005);
      const w = ramp(t, C1 + 0.08, C1 + 0.3, easeOut);
      close.rim = {color: '#ffd9a0', side: 1, k: 0.7};
      close.set({...stand(t), hip: [-0.02, 0.8], lean: 0.14 - w * 0.07, head: -w * 0.09, turn: 0.75, hF: [0.42, 1.1], hB: [0.52, 1.11], mood: t < C1 + 0.14 ? 'neutral' : 'asombro', helmet: false, look: [lerp(0.8, 0.45, w), -0.3],
        // el brillo de la tronera en los ojos
        front: (c, j) => {const f = 0.75 * 0.085, sx = 0.072 * (1 - 0.75 * 0.25); c.fillStyle = `rgba(255,236,190,${0.55 + 0.45 * w})`; for (const k of [-1, 1]) {c.beginPath(); c.arc(j.headC[0] + f + k * sx + 0.012, j.headC[1] + 0.004, 0.005 + 0.003 * w, 0, 7); c.fill();}
          helmetUp(helm, c, j.headC, 0.1 + 0.012 * w, 0.07 + 0.07 * w);}}, t).at(F.x, F.y - w * 0.0, F.z, camera);
      eye.position.set(1.2, Y0 + 1.6, -0.1); eye.intensity = 0.6 + w * 0.9; rimL.position.set(-0.8, Y0 + 2, 1.5); rimL.intensity = 2.5;
      Object.assign(look, {exposure: 0.98, shafts: 0, sun: null, focus: camera.position.distanceTo(F) , focusRange: 0.35, dof: 0.9, vignette: 0.7, flash: 0.06 * (1 - clamp(u * 5)), bloom: 0.25});
    } else {
      const u = clamp((t - C2) / (25.45 - C2)), k = easeOut(u);
      camera.fov = lerp(74, 62, k); aim(camera, [0.35 - k * 0.55, Y0 + lerp(1.62, 1.95, k), lerp(0.95, -2.3, k)], [-0.05 - k * 0.3, Y0 + lerp(1.3, -0.1, k), -14], t, 0.012);
      mg.g.visible = u < 0.3;
      Object.assign(look, {exposure: 0.82, shafts: 0.25, sun: s.sunPos, focus: 60, focusRange: 300, dof: 0, vignette: 0.55, flash: 0.14 * (1 - clamp(u * 7)), bloom: 0.3});
    }
    camera.updateProjectionMatrix();
    bk.update(t, cut === 2 ? 0.3 : 1);
    coast.update(t, camera, 1.4);
    // flota: humo de chimeneas, fogonazos de la artillería naval y bengalas
    const ships = coast.fleet.children;
    for (let i = 0; i < 60; i++) {const sh = ships[(i % 12) * 3 + 1], u = (i / 60 * 12 + t * 0.09) % 1, q = i % 12; smoke.set(i, {p: [sh.position.x + u * 14 + q, 9 + u * 20, sh.position.z], s: 4 + u * 12, a: 0.55 * Math.sin(Math.PI * Math.sqrt(u)), rot: rnd(i, 2) * 6 + t * 0.1, c: '#4a4548'});}
    for (let i = 0; i < 9; i++) {const t0 = 23.75 + i * 0.19 + rnd(i, 7) * 0.08 - (i % 3 === 2 ? 0.9 : 0), d = t - t0, sh = ships[(i * 11 + 3) % ships.length]; const on = d > 0 && d < 1.6;
      glowP.set(i, {p: [sh.position.x - 8, 6, sh.position.z + 6], s: 13 + d * 14, a: on ? Math.exp(-d * 8) : 0, c: '#ffab4a', e: 5, rot: i});
      smoke.set(60 + i, {p: [sh.position.x - 8 - d * 3, 6 + d * 3, sh.position.z + 8], s: 6 + d * 9, a: on ? 0.75 * clamp(d * 10) * (1 - d / 1.6) : 0, c: '#d6c4ac', rot: i * 2});}
    for (let i = 0; i < 4; i++) {const t0 = 23.6 + i * 0.22, d = t - t0, x = [-38, 26, -8, 48][i], y = [30, 38, 46, 24][i] - d * 2.5, z = -170 - i * 14;
      glowP.set(20 + i, {p: [x + d, y, z], s: 6 * (0.85 + 0.15 * Math.sin(t * 40 + i)), a: d > 0 ? 1 : 0, c: i % 2 ? '#ff5a3a' : '#ffe08a', e: 5});
      for (let k = 0; k < 7; k++) smoke.set(70 + i * 7 + k, {p: [x + d - k * 0.5, y + k * 2.4, z], s: 2 + k * 0.7, a: d > 0 ? 0.6 * (1 - k / 7) : 0, c: '#d8ccc0', rot: k});}
    seaFog(smoke, t, 98, 22, '#c9bba8', 0.22, {x: 340, z0: -230, z1: -380, y: 4, size: 45});
    tr.update(t, (i) => [-40 + rnd(i) * 80, 3, -110 - rnd(i, 2) * 60], (i) => [-60 + rnd(i, 3) * 120, 30 + rnd(i, 4) * 30, -20], {rate: 6, speed: 90, len: 3.5, w: 0.09, on: cut === 2});
  }};
};
