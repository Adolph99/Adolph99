// 99.65–103.8 · Amanecer frío: repta hacia cámara con el brazo entablillado, deja un surco; al final, la luz de sanidad y las manos de los suyos.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Puffs, Tracers, fog, mat, mist, plume, sky, sun} from '../kit';
import {Pose, Stick, crawl, splint, stand, treat} from '../stick';
import {fill, halo, motes} from './_lib';
import {craterH, lantern, mudfield, puddle} from './_noche';
import {redCross, tent} from './_pie';

const A = new THREE.Vector2(-0.95, -1.5), B = new THREE.Vector2(0.02, 0.55);

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(44, 0.5625, 0.1, 500);
  const s = sky(scene, {top: '#14203e', mid: '#4c6492', horizon: '#b88a92', ground: '#2a2a36', sunDir: [-0.35, 0.07, -0.93], sunColor: '#ffc8a0', sunPower: 1.1, sunSize: 0.04, glow: 0.3, stars: 0.25, clouds: 0.62, cloudLight: '#b898a8', cloudDark: '#1e2848', envK: 0.8});
  fog(scene, '#5c6484', 0.035);
  sun(scene, [-0.6, 0.55, 0.55], '#c4d4ff', 2.3, 7, [0, 0, 0], 2048); fill(scene, [5, 1.5, 3], '#6a7cc0', 0.8); fill(scene, [-2, 2, -6], '#ffb090', 1.7);
  const h = craterH([[-4, -3, 2], [3.4, -5, 2.4], [-2.6, 2.4, 1.1], [6, -9, 3], [-8, -8, 2.6]], 0.26, 5);
  mudfield(scene, h, {w: 34, d: 34, at: [0, 0, -8], color: '#564838', color2: '#2e2a28', stumps: 13, seed: 4, clear: 2});
  for (const [x, z, r] of [[1.0, 1.9, 0.42], [-2.2, -0.6, 0.6], [1.6, -3.5, 1.1], [-3, -7, 1.4]]) puddle(scene, x, h(x, z) + 0.02, z, r);

  // surco: huella oscura y dos cordones de barro removido que aparecen a su paso
  const marks: {o: THREE.Object3D; u: number}[] = [];
  const dark = mat('#1c1612', 0.55), clod = mat('#4a3a2c', 0.95), cg = new THREE.DodecahedronGeometry(1, 0);
  const dir = B.clone().sub(A), side = new THREE.Vector2(-dir.y, dir.x).normalize(), ang = Math.atan2(dir.x, dir.y);
  for (let i = 0; i < 150; i++) {const u = -0.6 + (i / 150) * 1.6, x = A.x + dir.x * u, z = A.y + dir.y * u;
    if (i % 3 === 0) {const d = new THREE.Mesh(new THREE.CircleGeometry(1, 14), dark); d.rotation.set(-Math.PI / 2, 0, ang); d.position.set(x, h(x, z) + 0.012 + (i % 9) * 0.0004, z); d.scale.set(0.17 + rnd(i, 3) * 0.07, 0.19, 1); d.receiveShadow = true; scene.add(d); marks.push({o: d, u});}
    for (const sd of [-1, 1]) {const k = 0.016 + rnd(i, 4 + sd) ** 3 * 0.05, w = sd * (0.2 + rnd(i, 6 + sd) * 0.09), cx = x + side.x * w, cz = z + side.y * w; const m = new THREE.Mesh(cg, clod); m.position.set(cx, h(cx, cz) + k * 0.4, cz); m.rotation.set(i, i * sd, i * 2); m.scale.setScalar(k); m.castShadow = m.receiveShadow = true; scene.add(m); marks.push({o: m, u});}}

  // puesto de socorro: tienda iluminada, farol y cruz roja
  const tn = tent(1.3, 1.7, 2, 1); tn.position.set(1.25, -0.05, -3.2); tn.rotation.y = -0.2; scene.add(tn);
  scene.add(redCross(0.55, [1.2, 1.35, -3.0], -0.2, 0.7));
  const flick = lantern(scene, [1.0, 0.42, -0.9], {s: 1.25, halo: 1.2, k: 0.7, h, pool: 1.6, post: 0.4});
  const warm = new THREE.PointLight('#ffb466', 0, 6, 1.4); warm.position.set(1.3, 0.85, 0.9); scene.add(warm);
  const glowW = halo(scene, '#ff9c40', 3.2, 0.0, [1.9, 0.8, -1.2]);

  const smoke = new Puffs(scene, 120, {light: '#c8b8c8', shade: '#343450'}), dust = new Puffs(scene, 40, {add: true});
  const tr = new Tracers(scene, 14, '#ffd090', 4);
  const doss = new Stick('doss', 1, {ppm: 900, box: [-1.15, -0.12, 1.2, 1.15], glow: 0.19}); doss.rim = {color: '#ffc4a0', side: -1, k: 1}; scene.add(doss.mesh);
  const help = [new Stick('yanqui', 40, {ppm: 560, glow: 0.12}), new Stick('recluta', 41, {ppm: 520, glow: 0.12})];
  help.forEach((m) => {m.rim = {color: '#ffc070', side: -1, k: 1}; scene.add(m.mesh);});

  const look = {exposure: 0.98, sun: s.sunPos, shafts: 0.14, shaftColor: '#ffc0a0', bloom: 0.55, aoRadius: 0.4, focus: 3.6, focusRange: 0.8, dof: 0.6, sat: 1, contrast: 1.12, shadows: '#1e2c60', highlights: '#ffd2b0', tint: 0.36, vignette: 0.58};
  return {scene, camera, look, update(t) {
    const prog = ramp(t, 99.3, 102.7, (x) => x), pull = Math.sin((t - 99.65) * 5.2), u = prog - pull * 0.012 * (1 - ramp(t, 102.4, 102.7));
    const px = A.x + dir.x * u, pz = A.y + dir.y * u, py = Math.max(h(px, pz), h(px + 0.6, pz), h(px - 0.6, pz)) + 0.15;
    const saved = ramp(t, 101.9, 102.5), drop = ramp(t, 102.65, 103.15, smooth);
    marks.forEach((m) => (m.o.visible = m.u < u - 0.08));
    // él: repta a tirones y al fin se deja caer
    const d = (prog * 2.2) % 100;
    const c = crawl(d, t);
    const go: Pose = {...c, view: 'tres', turn: 0.55, hF: [c.hF[0] + 0.02, c.hF[1]], head: -0.55 + noise1(t * 2, 3) * 0.08, mood: saved > 0.5 ? 'asombro' : Math.sin((t - 99.65) * 2.6) > 0.3 ? 'dolor' : 'foco', look: [saved, 0.2], talk: (1 - saved) * Math.max(0, pull) * 0.4, front: splint()};
    const p: Pose = drop <= 0 ? go : {...go, head: lerp(-0.55, 0.06, drop), hF: [lerp(go.hF[0], 0.3, drop), lerp(go.hF[1], 0.92, drop)], hB: [lerp(go.hB[0], 0.24, drop), lerp(go.hB[1], 0.6, drop)], fF: [lerp(go.fF[0], 0.1, drop), lerp(go.fF[1], -0.64, drop)], mood: drop > 0.55 ? 'cerrado' : 'sonrisa', talk: 0};
    // cámara a ras de suelo, retrocede con él y se abre cuando llegan
    const open = ramp(t, 101.8, 102.6);
    camera.fov = lerp(43, 52, open); camera.updateProjectionMatrix();
    const cx = px + lerp(0.1, 0.5, open);
    aim(camera, [cx + 0.25, 0.82 + open * 0.2, pz + 4.3], [cx, lerp(0.2, 0.34, open), pz], t, 0.012 + Math.max(0, pull) * 0.012 * (1 - saved));
    look.focus = Math.hypot(camera.position.x - px - 0.4, camera.position.z - pz);
    doss.set(p, t).at(px, py - 0.01, pz, camera);
    // los suyos: entran y le tienden las manos
    help.forEach((m, i) => {
      const k = ramp(t, 101.95 + i * 0.14, 102.65 + i * 0.14, easeOut);
      const tx = B.x + [1.18, 0.7][i], tz = B.y + [0.04, -0.6][i], x = lerp(tx + 1.4, tx, k), z = lerp(tz - 0.2, tz, k);
      const low: Pose = {...treat(t + i), face: -1, view: 'tres', helmet: true, mood: i ? 'triste' : 'asombro', look: [0.8, -0.6], hF: [lerp(0.3, 0.55, k), lerp(0.7, i ? 0.52 : 0.36, k)], hB: [lerp(0.2, 0.62, k), lerp(0.6, i ? 0.5 : 0.34, k)], talk: Math.max(0, Math.sin(t * 12 + i * 2)) * 0.5};
      const q: Pose = k < 0.75 ? {...stand(t, i), face: -1, view: 'tres', turn: 0.8, hip: [-0.06, 0.7], lean: 0.34, fF: [0.3 + Math.sin(t * 13 + i) * 0.14, 0], fB: [-0.3 - Math.sin(t * 13 + i) * 0.14, 0.05], hF: [0.55, 0.8], hB: [0.6, 0.76], mood: 'asombro'} : low;
      m.mesh.visible = t > 101.95 + i * 0.14; m.set(q, t).at(x, h(x, z), z, camera);
    });
    flick(t); warm.intensity = 0.6 + saved * 2.2 * (1 + noise1(t * 8, 4) * 0.08); (glowW.material as THREE.SpriteMaterial).opacity = 0.1 + saved * 0.25;
    look.exposure = 0.98;
    tr.update(t, (i) => [-16, 2.3 + rnd(i, 2) * 2.4, -13 - rnd(i, 3) * 5], (i) => [16, 3 + rnd(i, 4) * 3, -16], {rate: 6, speed: 42, len: 1.6, w: 0.03, on: t < 102.4});
    mist(smoke, t, {from: [-10, 0.1, -12], to: [9, 1.3, -3], size: 3.2, a: 0.24, color: '#b4aac4', wind: 0.3, i0: 0, n: 56});
    mist(smoke, t, {from: [-3, 0.02, -2], to: [3, 0.25, 1], size: 1.1, a: 0.1, color: '#c0b8d0', wind: 0.2, i0: 56, n: 16});
    plume(smoke, t, 72, 22, [-5, 0, -12], {h: 7, size: 2.2, color: '#4c4258', a: 0.55, wind: 0.8}); plume(smoke, t, 94, 22, [5.5, 0, -16], {h: 9, size: 3, color: '#423c54', a: 0.5, wind: 0.6, seed: 7});
    motes(dust, t, [-2, 0, -1], [2.2, 1.6, 2], '#ffc090', 0.4 + saved * 0.4, 0.01);
  }};
};
