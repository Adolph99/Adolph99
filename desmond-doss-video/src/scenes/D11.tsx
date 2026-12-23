// 35.6–39.6 · «Llega la orden: ¡retirada! Bajan todos los que pueden.» Él se queda mirando hacia el humo.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Boom, CargoNet, Puffs, Rope, Tracers, cyl, topH, wallZ, wood} from '../kit';
import {Pose, Stick, climb, front, girar, mix, run, stand, walk, wrapped} from '../stick';
import {motes} from './_lib';
import {Debris, cima, cresta, punch} from './_cima';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(44, 0.5625, 0.1, 500);
  const E = cima(scene, 'mediodia', {seed: 11, w: 56, key: [-0.55, 0.55, 0.55], fillFrom: [-3, 2, -7], center: [0, 0, -2], shadowR: 8, valle: true, clutter: 0.8, smoke: 0.9, clear: (x, z) => x > -7 && x < 7 && z > -5.5});
  E.key.intensity = 2.5; E.fill.intensity = 1.7; E.back.intensity = 1.6;
  for (const [x, c, h0] of [[30, '#2c3244', 1], [70, '#545a68', 4]] as [number, string, number][]) {const n = scene.children.length, m = cresta(scene, 0, 160, h0, h0 + 4, c, x); scene.remove(...scene.children.slice(n + 1)); m.rotation.y = -Math.PI / 2; m.position.set(x, -3, 0);}
  new CargoNet(scene, 1.4, 8.4, 0.45);
  for (let i = 0; i < 6; i++) {const x = -2.4 + i * 1.5; const s = cyl(0.05, 0.065, 0.55, wood('#5a442e'), [x, 0.18, -0.42], [-0.25, 0, 0], 7); scene.add(s);}
  const ropes = [new Rope(scene, 10, 0.02, '#c9a868'), new Rope(scene, 10, 0.02, '#c9a868')];
  ropes.forEach((r, i) => r.sag([-2.4 + i * 3, 0.36, -0.45], [-0.9 + i * 3, 0.36, -0.45], 0.14));
  const mk = (o: ConstructorParameters<typeof Stick>[0], seed: number, ppm: number) => {const s = new Stick(o, seed, {ppm, box: [-1.1, -0.15, 1.2, 2.15], glow: 0.14}); s.rim = {color: '#ffe4b4', side: -1, k: 0.9}; scene.add(s.mesh); return s;};
  const doss = mk('doss', 1, 560), cap = mk('capitan', 2, 460);
  // los que se retiran: [x, z inicial, salida (s), fase]
  const R: [number, number, number, number][] = [[1.6, -1.6, 36.9, 0.1], [3.4, -3.0, 37.2, 0.6], [0.55, -4.4, 37.75, 0.3], [-0.35, -5.0, 38.0, 0.8], [4.6, -2.2, 37.55, 0.45]];
  const men = R.map((_, i) => mk(i % 3 === 1 ? 'recluta' : 'yanqui', 50 + i, 300));
  const hurt = mk('yanqui', 61, 300), helper = mk('recluta', 62, 300);
  const smoke = new Puffs(scene, 80, {light: '#c8b8a4', shade: '#20222e', order: 4}), fx = new Puffs(scene, 70, {light: '#e8d8b8', shade: '#3a3438', order: 6}), fire = new Puffs(scene, 70, {add: true, order: 7}), dust = new Puffs(scene, 40, {light: '#d8ccb4', shade: '#5a5450'}), ash = new Puffs(scene, 40, {add: true});
  for (let i = 0; i < 70; i++) {fx.hide(i); fire.hide(i);}
  const booms = [new Boom(scene, fx, fire, 0, [9, 0, -4.6], 36.15, 1.1), new Boom(scene, fx, fire, 34, [12, 0, -2.5], 38.5, 1.2)];
  const deb = new Debris(scene, 50, 36.15, [9, 0.2, -4.6], {v: 3, up: 6, size: 0.11});
  const tr = new Tracers(scene, 16, '#ffd080', 6);
  const look = {...E.P.look, sun: E.sunPos, aoRadius: 0.8, focus: 4.8, focusRange: 1.8, dof: 0.55, exposure: 0.94, contrast: 1.16};
  const V = new THREE.Vector3();
  return {scene, camera, look, update(t) {
    const k = ramp(t, 35.6, 39.8, (x) => x), hit = punch(t, 36.15, 4) + punch(t, 38.5, 4) * 0.6;
    aim(camera, [lerp(-6.5, -5.95, k), lerp(1.75, 1.6, k), lerp(-1.2, -1.45, k)], [0, lerp(0.72, 0.8, k), lerp(-0.8, -0.7, smooth(k))], t, 0.02 + hit * 0.09);
    // protagonista: de espaldas mirando al humo; en 38.3 gira a perfil, a contracorriente
    const firm = ramp(t, 37.9, 38.8), br = Math.sin(t * 2.1) * 0.01;
    const deEspalda: Pose = {...front(t), view: 'espalda', hF: [0.27, 0.8 + br + ramp(t, 36.7, 37.1) * 0.08], hB: [-0.27, 0.8 + br], head: noise1(t * 0.9, 4) * 0.06, lean: noise1(t * 0.6, 2) * 0.025, hip: [noise1(t * 0.5, 6) * 0.025, 0.835]};
    const dePerfil: Pose = {...stand(t), view: 'perfil', face: -1, turn: 0.85, lean: 0.06, head: -0.06, fF: [0.2, 0], fB: [-0.2, 0], hF: [0.17 + noise1(t, 3) * 0.015, 1.02 + br], hB: [-0.2, 0.82], mood: t < 38.9 ? 'triste' : 'serio', look: [0.6, 0]};
    doss.set(girar(deEspalda, dePerfil, ramp(t, 38.2, 38.52)), t).at(-1.6, 0, -1.5, camera, 1.05);
    // capitán DE FRENTE: grita y hace señas hacia el borde
    const g = ramp(t, 36.55, 36.75), w = Math.sin((t - 36.6) * 9.5), shout = t > 35.85 && t < 39.3 ? 0.55 + 0.45 * Math.sin(t * 19) : 0;
    const calm: Pose = {...front(t + 2), hF: [0.2, 1.38], hB: [-0.2, 1.38], fF: [0.22, 0], fB: [-0.22, 0], hip: [0, 0.81], head: noise1(t * 2, 5) * 0.08};
    const wave: Pose = {...calm, hF: [0.54 + w * 0.1, 1.5 + Math.cos((t - 36.6) * 9.5) * 0.28], hB: [-0.4, 1.02 + w * 0.05], lean: 0.08 + w * 0.05, head: 0.08};
    cap.set({...(g < 0.5 ? calm : mix(calm, wave, g)), mood: 'serio', talk: shout, look: [g > 0.5 ? 0.6 : -0.3, 0]}, t).at(0.25, 0, -0.85, camera, 1.04);
    // soldados: corren al borde, se giran y se descuelgan
    men.forEach((s, i) => {
      const [x, z0, go, ph] = R[i], V2m = 2.5, lip = -0.28, arr = go + (lip - z0) / V2m;
      if (t < go) { // todavía agachados, miran al capitán
        const c = stand(t + i, i); s.set({...c, face: 1, hip: [-0.05, 0.6], lean: 0.3, head: -0.12, turn: 0.5, fF: [0.25, 0], fB: [-0.3, 0], hF: [0.32, 0.8], hB: [0.2, 0.85], mood: 'miedo', look: [-0.4 + noise1(t * 1.4, i), 0.1]}, t + i).at(x, topH(x, z0), z0, camera);
      } else if (t < arr) {
        const d = (t - go) * V2m, r = run(d + ph * 2.5, t + i); s.set({...r, turn: 0.55, hF: [r.hF[0] + 0.04, r.hF[1]], mood: 'miedo'}, t + i).at(x, topH(x, z0 + d), z0 + d, camera);
      } else {
        const u = t - arr, turnK = ramp(u, 0, 0.45), down = Math.max(0, u - 0.25) * 1.15 + ramp(u, 0.15, 0.8) * 1.1;
        const y = -down, c = climb(-down + ph, t + i);
        const crouch: Pose = {...stand(t + i), face: -1, hip: [-0.1, 0.45], lean: 0.6, head: 0.1, fF: [0.2, 0], fB: [-0.25, 0], hF: [0.45, 0.15], hB: [0.5, 0.12], mood: 'foco', turn: 0.5};
        const p = turnK < 0.5 ? {...mix(run(lip - z0 + ph * 2.5, t), crouch, turnK), face: 1 as const} : {...mix(crouch, {...c, face: -1}, ramp(u, 0.45, 0.85)), face: -1 as const};
        const zw = wallZ(x, Math.min(0, y + 0.6)) + 0.6;
        s.set({...p, mood: 'foco', turn: 0.45}, t + i).at(x, y, lerp(lip, zw, ramp(u, 0.1, 0.55)), camera);
      }
    });
    // un herido leve que baja ayudado
    const d = Math.min(1.75, Math.max(0, t - 36.7) * 0.62), a = walk(d, t), b = walk(d + 0.3, t + 1), hz = -3.5 + d;
    helper.set({...a, turn: 0.6, lean: 0.14, hF: [0.44, 1.12], hB: [0.3, 1.1], mood: 'foco'}, t).at(2.35, topH(2.35, hz - 0.2), hz - 0.2, camera);
    hurt.set({...b, turn: 0.45, lean: 0.2, head: 0.18, hip: [b.hip[0], b.hip[1] - 0.04 - Math.max(0, Math.sin(d * 9)) * 0.06], hF: [0.1, 0.95], hB: [-0.3, 1.3], mood: 'dolor', talk: Math.max(0, Math.sin(t * 3.3)) * 0.4, front: wrapped('cabeza'), helmet: false}, t).at(2.15, topH(2.15, hz + 0.2), hz + 0.2, camera);
    booms.forEach((x) => x.update(t)); booms.forEach((x) => (x.light.intensity *= 0.5)); deb.update(t);
    // polvo de botas
    for (let i = 0; i < 40; i++) {const j = i % 5, born = Math.floor(t * 10 - Math.floor(i / 5)) / 10, age = t - born, [x, z0, go] = R[j], z = z0 + Math.max(0, born - go) * 2.5; dust.set(i, {p: [x, 0.08 + age * 0.3, z - 0.15], s: 0.2 + age * 0.7, a: born > go && z < -0.2 ? 0.55 * clamp(1 - age / 0.8) : 0, rot: i + age, c: '#a89478'});}
    // muro de humo hacia el enemigo (izquierda del cuadro)
    for (let i = 0; i < 80; i++) {const c = i % 4, u = (i / 80) * 4 % 1, uu = (u + t * 0.09 + c * 0.23) % 1; const [bx, bz, sz] = [[5.5, -5.6, 2.2], [11, -5.4, 3.4], [17, -6, 4.6], [3.5, -9, 2.4]][c]; smoke.set(i, {p: [bx + (rnd(i, 3) - 0.5) * 1.8, 0.1 + uu * sz * 2.2, bz + (rnd(i, 4) - 0.5) + uu * 1.2], s: sz * (0.5 + uu), a: 0.8 * Math.sin(Math.PI * Math.pow(uu, 0.6)), rot: i * 1.7 + t * 0.25, c: i % 3 ? '#54505a' : '#34323c'});}
    tr.update(t, (i) => [8 + rnd(i, 3) * 14, 0.8 + rnd(i, 4) * 1.6, -16], (i) => [-3 + rnd(i, 5) * 12, 1.5 + rnd(i, 6) * 2.6, 9], {rate: 11, speed: 34, len: 1.5, w: 0.024});
    E.update(t);
    motes(ash, t, [-3, 0, -4], [3, 3.5, 1], '#ffd090', 0.6, 0.025);
    look.focus = camera.position.distanceTo(V.set(-1.6, 1.3, -1.5));
  }};
};
