// 34.05–40.95 · «Dispara una hora. Dos. Cinco. Nueve. Según contó él, más de trece mil balas.» Montaje en el mismo encuadre y mar de casquillos.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, burst, fog, point, sky, sun} from '../kit';
import {Pose, Stick, gunner, mix, sit} from '../stick';
import {Y0, makeCoast} from './_costa';
import {makeBunker} from './_bunkerInt';
import {Casings, flashFx, holdMG, makeMG, onStick} from './_arma';

const CUTS = [34.05, 34.39, 35.71, 36.37, 37.14];
type Ph = {sun: [number, number, number]; col: string; k: number; sky: number; fog: string; sh: string; hi: string; ex: number; shaft: string; lamp: number};
const PH: Ph[] = [
  {sun: [0.55, 0.38, -1], col: '#dfe4ea', k: 2.8, sky: 0, fog: '#aeb4b6', sh: '#213c5a', hi: '#dfe6ee', ex: 1.02, shaft: '#cfdcea', lamp: 0.8},
  {sun: [0.25, 0.55, -1], col: '#ffe6bc', k: 3.6, sky: 0, fog: '#c2b29a', sh: '#2a4258', hi: '#ffe2b4', ex: 1.05, shaft: '#ffe0b0', lamp: 0.7},
  {sun: [0.0, 0.9, -0.8], col: '#fff6e6', k: 4.6, sky: 1, fog: '#b9c4cc', sh: '#2c4660', hi: '#fff0d8', ex: 1.08, shaft: '#fff4e0', lamp: 0.5},
  {sun: [-0.45, 0.42, -1], col: '#ffb45c', k: 4.2, sky: 1, fog: '#c49668', sh: '#2e3858', hi: '#ffc070', ex: 1.02, shaft: '#ffb058', lamp: 0.9},
  {sun: [-0.62, 0.2, -1], col: '#ff5230', k: 4.2, sky: 2, fog: '#8c3f38', sh: '#30204a', hi: '#ff8a5c', ex: 0.98, shaft: '#ff6038', lamp: 1.2},
];

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.05, 1200);
  const mkSky = (o: Parameters<typeof sky>[1]) => {sky(scene, o); return [scene.background as THREE.Texture, scene.environment as THREE.Texture];};
  const skies = [
    mkSky({top: '#4a5e74', mid: '#97a2a6', horizon: '#d8cdb8', ground: '#4b5258', sunDir: [0.5, 0.3, -1], sunColor: '#ffe0b8', clouds: 0.75, cloudLight: '#e8e2d8', cloudDark: '#58626c', sunPower: 5, glow: 0.5, envK: 0.34, seed: 3}),
    mkSky({top: '#4478b0', mid: '#8fb4d4', horizon: '#dbe4e4', ground: '#56585a', sunDir: [0, 0.8, -1], sunColor: '#fff2d8', sunPower: 6, glow: 0.5, envK: 0.34}),
    mkSky({top: '#241a3c', mid: '#8a3a46', horizon: '#f06a36', ground: '#3a2830', sunDir: [-0.45, 0.07, -1], sunColor: '#ff6a30', sunPower: 9, glow: 0.8, envK: 0.34}),
  ];
  const fg = fog(scene, '#b3a795', 0.0035), sl = sun(scene, [0.5, 0.4, -1], '#ffd6a4', 3.4, 5.5, [0, Y0 + 0.6, 1.2], 1024);
  const coast = makeCoast(scene, {ships: 21, men: 0, craft: 9, obstacles: 30, grass: 0, balloons: 4});
  const bk = makeBunker(scene); bk.floorCas.mesh.visible = false;
  const mg = makeMG(); scene.add(mg.g);
  const hein = new Stick('soldado', 1, {ppm: 560, box: [-0.95, -0.1, 1.05, 2.05], glow: 0.2}); scene.add(hein.mesh);
  const flash = flashFx(scene), key = point(scene, [1.6, Y0 + 2, 1.4], '#ffe0b8', 2, 6), back = point(scene, [-1.4, Y0 + 1.9, 0.3], '#88a8e0', 2, 5);
  const fly = new Casings(scene, 60, 1.15), smoke = new Puffs(scene, 90, {light: '#f0dcc8', shade: '#4e4a52'});
  // mar de casquillos: el orden de aparición llena primero junto al arma y después todo el suelo
  const N = 5200, sea = new Casings(scene, N, 1.45);
  for (let i = 0; i < N; i++) {
    const u = i / N, R = 0.35 + Math.pow(u, 0.6) * 3.6, r = Math.sqrt(rnd(i, 2)) * R, a = rnd(i, 3) * 6.283;
    let x = 0.55 + Math.cos(a) * r, z = 0.9 + Math.sin(a) * r * 0.9;
    if (x < -2.9 || x > 2.9) x = -2.9 + rnd(i, 4) * 5.8; if (z < 0.08 || z > 4.6) z = 0.08 + rnd(i, 5) * 4.5;
    const hill = Math.max(0, 1 - Math.hypot(x - 0.75, z - 0.85) / (0.3 + u * 1.2)) * 0.26 * Math.min(1, u * 2.5);
    sea.lay(i, x, Y0 + 0.03 + hill * rnd(i, 6) + rnd(i, 7) * 0.025, z);
  }
  const F = new THREE.Vector3();
  const count = (t: number) => {const K = [[34.05, 40], [34.39, 260], [35.71, 800], [36.37, 1600], [37.14, 2900], [37.95, 4200], [39.2, N]]; let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; const [a, na] = K[i], [b, nb] = K[i + 1]; return Math.round(lerp(na, nb, clamp((t - a) / (b - a)) * (t < 37.95 ? 0.35 : 1)));};
  const look: Built['look'] = {exposure: 1, sun: null, shafts: 0.5, bloom: 0.45, ao: 1, aoRadius: 0.55, sat: 0.95, contrast: 1.12, tint: 0.45, vignette: 0.66};
  return {scene, camera, look, update(t) {
    let n = 0; while (n < 4 && t >= CUTS[n + 1]) n++; const P = PH[n], u = t - CUTS[n];
    const rise = ramp(t, 37.75, 40.6), stop = ramp(t, 37.55, 38.0), down = ramp(t, 37.95, 39.1);
    const [bg, env] = skies[P.sky]; scene.background = bg; scene.environment = env; fg.color.set(P.fog);
    // la luz gira dentro de cada salto de hora
    const sd = new THREE.Vector3(...P.sun); sd.x -= u * 0.08; sd.normalize(); sl.color.set(P.col); sl.intensity = lerp(P.k, P.k * 0.8, rise);
    sl.position.copy(sl.target.position).addScaledVector(sd, 60);
    const fire = stop > 0.02 ? 0 : burst(t, CUTS[n] + 0.02, CUTS[n] + (n === 4 ? 0.35 : 9));
    // posición: en el arma; al final retrocede y se sienta
    F.set(lerp(0.12, -0.15, down), Y0, lerp(0.78, 1.75, down));
    const g = gunner(t, fire > 0.05 ? 1 : 0), w = n / 4;
    const tired: Pose = {...g, lean: g.lean + w * 0.16, hip: [-0.1, 0.78 - w * 0.07], head: 0.06 + w * 0.16 + Math.sin(t * (3 + n)) * 0.012 * n, fF: [0.22 + w * 0.05, 0], fB: [-0.34 - w * 0.03, 0]};
    const exh: Pose = {...sit(t, 0.34), hip: [-0.12, 0.42 + Math.sin(t * 2.6) * 0.008], lean: 0.36 + Math.sin(t * 2.6) * 0.02, head: 0.22 + noise1(t * 0.7, 3) * 0.04, hF: [0.3, 0.45], hB: [0.24, 0.5], fF: [0.42, 0], fB: [0.22, 0], turn: 0.55};
    const p = mix(tired, exh, down);
    const mood = down > 0.6 ? (t > 40.0 ? 'cerrado' : 'triste') : n === 0 ? 'foco' : n === 1 ? 'serio' : n === 2 ? 'foco' : n === 3 ? 'dolor' : stop > 0.5 ? 'triste' : 'dolor';
    hein.rim = {color: n === 4 ? '#ff7a48' : n === 3 ? '#ffc070' : '#ffe6c4', side: 1, k: 0.85};
    hein.set({...p, mood, turn: lerp(0.8, 0.55, down), look: [0.6, -0.2 - down * 0.7],
      front: (c, j) => {
        // tizne
        const soot = [0, 0.16, 0.32, 0.45, 0.6][n]; if (soot) {c.fillStyle = `rgba(35,26,20,${soot})`; for (const [dx, dy, rx, ry] of [[-0.08, -0.06, 0.055, 0.03], [0.14, -0.1, 0.035, 0.028], [-0.12, 0.05, 0.03, 0.022], [0.05, -0.155, 0.045, 0.018]]) {c.beginPath(); c.ellipse(j.headC[0] + dx * (1 - 0.3 * (n < 2 ? 1 : 0)), j.headC[1] + dy, rx, ry, dx * 3, 0, 7); c.fill();}}
        if (n >= 2) {const x = lerp(j.elF[0], j.hF[0], 0.4), y = lerp(j.elF[1], j.hF[1], 0.4), a = Math.atan2(j.hF[1] - j.elF[1], j.hF[0] - j.elF[0]); c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = '#17120f'; c.fillRect(-0.085, -0.053, 0.17, 0.106); c.fillStyle = '#e9e1cc'; c.fillRect(-0.072, -0.04, 0.144, 0.08); c.strokeStyle = '#a99f88'; c.lineWidth = 0.007; for (let i = -2; i < 3; i++) {c.beginPath(); c.moveTo(i * 0.03 - 0.012, -0.04); c.lineTo(i * 0.03 + 0.012, 0.04); c.stroke();} if (n >= 3) {c.fillStyle = 'rgba(150,60,40,.55)'; c.beginPath(); c.ellipse(0.012, 0.004, 0.022, 0.016, 0, 0, 7); c.fill();} c.restore();}
        if (n >= 1) {const d = (t * 0.9) % 1; c.fillStyle = '#bfe6fa'; c.beginPath(); c.ellipse(j.headC[0] + 0.14, j.headC[1] + 0.03 - d * 0.14, 0.011, 0.019, 0, 0, 7); c.fill();}
      }}, t).at(F.x, F.y, F.z, camera);
    // cámara
    const shake = fire * 0.012, push = u * 0.06;
    const pos: [number, number, number] = [lerp(2.55 - push - n * 0.05, 1.4, rise), Y0 + lerp(1.78, 4.15, rise), lerp(3.85 - push - n * 0.06, 4.3, rise)];
    const tg: [number, number, number] = [lerp(0.12, 0.0, rise), Y0 + lerp(1.12, 0.1, rise), lerp(0.55, 1.35, rise)];
    camera.fov = lerp(46, 52, rise);
    aim(camera, pos, tg, t, 0.008 + shake, noise1(t * 30, 5) * shake * 0.6);
    camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    bk.openRoof(pos[1] > Y0 + 2.4);
    hein.at(F.x, F.y, F.z, camera);
    // arma: en las manos mientras dispara; después queda apoyada
    const g0 = gunner(t, fire > 0.05 ? 1 : 0);
    const rest = new THREE.Vector3(0.62, Y0 + 1.22, 0.42), hand = onStick(new THREE.Vector3(0.12, Y0, 0.78), camera, 0.4 - fire * 0.012, p.hF[1] - 0.02, 0.085);
    hand.y = Y0 + lerp(g0.hF[1] - 0.02 - w * 0.06, 1.22, down); hand.lerp(rest, down);
    const {muzzle: m, port} = holdMG(mg.g, hand, new THREE.Vector3(-0.05 - down * 0.15, -0.03 - down * 0.04, -1)); mg.hot.emissiveIntensity = 0.3 + w * 2.2;
    flash.g.position.copy(m); flash.set(fire, t, 0.65); flash.light.intensity = fire * 6;
    fly.eject(t, 0, 60, CUTS[n] - 0.5, 37.55, 24, () => port, [0.6, 0.5], Y0 + 0.04);
    sea.mesh.count = count(t);
    // humo: del cañón y ambiente de pólvora
    for (let i = 0; i < 40; i++) {const q = (t * (stop > 0.5 ? 0.45 : 1.3) + i / 40) % 1; smoke.set(i, {p: [m.x + (rnd(i, 1) - 0.5) * 0.3 * q + q * q * 0.35, m.y + q * (stop > 0.5 ? 1.3 : 0.7), m.z + 0.25 * q + (rnd(i, 2) - 0.5) * 0.2], s: 0.07 + q * 0.55, a: (0.25 + w * 0.25) * (1 - q) * clamp(q * 6), rot: i + t * 0.6, c: '#e6ddd2'});}
    for (let i = 0; i < 16; i++) {const q = (rnd(i, 5) + t * 0.025) % 1; smoke.set(40 + i, {p: [(rnd(i, 6) - 0.5) * 4.5 + q * 0.6, Y0 + 2.35 - rnd(i, 7) * 0.5, 0.2 + rnd(i, 8) * 2.8], s: 1.1 + rnd(i, 9), a: (0.04 + w * 0.16) * Math.sin(Math.PI * q) * (1 - rise), rot: i + t * 0.05, c: '#8a8078'});}
    bk.update(t, P.lamp);
    coast.update(t, camera);
    key.color.set(P.col); key.intensity = 2.4 + rise * 1.5; key.position.set(lerp(1.6, 0.7, down), Y0 + lerp(2, 2.2, down), lerp(1.5, 2.2, down));
    back.intensity = 2 + rise * 5; back.color.set(n === 4 ? '#8068c8' : '#88a8e0'); back.position.set(lerp(-1.4, -1.6, rise), Y0 + lerp(1.9, 2.6, rise), lerp(0.3, 2.8, rise));
    const cut = n > 0 ? Math.max(0, 1 - u / 0.14) : 0;
    look.shadows = P.sh; look.highlights = P.hi; look.shaftColor = P.shaft; look.sun = rise < 0.3 ? new THREE.Vector3(sd.x * 1.6, Y0 + 1.6 + sd.y * 0.6, -2.2) : null;
    look.exposure = P.ex * (1 + rise * 0.06) * (1 - ramp(t, 40.3, 40.95) * 0.3); look.flash = cut * cut * 0.2 + fire * 0.004; look.vignette = lerp(0.66, 0.75, rise);
    look.shafts = n === 4 ? 0.32 * (1 - stop * 0.5) : 0.45; void easeOut;
  }};
};
