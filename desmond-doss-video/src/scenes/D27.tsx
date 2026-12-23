// 112.45–118.6 · «Aquel muchacho se llamaba Desmond Doss.» Amanecer en el risco: la cámara lo rodea (espalda → perfil → frente al decir el nombre) y detrás aparecen los que salvó.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, Rope, Sea, fog, mist, risco, sky, steelHelmet, stump, sun, topH, wallZ} from '../kit';
import {Pose, Stick, front, wrapped} from '../stick';
import {Birds, fill, motes} from './_lib';

const Z0 = -0.42, SC = 1.04;

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 900);
  const SUN = new THREE.Vector3(0.2, 0.1, -1).normalize();
  sky(scene, {top: '#0c2260', mid: '#3a5aa4', horizon: '#f49a58', ground: '#2e3660', sunDir: [SUN.x, SUN.y, SUN.z], sunColor: '#ffbe6a', clouds: 0.6, cloudLight: '#ffc890', cloudDark: '#33447a', sunPower: 4, sunSize: 0.04, glow: 0.45, seed: 4});
  fog(scene, '#70709e', 0.0055);
  const key = sun(scene, [SUN.x, 0.32, SUN.z], '#ffb466', 3.4, 9, [0, 0, -4], 2048), cool = fill(scene, [-3, 3, 6], '#6a94ff', 1.45), warm = fill(scene, [4, 2, 5], '#ffc8a0', 0.65);
  risco(scene, {w: 46, foot: false, dirt: '#7a6658', dirt2: '#3e3844', rock: '#6e6468', rock2: '#2c2834', rubble: 190});
  const sea = new Sea(scene, 700, 700, [0, -13, 0], 0.35, '#10244a', 120, 0.48);
  const isle = new THREE.MeshStandardMaterial({color: '#1c264c', roughness: 1});
  for (let i = 0; i < 26; i++) {const a = (i / 26) * 6.283 + rnd(i, 1) * 0.2, r = 150 + rnd(i, 2) * 170, h = 6 + rnd(i, 3) * 13; const m = new THREE.Mesh(new THREE.ConeGeometry(h * (1.8 + rnd(i, 4) * 2), h, 9, 1), isle); m.position.set(Math.sin(a) * r, -13 + h / 2 - 0.5, Math.cos(a) * r); m.rotation.y = i; scene.add(m);}
  for (const [x, z, h] of [[-3.6, -5.8, 2.3], [4.3, -7.5, 3.0], [-10.5, -11, 2.8], [5.4, -13, 2.2], [8, -4, 2.4], [-9, -3, 2.0]]) {const o = stump(h, x); o.position.set(x, topH(x, z) - 0.1, z); scene.add(o);}
  for (let i = 0; i < 5; i++) {const o = steelHelmet(), x = [1.3, -1.6, 2.4, -2.6, 0.9][i], z = [-1.1, -1.5, -2.3, -0.9, -2.0][i]; o.position.set(x, topH(x, z) + 0.02, z); o.rotation.set(rnd(i, 7) * 0.5, i, 0.2); scene.add(o);}
  // peñas de la pared bajo sus pies (detrás del nombre)
  const boulders = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), new THREE.MeshStandardMaterial({color: '#ffffff', roughness: 0.92, flatShading: true}), 330), o3 = new THREE.Object3D(), col = new THREE.Color();
  for (let i = 0; i < 240; i++) {const x = (rnd(i, 61) - 0.5) * 9, y = -0.3 - Math.pow(rnd(i, 62), 1.3) * 4.5, k = 0.07 + rnd(i, 63) ** 3 * 0.3; o3.position.set(x, y, wallZ(x, y) - k * 0.25); o3.rotation.set(rnd(i, 64) * 6, rnd(i, 65) * 6, rnd(i, 66) * 6); o3.scale.set(k * 1.5, k * 0.7, k); o3.updateMatrix(); boulders.setMatrixAt(i, o3.matrix); boulders.setColorAt(i, col.set('#4c4456').lerp(new THREE.Color('#7a6668'), rnd(i, 67)));}
  // y piedras que rompen la línea del borde
  for (let i = 240; i < 330; i++) {const x = (rnd(i, 71) - 0.5) * 10, k = 0.03 + rnd(i, 72) ** 2 * 0.13 * (Math.abs(x) < 0.45 ? 0.2 : 1); o3.position.set(x, topH(x, 0) - k * 0.15, -0.02 + rnd(i, 73) * 0.16); o3.rotation.set(rnd(i, 74) * 6, rnd(i, 75) * 6, rnd(i, 76) * 6); o3.scale.set(k * 1.5, k * 0.75, k); o3.updateMatrix(); boulders.setMatrixAt(i, o3.matrix); boulders.setColorAt(i, col.set('#54485a').lerp(new THREE.Color('#8a7268'), rnd(i, 77)));}
  boulders.castShadow = boulders.receiveShadow = true; scene.add(boulders);
  const doss = new Stick('doss', 1, {ppm: 900, box: [-0.7, -0.12, 0.7, 2.1], glow: 0.24}); scene.add(doss.mesh);
  // los que salvó: láminas compartidas, cada uno con su propia opacidad
  const kinds = [['yanqui', 3], ['recluta', 4], ['yanqui', 9], ['capitan', 6], ['recluta', 12], ['yanqui', 15]].map(([o, n]) => {const s = new Stick(o as 'yanqui', n as number, {ppm: 190, glow: 0}); s.rim = {color: '#ffd8a0', side: (n as number) % 2 ? 1 : -1, k: 1}; return s;});
  const spots: [number, number][] = [[-0.95, -2.9], [0.98, -3.2], [-1.75, -3.9], [1.8, -3.7], [-0.45, -4.6], [0.55, -4.9], [-1.25, -5.6], [1.35, -5.4], [2.45, -5.2], [-2.5, -5.0], [0.05, -6.3], [-2.0, -6.8], [2.05, -6.6], [-0.8, -7.3], [0.95, -7.5], [3.0, -7.9], [-3.1, -7.7], [-1.6, -8.6], [1.7, -8.8], [0.3, -9.4], [-0.55, -10.6], [2.7, -10.2], [-2.7, -10.4], [1.1, -11.2], [-3.8, -9.6], [3.9, -9.3], [-4.4, -12], [4.3, -12.3]];
  const men = spots.map(([x, z], i) => {const k = kinds[i % 6], m = k.mesh.clone(); const mt = (k.mesh.material as THREE.MeshStandardMaterial).clone(); mt.transparent = true; mt.alphaTest = 0.06; mt.alphaToCoverage = false; mt.color.set('#5a5684'); mt.emissiveIntensity = 0.1; mt.emissive.set('#ffa870'); m.material = mt; m.position.set(x, topH(x, z) - 0.02, z); m.scale.setScalar(0.95 + rnd(i, 9) * 0.09); m.castShadow = true; scene.add(m); return {m, mt, t0: 114.75 + (i < 8 ? i * 0.12 : 0.55 + rnd(i, 10) * 1.0)};});
  const rope = new Rope(scene, 36, 0.022, '#e8c684');
  const smoke = new Puffs(scene, 70, {light: '#ffd2a0', shade: '#6a5068'}), clouds = new Puffs(scene, 90, {light: '#ffc8a8', shade: '#6a6a9c', order: 3}), air = new Puffs(scene, 90, {add: true});
  const birds = new Birds(scene, 9, [-12, 6, -60], 12, 0.9, '#2a2238');
  const sunPos = SUN.clone().multiplyScalar(300);
  const look = {exposure: 0.84, sun: sunPos as THREE.Vector3, shafts: 0.14, shaftColor: '#ffb866', bloom: 0.25, aoRadius: 0.8, focus: 5, focusRange: 0.8, dof: 0.55, sat: 1.04, contrast: 1.16, shadows: '#1c3a86', highlights: '#ffd59c', tint: 0.42, vignette: 0.62, fade: 0};
  const V = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
  return {scene, camera, look, update(t) {
    // órbita: θ = π detrás de él, π/2 de perfil, 0 de frente (llega al decir el nombre)
    const orbit = ramp(t, 113.02, 114.12), drift = ramp(t, 114.2, 118.6, (x) => x);
    const th = Math.PI * (1 - orbit) - drift * 0.07 + (1 - ramp(t, 112.45, 113.3)) * 0.28;
    const fk = easeOut(ramp(t, 113.55, 114.35, (x) => x)), r = lerp(lerp(5.1, 5.4, orbit), 5.95, fk) - drift * 0.45;
    const ly = lerp(1.22, 0.74, fk) + drift * 0.05, cy = lerp(2.05, 1.55, orbit) - drift * 0.05;
    aim(camera, [Math.sin(th) * r, cy, Z0 + Math.cos(th) * r], [0, ly, Z0], t, 0.006);
    // el cielo, el sol y las luces acompañan a la cámara: el amanecer siempre queda detrás de él
    scene.backgroundRotation.set(0, th, 0); scene.environmentRotation.set(0, th, 0);
    sunPos.copy(SUN).applyAxisAngle(UP, th).multiplyScalar(300);
    V.set(SUN.x * 60, 19, SUN.z * 60).applyAxisAngle(UP, th); key.position.set(V.x, V.y, V.z - 4);
    cool.position.set(-3, 3, 6).applyAxisAngle(UP, th); warm.position.set(4, 2, 5).applyAxisAngle(UP, th);
    look.focus = r; look.focusRange = 0.7;
    // vista del muchacho según el ángulo, con estrechamiento en cada cambio
    const deg = (th * 180) / Math.PI, view = deg > 128 ? 'espalda' : deg > 48 ? 'perfil' : 'frente';
    const sq = 1 - 0.42 * Math.max(0, 1 - Math.min(Math.abs(deg - 128), Math.abs(deg - 48)) / 16);
    const smile = t > 114.75, gaze = ramp(t, 116.2, 116.7), br = Math.sin(t * 2.1) * 0.009, wind = Math.sin(t * 6.3) * 0.5 + Math.sin(t * 9.7) * 0.5;
    const base: Pose = {...front(t, 1), lean: noise1(t * 0.8, 3) * 0.018, helmet: true, mood: smile ? 'sonrisa' : 'neutral', look: [gaze * 0.95, gaze * 0.2], head: gaze * 0.05};
    let hand: [number, number];
    let p: Pose;
    if (view === 'perfil') {hand = [-0.15, 0.86 + br]; p = {...base, view: 'perfil', turn: 0.9, face: -1, fF: [0.12, 0], fB: [-0.1, 0], hF: [0.15, 0.86 + br], hB: [-0.06, 0.79], mood: 'neutral', look: [0.9, 0.1]};}
    else if (view === 'espalda') {hand = [-0.3, 0.86 + br]; p = {...base, view: 'espalda', hF: [0.27, 0.8 + br], hB: [-0.3, 0.86 + br]};}
    else {hand = [0.3, 0.86 + br]; p = {...base, view: 'frente', hF: [0.3, 0.86 + br], hB: [-0.27, 0.8 + br]};}
    p.sx = sq;
    p.front = (c, j) => {const [x, y] = j.hip; c.strokeStyle = '#cdbd88'; c.lineWidth = 0.028; c.beginPath(); c.moveTo(x - 0.15, y + 0.02); c.quadraticCurveTo(x - 0.27, y - 0.02 + wind * 0.02, x - 0.33 - wind * 0.02, y - 0.09 + wind * 0.05); c.stroke();};
    doss.rim = {color: '#ffd48a', side: view === 'perfil' ? -1 : 1, k: 1};
    const gy = topH(0, Z0); doss.set(p, t + 0.35).at(0, gy, Z0, camera, SC);
    const hx = hand[0] * SC * sq, H = new THREE.Vector3(hx * Math.cos(th), gy + hand[1] * SC, Z0 - hx * Math.sin(th));
    const way: [number, number, number][] = [[H.x, H.y, H.z], [H.x * 1.5 + 0.12, gy + 0.32, H.z + 0.1], [0.72, gy + 0.04, -0.22], [0.95, gy + 0.05, 0.06], [1.02, -0.8, wallZ(1.02, -0.8) + 0.08], [1.22, -2.2, wallZ(1.22, -2.2) + 0.08], [1.3, -4, wallZ(1.3, -4) + 0.1]];
    const curve = new THREE.CatmullRomCurve3(way.map((q) => new THREE.Vector3(...q)), false, 'centripetal');
    rope.set((u) => {const q = curve.getPoint(Math.min(1, u)); return [q.x + Math.sin(t * 2.2 + u * 9) * 0.02 * u, q.y, q.z];});
    // los salvados
    kinds.forEach((k, i) => k.set({...front(t, i * 5), helmet: i !== 4, lean: noise1(t * 0.4, i) * 0.03 + (i === 2 ? 0.07 : 0), hF: i === 1 ? [0.06, 1.1] : [0.27, 0.8], mood: 'neutral', front: i === 4 ? wrapped('cabeza') : i === 1 ? wrapped('brazo') : undefined}, t));
    for (const q of men) {const o = ramp(t, q.t0, q.t0 + 0.55); q.mt.opacity = o; q.m.visible = o > 0.02; q.m.rotation.y = Math.atan2(camera.position.x - q.m.position.x, camera.position.z - q.m.position.z);}
    // humo que se abre, mar de nubes y polvo dorado
    const clear = ramp(t, 114.6, 117.0, (x) => x);
    for (let i = 0; i < 70; i++) {const side = i % 2 ? 1 : -1, x = side * (0.2 + rnd(i, 21) * 3.6 + clear * (0.8 + rnd(i, 22) * 2.2)) + Math.sin(t * 0.5 + i) * 0.2, z = -2.4 - rnd(i, 23) * 9; smoke.set(i, {p: [x, 0.2 + rnd(i, 24) * 1.5 + clear * 0.5, z], s: 1.6 + rnd(i, 25) * 2.0, a: lerp(0.4, 0.1, clear) * (1 - ramp(th, 0.6, 1.5)) * (0.5 + rnd(i, 26) * 0.5), rot: rnd(i, 27) * 6 + t * 0.12 * side, c: '#d8a090'});}
    mist(clouds, t, {from: [-90, -11.5, -90], to: [90, -8.5, 70], size: 17, a: 0.5, color: '#a898c0', wind: 1.6});
    motes(air, t, [-2.5, 0, -3], [2.5, 3, 2], '#ffcc80', 0.6, 0.018);
    sea.update(t); birds.update(t, 1.4, 112.45);
    look.exposure = lerp(0.76, 0.86, orbit); look.shafts = lerp(0.05, 0.14, orbit);
    look.fade = clamp(ramp(t, 117.7, 118.5, (x) => x));
  }};
};
