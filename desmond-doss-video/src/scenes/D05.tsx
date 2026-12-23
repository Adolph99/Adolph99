// 14.7–17.95 · «Y se rieron de él. Le lanzaban zapatos mientras rezaba.» Barracón: reza de rodillas junto a su litera; las botas le dan en la espalda.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp} from '../engine';
import {Puffs, box, cyl, grimeTex, mat, normalTex} from '../kit';
import {Pose, Stick, V2, mix, prayFront, stand} from '../stick';
import {barracon} from './_barracon';
import {Card, fill, ln, poly, dot} from './_lib';

type V3 = [number, number, number];
const boot = () => new Card([-0.24, -0.24, 0.24, 0.24], (c) => {
  poly(c, [[-0.11, 0.17], [0.02, 0.17], [0.035, 0.02], [0.15, -0.02], [0.18, -0.08], [0.15, -0.11], [-0.11, -0.11]], '#8a5a34', 0.026);
  ln(c, [[-0.11, -0.12], [0.165, -0.12]], 0.05, '#17120f'); ln(c, [[-0.1, -0.115], [0.155, -0.115]], 0.022, '#c9a06a');
  for (const y of [0.11, 0.06, 0.01]) ln(c, [[-0.02, y], [0.04, y - 0.012]], 0.014, '#f2e6cc'); ln(c, [[-0.11, 0.14], [0.02, 0.14]], 0.018, '#5a3820'); dot(c, 0.12, -0.055, 0.02, 0.012, 'rgba(255,230,190,.6)', 0);
}, 420, 0.3);

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 60);
  const bar = barracon(scene, {camera, watchers: false, back: -5.0});
  // su litera, justo detrás
  const iron = mat('#565a66', 0.4, {metalness: 0.7}), sheet = mat('#8d877a', 0.95, {normalMap: normalTex('tela', 2, 3)}), blank = mat('#3e4128', 1, {map: grimeTex('tela', 2, 0.6), normalMap: normalTex('tela', 3, 4)});
  scene.add(box(1.7, 0.07, 0.04, iron, [0.12, 0.32, -0.34]), box(1.66, 0.17, 0.6, sheet, [0.12, 0.42, -0.66]), box(1.1, 0.19, 0.63, blank, [-0.14, 0.425, -0.655]), box(0.36, 0.13, 0.46, sheet, [0.72, 0.56, -0.66], [0, 0, 0.1]));
  for (const x of [-0.73, 0.97]) scene.add(cyl(0.028, 0.028, 1.0, iron, [x, 0.5, -0.34], [0, 0, 0], 10), cyl(0.045, 0.045, 0.06, iron, [x, 1.02, -0.34]), cyl(0.016, 0.016, 0.62, iron, [x, 0.85, -0.66], [Math.PI / 2, 0, 0]));
  const doss = new Stick('dossCampo', 1, {ppm: 640, box: [-0.8, -0.12, 0.8, 1.6]}); doss.rim = {color: '#ffd49a', side: -1, k: 0.95}; scene.add(doss.mesh);
  fill(scene, [2.5, 1.5, 3], '#ffc690', 0.55); fill(scene, [-3, 1, 2], '#6f8cff', 0.25);
  // los que se burlan: [x, y, z, mira, atuendo, sentado]
  const G: [number, number, number, 1 | -1, 'burlon' | 'recluta', boolean][] = [[-0.82, 0, -1.55, 1, 'burlon', false], [0.66, 0, -1.9, -1, 'recluta', false], [-0.18, 0, -3.0, 1, 'recluta', false], [1.02, 1.5, -2.1, -1, 'burlon', true], [-1.04, 1.5, -2.4, 1, 'recluta', true]];
  const gang = G.map((g, i) => {const s = new Stick(g[4], 40 + i, {ppm: 300, glow: 0.12, box: [-1.05, -0.65, 1.25, 2.15]}); s.rim = {color: '#ffb46a', side: g[3], k: 0.4}; s.mesh.material.color.setScalar(g[4] === 'burlon' ? 0.3 : 0.5); s.mesh.material.emissiveIntensity = 0.05; scene.add(s.mesh); return s;});
  // botas: [sale, llega, desde, hasta, ¿le da?, quién la tira]
  const HZ = 0.2; // él
  const P: {t0: number; t1: number; a: V3; b: V3; hit: boolean; who: number; rest: V3}[] = [
    {t0: 16.18, t1: 16.55, a: [-0.7, 1.35, -1.3], b: [0.46, 0.125, 0.5], hit: false, who: 0, rest: [0.52, 0.125, 0.55]},
    {t0: 16.42, t1: 16.75, a: [-0.95, 1.5, -1.2], b: [-0.2, 0.93, HZ - 0.05], hit: true, who: 0, rest: [-0.48, 0.125, 0.55]},
    {t0: 16.98, t1: 17.3, a: [1.0, 1.85, -1.6], b: [0.2, 0.96, HZ - 0.05], hit: true, who: 3, rest: [0.36, 0.125, 0.75]},
    {t0: 17.42, t1: 17.92, a: [0.9, 1.5, -1.6], b: [-0.36, 0.125, 0.75], hit: false, who: 1, rest: [-0.38, 0.125, 0.77]},
  ];
  const boots = P.map(() => {const b = boot(); b.set(0); scene.add(b.mesh); return b;});
  const dust = new Puffs(scene, 24, {light: '#ffe0b0', shade: '#8a6a50'});
  const look = {exposure: 1.1, bloom: 0.4, aoRadius: 0.5, focus: 3, focusRange: 0.7, dof: 0.65, sat: 0.98, contrast: 1.1, shadows: '#22346a', highlights: '#ffd2a0', tint: 0.4, vignette: 0.65};
  return {scene, camera, look, update(t) {
    bar.update(t);
    const k = ramp(t, 14.7, 18.1, (x) => x);
    const h1 = t > 16.75 ? Math.exp(-(t - 16.75) * 5) : 0, h2 = t > 17.3 ? Math.exp(-(t - 17.3) * 4) : 0, hurt = h1 + h2;
    aim(camera, [lerp(0.22, 0.0, k), lerp(1.25, 0.98, k), lerp(3.95, 3.15, easeOut(k))], [0.0, lerp(0.56, 0.49, k), -0.2], t, 0.008 + hurt * 0.025, hurt * 0.012 * Math.sin(t * 45));
    look.focus = camera.position.z - 0.2;
    // protagonista: reza de frente; las botas le llegan por la espalda
    const p = prayFront(t); const dn = t > 16.75 ? ramp(t, 16.75, 16.85) * (1 - 0.6 * ramp(t, 17.0, 17.3)) : 0, dn2 = ramp(t, 17.3, 17.4) * (1 - 0.35 * ramp(t, 17.55, 17.95));
    const d = Math.max(dn, dn2), side = t < 17.3 ? 1 : -1, sh = Math.sin(t * 40) * 0.01 * hurt;
    const pose: Pose = {...p, helmet: false, hip: [sh, 0.35 - d * 0.055], lean: side * d * 0.15, head: side * d * 0.2, hF: [side * d * 0.04, 0.77 - d * 0.12], hB: [side * d * 0.04, 0.77 - d * 0.12],
      mood: hurt > 0.2 ? 'dolor' : 'cerrado', talk: hurt > 0.2 ? 0 : Math.max(0, Math.sin(t * 8)) * 0.2,
      front: (c, j) => {
        // rodillas en el suelo y palmas juntas
        for (const q of [-1, 1]) {dot(c, q * 0.27, 0.05, 0.075, 0.042, '#3e2d1b', 0.022); ln(c, [[q * 0.07 + sh, j.hip[1] - 0.04], [q * 0.15, 0.1]], 0.175, '#17120f'); ln(c, [[q * 0.07 + sh, j.hip[1] - 0.04], [q * 0.15, 0.1]], 0.145, '#7d7950'); ln(c, [[q * 0.115, 0.115], [q * 0.15, 0.092], [q * 0.19, 0.11]], 0.012, '#4f4c2e');}
        const x = (j.hF[0] + j.hB[0]) / 2, y = j.hF[1];
        poly(c, [[x - 0.062, y - 0.05], [x - 0.052, y + 0.055], [x - 0.012, y + 0.135], [x + 0.012, y + 0.135], [x + 0.052, y + 0.055], [x + 0.062, y - 0.05], [x, y - 0.075]], '#f4ead8', 0.02); ln(c, [[x, y - 0.065], [x, y + 0.128]], 0.011, '#17120f');
        if (t > 17.42) {const k = ramp(t, 17.42, 17.95); dot(c, j.headC[0] + 0.082, j.headC[1] - 0.025 - k * 0.11, 0.017, 0.028, '#bfe6ff', 0.008);}
      }};
    doss.set(pose, t).at(0.0, 0, HZ, camera, 1.04); doss.mesh.scale.y = 1.04 * (1 - d * 0.035);
    // burla
    gang.forEach((s, i) => {
      const [x, y, z, face, , seated] = G[i], on = ramp(t, 14.75 + i * 0.12, 15.1 + i * 0.12), q = Math.sin(t * 13 + i * 2), bounce = Math.abs(q) * 0.035 * on;
      const grin = (c: CanvasRenderingContext2D, j: {headC: V2}) => {const x = j.headC[0] + 0.05, y = j.headC[1] - 0.068, o = 0.035 + Math.abs(q) * 0.035; c.fillStyle = '#3a1713'; c.strokeStyle = '#17120f'; c.lineWidth = 0.014; c.beginPath(); c.moveTo(x - 0.065, y); c.quadraticCurveTo(x, y - o * 2.1, x + 0.065, y); c.closePath(); c.fill(); c.stroke(); ln(c, [[x - 0.045, y - 0.008], [x + 0.045, y - 0.008]], 0.013, '#f6f0e2');};
      const hand: V2 = seated ? [0.55, 0.62 + q * 0.02] : i === 2 ? [0.14, 0.9] : [0.56, 1.14 + q * 0.025];
      let a: Pose = seated ? {...stand(t, i), face, hip: [0, 0.14 + bounce * 0.5], lean: 0.1 - bounce * 2 + Math.sin(t * 3 + i) * 0.08, head: -0.1 + q * 0.07, turn: 0.55, fF: [0.36, -0.36 + q * 0.05], fB: [0.24, -0.42 - q * 0.05], hF: hand, hB: [0.1, 0.32], mood: 'sonrisa', talk: 0, front: grin, look: [0.7, -0.6], helmet: false}
        : {...stand(t, i), face, hip: [-0.02, 0.8 + bounce], lean: (i === 2 ? -0.14 : 0.14) + q * 0.04, head: (i === 2 ? -0.16 : 0.05) + q * 0.08, turn: 0.6, hF: hand, hB: i === 2 ? [0.1, 1.02 + q * 0.02] : [0.04, 0.98], fF: [0.22, 0], fB: [-0.2, 0], mood: 'sonrisa', talk: 0, front: grin, look: [0.8, -0.5], helmet: false};
      // lanzamiento: carga atrás y latigazo
      for (const b of P) if (b.who === i) {const w = ramp(t, b.t0 - 0.3, b.t0 - 0.08) * (1 - ramp(t, b.t0 - 0.05, b.t0 + 0.06)), r = ramp(t, b.t0 - 0.05, b.t0 + 0.08) * (1 - ramp(t, b.t0 + 0.2, b.t0 + 0.45)); const sy = seated ? 0.62 : 1.3; a = mix(a, {...a, hF: [-0.32, sy + 0.3], lean: -0.15}, w); a = mix(a, {...a, hF: [0.55, sy + 0.02], lean: 0.35}, r);}
      s.set(a, t).at(x, y, z, camera);
    });
    boots.forEach((b, i) => {
      const q = P[i]; if (t < q.t0) {b.mesh.visible = false; return;} b.mesh.visible = true;
      const u = clamp((t - q.t0) / (q.t1 - q.t0)); let pos: V3, rot: number;
      if (t <= q.t1) {pos = [lerp(q.a[0], q.b[0], u), lerp(q.a[1], q.b[1], u) + Math.sin(Math.PI * u) * 0.28, lerp(q.a[2], q.b[2], u)]; rot = -u * 7.5 + i;}
      else {const v = clamp((t - q.t1) / (q.hit ? 0.45 : 0.22)); pos = [lerp(q.b[0], q.rest[0], v), lerp(q.b[1], q.rest[1], v * v) + Math.sin(Math.PI * v) * (q.hit ? 0.28 : 0.07), lerp(q.b[2], q.rest[2], v)]; rot = lerp(-7.5 + i, q.hit ? -10.9 + i * 0.2 : -6.2, easeOut(v));}
      b.at(...pos); b.mesh.rotation.set(0, 0, rot); b.mesh.scale.setScalar(1.05);
    });
    // polvo de los impactos
    for (let i = 0; i < 24; i++) {const q = P[i < 12 ? 1 : 2], u = (t - q.t1) / 0.55, a = i * 2.4; if (u < 0 || u > 1) {dust.hide(i); continue;} const r = 0.02 + easeOut(u) * (0.08 + (i % 4) * 0.055); dust.set(i, {p: [q.b[0] * 1.15 + Math.cos(a) * r, q.b[1] + 0.03 + Math.sin(a) * r * 0.9, HZ + 0.06], s: 0.07 + u * 0.13, a: 0.6 * (1 - u), rot: a, c: '#c9ad88', e: 0.15});}
    bar.hemi.intensity = 0.8; bar.bulbs[0].l.intensity *= 1.15 + noise1(t, 3) * 0.02;
  }};
};
