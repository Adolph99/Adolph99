// 86.0–92.75 · Herido, en camilla. Ve a otro peor que él y le cede su lugar; se queda solo en el barro viéndola irse.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Boom, Puffs, Tracers, box, fog, mat, mist, plume, sky, stretcher, sun} from '../kit';
import {Draw, Pose, Stick, V2, lie, run, stand, wrapped} from '../stick';
import {fill, halo, motes} from './_lib';
import {Flare, craterH, mudfield, puddle} from './_noche';
import {tent} from './_pie';

/** Las dos piernas vendadas (la de detrás primero). */
const legs: Draw = (c, j) => {for (const f of [j.fB, j.fF]) {const p = (k: number): V2 => [lerp(j.hip[0], f[0], k), lerp(j.hip[1], f[1], k)]; c.lineCap = 'round'; for (const [w, col] of [[0.125, '#17120f'], [0.1, '#f6f0e2']] as const) {c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(...p(0.42)); c.lineTo(...p(0.8)); c.stroke();} c.strokeStyle = '#b9ad93'; c.lineWidth = 0.008; for (const k of [0.5, 0.6, 0.7]) {const q = p(k); c.beginPath(); c.moveTo(q[0] - 0.035, q[1] - 0.03); c.lineTo(q[0] + 0.035, q[1] + 0.03); c.stroke();}}};
/** Venda cruzada en el pecho. */
const chest: Draw = (c, j) => {const p = (k: number, s: number): V2 => [lerp(j.hip[0], j.neck[0], k) + s, lerp(j.hip[1], j.neck[1], k)]; c.lineCap = 'round'; for (const [a, b] of [[p(0.45, -0.13), p(0.68, 0.13)], [p(0.48, 0.13), p(0.7, -0.13)], [p(0.45, -0.14), p(0.46, 0.14)]]) {for (const [w, col] of [[0.09, '#17120f'], [0.065, '#f6f0e2']] as const) {c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke();}}};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.1, 500);
  sky(scene, {top: '#040818', mid: '#12224a', horizon: '#44609c', ground: '#161a28', sunDir: [0.3, 0.3, -0.9], sunColor: '#b8ccff', sunPower: 0, glow: 0.2, stars: 0.5, clouds: 0.55, cloudLight: '#4c62a0', cloudDark: '#0c1430', envK: 0.85});
  fog(scene, '#1c2c52', 0.03);
  const key = sun(scene, [-0.5, 0.7, 0.55], '#ffdcb0', 2.6, 9, [0, 0, 0], 2048); fill(scene, [5, 2, 2], '#5a80ff', 0.9); fill(scene, [2, 4, -6], '#90b0ff', 1.3);
  const h = craterH([[-6, -3.5, 2], [-2, -5, 2.4], [3.6, -3, 1.8], [6.5, -7, 2.6], [-9, 1, 1.8], [5.5, 2.5, 1.4]], 0.28, 2);
  mudfield(scene, h, {w: 36, d: 36, at: [-1, 0, -8], color: '#544636', color2: '#2c2620', stumps: 14, seed: 9, clear: 2.2});
  for (const [x, z, r] of [[-3.8, 1.2, 0.7], [-1.2, 1.9, 0.5], [2.9, 1.0, 0.6], [-6, -1, 1], [1, -3.5, 1.2]]) puddle(scene, x, h(x, z) + 0.025, z, r);
  const t1 = tent(1.7, 2.1, 2.6, 0.9); t1.position.set(5.6, -0.1, -8.5); t1.rotation.y = -0.4; scene.add(t1);
  halo(scene, '#ff7a28', 3, 0.85, [-7, 0.8, -13]); halo(scene, '#ff8a30', 2, 0.8, [2, 0.6, -15]);
  const smoke = new Puffs(scene, 130, {light: '#9aa8cc', shade: '#262c48'}), bp = new Puffs(scene, 34, {light: '#b89878', shade: '#3a3030'}), bf = new Puffs(scene, 34, {add: true}), dust = new Puffs(scene, 50, {add: true});
  const f1 = new Flare(scene, smoke, 0, 14, 0.8), f2 = new Flare(scene, smoke, 14, 14, 0.6);
  const boom = new Boom(scene, bp, bf, 0, [-3.5, 0, -8], 86.7, 1.1, 'tierra', 21);
  const tr = new Tracers(scene, 12, '#ffc070', 4);

  const bed = stretcher(); scene.add(bed);
  const doss = new Stick('doss', 1, {ppm: 700, box: [-1.15, -0.12, 1.15, 1.6], glow: 0.19}); doss.rim = {color: '#b8ccff', side: 1, k: 1};
  const other = new Stick('yanqui', 16, {ppm: 800, box: [-1.15, -0.12, 1.1, 1.1], glow: 0.17}); other.rim = {color: '#ffb470', side: -1, k: 0.7};
  const br = new Stick('yanqui', 21, {ppm: 480}), bf2 = new Stick('recluta', 22, {ppm: 480});
  br.rim = {color: '#b8ccff', side: -1, k: 0.9}; bf2.rim = {color: '#ffc890', side: 1, k: 0.9}; scene.add(doss.mesh, other.mesh, br.mesh, bf2.mesh);
  const OX = 1.3, OZ = 1.05;
  const poncho = box(2.1, 0.04, 0.8, mat('#3a3426', 0.95), [OX - 0.05, h(OX, OZ) + 0.02, OZ]); scene.add(poncho);

  /** Camillero corriendo (hacia +x) con las manos en las varas; d = metros. */
  const bearer = (d: number, t: number, ahead: boolean, moving: number, low: number): Pose => {
    const r = run(d, t), still = stand(t, ahead ? 2 : 3); const y = lerp(0.86, 0.34, low) + Math.sin(d * 5) * 0.015 * moving;
    const base = moving > 0.5 ? r : {...still, lean: 0.14};
    return {...base, hip: [moving > 0.5 ? r.hip[0] : -0.05, lerp(base.hip[1], 0.5, low)], lean: lerp(moving > 0.5 ? 0.24 : 0.08, 0.34, low), fF: low > 0.3 ? [0.3, 0] : base.fF, fB: low > 0.3 ? [-0.36, 0.02] : base.fB, hF: ahead ? [-0.3, y] : [0.38, y], hB: ahead ? [-0.34, y + 0.01] : [0.34, y + 0.01], head: low * 0.15, view: 'tres', turn: 0.6, mood: 'serio', look: ahead ? [0.6, 0] : [0.4, -0.5]};
  };
  const look = {exposure: 1.16, bloom: 0.6, aoRadius: 0.45, focus: 6, focusRange: 1.2, dof: 0.55, sat: 1.02, contrast: 1.12, shadows: '#1a2c62', highlights: '#ffd0a0', tint: 0.4, vignette: 0.6, sun: null};
  const place = (sx: number, z: number, hgt: number, s = 0.86) => {bed.position.set(sx, hgt, z); bed.scale.set(s, 1, 1);};
  return {scene, camera, look, update(t) {
    boom.update(t);
    f1.update(t, (u) => [-4.5 + (u - 86) * 0.35 + Math.sin(u) * 0.3, 5.6 - (u - 86) * 0.33, -8]); f2.update(t, (u) => [4.2 - (u - 86) * 0.2, 7.2 - (u - 86) * 0.4, -11]);
    key.position.set(-30 + (t - 86) * 5 + Math.sin(t * 1.4) * 2, 42, 33); key.intensity = 2.6 * (1 + noise1(t * 9, 2) * 0.08);
    tr.update(t, (i) => [-18, 1.6 + rnd(i, 2) * 2, -14 - rnd(i, 3) * 4], (i) => [18, 2 + rnd(i, 4) * 3, -15], {rate: 5, speed: 40, len: 1.6, w: 0.03});
    mist(smoke, t, {from: [-12, 0.1, -12], to: [10, 1.6, -2.5], size: 3.4, a: 0.2, color: '#8494c0', wind: 0.35, i0: 28, n: 56}); plume(smoke, t, 84, 22, [-7, 0, -13], {h: 8, size: 2.4, color: '#4a3a40', a: 0.6, wind: 0.9}); plume(smoke, t, 106, 22, [2, 0, -15], {h: 9, size: 3, color: '#3a3448', a: 0.55, wind: 0.6, seed: 5});

    const otherPose = (k: number): Pose => {const b = Math.sin(t * 1.7) * 0.02, lift = smooth(clamp(Math.sin((t - 89.6) * 2.2))) * (t > 89.6 && t < 91.1 ? 1 : 0); return {...lie(t, true, 4), helmet: false, roll: -1.42 + b * 0.6, hF: [0.2 + lift * 0.16, 0.52 + lift * 0.34 + b], hB: [0.14, 0.42], head: 0.3 + noise1(t * 0.8, 6) * 0.14, turn: 0.2, mood: 'dolor', look: [lift, 0.2], talk: lift * 0.35, front: (c, j) => {chest(c, j); wrapped('cabeza')(c, j); if (k > 0) legs(c, j);}};};

    if (t < 89.3) {
      // ---- carrera: travelling lateral; se detienen y él se incorpora sobre un codo ----
      const u = ramp(t, 85.6, 88.35, (x) => (x < 0.75 ? x : 0.75 + (1 - Math.pow(1 - (x - 0.75) / 0.25, 2)) * 0.125)) / 0.875, sx = -5.6 * (1 - u), moving = t < 88.1 ? 1 : 0, d = sx + 40;
      const gait = moving * Math.abs(Math.sin(d * 2.5)) * 0.045;
      place(sx, 0, 0.82 + gait);
      const push = ramp(t, 88.25, 89.3);
      camera.fov = 46; camera.updateProjectionMatrix();
      aim(camera, [lerp(sx + 0.25, -0.35, push), lerp(1.7, 1.45, push), lerp(6.4, 3.9, push)], [lerp(sx, -0.02, push), lerp(0.8, 1.0, push), 0], t, 0.012 + moving * 0.03);
      camera.updateMatrixWorld();
      br.set(bearer(d, t, false, moving, 0), t).at(sx - 1.2, 0, -0.04, camera); bf2.set(bearer(d + 0.9, t, true, moving, 0), t).at(sx + 1.2, 0, -0.04, camera);
      const up = ramp(t, 88.2, 88.65), breathe = Math.sin(t * 5) * 0.012;
      const p: Pose = {...lie(t, true, 1), view: 'perfil', turn: 1, roll: lerp(-1.45, -0.88, up) + breathe + gait * 0.4, head: lerp(0.35 + noise1(t * 4, 8) * 0.15, 0.85, up), hF: [lerp(0.2, 0.34, up), lerp(0.56, 0.66, up)], hB: [lerp(0.12, -0.24, up), lerp(0.42, 0.34, up)], fF: [0.1, -0.66], fB: [-0.06, -0.64], mood: t < 87.3 ? 'dolor' : t < 88.25 ? 'cerrado' : t < 88.7 ? 'asombro' : 'serio', look: [up, -0.4 * up], front: legs};
      doss.set(p, t).at(sx + 0.02, 0.82 + gait - 0.1 + up * 0.16, 0.02, camera);
      other.set(otherPose(0), t).at(OX + 0.3, h(OX, OZ) + 0.05, OZ, camera);
      other.mesh.visible = poncho.visible = t > 88.0 && push < 0.45;
      look.focus = camera.position.z; look.focusRange = 0.8; look.dof = lerp(0.45, 0.75, push);
    } else if (t < 91.1) {
      // ---- lo que él ve: otro, peor, en el barro ----
      const k = ramp(t, 89.3, 91.1, (x) => x);
      other.mesh.visible = poncho.visible = true; doss.mesh.visible = false; br.mesh.visible = bf2.mesh.visible = false; bed.visible = false;
      camera.fov = 40; camera.updateProjectionMatrix();
      const gy = h(OX, OZ);
      aim(camera, [lerp(OX - 0.4, OX - 0.15, k), gy + lerp(2.4, 2.0, k), OZ + lerp(5.0, 4.2, k)], [OX - 0.08, gy + 0.2, OZ], t, 0.008);
      other.set(otherPose(0), t).at(OX, gy + 0.05, OZ, camera);
      look.focus = camera.position.distanceTo(new THREE.Vector3(OX - 0.3, gy + 0.3, OZ)); look.focusRange = 0.6; look.dof = 0.8;
    } else {
      // ---- rueda fuera, señala, suben al otro; se van y él se queda ----
      const off = ramp(t, 91.12, 91.52), point = ramp(t, 91.35, 91.6, easeOut) * (1 - ramp(t, 92.05, 92.35)), load = ramp(t, 91.62, 92.05), go = ramp(t, 92.05, 93.0, (x) => x * x * 0.4 + x * 0.6);
      doss.mesh.visible = br.mesh.visible = bf2.mesh.visible = bed.visible = other.mesh.visible = poncho.visible = true;
      const gx = 0.35 + go * 1.1, gz = -0.15 - go * 3.8, low = off * (1 - ramp(t, 91.95, 92.15)), bh = lerp(0.82, 0.3, low) + Math.abs(Math.sin(go * 11)) * 0.05 * (go > 0 ? 1 : 0), d = go * 4.2;
      place(gx, gz, bh);
      camera.fov = 46; camera.updateProjectionMatrix();
      const k = ramp(t, 91.1, 92.75, (v) => v);
      aim(camera, [lerp(0.4, -0.05, k), lerp(2.0, 1.55, k), lerp(6.9, 6.0, k)], [lerp(0.25, 0.1, k), lerp(0.7, 0.75, k), 0.2], t, 0.01);
      br.set(bearer(d, t, false, go > 0.02 ? 1 : 0, low), t).at(gx - 1.18, 0, gz - 0.05, camera); bf2.set(bearer(d + 0.9, t, true, go > 0.02 ? 1 : 0, low), t).at(gx + 1.18, 0, gz - 0.05, camera);
      // el otro: del barro a la camilla en un arco
      const ox = lerp(OX, gx, load), oz = lerp(OZ, gz + 0.03, load), oy = lerp(h(OX, OZ) + 0.05, bh - 0.08, load) + Math.sin(Math.PI * load) * 0.35;
      other.set({...otherPose(0), mood: load > 0.5 ? 'cerrado' : 'dolor'}, t).at(ox, oy, oz, camera);
      // él: cae de la camilla al barro, señala y se queda mirando
      const X1 = -0.38, Z1 = 1.55, b = Math.sin(t * 4.2) * 0.012;
      const sitp: Pose = {...stand(t, 1), view: 'perfil', turn: 1, hip: [-0.12, 0.17], lean: -0.22 + b * 2 + point * 0.14, head: lerp(-0.02, 0.1, go), fF: [0.68, 0.06], fB: [0.6, 0.12], hF: [lerp(0.12, 0.52, point), lerp(0.32, 0.78, point)], hB: [-0.52, 0.12], mood: t < 92.1 ? 'foco' : t < 92.45 ? 'serio' : 'sonrisa', talk: t > 91.35 && t < 92.0 ? Math.abs(Math.sin(t * 16)) * 0.7 : 0, look: [1, 0.2 * point], front: legs};
      const x = lerp(0.3, X1, off), y = lerp(0.72, 0, off) + Math.sin(Math.PI * off) * 0.22, z = lerp(0, Z1, off);
      doss.set({...sitp, roll: (1 - off) * -1.0 - Math.sin(Math.PI * off) * 0.4}, t).at(x, y, z, camera);
      look.focus = camera.position.z - lerp(0.5, Z1, ramp(t, 92.0, 92.6)); look.focusRange = 0.9; look.dof = 0.55;
    }
    if (t < 89.3) {bed.visible = br.mesh.visible = bf2.mesh.visible = doss.mesh.visible = true;}
    motes(dust, t, [-4, 0, -2], [3, 2.2, 3], '#ffb060', 0.6, 0.014);
  }};
};
