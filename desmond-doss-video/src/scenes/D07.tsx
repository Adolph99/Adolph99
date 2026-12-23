// 21.75–26.2 · «Pero el muchacho se quedó. No para matar. Para curar.» Amanecer: plantado de frente; pasa junto a un fusil; venda un brazo.
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, noise1, ramp} from '../engine';
import {Puffs, box, fog, mist, rifle3d, sky, sun, wood} from '../kit';
import {Draw, Pose, Stick, V2, bandage, front, rifle, sit, stand, treat, walk, wrapped} from '../stick';
import {crate, patio, rack, tent} from './_patio';
import {Birds, dot, fill, halo, ln, motes, poly} from './_lib';

const CX = 30; // campamento
const satchel = (c: CanvasRenderingContext2D, x: number, y: number) => {poly(c, [[x - 0.14, y - 0.12], [x + 0.14, y - 0.12], [x + 0.14, y + 0.11], [x - 0.14, y + 0.11]], '#cdbd88', 0.024); ln(c, [[x - 0.13, y + 0.045], [x + 0.13, y + 0.045]], 0.05, '#b3a26c'); dot(c, x, y - 0.035, 0.064, 0.064, '#fbf7ec', 0); ln(c, [[x, y - 0.075], [x, y + 0.005]], 0.028, '#cf3f2b'); ln(c, [[x - 0.04, y - 0.035], [x + 0.04, y - 0.035]], 0.028, '#cf3f2b');};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  const s = sky(scene, {top: '#27447f', mid: '#8a6a94', horizon: '#f2a866', ground: '#8a6444', sunDir: [0.16, 0.14, -1], sunColor: '#ffc06a', clouds: 0.56, cloudLight: '#ffc99a', cloudDark: '#5a4a72', sunPower: 6, sunSize: 0.035, glow: 0.6});
  fog(scene, '#d8a47c', 0.014);
  const sl = sun(scene, [0.3, 0.3, -1], '#ffb266', 3.0, 8, [0, 0, -1], 2048); fill(scene, [-3, 2.5, 5], '#ffd2b0', 1.0); fill(scene, [5, 2, 2], '#7a96f0', 0.9);
  const p = patio(scene, {flagAt: [-2.4, 0, -9], flagH: 4.6, dirt: '#a57a52', dirt2: '#6e5038'});
  // campamento: tiendas, cajas y astillero
  for (const [x, z, ry, k] of [[-3.2, -5, 0.5, 1.15], [0.2, -7.5, 0.05, 1.2], [3.4, -5.8, -0.5, 1.15], [-4.8, -10, 0.3, 1.2], [4.6, -10.5, -0.3, 1.2]]) {const q = tent(k); q.position.set(CX + x, 0, z); q.rotation.y = ry; scene.add(q);}
  const rk = rack(7); rk.position.set(CX - 1.5, 0, -2.6); rk.rotation.y = 0.35; scene.add(rk);
  for (const [x, y, z, ry] of [[1.45, 0, -1.6, 0.3], [1.75, 0, -1.1, -0.4], [1.6, 0.43, -1.4, 0.1], [-1.8, 0, -1.0, 0.2]]) {const c = crate(); c.position.set(CX + x, y, z); c.rotation.y = ry; scene.add(c);}
  const lean = crate(0.62, 0.5, 0.5); lean.position.set(CX + 0.6, 0, 1.25); lean.rotation.y = 0.35; scene.add(lean);
  const gun = rifle3d(); gun.rotation.set(0, -0.15, 1.36); gun.position.set(CX + 0.36, 0.62, 1.58); gun.scale.setScalar(1.05); gun.traverse((o) => {o.castShadow = true;}); scene.add(gun);
  const seat = box(0.5, 0.42, 0.45, wood('#7a5c40'), [CX + 0.42, 0.21, -0.02]); scene.add(seat);
  const rimR = (st: Stick, k = 0.95) => {st.rim = {color: '#ffd08a', side: 1, k}; scene.add(st.mesh); return st;};
  const hero = rimR(new Stick('dossCampo', 1, {ppm: 720, box: [-0.85, -0.12, 1.0, 2.05]})), medic = rimR(new Stick('doss', 1, {ppm: 620})), mate = rimR(new Stick('recluta', 8, {ppm: 560}));
  const march = Array.from({length: 18}, (_, i) => rimR(new Stick(i % 4 === 1 ? 'burlon' : 'recluta', 70 + i, {ppm: i < 6 ? 260 : 150, glow: 0.12}), 0.7));
  const birds = new Birds(scene, 8, [-6, 7, -28], 8, 0.55), dust = new Puffs(scene, 70, {light: '#ffd0a0', shade: '#8a5a48'}), air = new Puffs(scene, 60, {add: true});
  const glow = halo(scene, '#ffb060', 5, 0.25, [0, 1.5, -6]);
  const look = {exposure: 1.0, sun: s.sunPos as THREE.Vector3, shafts: 0.3, shaftColor: '#ffb868', bloom: 0.3, aoRadius: 0.6, focus: 4, focusRange: 1, dof: 0.6, sat: 1.02, contrast: 1.12, shadows: '#33407a', highlights: '#ffd4a0', tint: 0.36, vignette: 0.55};
  return {scene, camera, look, update(t) {
    p.update(t); birds.update(t, 0.8, 21.7);
    const shot = t < 23.4 ? 0 : t < 24.6 ? 1 : 2; const ox = shot ? CX : 0;
    hero.mesh.visible = shot < 2; medic.mesh.visible = mate.mesh.visible = false; seat.visible = gun.visible = lean.visible = true; march.forEach((m) => {m.mesh.visible = shot === 0;});
    sl.position.set(ox + 0.3 * 55, 0.3 * 55, -55); sl.target.position.set(ox, 0, -1);
    glow.position.set(ox + (shot === 2 ? 0.9 : 0), 1.5, -6);
    mist(dust, t, {from: [ox - 6, 0.05, -7], to: [ox + 6, 0.6, -1.0], size: 1.4, a: shot === 0 ? 0.34 : 0.2, color: '#e8b080', wind: 1.4});
    motes(air, t, [ox - 1.6, 0.2, -1.5], [ox + 1.6, 2.4, 1.6], '#ffd090', 0.55, 0.013);
    if (shot === 0) {
      const k = ramp(t, 21.75, 23.45, (x) => x), e = easeOut(k);
      aim(camera, [lerp(0.35, 0.05, e), lerp(0.62, 0.78, k), lerp(4.9, 3.6, e)], [0, lerp(1.24, 1.3, k), 0], t, 0.007);
      look.focus = camera.position.z; look.focusRange = 0.8; look.dof = 0.75;
      const b = Math.sin(t * 2.4) * 0.008, chin = ramp(t, 22.3, 22.75);
      hero.set({...front(t, 1), helmet: false, hF: [0.25 - chin * 0.02, 0.8 + b], hB: [-0.25 + chin * 0.02, 0.8 + b], fF: [0.17, 0], fB: [-0.17, 0], lean: noise1(t * 1.5, 3) * 0.015, mood: 'neutral', head: Math.sin(t * 1.3) * 0.02 + chin * -0.02, look: [0, 0.05]}, t).at(0, 0, 0, camera, 1.04);
      march.forEach((m, i) => {
        const lane = i % 3, dir = lane === 1 ? -1 : 1, z = [-1.7, -3.1, -4.9][lane], speed = 0.95, span = 8.4;
        const d = (t - 21.7) * speed + Math.floor(i / 3) * (span / 6) + lane * 0.5; const x = dir * (((d % span) + span) % span - span / 2);
        m.set({...walk(d, t), face: dir as 1 | -1, helmet: true, hF: [0.2, 1.04], hB: [-0.03, 1.36], front: rifle(), mood: i % 5 === 2 ? 'neutral' : 'serio', look: [1, 0]}, t).at(x, 0, z, camera);
      });
    } else if (shot === 1) {
      const k = ramp(t, 23.4, 24.6, (x) => x);
      aim(camera, [CX + lerp(0.62, 0.35, k), lerp(1.05, 1.15, k), lerp(4.3, 3.95, k)], [CX + 0.05, 0.98, 0], t, 0.008);
      look.focus = camera.position.z; look.focusRange = 0.7; look.dof = 0.95;
      const d = (t - 23.4) * 1.05;
      hero.set({...walk(d, t), helmet: false, turn: 0.85, mood: 'neutral', look: [0.9, 0.05]}, t).at(CX - 0.72 + d, 0, 0, camera, 1.02);
    } else {
      gun.visible = lean.visible = false;
      const k = ramp(t, 24.6, 26.4, (x) => x), e = easeOut(k), kneelK = t >= 25.02;
      aim(camera, [CX + lerp(-0.2, 0.12, e), lerp(1.35, 1.14, e), lerp(4.2, 3.55, e)], [CX + lerp(-0.04, 0.0, e), lerp(1.0, 0.9, e), 0], t, 0.006);
      look.focus = camera.position.z; look.focusRange = 0.6; look.dof = 0.85;
      mate.mesh.visible = true; hero.mesh.visible = !kneelK; medic.mesh.visible = kneelK;
      const bk = ramp(t, 24.62, 25.0);
      const mp: Pose = {...sit(t, 0.42), face: -1, helmet: false, turn: 0.6, hF: [0.5, 0.8], hB: [0.2, 0.62], fF: [0.42, 0], fB: [0.34, 0], mood: t > 25.55 ? 'sonrisa' : 'dolor', look: [0.8, t > 25.6 ? 0.1 : -0.3], head: 0.05 + noise1(t, 4) * 0.03,
        front: t > 25.2 ? wrapped('brazo') : undefined};
      mate.set(mp, t).at(CX + 0.44, 0, 0.07, camera);
      if (!kneelK) {
        // se cuelga la bolsa por encima de la cabeza
        const hands: V2 = [lerp(0.34, 0.06, bk), lerp(1.5, 1.05, bk)];
        const bag: Draw = (c, j) => {const [x, y] = j.hF; const bx = lerp(x, -0.12, bk * bk), by = lerp(y - 0.12, 0.86, bk * bk); ln(c, [[bx - 0.1, by + 0.1], [j.sh[0] + 0.02, j.sh[1] + 0.06], [bx + 0.1, by + 0.1]], 0.032, '#cdbd88'); satchel(c, bx, by);};
        hero.set({...stand(t, 1), helmet: false, turn: 0.55, hF: hands, hB: [hands[0] - 0.2, hands[1] + 0.02], mood: 'sonrisa', look: [0.7, -0.2], front: bag}, t).at(CX - 0.3, 0, 0.02, camera);
      } else {
        const work = Math.sin(t * 8), wind: Draw = (c, j) => {bandage()(c, j); const [x, y] = [j.hF[0] + 0.05, j.hF[1] + 0.02]; ln(c, [[x, y], [x + 0.11 + work * 0.02, y + 0.04]], 0.026, '#fbf7ec');};
        medic.set({...treat(t), helmet: false, turn: 0.65, lean: 0.2, head: 0.04, hF: [0.43 + Math.cos(t * 8) * 0.05, 0.79 + work * 0.06], hB: [0.5, 0.74 - work * 0.02], mood: 'sonrisa', look: [0.8, t > 25.6 ? 0.45 : -0.2], front: wind}, t).at(CX - 0.3, 0, 0.0, camera);
      }
    }
    look.shafts = shot === 1 ? 0.2 : 0.3; look.exposure = shot === 2 ? 0.95 : 0.86;
  }};
};

