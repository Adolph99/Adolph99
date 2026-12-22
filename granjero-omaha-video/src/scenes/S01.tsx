// 0–3.45 · GANCHO «Un granjero pasó nueve horas disparando contra los soldados de una playa.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Boom, Puffs, Tracers, box, burst, bunker, concrete, cyl, fog, mat, mist, point, sandbags, sky, sun, wood} from '../kit';
import {Stick, gunner} from '../stick';
import {Y0, hAt, makeCoast} from './_costa';
import {Casings, flashFx, holdMG, makeMG, onStick} from './_arma';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 900);
  const s = sky(scene, {top: '#33495e', mid: '#77868f', horizon: '#e2bd8c', ground: '#4b5258', sunDir: [-0.34, 0.2, -1], sunColor: '#ffc88a', clouds: 0.72, cloudLight: '#f0d4b2', cloudDark: '#48525d', sunPower: 9, envK: 0.75});
  fog(scene, '#b0a393', 0.0034);
  sun(scene, [0.25, 0.55, -0.7], '#ffd2a0', 3.1, 6, [0, Y0, 0], 1024);
  const coast = makeCoast(scene, {ships: 28, men: 22, craft: 12, grass: 1800});
  // puesto de tiro: losa, sacos, muro de hormigón y búnker a la espalda
  const c = concrete('#8f8a7c', 2);
  scene.add(box(5.2, 0.3, 4.4, concrete('#6f6a5e', 3), [-0.6, Y0 - 0.13, 0.9]));
  const bags = sandbags(3.9, 5, '#a89066', 3); bags.position.set(-0.55, Y0, -0.72); scene.add(bags);
  const side = sandbags(2.8, 5, '#9c855c', 7); side.position.set(-1.75, Y0, 0.6); side.rotation.y = Math.PI / 2; scene.add(side);
  const bk = bunker('#8f8b7e'); bk.position.set(-5.6, Y0 - 0.95, 2.6); bk.rotation.y = Math.PI - 0.3; scene.add(bk);
  const top = sandbags(5, 2, '#9c855c', 11); top.position.set(-4.6, Y0 + 2.3, 1.4); top.rotation.y = 1.1; scene.add(top);
  const leaves = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.13, 0), mat('#4a5530', 1), 260), lo = new THREE.Object3D(), lc = new THREE.Color(); for (let i = 0; i < 260; i++) {lo.position.set(-3.9 - rnd(i, 22) * 2.6, Y0 + 2.34 + rnd(i, 23) * 0.22, 0.5 + rnd(i, 24) * 3.8); lo.rotation.set(rnd(i, 25) * 6, rnd(i, 26) * 6, 0); lo.scale.set(1, 0.45 + rnd(i, 27) * 0.5, 1); lo.updateMatrix(); leaves.setMatrixAt(i, lo.matrix); leaves.setColorAt(i, lc.setScalar(0.6 + rnd(i, 28) * 0.8));} leaves.castShadow = true; scene.add(leaves);
  for (let i = 0; i < 5; i++) scene.add(cyl(0.015, 0.015, 0.8 + rnd(i, 28) * 0.6, mat('#3a2c22', 0.7, {metalness: 0.5}), [-3.2 - rnd(i, 29) * 2, Y0 + 2.6, 0.5 + i * 0.7], [rnd(i, 30) - 0.5, 0, rnd(i, 31) - 0.5]));
  scene.add(box(0.5, 1.5, 2.2, c, [-2.3, Y0 + 0.6, 2.4], [0, 0.2, 0]));
  // cajas de munición, latas, pala, estaca con cable
  const olive = mat('#4d5737', 0.7);
  for (const [x, y, z, r] of [[-0.9, 0.16, 0.45, 0.3], [-1.2, 0.16, 0.8, -0.2], [-1.0, 0.45, 0.6, 0.1], [0.85, 0.16, 1.5, 0.8]]) {const g = new THREE.Group(); g.add(box(0.46, 0.27, 0.2, olive), box(0.47, 0.03, 0.21, mat('#2e331f', 0.7), [0, 0.07, 0]), box(0.16, 0.012, 0.015, mat('#d9c99a', 0.8), [0, -0.02, 0.107])); g.position.set(x, Y0 + y, z); g.rotation.y = r; scene.add(g);}
  scene.add(cyl(0.035, 0.035, 1.3, wood('#5a4330'), [-1.55, Y0 + 0.62, -0.35], [0.2, 0, 0.35]));
  // hierba seca y casco de repuesto
  scene.add(cyl(0.12, 0.17, 0.12, mat('#4a5142', 0.6, {metalness: 0.3}), [-1.0, Y0 + 0.66, 0.6]));
  const mg = makeMG(); scene.add(mg.g);
  const hein = new Stick('soldado', 1, {ppm: 760, box: [-0.75, -0.1, 1.0, 2.05], glow: 0.24}); hein.rim = {color: '#ffdcae', side: -1, k: 0.85}; scene.add(hein.mesh);
  const cas = new Casings(scene, 90, 1.05), pile = new Casings(scene, 160, 1.05);
  for (let i = 0; i < 160; i++) {const r = Math.sqrt(rnd(i, 2)) * 0.8, a = rnd(i, 3) * 6.3; pile.lay(i, 0.55 + Math.cos(a) * r * 0.8, Y0 + 0.035 + (i < 40 ? 0.02 : 0), 0.2 + Math.sin(a) * r);}
  const flash = flashFx(scene), face = point(scene, [0, Y0 + 1.6, 0], '#ffb466', 0, 3.2);
  const smoke = new Puffs(scene, 250, {light: '#f6dcc0', shade: '#4a484c'}), fire = new Puffs(scene, 250, {add: true});
  for (let i = 136; i < 250; i++) fire.hide(i);
  const booms = [
    new Boom(scene, smoke, fire, 0, [-3.5, 0.6, -25], -0.12, 3.2, 'tierra'),
    new Boom(scene, smoke, fire, 34, [3, 0.1, -52], 1.15, 4, 'agua'),
    new Boom(scene, smoke, fire, 68, [-9, 0.6, -31], 1.95, 3, 'tierra'),
    new Boom(scene, smoke, fire, 102, [5, 0.8, -21], 2.55, 2.2, 'tierra'),
  ];
  booms.forEach((b) => {b.light.visible = false;});
  const tr = new Tracers(scene, 9, '#ffc870', 7), tr2 = new Tracers(scene, 14, '#ffe2a0', 5);
  const F = new THREE.Vector3(0, Y0 + 0.02, 0), tgt = new THREE.Vector3();
  const fireK = (t: number) => Math.max(burst(t + 0.001, 0, 1.05), burst(t, 1.3, 2.2), burst(t, 2.42, 3.6));
  return {scene, camera, look: {exposure: 1.04, sun: s.sunPos, shafts: 0.42, shaftColor: '#ffc890', bloom: 0.5, ao: 1, aoRadius: 0.6, dof: 0.55, sat: 0.92, contrast: 1.13, shadows: '#203f57', highlights: '#ffd8a4', tint: 0.42, vignette: 0.6}, update(t) {
    const k = ramp(t, 0.55, 3.1), f = fireK(t);
    const shock = booms.reduce((a, b) => a + (t > b.t0 ? Math.exp(-(t - b.t0) * 6) * b.size * 0.22 : 0), 0);
    // órbita: de delante-derecha a la espalda, por encima del hombro
    const th = lerp(-0.6, 1.3, k), R = 3.3 - 0.35 * k + Math.sin(Math.PI * k) * 0.35;
    const pos: [number, number, number] = [Math.cos(th) * R, Y0 + lerp(1.55, 2.75, k), -0.2 + Math.sin(th) * R];
    camera.fov = lerp(43, 58, k);
    // mirar a Heinrich y abrir hacia el mar sin perderlo de cuadro
    const hx = 0.12 - pos[0], hz = -0.2 - pos[2], yawH = Math.atan2(hx, -hz), yaw = yawH + lerp(0.085, 0.15, k), D = Math.hypot(hx, hz);
    const pitch = Math.atan2(Y0 + 1.38 - pos[1], D) * (1 - k) + lerp(0, -0.33, k);
    const tg: [number, number, number] = [pos[0] + Math.sin(yaw) * 10, pos[1] + Math.tan(pitch) * 10, pos[2] - Math.cos(yaw) * 10];
    aim(camera, pos, tg, t, 0.012 + f * 0.012 + shock * 0.035, noise1(t * 7, 2) * (f * 0.008 + shock * 0.012) + lerp(0.035, 0, k));
    camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    const p = gunner(t, f > 0.05 ? 1 : 0);
    hein.set({...p, fF: [0.2, 0], fB: [-0.3, 0], mood: t % 1.25 > 0.95 && t < 2.6 ? 'serio' : 'foco', look: [0.6, -0.2 - 0.3 * k], head: p.head - (f > 0.5 ? 0.02 : 0) + noise1(t * 3, 4) * 0.02, turn: lerp(0.45, 0.85, k)}, t).at(F.x, F.y, F.z, camera);
    const hand = onStick(F, camera, 0.36 - f * 0.012, 1.22, 0.085);
    tgt.set(lerp(-0.6, 0.6, k) + noise1(t * 1.6, 8) * 0.9, 1, -30);
    const dir = tgt.clone().sub(hand); dir.y *= lerp(0.15, 0.55, k);
    const { muzzle: m, port } = holdMG(mg.g, hand, dir); mg.hot.emissiveIntensity = 0.5 + clamp(t / 3) * 0.8;
    flash.g.position.copy(m).addScaledVector(dir.normalize(), 0.08); flash.set(f, t, lerp(0.62, 0.7, k)); flash.light.intensity = f * 4.5;
    face.position.copy(m).lerp(onStick(F, camera, 0.2, 1.55, -0.55), 0.7); face.intensity = f * 0.9 + 0.2;
    cas.eject(t, 0, 90, -0.6, 3.6, 17, () => port, [Math.cos(th) * 0.8 + 0.2, Math.sin(th) * 0.8 + 0.35], Y0 + 0.02);
    // humo del cañón
    for (let i = 0; i < 26; i++) {const u = (t * 1.5 + i / 26) % 1; smoke.set(136 + i, {p: [m.x + (rnd(i, 1) - 0.5) * 0.25 * u + u * u * 0.6, m.y + u * u * 0.9, m.z + (rnd(i, 2) - 0.5) * 0.2 * u], s: 0.08 + u * 0.55, a: 0.34 * (1 - u) * Math.min(1, u * 6), rot: i + t, c: '#e8ddd0'});}
    booms.forEach((b) => b.update(t));
    mist(smoke, t, {from: [-34, 1, -48], to: [34, 6, -18], size: 9, a: 0.2, color: '#c9b7a0', i0: 162, n: 34, wind: 1.2});
    // columnas de humo en la playa
    for (let j = 0; j < 3; j++) for (let i = 0; i < 18; i++) {const u = (i / 18 + t * 0.06) % 1, x = [-19, 11, -9][j], z = [-34, -44, -88][j]; smoke.set(196 + j * 18 + i, {p: [x + u * u * 8 + rnd(i, j) * 1.5, hAt(x, z) + u * [9, 10, 14][j], z + rnd(i, j + 4)], s: 0.9 + u * 4.2, a: 0.55 * Math.sin(Math.PI * Math.sqrt(u)), rot: rnd(i, j) * 6 + t * 0.2, c: j === 1 ? '#3a3536' : '#554b45'});}
    tr.update(t + 0.3, () => [m.x, m.y - 0.02, m.z], (i) => [tgt.x + (rnd(i, 3) - 0.5) * 7, 0.6, -26 - rnd(i, 4) * 14], {rate: 9, speed: 48, len: 1.8, w: 0.035});
    tr2.update(t + 2, (i) => [-20 + rnd(i) * 42, 1.5 + rnd(i, 2) * 3, -46 - rnd(i, 6) * 18], (i) => [-18 + rnd(i, 3) * 30, Y0 + 2 + rnd(i, 4) * 7, 6], {rate: 7, speed: 70, len: 2.2, w: 0.035});
    coast.update(t, camera, 1.3);
    this.look.focus = camera.position.distanceTo(onStick(F, camera, 0.1, 1.5)) + lerp(0, 3, k ** 3); this.look.focusRange = lerp(1.2, 16, k ** 2); this.look.flash = f * 0.006;
  }};
};
