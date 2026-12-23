// 50.65–53.4 · «Lo ata a una cuerda. Y lo baja.» Perfil en el borde anudando; corte: desde abajo, el herido desciende y él frena la cuerda contra el sol.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {CargoNet, Puffs, Rope, fog, mist, plume, risco, rifle3d, sky, steelHelmet, stump, sun, topH, wallZ} from '../kit';
import {Draw, Pose, Stick, V2, belay, front, lie, stand, wrapped} from '../stick';
import {fill, halo, motes} from './_lib';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(36, 0.5625, 0.1, 500);
  const s = sky(scene, {top: '#2c3558', mid: '#a0684e', horizon: '#e89a5c', ground: '#4a3a34', sunDir: [0.45, 0.17, -1], sunColor: '#ffb25a', clouds: 0.68, cloudLight: '#ffbc80', cloudDark: '#4c3a50', sunPower: 5, sunSize: 0.04, glow: 0.5});
  fog(scene, '#b87c5c', 0.011);
  sun(scene, [-0.55, 0.45, 0.6], '#ffbe84', 2.7, 9, [0, -1, 0], 2048); fill(scene, [7, 2, 5], '#7f9ff0', 1.6); fill(scene, [2, 5, -7], '#ff9a4c', 0.7);
  risco(scene, {w: 46, dirt: '#6d6050', dirt2: '#3a3436', rock: '#a39a8c', rock2: '#4c4a4e'});
  new CargoNet(scene, 3.6, 2.8);
  for (const [x, z, h] of [[-4.2, -5, 2.6], [3.2, -6.5, 3.2], [-1.8, -9, 2.4], [7.5, -4, 2.6], [-8, -8, 3]]) {const o = stump(h, x * 2); o.position.set(x, topH(x, z) - 0.1, z); scene.add(o);}
  for (let i = 0; i < 10; i++) {const o = i % 2 ? steelHelmet() : rifle3d(), x = -4 + rnd(i, 3) * 8, z = -1.8 - rnd(i, 4) * 3.4; o.position.set(x, topH(x, z) + 0.05, z); o.rotation.set(0.1, i * 1.7, i % 2 ? 0.5 : 0.1); scene.add(o);}
  const doss = new Stick('doss', 1, {ppm: 800, box: [-0.85, -0.12, 1.15, 1.75]}), man = new Stick('yanqui', 5, {ppm: 700});
  doss.rim = {color: '#ffcf8a', side: -1, k: 1}; man.rim = {color: '#ffcf8a', side: 1, k: 1}; scene.add(doss.mesh, man.mesh);
  const others = [0, 1].map((i) => {const w = new Stick('yanqui', 11 + i, {ppm: 320}); w.rim = {color: '#ffcf8a', side: 1, k: 0.9}; scene.add(w.mesh); return w;});
  // compañeros que lo reciben desde el pie (de espaldas, con los brazos en alto)
  const catchers = [0, 1].map((i) => {const w = new Stick(i ? 'recluta' : 'yanqui', 20 + i, {ppm: 520, box: [-0.9, -0.12, 0.9, 2.3]}); w.rim = {color: '#ffcf8a', side: i ? -1 : 1, k: 0.9}; scene.add(w.mesh); return w;});
  const rope = new Rope(scene, 34, 0.017, '#ffe2a8'), tail = new Rope(scene, 26, 0.015, '#ffe2a8');
  // sol bajo justo detrás de él en el plano desde abajo
  const backSun = halo(scene, '#ffbc6a', 9, 0.55, [-0.4, 9.5, -12]);
  const smoke = new Puffs(scene, 140, {light: '#ffc890', shade: '#4a3238'}), dust = new Puffs(scene, 40, {add: true});
  /** Lazo doble bajo los brazos: k 0..2 va rodeando el pecho. */
  const loop = (k: number): Draw => (c, j) => {
    const at = (u: number): V2 => [lerp(j.hip[0], j.neck[0], u), lerp(j.hip[1], j.neck[1], u)];
    [0.72, 0.56].forEach((u, i) => {const p = Math.min(1, Math.max(0, k - i)); if (p <= 0) return; const [x, y] = at(u); c.lineCap = 'round'; const path = () => {c.beginPath(); c.moveTo(x - 0.17, y + 0.02); c.quadraticCurveTo(x - 0.17 + 0.17 * p, y - 0.07, x - 0.17 + 0.35 * p, y + 0.02 * p); c.stroke();}; c.strokeStyle = '#17120f'; c.lineWidth = 0.05; path(); c.strokeStyle = '#ffe2a8'; c.lineWidth = 0.03; path();});
    if (k > 1.6) {const [x, y] = at(0.66); c.fillStyle = '#17120f'; c.beginPath(); c.arc(x + 0.06, y, 0.052, 0, 7); c.fill(); c.fillStyle = '#ffe2a8'; c.beginPath(); c.arc(x + 0.06, y, 0.035, 0, 7); c.fill();}
  };
  const look = {exposure: 1.0, sun: s.sunPos, shafts: 0.6, shaftColor: '#ffb060', bloom: 0.55, aoRadius: 0.5, focus: 4, focusRange: 0.8, dof: 0.6, sat: 0.95, contrast: 1.1, shadows: '#2a3f74', highlights: '#ffd9b0', tint: 0.35};
  return {scene, camera, look, update(t) {
    mist(smoke, t, {from: [-14, 0.2, -18], to: [16, 3.5, -5], size: 5.5, a: 0.25, color: '#d99a68', n: 70, wind: 0.8});
    plume(smoke, t, 70, 34, [-6, 0, -15], {h: 13, size: 4.5, color: '#5a4038', a: 0.55, wind: 1});
    plume(smoke, t, 104, 34, [8, 0, -17], {h: 15, size: 5, color: '#4e3a3c', a: 0.5, wind: 1.2, seed: 6});
    others.forEach((w, i) => w.set({...lie(t, true, i * 2), mood: 'neutral', head: 0.2 + Math.sin(t * 2 + i) * 0.1, front: wrapped(i ? 'pierna' : 'brazo'), helmet: i === 0}, t).at([2.0, -2.6][i], topH(1, [-2.6, -3.4][i]), [-2.6, -3.4][i], camera));
    if (t < 52.1) {
      // ---- plano corto de perfil en el borde: él anuda, el herido lo mira ----
      const k = ramp(t, 50.6, 52.1, (x) => x), tie = ramp(t, 50.85, 51.95, (x) => x) * 2, snug = ramp(t, 51.75, 52.05);
      camera.fov = 34; camera.updateProjectionMatrix(); backSun.visible = false; look.sun = s.sunPos; look.shafts = 0.25; look.exposure = 0.86;
      aim(camera, [lerp(-0.55, 0.15, k), lerp(1.4, 1.25, k), lerp(5.0, 4.35, k)], [0.02, lerp(0.64, 0.68, k), -0.55], t, 0.012);
      look.focus = camera.position.z + 0.55; look.focusRange = 0.55; look.dof = 0.7;
      catchers.forEach((c) => (c.mesh.visible = false));
      const bz = -0.55, mx = 0.25, dx = -0.34;
      man.set({...stand(t, 2), view: 'tres', face: -1, helmet: false, hip: [-0.12, 0.2], lean: -0.16 + Math.sin(t * 2.6) * 0.02 - snug * 0.05, head: 0.08 + noise1(t * 1.5, 4) * 0.05, fF: [0.56, 0.08], fB: [0.5, 0.13], hF: [-0.1, 0.3], hB: [-0.38, 0.18], turn: 0.75, mood: t < 51.6 ? 'dolor' : 'serio', look: [0.8, 0.5], front: (c, j) => {wrapped('cabeza')(c, j); loop(tie)(c, j);}}, t).at(mx, 0, bz, camera, 1.05);
      // manos rápidas en torno al nudo
      const a = t * 15, fast = 1 - snug, knot: V2 = [mx - dx - 0.1, 0.62];
      const hF: V2 = [knot[0] - 0.1 + Math.cos(a) * 0.1 * fast - snug * 0.2, knot[1] + Math.sin(a) * 0.08 * fast], hB: V2 = [knot[0] + Math.sin(a * 1.3) * 0.11 * fast - snug * 0.12, knot[1] + 0.05 - Math.cos(a * 1.1) * 0.09 * fast];
      doss.set({...stand(t, 1), view: 'perfil', turn: 1, hip: [-0.1, 0.45], lean: 0.34 + Math.sin(t * 7) * 0.015 - snug * 0.16, head: 0.16 - snug * 0.2, fF: [0.28, 0], fB: [-0.45, 0.03], hF, hB, mood: 'foco', look: [0.8, lerp(-0.5, 0.2, snug)]}, t).at(dx, 0, bz + 0.12, camera, 1.05);
      const h: [number, number, number] = [dx + hF[0] * 1.05, hF[1] * 1.05, bz + 0.14], w: [number, number, number] = [mx - 0.06, 0.62, bz + 0.06];
      rope.set((u) => [lerp(h[0], w[0], u), lerp(h[1], w[1], u) - Math.sin(Math.PI * u) * 0.08 * fast, lerp(h[2], w[2], u)]);
      tail.set((u) => {const x = lerp(dx + hB[0], -2.6, u), y = Math.max(0.03, hB[1] * (1 - u * 3.2)) + Math.sin(u * 14 + t * 8) * 0.04 * (1 - u) * fast; return [x, y, lerp(bz + 0.1, bz - 0.9, Math.min(1, u * 2)) + Math.sin(u * 9) * 0.12 * u];});
    } else {
      // ---- desde abajo: desciende hacia la cámara; él recortado contra el sol frenando la cuerda ----
      const k = ramp(t, 52.1, 53.5, (x) => x), d = (t - 52.1) * 1.0, dz = -0.6;
      camera.fov = 43; camera.updateProjectionMatrix(); backSun.visible = true; look.sun = backSun.position; look.shafts = 0.5; look.exposure = 1.0;
      aim(camera, [lerp(-0.7, -0.4, k), lerp(-3.7, -4.1, k), lerp(5.2, 5.0, k)], [0.1, lerp(-0.75, -1.05, k), 0], t, 0.018);
      look.focus = 6; look.focusRange = 2.2; look.dof = 0.4;
      catchers.forEach((c) => (c.mesh.visible = true));
      const strain = Math.sin(d * 5) * 0.5 + 0.5;
      doss.set({...belay(t, d * 0.8), view: 'tres', head: 0.05 + strain * 0.1, look: [0.5, -0.9], mood: strain > 0.4 ? 'dolor' : 'foco'}, t).at(-0.27, 0, dz, camera, 1.45);
      const my = -1.55 - d * 0.85, sw = noise1(t * 1.3, 7) * 0.12, mx = 0.32 + sw * 0.5, mz = Math.max(wallZ(mx, my), wallZ(mx, my + 0.8), wallZ(mx + 0.4, my + 0.3)) + 0.55;
      const spin = Math.sin((t - 52.1) * 3.2);
      man.set({...front(t, 2), view: spin > 0.55 ? 'tres' : 'frente', turn: spin > 0.55 ? 0.5 : 0, sx: 1 - Math.abs(Math.sin((t - 52.1) * 3.2)) * 0.12, helmet: false, hip: [0, 0.62], lean: 0.06 + sw, head: 0.14, fF: [0.22 + sw, 0.0], fB: [-0.16 + sw, 0.08], hF: [0.34, 0.86], hB: [-0.34, 0.9], mood: 'dolor', look: [0, -0.5], front: (c, j) => {wrapped('cabeza')(c, j); loop(2)(c, j);}}, t).at(mx, my, mz, camera);
      man.mesh.rotation.z = sw * 0.6;
      const chest: [number, number, number] = [mx + 0.05 - sw * 0.4, my + 1.04, mz + 0.03], lip: [number, number, number] = [0.2, 0.06, 0.12], hand: [number, number, number] = [0.07, 0.775, dz + 0.3];
      rope.set((u) => {if (u < 0.22) {const q = u / 0.22; return [lerp(hand[0], lip[0], q), lerp(hand[1], lip[1], q), lerp(hand[2], lip[2], q)];} const q = (u - 0.22) / 0.78, y = lerp(lip[1], chest[1], q); return [lerp(lip[0], chest[0], q), y, lerp(Math.max(lip[2], wallZ(0.2, y) + 0.05), chest[2], q * q)];});
      tail.set((u) => [hand[0] - u * 1.2 + Math.sin(u * 11 + d * 3) * 0.1 * u, 0.05 + (hand[1] - 0.05) * Math.pow(1 - Math.min(1, u * 2.5), 2), dz + 0.3 - u * 1.8]);
      catchers.forEach((c, i) => {
        const side = i ? 1 : -1, up = ramp(t, 52.15, 52.8, easeOut), wob = Math.sin(t * 6 + i * 2) * 0.03, x = mx * 0.4 + side * 0.66, y = -4.7 - d * 0.12, z = 2.1;
        const p: Pose = {...front(t, i + 4), view: 'espalda', head: -side * 0.06, hF: [lerp(0.3, 0.22 - (i ? 0.3 : -0.04), up), lerp(1.0, 1.98, up) + wob], hB: [lerp(-0.3, -0.22 + (i ? -0.04 : 0.3), up), lerp(1.0, 1.9, up) - wob]};
        c.set(p, t).at(x, y - 0.1, z, camera);
      });
    }
    motes(dust, t, [-3, -4, -1], [3, 2.5, 4], '#ffb060', 0.7, 0.028);
  }};
};
