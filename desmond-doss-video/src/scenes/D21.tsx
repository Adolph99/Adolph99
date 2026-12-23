// 80.05–86.0 · Hoyo de tirador, bengala. La granada rueda hasta su bota; en cámara lenta se pone delante y da la patada. Estalla. Queda el casco rodando.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Boom, Puffs, box, fbm, fog, ground, mat, mist, sandbags, sky, steelHelmet, stump, sun, wood} from '../kit';
import {Pose, Stick, front, girar, stand} from '../stick';
import {fill, halo, motes} from './_lib';
import {Flare, Rain} from './_noche';

const EX = 84.99;
/** Hoyo: fondo llano y paredes de tierra detrás y a los lados. */
const holeH = (x: number, z: number) => {const r = Math.hypot(x * 1.05, Math.min(0, z + 0.3) * 1.0 + Math.max(0, z - 1.4) * 0.15); const w = smooth(clamp((r - 1.6) / 0.85)); return w * (1.0 + (fbm(x * 0.9 + 3, z * 0.9, 12, 4) - 0.5) * 0.7) - smooth(clamp((r - 3.4) / 2)) * 0.6 + (fbm(x * 2.2, z * 2.2, 13, 3) - 0.5) * 0.09;};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(44, 0.5625, 0.1, 500);
  sky(scene, {top: '#030716', mid: '#101c40', horizon: '#3a5088', ground: '#121624', sunDir: [-0.4, 0.3, -0.86], sunColor: '#b8ccff', sunPower: 0, glow: 0.2, stars: 0.6, clouds: 0.55, cloudLight: '#4a5c94', cloudDark: '#0a1028', envK: 0.75});
  fog(scene, '#182648', 0.028);
  const flareL = sun(scene, [-0.6, 0.8, 0.5], '#ffdcae', 3.0, 6, [0, 0, 0], 2048); fill(scene, [5, 1.5, 2], '#4a70ff', 1.1); fill(scene, [2, 3, -5], '#90b0ff', 1.3);
  ground(scene, 16, 18, 130, holeH, '#604c38', {color2: '#2e261e', at: [0, 0, -4], rep: 7, rough: 0.85, nk: 1.8});
  // parapeto, tablas, cajas, tocones y alambre
  const bags = (x: number, z: number, ry: number, len: number, seed: number) => {const b = sandbags(len, 2, '#8a7a56', seed); b.position.set(x, holeH(x, z) - 0.08, z); b.rotation.y = ry; scene.add(b);};
  bags(0, -2.65, 0, 2.8, 2); bags(-2.15, -1.6, 1.0, 1.8, 5); bags(2.15, -1.6, -1.0, 1.8, 9);
  for (let i = 0; i < 70; i++) {const a = rnd(i, 3) * Math.PI + Math.PI, r = 1.75 + rnd(i, 4) * 1.3, x = Math.cos(a) * r, z = Math.sin(a) * r * 0.9 - 0.2, k = 0.04 + rnd(i, 5) ** 3 * 0.17; const m = new THREE.Mesh(new THREE.DodecahedronGeometry(k, 0), mat('#43372a', 0.9)); m.position.set(x, holeH(x, z) + k * 0.3, z); m.rotation.set(i, i * 2, i); m.castShadow = m.receiveShadow = true; scene.add(m);}
  for (const [x, z, ry] of [[-1.55, -0.7, 1.2], [1.6, -0.2, 1.8], [-0.4, -1.9, 0.1]]) scene.add(box(1.0, 0.07, 0.16, wood('#4a3822'), [x, holeH(x, z) + 0.12, z], [0.1, ry, 0.2]));
  scene.add(box(0.45, 0.3, 0.3, mat('#4a5234', 0.8), [-1.35, holeH(-1.35, -1) + 0.15, -1.0], [0, 0.4, 0]));
  for (const [x, z, h] of [[-3.4, -5, 2.8], [2.6, -6.5, 3.4], [-1.2, -9, 2.5], [5, -4, 2.2], [1, -12, 3]]) {const s = stump(h, x); s.position.set(x, holeH(x, z) - 0.1, z); scene.add(s);}
  halo(scene, '#ff7a28', 2.6, 0.8, [3.6, 0.9, -12]); halo(scene, '#ff7a28', 1.6, 0.7, [-4.8, 0.9, -10]);

  const smoke = new Puffs(scene, 110, {light: '#9aa8cc', shade: '#2a2c44'}), boomP = new Puffs(scene, 90, {light: '#d8b890', shade: '#4a3a34', order: 8}), boomF = new Puffs(scene, 90, {add: true, order: 9}), dust = new Puffs(scene, 50, {add: true});
  const flare = new Flare(scene, smoke, 0, 16, 0.8);
  const rain = new Rain(scene, 220, [-3, 0, -3], [3, 4, 1.6], 0.14, 0.2);
  const doss = new Stick('doss', 1, {ppm: 800, glow: 0.19}); doss.rim = {color: '#a8c4ff', side: 1, k: 1}; scene.add(doss.mesh);
  const mates = [new Stick('yanqui', 8, {ppm: 600}), new Stick('recluta', 9, {ppm: 600}), new Stick('yanqui', 14, {ppm: 500})];
  mates.forEach((m, i) => {m.rim = {color: '#ffc890', side: i === 1 ? 1 : -1, k: 0.8}; scene.add(m.mesh);});

  // la granada: piña pequeña con mecha chispeante
  const nade = new THREE.Group(); {const m = mat('#59603a', 0.4, {metalness: 0.55}); const b = new THREE.Mesh(new THREE.SphereGeometry(0.075, 16, 12), m); b.scale.y = 1.25; b.castShadow = true; nade.add(b); for (let i = -1; i <= 1; i++) {const r = new THREE.Mesh(new THREE.TorusGeometry(0.074 * (i ? 0.88 : 1), 0.006, 5, 20), mat('#2e3320', 0.6)); r.rotation.x = Math.PI / 2; r.position.y = i * 0.042; nade.add(r);} const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.035, 0.05, 10), mat('#c0b070', 0.3, {metalness: 0.9})); cap.position.y = 0.11; const lever = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.12, 0.014), mat('#c0b070', 0.3, {metalness: 0.9})); lever.position.set(0.055, 0.075, 0); lever.rotation.z = 0.5; nade.add(cap, lever);} scene.add(nade);
  const nadeGlow = halo(scene, '#ffb050', 0.42, 0.85), nadeL = new THREE.PointLight('#ffa040', 0, 1.6, 1.6); scene.add(nadeL);
  const helmet = new THREE.Group(); helmet.visible = false; scene.add(helmet); {const h = steelHelmet(); const rim = new THREE.Mesh(new THREE.TorusGeometry(0.172, 0.011, 6, 32), mat('#3a3c26', 0.5, {metalness: 0.4})); rim.rotation.x = Math.PI / 2; rim.scale.set(1, 1.12, 1); const strap = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.008, 5, 20, Math.PI), mat('#a8976a', 0.9)); strap.rotation.z = Math.PI; helmet.add(h, rim, strap);}
  const hl = new THREE.PointLight('#ffc888', 0, 4, 1.6); hl.position.set(-0.8, 0.9, 1.5); scene.add(hl);
  const booms = [new Boom(scene, boomP, boomF, 0, [0.42, 0.05, 0.75], EX, 0.75, 'tierra', 3), new Boom(scene, boomP, boomF, 40, [0.0, 0.0, 0.2], EX + 0.04, 0.8, 'tierra', 11)];

  const N0 = new THREE.Vector3(2.1, 1.9, 0.4), N1 = new THREE.Vector3(0.72, 0.09, 1.05), N2 = new THREE.Vector3(0.3, 0.09, 0.62);
  const look = {exposure: 1.14, bloom: 0.6, aoRadius: 0.45, focus: 4, focusRange: 1.0, dof: 0.6, sat: 1.02, contrast: 1.12, shadows: '#182a60', highlights: '#ffd4a4', tint: 0.4, vignette: 0.62, flash: 0, sun: null};
  return {scene, camera, look, update(t) {
    // tiempo de los elementos (se frena en la cámara lenta)
    const tw = t < 83.05 ? t : t < 84.3 ? 83.05 + (t - 83.05) * 0.3 : t < EX ? 83.425 + (t - 84.3) * 0.5 : 83.77 + (t - EX);
    const boom = t - EX, shock = boom > 0 ? Math.exp(-boom * 3.2) : 0, slow = ramp(t, 82.9, 83.4), aft = t >= 85.22;
    look.flash = boom >= 0 ? Math.exp(-boom * 7.5) * 2.4 : 0;
    // bengala que desciende y arrastra las sombras
    const fp = (u: number): [number, number, number] => [-2.3 + (u - 80) * 0.42 + Math.sin(u * 1.5) * 0.22, 6.0 - (u - 80) * 0.4, -5.5];
    flare.update(tw, fp);
    const fa = fp(tw); flareL.position.set(fa[0] * 7, Math.max(3.5, fa[1]) * 7, 3.2 * 7); flareL.intensity = 3.0 * (1 + noise1(tw * 9, 2) * 0.08);
    rain.update(tw);
    // cámara
    const kA = ramp(t, 80.05, 83.05, (x) => x), kS = ramp(t, 83.05, EX, (x) => x), kE = ramp(t, 85.22, 86.0, (x) => x);
    let pos: [number, number, number] = [lerp(-0.45, 0.05, kA), lerp(1.55, 1.15, kA), lerp(5.7, 4.9, kA)], at: [number, number, number] = [0.08, lerp(0.7, 0.62, kA), 0.2];
    if (t >= 83.05) {pos = [lerp(0.05, -0.35, kS), lerp(1.15, 0.72, slow), lerp(4.9, 4.4, kS)]; at = [0.12, lerp(0.55, 0.62, slow), 0.35];}
    if (aft) {pos = [lerp(-0.3, 0.05, kE), lerp(1.2, 1.05, kE), lerp(4.6, 4.1, kE)]; at = [-0.02, 0.4, 0.5];}
    camera.fov = t >= 83.05 && !aft ? 41 : 44; camera.updateProjectionMatrix();
    aim(camera, pos, at, t, 0.01 + shock * 0.13, shock * 0.05 * Math.sin(t * 37));
    look.focus = camera.position.distanceTo(new THREE.Vector3(0.1, 0.6, aft ? 0.6 : 0.4)); look.dof = aft ? 0.75 : lerp(0.55, 0.75, slow);
    // granada: arco, rebote y rodada hasta la bota
    const fly = ramp(t, 81.15, 81.62, (x) => x), bounce = ramp(t, 81.62, 81.95, (x) => x), roll = ramp(t, 81.95, 82.55, easeOut), fling = ramp(t, 83.82, EX, easeOut);
    const np = new THREE.Vector3().lerpVectors(N0, N1, fly); np.y += Math.sin(Math.PI * fly) * 0.45;
    if (t >= 81.62) {np.lerpVectors(N1, N2, bounce * 0.45 + roll * 0.55); np.y = 0.09 + Math.sin(Math.PI * bounce) * 0.2;}
    np.x += fling * 0.5; np.y += fling * 0.34; np.z += fling * 0.2;
    nade.position.copy(np); nade.rotation.set(t * 1.3 * (t < 81.6 ? 5 : 0), 0.4, -(fly * 9 + bounce * 3 + roll * 5 + fling * 4));
    nade.visible = t >= 81.15 && t < EX; const fz = 1 + noise1(t * 25, 4) * 0.35;
    nadeGlow.visible = nade.visible; nadeGlow.position.copy(np).add(new THREE.Vector3(0, 0.12, 0.06)); nadeGlow.scale.setScalar(0.3 * fz); nadeL.position.copy(nadeGlow.position); nadeL.intensity = nade.visible ? 1.2 * fz : 0;
    for (let i = 0; i < 14; i++) {const u = (((i / 14 + tw * 2.6) % 1) + 1) % 1; if (!nade.visible) {boomF.hide(70 + i); continue;} boomF.set(70 + i, {p: [np.x + (rnd(i, 3) - 0.5) * 0.24 * u, np.y + 0.12 + u * 0.22 - u * u * 0.12, np.z + 0.05], s: 0.022 * (1 - u) + 0.008, a: 1 - u, c: '#ffd070', e: 4});}
    // ---------- él ----------
    const see = ramp(t, 81.55, 81.85, easeOut), rise = ramp(t, 82.45, 83.05), step = ramp(t, 83.05, 83.55), wind = ramp(t, 83.2, 83.6), kick = ramp(t, 83.6, 84.05, easeOut);
    const b = Math.sin(t * 2.3) * 0.01;
    const calm: Pose = {...front(t, 1), hip: [0, 0.46 + b], fF: [0.22, 0.02], fB: [-0.24, 0.02], hF: [0.2 + Math.sin(t * 5) * 0.05, 0.66 + Math.cos(t * 4) * 0.04], hB: [-0.24, 0.5], head: noise1(t * 1.2, 3) * 0.1, mood: t < 80.9 ? 'sonrisa' : 'neutral', talk: t < 81.3 ? Math.max(0, Math.sin(t * 13)) * 0.6 : 0, look: [-Math.sin((t - 80) * 2.2), 0]};
    const alarm: Pose = {...calm, lean: 0, head: 0.02, mood: 'asombro', talk: 0, look: [lerp(1, 0.5, roll), -1], hF: [0.34, 0.85], hB: [-0.34, 0.82]};
    const mix2 = (a: number, c: number, k: number) => lerp(a, c, k);
    let p: Pose = see <= 0 ? calm : see < 1 ? {...alarm, hF: [mix2(calm.hF[0], alarm.hF[0], see), mix2(calm.hF[1], alarm.hF[1], see)], hB: [mix2(calm.hB[0], alarm.hB[0], see), mix2(calm.hB[1], alarm.hB[1], see)]} : alarm;
    if (rise > 0) p = {...p, hip: [0, lerp(0.46 + b, 0.83, rise)], fF: [lerp(0.22, 0.14, rise), 0], fB: [lerp(-0.24, -0.14, rise), 0], mood: 'foco'};
    // de perfil: paso delante de los suyos y patada
    const kf: Pose = {...stand(t, 1), view: 'perfil', turn: 1, face: 1, hip: [-0.08 + wind * 0.02 + kick * 0.04, 0.8 + kick * 0.02], lean: 0.12 - kick * 0.36, head: 0.2 - kick * 0.05, fB: [-0.1, 0], fF: [kick > 0 ? lerp(-0.45, 0.72, kick) : lerp(0.2, -0.45, wind), kick > 0 ? lerp(0.3, 0.3, kick) + Math.sin(Math.PI * kick) * -0.16 : Math.sin(Math.PI * step) * 0.12 + wind * 0.3], hF: [lerp(0.15, -0.5, kick), lerp(0.95, 1.12, kick)], hB: [lerp(-0.2, 0.45, kick), lerp(0.9, 1.3, kick)], mood: 'foco', look: [0.8, -0.8]};
    const turnK = ramp(t, 83.02, 83.3);
    doss.set(t < 83.02 ? p : girar(p, kf, turnK), t).at(lerp(-0.1, -0.22, step), 0, lerp(0.3, 0.66, step), camera);
    // ---------- compañeros ----------
    const rec = ramp(t, 83.1, 84.2, easeOut);
    const spots: [number, number, number, 1 | -1][] = [[-0.6, -0.65, 0, 1], [0.62, -0.75, 1, -1], [0.2, -1.3, 2, -1]];
    mates.forEach((m, i) => {
      const [x, z, , face] = spots[i], sc = ramp(t, 81.6 + i * 0.08, 81.95 + i * 0.08, easeOut), br = Math.sin(t * 2.4 + i * 2) * 0.012;
      const chat: Pose = {...stand(t, i), face, view: 'tres', hip: [-0.12, 0.42 + br], lean: 0.1, fF: [0.38, 0.03], fB: [0.3, 0.05], hF: [0.3 + Math.sin(t * 4 + i) * 0.05 * (i === 0 ? 1 : 0.2), 0.6 + br], hB: [0.2, 0.55], turn: 0.55, head: noise1(t * 0.9, i + 5) * 0.12, mood: i === 0 ? 'sonrisa' : 'neutral', talk: i === 1 && t < 81.4 ? Math.max(0, Math.sin(t * 11)) * 0.6 : 0, look: [0.3, 0]};
      const fear: Pose = {...chat, lean: lerp(0.1, -0.24 - rec * 0.24, sc), head: -0.05 * sc, hF: [lerp(chat.hF[0], 0.34, sc), lerp(chat.hF[1], 1.02 + rec * 0.14, sc)], hB: [lerp(chat.hB[0], 0.14, sc), lerp(chat.hB[1], 1.06 + rec * 0.18, sc)], mood: i === 1 ? 'miedo' : 'asombro', talk: 0, look: [0.8, -0.8]};
      m.set(sc > 0 ? fear : chat, t).at(x - face * rec * 0.08, 0, z - rec * 0.15, camera);
      m.mesh.visible = !aft;
    });
    doss.mesh.visible = !aft;
    // ---------- explosión y elipsis ----------
    booms.forEach((bo) => bo.update(t));
    for (let i = 70; i < 84; i++) if (boom >= 0) boomF.hide(i);
    helmet.visible = aft; hl.intensity = aft ? 3.5 : 0;
    if (aft) {const k = easeOut(clamp((t - 85.22) / 0.75)); const ang = (1 - k) * 9 + Math.sin(t * 15) * 0.25 * (1 - k * 0.7); helmet.position.set(lerp(0.55, -0.12, k), 0.11 + Math.abs(Math.sin((t - 85.22) * 11)) * 0.14 * (1 - k), lerp(0.45, 0.85, k)); helmet.rotation.set(0.45 + Math.sin(ang * 0.6) * 0.3, ang * 0.7, ang); helmet.scale.setScalar(1.05); look.exposure = 1.0;}
    else look.exposure = 1.14;
    for (let i = 0; i < 40; i++) {if (boom < 0.12) {boomP.hide(48 + i); continue;} const a = rnd(i, 21) * 6.283, e = 1 - Math.exp(-(boom) * 2.4), q = clamp(boom / 1.4); boomP.set(48 + i, {p: [Math.cos(a) * (0.3 + rnd(i, 22) * 1.3) * e, 0.1 + rnd(i, 23) * 1.3 * e * (1 - q * 0.6), 0.3 + Math.sin(a) * 0.7 * e - 0.2], s: 0.5 + e * 0.9, a: lerp(0.85, 0.22, smooth(q)) * clamp((boom - 0.12) * 8), rot: a + boom * 0.3, c: i % 3 ? '#6a5844' : '#3a3440'});}
    mist(smoke, t, {from: [-8, 0.2, -12], to: [8, 2, -3.5], size: 3.4, a: 0.2, color: '#8494c0', wind: 0.35, i0: 16, n: 50});
    motes(dust, tw, [-1.6, 0, -1], [1.6, 2.2, 2], '#ffc080', 0.55 + (boom > 0 ? 0.3 : 0), 0.012);
  }};
};
