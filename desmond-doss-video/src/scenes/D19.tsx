// 69.1–75.6 · «Así, durante unas doce horas… setenta y cinco.» Grúa continua: del herido que toca tierra a las filas de salvados; él, diminuto, contra la luna.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {Puffs, Rope, box, fog, footH, mat, mist, point, risco, sky, stretcher, stump, sun, wallZ} from '../kit';
import {Draw, Pose, Stick, belay, lie, stand, treat, walk, wrapped} from '../stick';
import {fill, halo, motes} from './_lib';
import {both, blanket, lantern} from './_noche';
import {camp, onFoot} from './_pie';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.3, 500);
  const endPos = new THREE.Vector3(20, -3.6, 17), DROP: [number, number] = [-1.6, 2.7];
  sky(scene, {top: '#040818', mid: '#122248', horizon: '#3a5590', ground: '#141a2c', sunDir: [-0.9, 0.35, -0.3], sunColor: '#a8c4ff', sunPower: 0, glow: 0.25, stars: 0.45, clouds: 0.45, cloudLight: '#5d76b0', cloudDark: '#0c1430', envK: 0.9});
  fog(scene, '#1a2a52', 0.012);
  sun(scene, [0.5, 0.75, 0.55], '#9ab8ff', 1.7, 24, [-4, -12, 7], 2048); fill(scene, [6, 2, 8], '#ffb070', 0.35);
  risco(scene, {w: 130, top: false, rock: '#8d8fa0', rock2: '#363a50', dirt: '#5c5248', dirt2: '#34322e', rubble: 90});
  // borde irregular y tocones en la cresta
  const dk = mat('#23232e', 1);
  for (let i = 0; i < 150; i++) {const x = -60 + i * 0.6 + rnd(i) * 0.5, k = 0.16 + rnd(i, 2) ** 3 * 0.95; if (Math.abs(x + 1.6) < 1.3) continue; const r = new THREE.Mesh(new THREE.DodecahedronGeometry(k, 0), dk); r.position.set(x, -0.08, -0.15 - rnd(i, 3) * 0.4); r.rotation.set(i, i * 2, i * 3); scene.add(r);}
  for (const [x, h] of [[-24, 2.6], [-17, 3.2], [-10.5, 2], [-6, 2.8], [2.6, 2.2]]) {const s = stump(h, x); s.position.set(x, -0.1, -0.6); scene.add(s);}
  // cornisas, peñas y matojos en la pared
  const ledge = mat('#5a5c74', 0.95), bush = mat('#343e48', 1);
  for (let i = 0; i < 75; i++) {const x = -48 + rnd(i, 31) * 58, y = -1 - rnd(i, 32) * 9.5, k = 0.14 + rnd(i, 33) ** 3 * 0.55; if (Math.abs(x + 1.6) < 1.6) continue; const r = new THREE.Mesh(new THREE.DodecahedronGeometry(1, 0), i % 4 === 0 ? bush : ledge); r.position.set(x, y, wallZ(x, y) - k * 0.4); r.scale.set(k * (i % 4 ? 1.3 : 0.8), k * 0.7, k * 0.65); r.rotation.set(i, i * 0.4, (rnd(i, 34) - 0.5) * 0.7); r.castShadow = r.receiveShadow = true; scene.add(r);}
  camp(scene, {tents: [[-12, 4, 0.9], [-19, 6.5, 1.0], [-27, 9, 1.0]], truckAt: [-17, 14, 0.5], lit: 0.9});

  // cuerda, él en la cresta y luna detrás
  const rope = new Rope(scene, 60, 0.035, '#d8c49a');
  const doss = new Stick('doss', 1, {ppm: 260, glow: 0.45}); doss.rim = {color: '#cfe0ff', side: -1, k: 1}; scene.add(doss.mesh);
  const crest = new THREE.Vector3(-1.6, 0.05, -0.55);
  const away = new THREE.Vector3(crest.x, crest.y + 1.0, crest.z).sub(endPos).normalize(), moonP = endPos.clone().addScaledVector(away, 120).add(new THREE.Vector3(0, 0.6, 0));
  const moon = new THREE.Mesh(new THREE.CircleGeometry(4.6, 48), new THREE.MeshBasicMaterial({color: new THREE.Color('#dfe8ff').multiplyScalar(0.95), fog: false})); moon.position.copy(moonP); moon.lookAt(endPos); scene.add(moon); halo(scene, '#8fabf0', 30, 0.5, [moonP.x, moonP.y, moonP.z]);
  for (let i = 0; i < 9; i++) {const c = new THREE.Mesh(new THREE.CircleGeometry(0.35 + rnd(i, 8) * 0.8, 20), new THREE.MeshBasicMaterial({color: '#c2cde8', fog: false, transparent: true, opacity: 0.55})); c.position.copy(moonP).addScaledVector(away, -0.2).add(new THREE.Vector3((rnd(i, 4) - 0.5) * 4.6, (rnd(i, 5) - 0.5) * 4.6, 0)); c.lookAt(endPos); scene.add(c);}

  // ---------- quien llega y quienes lo reciben ----------
  const man = new Stick('yanqui', 6, {ppm: 620, glow: 0.07}), rA = new Stick('yanqui', 8, {ppm: 520, glow: 0.07}), rB = new Stick('recluta', 9, {ppm: 520, glow: 0.07});
  for (const s of [man, rA, rB]) {s.rim = {color: '#ffb866', side: 1, k: 0.5}; scene.add(s.mesh);}
  const flick: ((t: number) => void)[] = [];
  const bed = stretcher(); bed.position.set(DROP[0], footH(...DROP) + 0.08, DROP[1]); bed.rotation.y = 0.55; scene.add(bed);
  const lan = (x: number, z: number, o: {y?: number; post?: number; pool?: number; poolK?: number; s?: number; halo?: number} = {}) => flick.push(lantern(scene, [x, footH(x, z) + (o.y ?? 0), z], {h: footH, pool: o.pool ?? 2.6, poolK: o.poolK ?? 0.22, s: o.s ?? 1.3, halo: o.halo ?? 1.1, seed: flick.length, post: o.post}));
  lan(-0.55, 4.1, {s: 1.35, halo: 0.75, poolK: 0.2});

  // ---------- filas de salvados (colocadas en coordenadas de la cámara final) ----------
  const fwd = new THREE.Vector2(-0.894, -0.447), right = new THREE.Vector2(0.447, -0.894);
  const spots: [number, number, number][] = [];
  for (let row = 0; row < 11; row++) for (let col = -7; col <= 7; col++) {
    const d = 11.5 + row * 2.25 + (rnd(row * 11 + col, 7) - 0.5) * 0.7, r = col * 2.25 + (row % 2) * 1.1 + (rnd(row * 17 + col, 2) - 0.5) * 0.5;
    if (Math.abs(r) > 0.36 * d + 0.5) continue;
    const x = endPos.x + fwd.x * d + right.x * r, z = endPos.z + fwd.y * d + right.y * r + (rnd(row * 13 + col, 3) - 0.5) * 0.3;
    if (z < 2.3 || Math.hypot(x - DROP[0], z - DROP[1]) < 2.2 || (x > -3 && x < 4.6 && z > 2.3 && z < 6.2)) continue;
    spots.push([x, z, d]);
  }
  spots.sort((a, b) => Math.hypot(a[0] - DROP[0], a[1] - DROP[1]) - Math.hypot(b[0] - DROP[0], b[1] - DROP[1]));
  const yawOf = (x: number, z: number) => Math.atan2(endPos.x - x, endPos.z - z) + (rnd(Math.floor(x * 5), Math.floor(z * 3)) - 0.5) * 0.4;
  const cover = ['#667058', '#7a6a50', '#5a6478', '#70604e', '#62704a', '#6e6a62'];
  const parts = ['cabeza', 'brazo', 'pierna'] as const;
  // Todos VIVOS: cinco de cada siete incorporados (beben, miran a la cresta, saludan, charlan, se apoyan en el codo); los tumbados, con los ojos abiertos.
  const BOX: [number, number, number, number] = [-1.15, -0.1, 1.15, 1.55];
  const canteen: Draw = (c, j) => {const [x, y] = j.hF; c.fillStyle = '#17120f'; c.beginPath(); c.ellipse(x - 0.03, y + 0.03, 0.085, 0.07, 0.6, 0, 7); c.fill(); c.fillStyle = '#7d8a6a'; c.beginPath(); c.ellipse(x - 0.03, y + 0.03, 0.065, 0.052, 0.6, 0, 7); c.fill(); c.fillStyle = '#c9b985'; c.fillRect(x - 0.11, y + 0.05, 0.04, 0.04);};
  const poseOf = (t: number, i: number): Pose => {
    const v = i % 7, q = t * 2 + i * 1.9, b = Math.sin(t * 2.3 + i) * 0.012, band = wrapped(parts[i % 3]), head = wrapped(i % 2 ? 'cabeza' : 'brazo');
    const base = {...stand(t, i), helmet: i % 5 === 1, turn: 0.45};
    if (v < 4) {
      const sit: Pose = {...base, hip: [-0.3, 0.17], lean: -0.1 + b * 2, fF: [0.5, 0.05], fB: [0.44, 0.1], hF: [0.05, 0.36 + b], hB: [-0.5, 0.2], front: both(head, blanket(cover[i % 6], 0.06), wrapped('pierna'))};
      if (v === 0) {const up = smooth(0.5 + 0.5 * Math.sin(t * 1.5 + i)); return {...sit, hF: [lerp(0.1, -0.1, up), lerp(0.5, 0.82, up)], head: -0.3 * up, mood: up > 0.6 ? 'cerrado' : 'neutral', front: both(head, blanket(cover[i % 6], 0.06), canteen)};}
      if (v === 1) return {...sit, head: -0.34 + noise1(t * 0.6, i) * 0.06, look: [0.3, 1], mood: 'asombro', turn: 0.25};
      if (v === 2) return {...sit, hF: [0.08 + Math.sin(t * 7 + i) * 0.09, 1.22 + Math.cos(t * 7 + i) * 0.03], mood: 'sonrisa', turn: 0.2};
      return {...sit, hF: [0.14 + Math.sin(q * 2.2) * 0.08, 0.62 + Math.cos(q * 1.7) * 0.08], head: Math.sin(q) * 0.09, talk: Math.max(0, Math.sin(t * 11 + i)) * 0.8, mood: 'sonrisa', turn: 0.75};
    }
    const lying = {...lie(t, true, i), helmet: base.helmet, mood: 'neutral' as const, turn: 0.1 + Math.sin(t * 0.9 + i) * 0.45, look: [Math.sin(t * 1.1 + i) * 0.8, 0.3] as [number, number], front: both(blanket(cover[i % 6], 0.1), head)};
    if (v === 4) return {...lying, hip: [0.05, 0.17], roll: -0.82 + b, head: 0.3 + noise1(t * 0.7, i) * 0.08, hB: [-0.12, 0.3], hF: [0.3, 0.72 + Math.sin(q) * 0.05], mood: i % 2 ? 'sonrisa' : 'neutral', talk: Math.max(0, Math.sin(t * 9 + i)) * 0.5, front: both(head, blanket(cover[i % 6], 0.06))};
    const lift = v === 6 ? smooth(clamp(Math.sin(t * 1.4 + i) * 0.9 + 0.3)) : 0;
    return {...lying, head: 0.14 + Math.sin(t * 1.3 + i) * 0.1, hF: [0.22 + lift * 0.12, 0.55 + lift * 0.5 + b]};
  };
  const NEAR = 14;
  const near = spots.slice(0, NEAR).map(([x, z], i) => {const s = new Stick('yanqui', 20 + i, {ppm: 260, box: BOX, glow: 0.3}); s.rim = {color: '#ffb866', side: i % 2 ? 1 : -1, k: 0.7}; scene.add(s.mesh); const st = stretcher(); st.position.set(x, footH(x, z) + 0.07, z); st.rotation.y = yawOf(x, z); scene.add(st); return {s, x, z, i};});
  const far = spots.slice(NEAR);
  const o3 = new THREE.Object3D(), matG = new THREE.InstancedMesh(new THREE.BoxGeometry(2.05, 0.05, 0.72), mat('#565238', 0.95), far.length), col = new THREE.Color();
  far.forEach(([x, z], i) => {o3.position.set(x, footH(x, z) + 0.05, z); o3.rotation.set(0, yawOf(x, z), 0); o3.scale.setScalar(1); o3.updateMatrix(); matG.setMatrixAt(i, o3.matrix); matG.setColorAt(i, col.set('#ffffff').multiplyScalar(0.75 + rnd(i, 9) * 0.5));}); matG.receiveShadow = true; scene.add(matG);
  // siete láminas compartidas (repintadas en cada fotograma: respiran y se mueven)
  const shared = [0, 1, 2, 3, 4, 5, 6].map((v) => {
    const s = new Stick('yanqui', 40 + v, {ppm: 170, box: BOX, glow: 0.42});
    const list = far.map((q, i) => [q, i] as const).filter(([, i]) => (i * 3) % 7 === v), I = new THREE.InstancedMesh(s.mesh.geometry, s.mesh.material, list.length);
    list.forEach(([[x, z], i], n) => {o3.position.set(x, footH(x, z) + 0.05, z); o3.rotation.set(0, yawOf(x, z), 0); o3.scale.set(i % 2 ? -1.04 : 1.04, 1.04, 1); o3.updateMatrix(); I.setMatrixAt(n, o3.matrix); I.setColorAt(n, col.setScalar(0.8 + rnd(n, v) * 0.35));});
    I.frustumCulled = false; scene.add(I); return {s, k: v + 7 * (v % 3)};
  });
  // faroles entre las filas
  spots.forEach(([x, z], i) => {if (i % 7 === 3) lan(x + 0.55, z + 0.95, {pool: 3, poolK: 0.2, halo: 1.2});});
  // primer término de la vista final: cajas y faroles desenfocados
  lan(13.6, 12.4, {s: 1.3, halo: 1.0, pool: 2.4}); lan(10.8, 16.4, {s: 1.3, halo: 1.0, pool: 2.4});

  // ---------- sanitarios que van y vienen ----------
  const medics = Array.from({length: 7}, (_, i) => {const s = new Stick(i % 3 === 0 ? 'recluta' : 'yanqui', 60 + i, {ppm: 260, glow: 0.3}); s.rim = {color: '#ffb866', side: i % 2 ? 1 : -1, k: 0.8}; scene.add(s.mesh); return s;});
  const route = [[2, 6.5, -5, 7.2], [-9, 5.6, -3, 5.0], [6, 9.5, -1, 10], [-12, 9, -6, 9.6]] as const;
  const kneel = [spots[1], spots[5], spots[16]];
  point(scene, [-0.5, -10.9, 4.3], '#ffa04a', 8, 12); point(scene, [-4, -9.8, 8], '#ff9a48', 48, 20); point(scene, [8, -9.5, 9], '#ff9a48', 45, 20);
  const air = new Puffs(scene, 90, {light: '#8a9ccc', shade: '#2a3050'}), dust = new Puffs(scene, 50, {add: true});

  const A = new THREE.Vector3(3.6, -10.1, 9.2), LA = new THREE.Vector3(-1.4, -10.95, 2.7), LB = new THREE.Vector3(-3.2, -7.55, 5.4);
  const look = {exposure: 1.2, sun: null, bloom: 0.62, threshold: 1, aoRadius: 0.6, focus: 6, focusRange: 2.5, dof: 0.6, sat: 1.02, contrast: 1.1, shadows: '#1c2f6a', highlights: '#ffcf94', tint: 0.4, vignette: 0.6};
  const P = new THREE.Vector3(), L = new THREE.Vector3();
  return {scene, camera, look, update(t) {
    const k = ramp(t, 69.75, 74.3), k2 = ramp(t, 74.3, 75.8, (x) => x), e = ramp(t, 69.1, 69.75, (x) => x);
    // grúa continua: sale hacia atrás y sube describiendo un arco
    P.lerpVectors(A, endPos, k); P.y += Math.sin(Math.PI * k) * 1.1; P.z += Math.sin(Math.PI * k) * 3.5;
    P.x += e * 0.25 - 0.25 + k2 * 0.5; P.y += k2 * 0.25; L.lerpVectors(LA, LB, smooth(k));
    camera.fov = lerp(34, 60, k); camera.updateProjectionMatrix();
    aim(camera, [P.x, P.y, P.z], [L.x, L.y, L.z], t, 0.015);
    look.focus = lerp(8.2, 24, k); look.focusRange = lerp(1.6, 12, k); look.dof = lerp(0.75, 0.35, k);
    flick.forEach((f) => f(t));
    // el herido llega a tierra y lo reciben
    const land = ramp(t, 69.1, 70.55, easeOut), gy = footH(...DROP), my = lerp(gy + 1.25, gy + 0.22, land), after = ramp(t, 70.55, 71.3);
    const sway = noise1(t * 1.4, 3) * 0.05 * (1 - land);
    man.set({...lie(t, true), roll: lerp(-0.55, -1.25, land), hip: [0, 0.2], fF: [0.16, -0.6], fB: [0.02, -0.62], hF: [0.24, 0.62], hB: [0.1, 0.5], helmet: false, mood: t > 70.6 ? 'sonrisa' : 'neutral', look: [0.3, 0.5], front: wrapped('cabeza')}, t).at(DROP[0] + sway, my, DROP[1], camera);
    const reach = ramp(t, 69.15, 69.9), bend = ramp(t, 69.9, 70.8);
    const arms = (s: Stick, face: 1 | -1, x: number, z: number) => s.set({...stand(t, x), face, hip: [-0.06, 0.82 - bend * 0.3], lean: 0.12 + bend * 0.4, fF: [0.3, 0], fB: [-0.3 - bend * 0.1, 0], hF: [lerp(0.2, 0.52, reach), lerp(0.85, 1.3, reach) - bend * 0.62], hB: [lerp(0, 0.4, reach), lerp(0.85, 1.42, reach) - bend * 0.62], turn: 0.55, mood: after > 0.5 ? 'sonrisa' : face > 0 ? 'serio' : 'asombro', look: [0.6, -0.2 + 0.6 * (1 - bend)]}, t).at(x, footH(x, z), z, camera);
    arms(rA, 1, DROP[0] - 1.5, DROP[1] - 0.25); arms(rB, -1, DROP[0] + 1.3, DROP[1] + 0.05);
    near.forEach(({s, x, z, i}) => {s.set({...poseOf(t, i), face: i % 3 === 2 ? -1 : 1}, t).at(x, footH(x, z) + 0.09, z, camera);});
    shared.forEach(({s, k}) => s.set(poseOf(t, k), t));
    medics.forEach((s, i) => {
      if (i < 4) {const [ax, az, bx, bz] = route[i], len = Math.hypot(bx - ax, bz - az), d = (t - 66) * (0.75 + i * 0.07), u = (d % (2 * len)) / len, go = u < 1 ? u : 2 - u, dirX = (u < 1 ? 1 : -1) * (bx - ax); const x = lerp(ax, bx, go), z = lerp(az, bz, go); const sx = (x - camera.position.x) * 0 + dirX; const p = walk(d, t); s.set({...p, face: sx * (camera.position.z > z ? 1 : -1) > 0 ? 1 : -1, hF: i % 2 ? [0.32, 1.02] : p.hF, hB: i % 2 ? [0.34, 0.98] : p.hB, mood: 'serio'}, t).at(x, footH(x, z), z, camera);}
      else {const [x, z] = kneel[i - 4]; s.set({...treat(t + i), face: 1, mood: 'serio'}, t).at(x - 0.55, footH(x, z - 0.45), z - 0.45, camera);}
    });
    // él en la cresta, frenando la cuerda
    const d = (t - 69.1) * 0.35;
    doss.set({...belay(t, d), mood: 'foco', look: [0.5, -0.7]}, t).at(crest.x, 0.02, crest.z, camera, 1.55);
    const hand: [number, number, number] = [crest.x + 0.38, 0.98, crest.z + 0.25], lip: [number, number, number] = [crest.x + 0.45, 0.02, 0.12], rl = -lerp(-0.55, -1.25, land), end: [number, number, number] = [DROP[0] + sway - 0.36 * Math.sin(rl) + after * 0.45, my + lerp(0.2 + 0.36 * Math.cos(rl), 0.0, after), DROP[1] - 0.06];
    rope.set((u) => {if (u < 0.05) {const q = u / 0.05; return [lerp(hand[0], lip[0], q), lerp(hand[1], lip[1], q), lerp(hand[2], lip[2], q)];} const q = (u - 0.05) / 0.95, y = lerp(lip[1], end[1], q), m = smooth(Math.max(0, (q - 0.82) / 0.18)); return [lerp(lip[0], end[0], q), y, lerp(Math.max(wallZ(lip[0], y) + 0.12, lip[2]), end[2], m)];});
    mist(air, t, {from: [-34, -12, 1.5], to: [6, -10.6, 14], size: 5, a: 0.13, color: '#8ea2d8', wind: 0.35, n: 60}); mist(air, t, {from: [-28, -5, 1.2], to: [12, -1.5, 3], size: 7, a: 0.1, color: '#7088c8', wind: -0.3, i0: 60, n: 30});
    motes(dust, t, [-4, -12, 2], [6, -8, 9], '#ffb060', 0.55, 0.03);
  }};
};
