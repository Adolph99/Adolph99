// 92.75–99.65 · Le destrozan un brazo; solo, mira la culata de un fusil roto… y se la ata al brazo. La única vez que toca un arma, y es un trozo de madera sin cañón.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, fog, mat, mist, plume, point, sky, sun, wood} from '../kit';
import {Draw, Pose, Stick, V2, front, girar, splint, stand, wrapped} from '../stick';
import {fill, halo, motes} from './_lib';
import {Flare, Rain, craterH, mudfield, puddle} from './_noche';

/** Culata rota: cantonera, pistolete, guardamonte y astillas. SIN cañón. Largo ≈0.66 m, a lo largo de +x desde la cantonera. */
const brokenStock = () => {
  const g = new THREE.Group(), w = wood('#96582c'), steel = mat('#565c66', 0.35, {metalness: 0.85});
  const sh = new THREE.Shape(); sh.moveTo(0, -0.085); sh.lineTo(0, 0.075); sh.quadraticCurveTo(0.14, 0.07, 0.25, 0.028); sh.quadraticCurveTo(0.31, 0.012, 0.37, 0.035); sh.lineTo(0.55, 0.045); sh.lineTo(0.66, 0.05); sh.lineTo(0.58, 0.022); sh.lineTo(0.69, 0.006); sh.lineTo(0.57, -0.008); sh.lineTo(0.63, -0.032); sh.lineTo(0.5, -0.028); sh.lineTo(0.36, -0.03); sh.quadraticCurveTo(0.28, -0.035, 0.24, -0.055); sh.quadraticCurveTo(0.14, -0.085, 0, -0.085);
  const wm = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 0.05, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 2}), w); wm.castShadow = wm.receiveShadow = true; g.add(wm);
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.185, 0.085), steel); plate.position.set(-0.012, -0.005, 0.025); g.add(plate);
  const guard = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.008, 6, 20, Math.PI), steel); guard.position.set(0.37, -0.038, 0.025); guard.rotation.z = Math.PI; g.add(guard);
  for (const x of [0.46, 0.4]) {const b = new THREE.Mesh(new THREE.BoxGeometry(x > 0.42 ? 0.04 : 0.13, x > 0.42 ? 0.1 : 0.025, 0.075), steel); b.position.set(x, x > 0.42 ? 0.01 : 0.05, 0.025); g.add(b);}
  const swivel = new THREE.Mesh(new THREE.TorusGeometry(0.026, 0.006, 6, 14), steel); swivel.position.set(0.11, -0.1, 0.025); g.add(swivel); const band = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.1, 0.082), steel); band.position.set(0.53, 0.01, 0.025); g.add(band);
  g.traverse((o) => (o.castShadow = true)); return g;
};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.1, 500);
  sky(scene, {top: '#040818', mid: '#12224a', horizon: '#46609a', ground: '#161a28', sunDir: [0.25, 0.25, -0.93], sunColor: '#b8ccff', sunPower: 4, sunSize: 0.035, glow: 0.2, stars: 0.4, clouds: 0.45, cloudLight: '#4c62a0', cloudDark: '#0c1430', envK: 0.85});
  fog(scene, '#1c2c52', 0.035);
  const key = sun(scene, [-0.55, 0.65, 0.55], '#a8c0ff', 2.2, 7, [0, 0, 0], 2048); fill(scene, [5, 2, 1], '#ff9a50', 0.5); fill(scene, [3, 4, -6], '#80a0ff', 1.4);
  const h = craterH([[-3.2, -2.5, 1.8], [2.8, -4.5, 2.2], [-1, -8, 2.6], [4.5, 0.5, 1.4], [-4, 2, 1.5]], 0.3, 2);
  mudfield(scene, h, {w: 34, d: 40, at: [0, 0, -10], color: '#4e4232', color2: '#2a2620', stumps: 12, seed: 5});
  for (const [x, z, r] of [[-1.3, 0.9, 0.5], [1.7, -1.2, 0.8], [-2.4, -4, 1.1], [0.5, -5, 0.9]]) puddle(scene, x, h(x, z) + 0.025, z, r);
  // incendio lejano y humo
  const embers: THREE.Sprite[] = [halo(scene, '#ff7a28', 3.2, 0.9, [-4.6, 0.5, -13]), halo(scene, '#ff8a30', 2.2, 0.8, [5.4, 0.4, -16]), halo(scene, '#ff7020', 1.4, 0.8, [2.2, 0.2, -11])];
  point(scene, [-4.6, 1.2, -12], '#ff7a28', 60, 14);
  const flare = new Flare(scene, null, 0, 0, 0.6);

  // ---------- la culata ----------
  const STOCK = new THREE.Vector3(0.04, 0.14, 0.55);
  const stock = brokenStock(); stock.position.set(STOCK.x, STOCK.y, STOCK.z); stock.rotation.set(-0.3, 0.08, -0.07); scene.add(stock);
  const clods: THREE.Mesh[] = []; for (let i = 0; i < 16; i++) {const k = 0.025 + rnd(i, 4) * 0.045; const c = new THREE.Mesh(new THREE.DodecahedronGeometry(k, 0), mat('#362c22', 0.8)); c.position.set(STOCK.x + 0.42 + (rnd(i, 1) - 0.4) * 0.34, k * 0.4, STOCK.z + (rnd(i, 2) - 0.35) * 0.2); c.rotation.set(i, i, i); c.castShadow = true; scene.add(c); clods.push(c);}
  const gleam = halo(scene, '#ffe0a8', 0.16, 0.9, [STOCK.x + 0.01, STOCK.y + 0.08, STOCK.z + 0.08]);
  const glow = point(scene, [STOCK.x + 0.3, 0.6, STOCK.z + 0.45], '#ffc080', 0, 3);

  const doss = new Stick('doss', 1, {ppm: 800, box: [-0.95, -0.12, 1.15, 1.75], glow: 0.17});
  const face = new Stick('doss', 1, {ppm: 1100, box: [-0.65, -0.12, 0.65, 1.75], glow: 0.15});
  doss.rim = {color: '#b8ccff', side: 1, k: 1}; face.rim = {color: '#ff9e50', side: 1, k: 0.95}; scene.add(doss.mesh, face.mesh);
  const air = new Puffs(scene, 90, {light: '#8a9ccc', shade: '#232a48'}), dirt = new Puffs(scene, 24, {light: '#c8a880', shade: '#4a3a30'}), spark = new Puffs(scene, 40, {add: true}), dust = new Puffs(scene, 40, {add: true});
  const rain = new Rain(scene, 260, [-2.5, 0, -2], [2.5, 3.6, 0.9], 0.13, 0.2);

  const leg = wrapped('pierna'), T = 93.15;
  const knees = (t: number): Pose => ({...stand(t, 1), hip: [-0.1, 0.45], lean: 0.14, fF: [0.3, 0], fB: [-0.46, 0.03], hF: [0.28, 0.66], hB: [-0.02, 0.6], turn: 0.6, mid: leg, front: undefined});
  /** Agarrándose el brazo, jadeando. */
  const hurt = (t: number): Pose => {const b = Math.sin(t * 5.2) * 0.022; return {...knees(t), lean: 0.27 + b * 1.4, hip: [-0.1, 0.45 + b * 0.25], head: 0.2 - b * 2, hF: [0.24, 0.62 + b], hB: [0.17, 0.68 + b], mood: 'dolor', talk: Math.max(0, Math.sin(t * 5.2)) * 0.45, look: [0.2, -0.4]};};

  /** De frente, de rodillas, agarrado el brazo herido (F = derecha de pantalla). */
  const facing = (t: number): Pose => {const b = Math.sin(t * 5.2) * 0.012; return {...front(t, 1), view: 'frente', hip: [0, 0.44 + b * 0.4], lean: noise1(t * 0.8, 3) * 0.02, fF: [0.2, 0.02], fB: [-0.22, 0.02], hF: [0.2, 0.62 + b], hB: [0.13, 0.7 + b], head: 0, mood: 'triste', look: [0, 0]};};
  const look = {exposure: 1.12, sun: null, bloom: 0.55, aoRadius: 0.35, focus: 3, focusRange: 0.8, dof: 0.6, sat: 1, contrast: 1.12, shadows: '#1a2c62', highlights: '#ffd0a0', tint: 0.4, vignette: 0.62, flash: 0};
  const cam = (pos: [number, number, number], at: [number, number, number], fov: number, t: number, amp: number, roll = 0) => {camera.fov = fov; camera.updateProjectionMatrix(); aim(camera, pos, at, t, amp, roll);};
  return {scene, camera, look, update(t) {
    const shot = t < 94.7 ? 0 : t < 95.85 ? 1 : t < 96.85 ? 2 : t < 97.54 ? 3 : 4;
    const d = t - T, hit = d >= 0 ? Math.exp(-d * 5.5) : 0;
    look.flash = d >= 0 ? Math.exp(-d * 22) * 0.5 : 0;
    key.intensity = 2.2;
    doss.mesh.visible = shot !== 2; face.mesh.visible = shot === 2; stock.visible = shot > 0 && shot < 4; clods.forEach((c) => (c.visible = stock.visible)); gleam.visible = shot > 0 && shot < 4; rain.update(t);
    glow.intensity = shot === 1 ? 1.2 : shot === 3 ? 0.15 : 0;
    (gleam.material as THREE.SpriteMaterial).opacity = 0.45 + 0.55 * Math.max(0, Math.sin(t * 5));
    flare.update(t, (u) => [-3.4 + noise1(u * 0.7, 2) * 0.3 + (u - 93) * 0.14, 6.2 - (u - 92.75) * 0.42, -10]);
    embers.forEach((e, i) => e.scale.setScalar([3.2, 2.2, 1.4][i] * (1 + noise1(t * 6, i) * 0.15)));
    if (shot === 0) {
      // impacto: sacudida, chispazo en el brazo; se lo agarra
      const k = ramp(t, 92.75, 94.7, (x) => x), jolt = d >= 0 ? Math.exp(-d * 7) : 0, clutch = ramp(t, T + 0.1, T + 0.42, easeOut);
      cam([lerp(0.75, 0.5, k), lerp(1.12, 1.0, k), lerp(3.75, 3.15, k)], [0.02, 0.6, 0], 42, t, 0.012 + hit * 0.09, hit * 0.05 * Math.sin(t * 46));
      const calm: Pose = {...knees(t), head: -0.08 + noise1(t * 2, 3) * 0.1, look: [Math.sin(t * 3), 0], mood: 'serio'};
      const blow: Pose = {...knees(t), hip: [-0.2, 0.47], lean: -0.22, head: -0.35, hF: [0.55, 1.05], hB: [-0.4, 0.95], mood: 'dolor', talk: 0.8};
      let p = calm; if (d >= 0) {const u = easeOut(clamp(d / 0.12)); const q = hurt(t); const m = (a: V2, b: V2, c2: V2): V2 => [lerp(lerp(a[0], b[0], u), c2[0], clutch), lerp(lerp(a[1], b[1], u), c2[1], clutch)]; p = {...q, hip: m(calm.hip, blow.hip, q.hip), hF: m(calm.hF, blow.hF, q.hF), hB: m(calm.hB, blow.hB, q.hB), lean: lerp(lerp(calm.lean, blow.lean, u), q.lean, clutch), head: lerp(lerp(calm.head, blow.head, u), q.head, clutch)};}
      doss.set(p, t).at(-0.05 - jolt * 0.12, 0, 0, camera);
      look.focus = 3.3; look.focusRange = 0.9; look.dof = 0.55;
      glow.intensity = 0;
    } else if (shot === 1) {
      // solo: la culata en primer término, él detrás mirándola
      const k = ramp(t, 94.7, 95.85, (x) => x), see = ramp(t, 95.0, 95.35);
      cam([lerp(0.95, 0.8, k), lerp(1.55, 1.36, k), lerp(3.7, 3.3, k)], [0.04, 0.26, 0.15], 42, t, 0.006);
      const q = hurt(t);
      const fq: Pose = {...facing(t), head: lerp(0, -0.06, see), look: [lerp(0, 0.9, see), lerp(0, -1, see)], mood: see > 0.5 ? 'serio' : 'dolor'};
      doss.set(girar(q, fq, ramp(t, 94.82, 95.12)), t).at(-0.36, 0, -0.15, camera);
      look.focus = lerp(3.6, 2.7, see); look.focusRange = 0.55; look.dof = 0.75;
    } else if (shot === 2) {
      // primer plano, DE FRENTE: la duda
      const k = ramp(t, 95.85, 96.85, (x) => x);
      const shut = t > 96.22 && t < 96.52, b = Math.sin(t * 5.2) * 0.012;
      const fr: Pose = {...front(t, 1), view: 'frente', turn: 0, hip: [0, 0.46 + b * 0.4], lean: noise1(t * 0.8, 3) * 0.02, fF: [0.2, 0.02], fB: [-0.22, 0.02], hF: [0.2, 0.62 + b], hB: [0.13, 0.7 + b],
        head: shut ? 0.02 : lerp(0.0, -0.07, ramp(t, 95.9, 96.1)) + (t > 96.5 ? -0.02 : 0), mood: shut ? 'cerrado' : t < 96.52 ? 'triste' : 'serio', look: t < 96.0 ? [0, 0] : t < 96.22 ? [0.9, -1] : t < 96.6 ? [0, 0] : [0.9, -1]};
      cam([lerp(-0.06, 0.02, k), lerp(1.4, 1.32, k), lerp(2.6, 2.15, k)], [0.02, 0.88, 0], 32, t, 0.003);
      face.set(fr, t).at(0, 0, 0, camera);
      look.focus = camera.position.z; look.focusRange = 0.35; look.dof = 0.95;
    } else if (shot === 3) {
      // aún de frente: se inclina y alarga la mano buena hasta la madera
      const k = ramp(t, 96.85, 97.54, (x) => x), r = ramp(t, 96.9, 97.34);
      cam([lerp(0.12, 0.08, k), lerp(1.12, 1.04, k), lerp(4.4, 4.05, k)], [-0.02, lerp(0.5, 0.46, k), 0.4], 40, t, 0.004);
      const q = facing(t);
      doss.set({...q, hip: [lerp(0, 0.04, r), lerp(q.hip[1], 0.36, r)], lean: lerp(0, 0.34, r), hF: [lerp(q.hF[0], 0.5, r), lerp(q.hF[1], 0.27, r)], head: lerp(0, -0.1, r), mood: r > 0.95 ? 'foco' : 'serio', look: [0.9, -1]}, t).at(-0.32, 0, STOCK.z - 0.04, camera);
      look.focus = camera.position.z - STOCK.z; look.focusRange = 0.45; look.dof = 0.7;
    } else {
      // se la ata: la mano buena tira del nudo
      const k = ramp(t, 97.54, 99.65, (x) => x), teeth = ramp(t, 98.45, 98.75), wind = t * 8.5;
      const yank = teeth * Math.pow(Math.max(0, Math.sin((t - 98.75) * 7)), 2), firm = ramp(t, 99.25, 99.55);
      cam([lerp(0.44, 0.2, k), lerp(1.08, 0.98, k), lerp(3.1, 2.75, k)], [-0.06, 0.68, 0], 41, t, 0.007);
      const hF: V2 = [0.23, 1.03 + yank * 0.02], hB: V2 = teeth < 0.01 ? [0.24 + Math.cos(wind) * 0.12, 0.89 + Math.sin(wind) * 0.09] : [lerp(0.24, 0.37 + yank * 0.07, teeth), lerp(0.89, 0.85 - yank * 0.03, teeth)];
      const strap: Draw = (c, j) => {
        splint()(c, j);
        const mid: V2 = [lerp(j.elF[0], j.hF[0], 0.45), lerp(j.elF[1], j.hF[1], 0.45)];
        // cabo corto y fino del nudo (sobre la culata) a la mano buena
        const path = () => {c.beginPath(); c.moveTo(...mid); c.quadraticCurveTo((mid[0] + j.hB[0]) / 2, (mid[1] + j.hB[1]) / 2 - (1 - yank) * 0.025, ...j.hB); c.stroke();};
        c.lineCap = 'round'; c.strokeStyle = '#17120f'; c.lineWidth = 0.028; path(); c.strokeStyle = '#d8d0bc'; c.lineWidth = 0.014; path();
        c.fillStyle = '#17120f'; c.beginPath(); c.arc(mid[0], mid[1], 0.026, 0, 7); c.fill(); c.fillStyle = '#e8e0cc'; c.beginPath(); c.arc(mid[0], mid[1], 0.017, 0, 7); c.fill();
      };
      const p: Pose = {...knees(t), view: 'tres', turn: lerp(0.45, 0.3, firm), hip: [-0.1, 0.45], lean: 0.16 - yank * 0.12 + Math.sin(t * 5) * 0.012, head: lerp(0.3, 0.2, teeth) - yank * 0.06 - firm * 0.1, hF, hB, mood: firm > 0.5 ? 'serio' : 'foco', look: firm > 0.5 ? [0.2, 0.1] : [0.6, -0.7], front: strap, talk: 0};
      // gira de frente a tres cuartos para entablillarse
      doss.set(girar({...facing(t), hF: [0.2, 0.95], hB: [0.16, 0.8], mood: 'serio'}, p, ramp(t, 97.56, 97.92)), t).at(-0.1, 0, 0, camera);
      look.focus = camera.position.z; look.focusRange = 0.6; look.dof = 0.65; glow.intensity = 1.2;
    }
    // chispazo, astillas de luz y tierra del impacto
    const hx = 0.17, hy = 0.66;
    for (let i = 0; i < 40; i++) {if (d < 0 || d > 0.55 || shot > 0) {spark.hide(i); continue;} const a = rnd(i, 7) * 6.283, v = 0.5 + rnd(i, 8) * 2.6; spark.set(i, {p: [hx + Math.cos(a) * v * d, hy + Math.sin(a) * v * d - d * d * 2.4, 0.12 + (rnd(i, 9) - 0.3) * d], s: i < 3 ? 0.5 - d * 0.6 : 0.035 + rnd(i) * 0.03, a: i < 3 ? Math.exp(-d * 16) : Math.exp(-d * 6), c: i % 2 ? '#ffd080' : '#ff9a40', e: 4});}
    for (let i = 0; i < 24; i++) {if (d < 0 || d > 1.3 || shot > 0) {dirt.hide(i); continue;} const e = 1 - Math.exp(-d * 4), a = rnd(i, 12) * 6.283; dirt.set(i, {p: [0.55 + Math.cos(a) * rnd(i, 13) * 0.6 * e, 0.05 + rnd(i, 14) * 0.6 * e - d * d * 0.15, -0.25 + Math.sin(a) * 0.3 * e], s: 0.12 + e * 0.45, a: 0.8 * clamp(d * 20) * (1 - d / 1.3), rot: a, c: '#6a5642'});}
    mist(air, t, {from: [-9, 0, -12], to: [9, 1.4, -2], size: 3.6, a: 0.2, color: '#7c92c8', wind: 0.3, n: 46}); plume(air, t, 46, 22, [-4.8, 0, -13], {h: 8, size: 2.4, color: '#4a3a40', a: 0.6, wind: 0.9}); plume(air, t, 68, 22, [5.6, 0, -16], {h: 9, size: 3, color: '#3a3448', a: 0.6, wind: 0.6, seed: 5});
    motes(dust, t, [-2, 0, -3], [2, 2.2, 1.5], '#ff9a48', 0.6, 0.014);
  }};
};
