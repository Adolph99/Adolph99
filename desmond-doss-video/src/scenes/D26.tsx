// 107.55–112.45 · «El presidente le entrega la Medalla de Honor. A un soldado que nunca disparó una bala.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, mat, point, wood} from '../kit';
import {Draw, Pose, Stick, front, stand} from '../stick';
import {casaBlanca} from './_casablanca';
import {dot, fill, halo, ln, motes} from './_lib';

const Z = -9; // tarima de la ceremonia
const star = (c: CanvasRenderingContext2D, x: number, y: number, k = 1) => {ln(c, [[x - 0.05, y + 0.14], [x, y + 0.045], [x + 0.05, y + 0.14]], 0.034, '#6fa8dc'); c.beginPath(); for (let i = 0; i < 10; i++) {const r = (i % 2 ? 0.028 : 0.068) * k, a = Math.PI / 2 + (i * Math.PI) / 5; c[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * r, y + Math.sin(a) * r);} c.closePath(); c.fillStyle = '#f5cf5a'; c.fill(); c.strokeStyle = '#17120f'; c.lineWidth = 0.01; c.stroke();};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  const wh = casaBlanca(scene); fill(scene, [3, 3, 6], '#b8c8ff', 0.75);
  wh.sun.position.set(-0.55 * 60, 0.6 * 60, Z + 0.65 * 60); wh.sun.target.position.set(0, 0, Z); const sc = wh.sun.shadow.camera; sc.left = sc.bottom = -8; sc.right = sc.top = 8; sc.updateProjectionMatrix();
  // alfombra roja, atril y mástiles
  scene.add(box(2.4, 0.03, 2.6, mat('#8a1e24', 0.95), [0, 0.02, Z]));
  for (const s of [-1, 1]) {const x = s * 1.75; scene.add(cyl(0.03, 0.04, 2.9, mat('#d4a44c', 0.3, {metalness: 0.9}), [x, 1.45, Z - 1.3]), box(0.46, 1.05, 0.06, mat(s < 0 ? '#22345e' : '#9a222a', 0.8), [x + 0.25, 2.22, Z - 1.3], [0, 0, -0.05])); for (let i = 0; i < 6; i++) if (s > 0) scene.add(box(0.06, 1.05, 0.065, mat('#efe8da', 0.8), [x + 0.08 + i * 0.075 + (i % 2) * 0.001, 2.22 - i * 0.004, Z - 1.29], [0, 0, -0.05]));}
  scene.add(box(0.5, 1.0, 0.36, wood('#5a3420'), [1.2, 0.5, Z - 0.55]), box(0.58, 0.07, 0.44, wood('#7a4a28'), [1.2, 1.02, Z - 0.55]));
  const mk = (o: ConstructorParameters<typeof Stick>[0], seed: number, ppm: number, box2?: [number, number, number, number]) => {const s = new Stick(o, seed, box2 ? {ppm, box: box2} : {ppm}); scene.add(s.mesh); return s;};
  const doss = mk('dossGala', 1, 640), pres = mk('presidente', 4, 640);
  doss.rim = {color: '#ffdfa4', side: -1, k: 0.95}; pres.rim = {color: '#ffdfa4', side: 1, k: 0.8};
  const hero = new Stick('dossGala', 1, {ppm: 1050, box: [-0.7, -0.1, 0.7, 2.1]}); hero.rim = {color: '#ffe2ae', side: -1, k: 1}; scene.add(hero.mesh);
  // filas de militares y civiles que aplauden
  const kinds = ['dossGala', 'capitanOficina', 'dossGala', 'presidente', 'capitanOficina', 'dossGala'] as const;
  const crowd = kinds.map((o, i) => {const s = new Stick(o, 30 + i, {ppm: 250, glow: 0.16}); return s;});
  const put: {m: THREE.Mesh}[] = [];
  for (let r = 0; r < 3; r++) for (let i = 0; i < 9; i++) {const k = (i + r * 2) % 6, m = crowd[k].mesh.clone(); m.position.set((i - 4) * 0.66 + (r % 2) * 0.32 + (rnd(i, r) - 0.5) * 0.1, r * 0.22, Z - 2.3 - r * 0.85); m.scale.setScalar(0.94 + rnd(i, r + 4) * 0.08); scene.add(m); put.push({m});}
  for (let r = 0; r < 3; r++) scene.add(box(7, 0.22 * r + 0.001, 0.85, mat('#cfc8b4', 0.8), [0, 0.11 * r, Z - 2.3 - r * 0.85]));
  // destellos de los fotógrafos, a los lados
  const flashes = [[-1.3, 1.75, Z - 0.9, 107.95], [1.35, 1.6, Z - 0.6, 108.75], [-1.3, 1.25, Z - 0.5, 109.62], [1.2, 1.9, Z - 1.0, 109.85], [-0.85, 1.7, Z - 1.2, 110.75], [0.85, 1.85, Z - 1.4, 111.7]].map(([x, y, z, t0]) => ({t0, h: halo(scene, '#eaf2ff', 0.9, 2.2, [x, y, z])}));
  const fl = point(scene, [0, 2, Z + 2], '#dfeaff', 0, 9);
  const air = new Puffs(scene, 50, {add: true});
  const look = {exposure: 0.86, sun: wh.sunPos as THREE.Vector3, shafts: 0.1, shaftColor: '#ffdca0', bloom: 0.35, aoRadius: 0.6, focus: 4, focusRange: 0.8, dof: 0.75, sat: 1.04, contrast: 1.1, shadows: '#34508c', highlights: '#ffe0b0', tint: 0.32, vignette: 0.55, flash: 0};
  return {scene, camera, look, update(t) {
    wh.update(t);
    const close = t >= 110.2;
    doss.mesh.visible = pres.mesh.visible = !close; hero.mesh.visible = close;
    // aplauden con fuerza tras colocar la medalla
    const clap = ramp(t, 109.3, 109.8);
    crowd.forEach((s, i) => {const c = Math.max(0, Math.sin(t * 15 + i * 2.1)) * clap, ap = clap * (i === 4 ? 0.3 : 1); s.set({...front(t, i * 4), mood: clap > 0.5 ? 'sonrisa' : 'neutral', hF: [lerp(0.27, 0.03 + c * 0.1, ap), lerp(0.8, 1.17, ap)], hB: [lerp(-0.27, -0.03 - c * 0.1, ap), lerp(0.8, 1.17, ap)], helmet: i !== 3}, t);});
    for (const {m} of put) m.rotation.y = Math.atan2(camera.position.x - m.position.x, camera.position.z - m.position.z);
    let f = 0; for (const q of flashes) {const u = t - q.t0, k = u >= 0 ? Math.exp(-u * 18) : 0; f += k; (q.h.material as THREE.SpriteMaterial).opacity = k; q.h.visible = k > 0.02; q.h.scale.setScalar(0.35 + k * 0.8); if (k > 0.02) fl.position.copy(q.h.position);}
    fl.intensity = f * 5; look.flash = clamp(f) * 0.035;
    motes(air, t, [-2, 0.3, Z - 1], [2, 3, Z + 2.5], '#ffe0a0', 0.4, 0.016);
    if (!close) {
      const k = ramp(t, 107.55, 110.2, (x) => x), e = easeOut(k);
      aim(camera, [lerp(0.55, -0.1, e), lerp(1.75, 1.52, e), Z + lerp(5.3, 4.2, e)], [0, lerp(1.45, 1.32, e), Z], t, 0.008);
      look.focus = camera.position.z - Z; look.focusRange = 0.7; look.dof = 0.8;
      // la medalla pasa de las manos del presidente a su pecho (108.6–109.6) y se dan la mano
      const reach = ramp(t, 108.45, 108.9), place = ramp(t, 108.9, 109.3), shake = ramp(t, 109.38, 109.62);
      const medal = ramp(t, 109.1, 109.6, (x) => x) , pumping = Math.sin((t - 109.62) * 13) * 0.035 * shake;
      const hold: Draw = (c, j) => {if (t < 109.12) star(c, (j.hF[0] + j.hB[0]) / 2 + 0.02, j.hF[1] - 0.08);};
      const hx = lerp(lerp(0.3, 0.6, reach), 0.62, place), hy = lerp(lerp(1.05, 1.42, reach), 1.3, place);
      const pHands: [number, number] = [lerp(hx, 0.47, shake), lerp(hy, 1.03 + pumping, shake)];
      const pose: Pose = {...stand(t, 4), face: -1, turn: 0.9, view: 'perfil', helmet: false, lean: 0.04 + reach * 0.12 * (1 - shake) + shake * 0.06, head: 0.05 + noise1(t, 4) * 0.03, fF: [0.14, 0], fB: [-0.14, 0], hF: pHands, hB: [lerp(hx - 0.06, -0.08, shake), lerp(hy + 0.02, 0.82, shake)], mood: 'sonrisa', talk: t < 108.4 ? Math.max(0, Math.sin(t * 14)) * 0.6 : 0, look: [0.8, 0], front: hold};
      pres.set(pose, t).at(0.5, 0, Z, camera);
      doss.set({...stand(t, 1), view: 'perfil', turn: 0.9, fF: [0.13, 0], fB: [-0.11, 0], lean: -0.01 + shake * 0.05, head: -0.02 + place * (1 - shake) * 0.07, hF: [lerp(0.06, 0.48, shake), lerp(0.8, 1.02 + pumping, shake)], hB: [-0.08, 0.8], mood: t > 109.6 ? 'sonrisa' : 'neutral', look: [0.8, 0], medal}, t).at(-0.45, 0, Z + 0.02, camera);
    } else {
      const k = ramp(t, 110.2, 112.7, (x) => x), a = lerp(-0.2, 0.17, k), r = lerp(2.75, 2.25, easeOut(k));
      aim(camera, [Math.sin(a) * r, lerp(1.52, 1.62, k), Z + Math.cos(a) * r], [0, lerp(1.3, 1.4, k), Z], t, 0.004);
      look.focus = r; look.focusRange = 0.35; look.dof = 0.95;
      const hand = ramp(t, 111.05, 111.6), br = Math.sin(t * 2.2) * 0.008, smile = ramp(t, 111.3, 111.5);
      hero.set({...front(t, 1), medal: 1, head: lerp(0, 0.05, hand), hF: [lerp(0.27, 0.035, hand), lerp(0.8, 1.04 + br, hand)], hB: [-0.27, 0.8 + br], mood: smile > 0.5 ? 'sonrisa' : 'neutral', look: [0, t < 111 ? -0.3 + ramp(t, 110.6, 110.9) * 0.35 : 0.05],
        front: (c, j) => {const q = ramp(t, 111.0, 112.4); if (q > 0 && q < 1) dot(c, j.headC[0] + 0.1, j.headC[1] - 0.04 - q * 0.13, 0.016, 0.027, '#bfe6ff', 0.008); const g = Math.max(0, Math.sin(t * 2.4)) ** 6; if (g > 0.05) {const x = 0.02, y = j.neck[1] - 0.25; c.globalAlpha = g; ln(c, [[x - 0.06 * g, y], [x + 0.06 * g, y]], 0.006, '#fffdf0'); ln(c, [[x, y - 0.075 * g], [x, y + 0.075 * g]], 0.006, '#fffdf0'); c.globalAlpha = 1;}}}, t).at(0, 0, Z, camera, 1.03);
    }
  }};
};
