// 75.6–80.05 · «Y entre ellos estaba su capitán. El mismo que había querido echarlo.» Farol, camilla, la mano cogida y la media sonrisa.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp, rnd} from '../engine';
import {CargoNet, Puffs, fog, footH, mist, point, risco, sky, spot, stretcher, sun} from '../kit';
import {Pose, Stick, V2, bandage, lie, stand, wrapped} from '../stick';
import {fill, halo, motes} from './_lib';
import {both, blanket, lantern} from './_noche';
import {camp, crate, onFoot} from './_pie';

/** Coordenada previa al giro para que, tras rotar el cuerpo `roll` alrededor de la cadera, caiga en `w`. */
const unroll = (w: V2, hip: V2, roll: number): V2 => {const x = w[0] - hip[0], y = w[1] - hip[1], c = Math.cos(roll), s = Math.sin(roll); return [hip[0] + x * c - y * s, hip[1] + x * s + y * c];};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 0.5625, 0.2, 500);
  sky(scene, {top: '#050a1c', mid: '#13234a', horizon: '#34508a', ground: '#141a2c', sunDir: [0.4, 0.5, -0.7], sunColor: '#a8c4ff', sunPower: 0, glow: 0.2, clouds: 0.4, cloudLight: '#54699c', cloudDark: '#0c1430', envK: 0.8});
  fog(scene, '#18264c', 0.02);
  const X = 0.4, Z = 6.2, G = footH(X, Z) + 0.02;
  sun(scene, [0.7, 0.8, -0.35], '#88acff', 2.4, 7, [X, G, Z], 2048); fill(scene, [-2, 3, 8], '#ffd0a0', 0.45);
  risco(scene, {w: 34, top: false, rock: '#8d8fa0', rock2: '#3a3e56', dirt: '#5c5248', dirt2: '#36322e', rubble: 110});
  new CargoNet(scene, -2.5, 2.8); point(scene, [X - 1.4, G + 3.4, 2.6], '#ff9a50', 7, 9); point(scene, [X + 2.4, G + 2.6, 2.8], '#5a80ff', 16, 9);
  camp(scene, {tents: [[-3.6, 2.6, 0.5], [3.9, 3, -0.6]], truckAt: null, lit: 0.95});
  onFoot(scene, crate(0.55, true), X + 1.35, Z - 1.2, -0.4);
  const bed = stretcher(); bed.position.set(X - 0.1, G + 0.05, Z - 0.02); scene.add(bed);
  const flick = [
    lantern(scene, [X - 0.68, G, Z + 0.55], {s: 1.1, halo: 0.7, k: 0.8, h: footH, pool: 1.6, poolK: 0.16}),
    lantern(scene, [X + 1.5, G + 0.45, Z - 1.25], {s: 1, halo: 0.9, seed: 3}),
    ...[[-1.7, 1.9, 3.1], [1.9, 2.0, 2.5], [-2.2, 2.7, 0.5], [-0.9, 2.2, 1.1], [1.1, 3.2, 0.2], [2.4, 2.4, 1.3], [-3.2, 4.4, 0.2], [3.4, 5, 0.3]].map(([x, z, y], i) => lantern(scene, [X + x, footH(X + x, z) + y, z], {s: 1.1, halo: 0.8, seed: 5 + i, h: footH, pool: 1.5, poolK: 0.18})),
  ];
  // bokeh
  for (let i = 0; i < 16; i++) halo(scene, i % 4 === 0 ? '#9ab8ff' : '#ffa648', 0.1 + rnd(i, 2) * 0.16, 0.7, [X + (rnd(i, 3) - 0.5) * 6, G + 0.3 + rnd(i, 4) * 1.6, 2.2 + rnd(i, 5) * 1.5]);
  const lamp = spot(scene, [X - 1.5, G + 1.15, Z + 1.3], [X - 0.2, G + 0.6, Z], '#ffa850', 9, 0.85, 0.8);

  // fondo: otros heridos, vivos, y un sanitario
  const bg = [[-1.75, 3.9, 1], [1.9, 4.1, -1], [-0.3, 3.1, 1]].map(([x, z, face], i) => {const s = new Stick('yanqui', 30 + i, {ppm: 220, glow: 0.24}); scene.add(s.mesh); return {s, x: X + x, z, face: face as 1 | -1, i};});
  const cap = new Stick('capitan', 2, {ppm: 900, box: [-1.15, -0.1, 1.05, 1.3], glow: 0.16}), doss = new Stick('doss', 1, {ppm: 900, box: [-0.9, -0.1, 0.9, 1.75], glow: 0.16});
  cap.rim = {color: '#ffb866', side: -1, k: 0.9}; doss.rim = {color: '#9fc0ff', side: 1, k: 1}; scene.add(cap.mesh, doss.mesh);
  const air = new Puffs(scene, 40, {light: '#8a9ccc', shade: '#2a3050'}), dust = new Puffs(scene, 40, {add: true});
  const look = {exposure: 1.08, bloom: 0.6, aoRadius: 0.35, focus: 5.4, focusRange: 0.5, dof: 0.82, sat: 1.02, contrast: 1.08, shadows: '#1c2f6a', highlights: '#ffd2a0', tint: 0.38, vignette: 0.62};
  const Ax = X - 0.04, DX = X + 0.5, DZ = Z + 0.22;
  return {scene, camera, look, update(t) {
    const k = ramp(t, 75.6, 80.2, (x) => x);
    const dist = lerp(6.5, 5.35, k);
    aim(camera, [Ax - 0.25 + k * 0.3, G + lerp(1.55, 1.3, k), Z + dist], [Ax + 0.07, G + lerp(0.74, 0.8, k), Z], t, 0.008);
    look.focus = dist; flick.forEach((f) => f(t)); lamp.intensity = 9 * (1 + noise1(t * 7, 1) * 0.07);
    // capitán: tendido y medio incorporado; en 77.9 le mira y le coge la mano
    const see = ramp(t, 77.55, 78.0), take = ramp(t, 77.9, 78.45), shame = ramp(t, 78.55, 79.05);
    const br = Math.sin(t * 2.4) * 0.014, hip: V2 = [0, 0.2], roll = -0.98 + br - take * 0.05;
    const H: V2 = [-0.02, 0.73]; // punto de encuentro de las manos (relativo a la cadera del capitán)
    const rest = unroll([-0.12, 0.34], hip, roll), grip = unroll(H, hip, roll);
    cap.set({...lie(t, true, 2), view: t < 77.75 ? 'perfil' : 'tres', helmet: false, hip, roll, head: lerp(0.62, 0.82, take) + shame * 0.14 + br, turn: lerp(0.25, 0.65, see), fF: [0.14, -0.64], fB: [-0.05, -0.62], hF: [lerp(rest[0], grip[0], take), lerp(rest[1], grip[1], take)], hB: [0.2, 0.4], mood: t < 77.6 ? 'dolor' : t < 78.6 ? 'serio' : 'triste', look: [lerp(-0.2, 0.9, see), lerp(0.1, 0.6, see) - shame * 0.5], front: wrapped('pierna'), mid: undefined}, t).at(X, G + 0.08, Z, camera);
    // él: venda la pierna; al sentir la mano, levanta la vista, asiente y sonríe
    const nod = Math.sin(clamp((t - 78.75) / 0.55) * Math.PI), nod2 = Math.sin(clamp((t - 79.4) / 0.5) * Math.PI), turnTo = ramp(t, 77.95, 78.35), work = 1 - turnTo;
    const dz = DZ, sx = DX; // face −1: x local = sx − x del mundo
    const hand: V2 = [sx - (X + H[0]), H[1] + 0.08];
    const wx = sx - (X + 0.36) + Math.cos(t * 6) * 0.06 * work, wy = 0.36 + Math.sin(t * 6) * 0.055 * work;
    const p: Pose = {...stand(t, 1), view: t < 78.1 ? 'perfil' : 'tres', sx: 1 - 0.45 * Math.max(0, 1 - Math.abs(t - 78.1) / 0.14), face: -1, hip: [-0.02, 0.45], lean: 0.3 - turnTo * 0.1 + Math.sin(t * 2) * 0.012 + nod * 0.06 + nod2 * 0.04, head: lerp(0.3, 0.05, turnTo) + nod * 0.3 + nod2 * 0.22, turn: lerp(0.6, 0.52, turnTo), fF: [0.28, 0], fB: [-0.42, 0.03],
      hF: [lerp(wx, hand[0], take), lerp(wy + 0.06, hand[1], take)], hB: [wx + 0.08, wy - 0.03 + take * 0.1],
      mood: t < 77.95 ? 'serio' : t < 78.55 ? 'neutral' : 'sonrisa', look: [lerp(0.4, 0.8, turnTo), lerp(-0.8, -0.35, turnTo)], mid: take < 0.3 ? bandage() : undefined};
    doss.set(p, t).at(sx, G, dz, camera);
    bg.forEach(({s, x, z, face, i}) => {const wave = i === 2 ? Math.sin(t * 2.6) * 0.05 : 0; s.set({...stand(t, i), face, hip: [-0.2, 0.17], lean: -0.12 + Math.sin(t * 2 + i) * 0.02, fF: [0.6, 0.05], fB: [0.54, 0.1], hF: [0.14 + wave * 2, i === 2 ? 0.68 + wave : 0.38], hB: [-0.4, 0.2], helmet: i === 1, head: noise1(t * 0.7, i) * 0.14, talk: i === 2 ? Math.max(0, Math.sin(t * 10)) * 0.6 : 0, mood: i === 0 ? 'neutral' : 'serio', front: both(wrapped(i % 2 ? 'brazo' : 'cabeza'), blanket(['#66705a', '#7a6a50', '#5a6478'][i], 0.08))}, t).at(x, footH(x, z), z, camera);});
    mist(air, t, {from: [-6, G, 1.5], to: [6, G + 1, 4], size: 2.6, a: 0.11, color: '#8ea2d8', wind: 0.2});
    motes(dust, t, [X - 1.6, G, Z - 1], [X + 1, G + 1.6, Z + 1], '#ffb060', 0.5, 0.014);
  }};
};
