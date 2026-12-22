// 40.95–48.4 · «…un soldado al que nunca pudo olvidar. Estaba cargando su fusil. Heinrich le apuntó al pecho. El tiro salió alto.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Boom, Puffs, Tracers, box, cyl, fog, hedgehog, mat, paint, point, sky, sun, wood} from '../kit';
import {Draw, Pose, Stick, V2, helmetTexture, run, stand} from '../stick';
import {Y0, hAt, makeCoast} from './_costa';
import {makeBunker} from './_bunkerInt';
import {flashFx, helmetUp, onStick} from './_arma';

const B = 43.8, C = 45.4, FIRE = 47.43, D = 47.6;
const INK = '#17120f';
const seg = (c: CanvasRenderingContext2D, a: V2, b: V2, w: number, col: string) => {c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke();};
/** Fusil del joven soldado en marco fijo, con cerrojo que corre (bolt 0 abierto … 1 cerrado). */
const garand = (bolt: number, shake: number): Draw => (c) => {
  const y = shake; const A: V2 = [-0.06, 0.66 + y], M: V2 = [0.18, 0.83 + y], Bc: V2 = [0.54, 1.02 + y], T: V2 = [0.92, 1.22 + y];
  seg(c, A, M, 0.12, INK); seg(c, M, Bc, 0.095, INK); seg(c, A, M, 0.085, '#8a5a32'); seg(c, M, Bc, 0.062, '#8a5a32'); seg(c, Bc, T, 0.05, INK); seg(c, Bc, T, 0.022, '#70757c'); seg(c, [0.2, 0.89 + y], [0.42, 1.01 + y], 0.045, '#3a3d42');
  const x = lerp(0.19, 0.33, bolt), by = lerp(0.9, 0.975, bolt); seg(c, [x, by + y], [x - 0.02, by + 0.07 + y], 0.022, '#b9bec6'); c.fillStyle = '#b9bec6'; c.beginPath(); c.arc(x - 0.02, by + 0.078 + y, 0.02, 0, 7); c.fill();
};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.05, 900);
  sky(scene, {top: '#40586e', mid: '#88959a', horizon: '#e0c094', ground: '#4b5258', sunDir: [0.5, 0.24, -1], sunColor: '#ffcc94', clouds: 0.72, cloudLight: '#eed4b4', cloudDark: '#4e5964', sunPower: 8, glow: 0.6, envK: 0.55, seed: 2});
  const fg = fog(scene, '#ab9f90', 0.011);
  const sl = sun(scene, [0.55, 0.45, -0.75], '#ffd2a0', 3.2, 6, [0, 0.5, -24], 1024);
  const coast = makeCoast(scene, {ships: 14, men: 6, craft: 9, obstacles: 40, grass: 300, balloons: 5});
  for (const m of coast.men) {m.x = (m.i < 3 ? -1 : 1) * (6 + rnd(m.i, 3) * 6); m.z = -34 - rnd(m.i, 4) * 10;}
  const bk = makeBunker(scene); bk.floorCas.mesh.visible = false;
  // el erizo del soldado, sacos rotos y restos
  const S = new THREE.Vector3(0, 0, -25); S.y = hAt(0, -25) - 0.04;
  const hh = hedgehog(0.62, mat('#4a3a30', 0.55, {metalness: 0.55})); hh.position.set(1.05, hAt(1.05, -24.7) - 0.14, -24.7); hh.rotation.y = 0.7; scene.add(hh);
  const hh2 = hedgehog(1.1); hh2.position.set(-2.6, hAt(-2.6, -28) - 0.1, -28); hh2.rotation.y = 2.1; scene.add(hh2);
  for (let i = 0; i < 70; i++) {const x = (rnd(i, 3) - 0.5) * 9, z = -19 - rnd(i, 4) * 12; const s = new THREE.Mesh(new THREE.DodecahedronGeometry(0.025 + rnd(i, 5) ** 3 * 0.13, 0), mat(i % 3 ? '#6e6252' : '#4c4a46', 1)); s.position.set(x, hAt(x, z) + 0.01, z); s.rotation.set(i, i * 2, 0); s.castShadow = true; scene.add(s);}
  scene.add(box(0.9, 0.05, 0.14, wood('#5a4634'), [-1.1, hAt(-1.1, -23.6) + 0.03, -23.6], [0, 0.7, 0]), cyl(0.04, 0.04, 1.2, wood('#4a3a2c'), [1.6, hAt(1.6, -22.8) + 0.04, -22.8], [0, 0.4, Math.PI / 2]));
  const yq = new Stick('yanqui', 9, {ppm: 640, box: [-0.85, -0.1, 1.15, 2.05], glow: 0.22}); yq.rim = {color: '#ffd29a', side: 1, k: 0.9}; scene.add(yq.mesh);
  const hein = new Stick('soldado', 1, {ppm: 900, box: [-0.6, 0.45, 0.75, 2.05], glow: 0.22}); scene.add(hein.mesh);
  const helm = helmetTexture('de').image as HTMLCanvasElement;
  // fusil 3D de Heinrich (eje +x; origen en la culata)
  const gun = new THREE.Group(), steel = mat('#3c4046', 0.32, {metalness: 0.8}), stockM = wood('#8a5630');
  gun.add(box(0.34, 0.11, 0.05, stockM, [0.17, -0.05, 0], [0, 0, 0.2]), box(0.52, 0.065, 0.055, stockM, [0.56, -0.01, 0]), box(0.24, 0.045, 0.045, steel, [0.44, 0.035, 0]), cyl(0.017, 0.017, 0.56, steel, [1.02, 0.025, 0], [0, 0, Math.PI / 2], 10), cyl(0.028, 0.028, 0.05, steel, [1.29, 0.025, 0], [0, 0, Math.PI / 2], 10), box(0.012, 0.07, 0.012, steel, [1.27, 0.065, 0]), box(0.015, 0.025, 0.03, steel, [0.55, 0.065, 0]));
  scene.add(gun);
  const flash = flashFx(scene), fill = point(scene, [0, 2, 0], '#ffe0bc', 0, 7), back = point(scene, [0, 2, 0], '#8fb0e0', 0, 6);
  // bala y estela: solo el proyectil (cola ligeramente cónica, cuerpo y ojiva afilada), de cobre y con las marcas del estriado
  const bullet = new THREE.Group(), BL = 0.175, BR = 0.019;
  const prof = [[0.001, -0.5], [0.74, -0.5], [0.8, -0.47], [1, -0.32], [1, 0.02], [0.97, 0.1], [0.88, 0.2], [0.72, 0.3], [0.52, 0.38], [0.3, 0.45], [0.1, 0.49], [0.001, 0.5]].map(([r, y]) => new THREE.Vector2(r * BR, y * BL));
  const rifling = paint(512, 256, (c, w, h) => {c.fillStyle = '#e8965a'; c.fillRect(0, 0, w, h); for (let i = -6; i < 12; i++) {const x = i * 86; c.strokeStyle = 'rgba(120,52,22,.55)'; c.lineWidth = 9; c.beginPath(); c.moveTo(x, h); c.lineTo(x + 130, h * 0.34); c.stroke(); c.strokeStyle = 'rgba(255,205,160,.7)'; c.lineWidth = 4; c.beginPath(); c.moveTo(x + 12, h); c.lineTo(x + 142, h * 0.34); c.stroke();}});
  const slug = new THREE.Mesh(new THREE.LatheGeometry(prof, 40), mat('#ffffff', 0.24, {map: rifling, metalness: 0.88, emissive: '#5a2408', emissiveIntensity: 0.55})); slug.rotation.x = -Math.PI / 2; bullet.add(slug); scene.add(bullet);
  // estela de velocidad y anillos de la onda de choque
  const glow = (o: number) => new THREE.MeshBasicMaterial({color: new THREE.Color('#ffdca8').multiplyScalar(2), transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false});
  const streak = new THREE.Group(); for (const [r, L, o] of [[0.007, 0.45, 0.22], [0.003, 1.1, 0.3]]) {const c = new THREE.Mesh(new THREE.CylinderGeometry(r, 0.001, L, 8, 1, true), glow(o)); c.rotation.x = -Math.PI / 2; c.position.z = L / 2 + 0.06; streak.add(c);} scene.add(streak);
  const air = new THREE.Group(); for (let k = 0; k < 3; k++) {const pts = Array.from({length: 40}, (_, i) => {const u = i / 39, a = k * 2.094 + u * 7, r = BR * (1.15 + u * 1.3); return new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r, -0.02 + u * 0.42);}); air.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.0007, 4), glow(0.16)));} streak.add(air);
  const rings = Array.from({length: 6}, (_, i) => {const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.035, 6, 40), glow(0.3 - i * 0.04)); scene.add(m); return m;});
  const smoke = new Puffs(scene, 250, {light: '#ffe2c2', shade: '#4c4a4e'}), fire = new Puffs(scene, 250, {add: true}); for (let i = 68; i < 250; i++) fire.hide(i);
  const booms = [new Boom(scene, smoke, fire, 0, [-6.5, 0.1, -41], 41.2, 2.6, 'agua'), new Boom(scene, smoke, fire, 34, [5, 0.5, -35], 42.55, 2.2, 'tierra')];
  booms.forEach((b) => {b.light.visible = false;});
  const tr = new Tracers(scene, 12, '#ffd28a', 7), trail = new Puffs(scene, 60, {light: '#fff4e0', shade: '#b0a8a0', order: 7}), glint = new Puffs(scene, 40, {add: true});
  const look: Built['look'] = {exposure: 1, sun: null, shafts: 0, bloom: 0.42, ao: 1, aoRadius: 0.6, dof: 0.75, sat: 0.9, contrast: 1.12, shadows: '#24465a', highlights: '#ffdcae', tint: 0.42, vignette: 0.66};
  const start = new THREE.Vector3(0.9, S.y + 1.9, -11), end = new THREE.Vector3(S.x + 0.04, S.y + 2.02, S.z);
  return {scene, camera, look, update(t) {
    const shot = t < B ? 0 : t < C ? 1 : t < D ? 2 : 3;
    yq.mesh.visible = shot !== 2; hein.mesh.visible = gun.visible = shot === 2; bk.g.visible = shot === 2; bullet.visible = shot === 3; flash.set(0, t); streak.visible = shot === 3; rings.forEach((r) => {r.visible = shot === 3;});
    fg.density = shot === 2 ? 0.003 : shot === 3 ? 0.006 : 0.011; bullet.position.set(0, -50, 0);
    if (shot === 2) {sl.target.position.set(0, Y0 + 1, 0.8); sl.position.copy(sl.target.position).addScaledVector(new THREE.Vector3(0.45, 0.42, -1).normalize(), 60);}
    else {sl.target.position.set(0, 0.5, -24); sl.position.copy(sl.target.position).addScaledVector(new THREE.Vector3(0.55, 0.45, -0.75).normalize(), 60);}
    // ---- soldado ----
    if (shot === 0) {
      const k = ramp(t, 40.95, 42.75, (x) => x), down = ramp(t, 42.65, 43.15);
      const P = new THREE.Vector3(lerp(-1.7, 0, easeOut(k)), 0, lerp(-33.5, -25, easeOut(k * 0.95 + 0.05 * k))); P.y = hAt(P.x, P.z) - 0.03 - down * 0.01;
      const d = easeOut(k) * 8.7, g = run(d, t);
      const carry: Pose = {...g, front: garand(1, 0), hF: [0.12, 0.9], hB: [0.5, 1.02], turn: 0.3, mood: 'miedo'};
      const knee: Pose = {...stand(t), hip: [-0.06, 0.47 + Math.sin(t * 8) * 0.008], lean: 0.24, head: 0.04, fF: [0.32, 0], fB: [-0.42, 0.02], hF: [0.2, 0.86], hB: [0.5, 1.02], turn: 0.3, mood: 'miedo', look: [Math.sin(t * 7) * 0.8, 0.1], front: garand(1, 0)};
      const p = down <= 0 ? carry : {...knee, hip: [lerp(g.hip[0], knee.hip[0], down), lerp(g.hip[1], knee.hip[1], down)] as V2, lean: lerp(g.lean, 0.24, down), fF: [lerp(g.fF[0], 0.32, down), lerp(g.fF[1], 0, down)] as V2, fB: [lerp(g.fB[0], -0.42, down), lerp(g.fB[1], 0.02, down)] as V2};
      camera.fov = lerp(44, 34, ramp(t, 40.95, 43.8));
      aim(camera, [lerp(0.9, 0.55, k), S.y + lerp(1.55, 1.25, k), lerp(-18.6, -20, ramp(t, 40.95, 43.8))], [lerp(-0.5, 0.12, easeOut(k)), S.y + lerp(1.2, 0.93, k), -26], t, 0.02 + (t < 42.6 ? 0.015 : 0));
      yq.set({...p, face: 1}, t).at(P.x, P.y, P.z, camera);
      fill.position.set(1.6, S.y + 2.3, -22.5); fill.intensity = 9; back.position.set(-1.8, S.y + 2.2, -26.5); back.intensity = 6;
      Object.assign(look, {focus: camera.position.distanceTo(P), focusRange: 1.6, exposure: 1, flash: 0.0, fade: 0, vignette: 0.66, dof: 0.7});
    } else if (shot === 1) {
      const u = t - B, tr1 = 0.012 * noise1(t * 17, 3), tr2 = 0.012 * noise1(t * 19, 8);
      // 0–0.45 busca el cartucho · 0.45–0.85 lo lleva al arma · 0.95–1.25 cierra el cerrojo · 1.3 levanta la vista
      const pouch: V2 = [0.09, 1.04], breech: V2 = [0.25, 0.94], boltP: V2 = [0.19, 0.985];
      const lp = (a: V2, b: V2, k: number): V2 => [lerp(a[0], b[0], k) + tr1, lerp(a[1], b[1], k) + tr2];
      const hF = u < 0.45 ? lp([0.2, 0.86], pouch, ramp(u, 0.05, 0.4)) : u < 0.92 ? lp(pouch, breech, ramp(u, 0.45, 0.85)) : lp(boltP, [0.33, 1.06], ramp(u, 1.02, 1.22));
      const bolt = ramp(u, 1.02, 1.22);
      const cart = u > 0.35 && u < 0.9;
      camera.fov = 30; aim(camera, [lerp(0.75, 0.55, u / 1.6), S.y + 1.12, lerp(-21.35, -21.6, u / 1.6)], [0.17, S.y + 0.98, -25], t, 0.008);
      yq.set({...stand(t), hip: [-0.06, 0.47], lean: 0.22 + Math.sin(t * 9) * 0.008, head: u < 1.3 ? 0.2 : lerp(0.2, -0.05, ramp(u, 1.3, 1.5)), turn: u < 1.3 ? 0.55 : lerp(0.55, 0.15, ramp(u, 1.3, 1.5)), fF: [0.32, 0], fB: [-0.42, 0.02], hF, hB: [0.52 + tr2 * 0.5, 1.02 + tr1 * 0.5], mood: u > 0.82 && u < 1.02 ? 'dolor' : 'miedo', look: u < 1.3 ? [0.3, -0.9] : [0.1, 0.2],
        front: (c, j) => {garand(bolt, tr2 * 0.4)(c, j);
          if (cart) {const [x, y] = j.hF; seg(c, [x + 0.015, y + 0.01], [x + 0.08, y + 0.04], 0.042, INK); seg(c, [x + 0.018, y + 0.012], [x + 0.06, y + 0.031], 0.026, '#e8b15a'); seg(c, [x + 0.06, y + 0.031], [x + 0.074, y + 0.037], 0.018, '#c8763c');}
          c.fillStyle = INK; c.beginPath(); c.arc(j.hB[0], j.hB[1] - 0.012, 0.044, 0, 7); c.fill(); c.fillStyle = '#f4ead8'; c.beginPath(); c.arc(j.hB[0], j.hB[1] - 0.012, 0.031, 0, 7); c.fill();
          const d = (t * 1.1) % 1; c.fillStyle = '#bfe6fa'; c.beginPath(); c.ellipse(j.headC[0] + 0.14, j.headC[1] - 0.02 - d * 0.1, 0.012, 0.019, 0, 0, 7); c.fill();}}, t).at(S.x, S.y, S.z, camera);
      fill.position.set(1.2, S.y + 1.9, -22.8); fill.intensity = 6; back.position.set(-1.6, S.y + 2, -26); back.intensity = 6;
      Object.assign(look, {focus: camera.position.distanceTo(S), focusRange: 0.7, exposure: 0.98, flash: 0, dof: 0.95, vignette: 0.72});
    } else if (shot === 3) {
      const u = t - D, k = Math.pow(clamp(u / 0.82), 1.25) * 0.93;
      const p = start.clone().lerp(end, k); bullet.position.copy(p); const dir = end.clone().sub(start).normalize(); bullet.lookAt(p.clone().sub(dir)); bullet.rotateOnWorldAxis(new THREE.Vector3(0, 1, 0), -0.95); bullet.rotateZ(t * 25);
      camera.fov = lerp(40, 32, k);
      const off = new THREE.Vector3(lerp(0.1, 0.08, k), lerp(0.085, 0.045, k), lerp(0.72, 1.1, k)), eye = p.clone().add(off);
      const fwd = eye.clone().addScaledVector(dir, 3).lerp(end.clone().add(new THREE.Vector3(0, -0.78, 0)), k * k);
      aim(camera, [eye.x, eye.y, eye.z], [fwd.x, fwd.y, fwd.z], t, 0.002);
      // alza la vista justo antes: corte antes del impacto
      const look1 = ramp(u, 0.15, 0.5);
      yq.set({...stand(t), hip: [-0.06, 0.47], lean: 0.2 - look1 * 0.08, head: 0.15 - look1 * 0.2, turn: 0.2, fF: [0.32, 0], fB: [-0.42, 0.02], hF: [0.2, 0.9], hB: [0.52, 1.02], mood: look1 > 0.5 ? 'asombro' : 'miedo', look: [0.1, look1 * 0.3], front: garand(1, 0)}, t * 0.3).at(S.x, S.y, S.z, camera);
      const side = new THREE.Vector3(-dir.z, 0, dir.x).normalize();
      air.rotation.z = t * 16; streak.position.copy(p); streak.lookAt(p.clone().sub(dir)); streak.rotateOnWorldAxis(new THREE.Vector3(0, 1, 0), -0.95);
      rings.forEach((r, i) => {const q = (t * 5 + i / 6) % 1; r.position.copy(p).add(new THREE.Vector3(-0.81, 0, 0.58).multiplyScalar(q * 0.3)); r.lookAt(p); r.scale.setScalar(0.022 + q * 0.055); (r.material as THREE.MeshBasicMaterial).opacity = 0.1 * (1 - q) * clamp(k * 20);});
      for (let i = 0; i < 60; i++) {const back1 = i * 0.075; const q = p.clone().addScaledVector(dir, -back1 - 0.08); const w = i * 0.008; trail.set(i, {p: [q.x + Math.sin(i * 0.9 + t * 3) * w * side.x * 0.5, q.y + Math.cos(i * 0.9 + t * 3) * w * 0.5, q.z + Math.sin(i * 0.9) * w * side.z * 0.5], s: 0.03 + i * 0.004, a: k > 0.01 && back1 > 0.5 && back1 < start.distanceTo(p) ? 0.18 * (1 - i / 60) * clamp((q.distanceTo(camera.position) - 0.25) * 2.5) : 0, rot: i, c: '#efe4d6'});}
      for (let i = 0; i < 6; i++) glint.set(i, {p: [p.x, p.y, p.z + 0.1], s: 0.02, a: 0, c: '#ffc872', e: 2});
      fill.position.set(1.4, S.y + 2, -22.5); fill.intensity = 7; back.position.copy(p).add(new THREE.Vector3(-0.7, 0.5, 0.2)); back.intensity = 2.5;
      Object.assign(look, {focus: lerp(camera.position.distanceTo(p), camera.position.distanceTo(end), ramp(u, 0.1, 0.4)), focusRange: lerp(0.5, 1.3, ramp(u, 0.1, 0.4)), exposure: 0.95, dof: lerp(0.75, 0.3, ramp(u, 0.1, 0.4)), vignette: 0.75, flash: ramp(t, 48.22, 48.36) * 3});
    }
    // ---- Heinrich apunta ----
    if (shot === 2) {
      const u = t - C, F = new THREE.Vector3(-0.12, Y0, 1.0), br = Math.sin(u * 3.6) * 0.012 * (1 - ramp(t, 46.6, 47.1));
      const fk = t >= FIRE ? 1 : 0, rec = fk * Math.exp(-(t - FIRE) * 9);
      camera.fov = lerp(37, 33, ramp(t, C, FIRE)) + rec * 3;
      aim(camera, [lerp(0.5, 0.36, u / 2), Y0 + lerp(1.56, 1.59, u / 2), lerp(-1.4, -1.15, ramp(t, C, FIRE))], [-0.23, Y0 + 1.38 + rec * 0.02, 1.0], t, 0.004 + rec * 0.03, -0.03);
      camera.updateProjectionMatrix(); camera.updateMatrixWorld();
      const turn = 0.55, head = 0.2 + br - rec * 0.1, hy = 1.29 + br - rec * 0.02;
      hein.rim = {color: '#ffd9a8', side: 1, k: 0.8};
      hein.set({...stand(t), hip: [-0.04, 0.76 + br * 0.5], lean: 0.08 - rec * 0.05, head, turn, fF: [0.2, 0], fB: [-0.22, 0], hF: [0.11, hy - 0.04], hB: [0.3, hy - 0.06], helmet: false, mood: rec > 0.3 ? 'dolor' : t > 46.95 ? 'triste' : 'foco', look: [0.55, -0.1],
        front: (c, j) => {
          const a = -(0.08 * 0.35 + head), f = turn * 0.085, sx = 0.072 * (1 - turn * 0.25), ca = Math.cos(a), sa = Math.sin(a);
          const eye = (dx: number, dy: number): V2 => [j.headC[0] + dx * ca - dy * sa, j.headC[1] + dx * sa + dy * ca];
          if (t < FIRE + 0.25) {const [x, y] = eye(f - sx, 0.005); c.fillStyle = '#f4ead8'; c.beginPath(); c.ellipse(x, y, 0.034, 0.042, 0, 0, 7); c.fill(); c.strokeStyle = INK; c.lineWidth = 0.015; c.beginPath(); c.arc(x, y + 0.018, 0.028, Math.PI * 1.15, Math.PI * 1.85); c.stroke();}
          helmetUp(helm, c, j.headC, 0.115, 0.02 - head * 0.5);
        }}, t).at(F.x, F.y, F.z, camera);
      const butt = onStick(F, camera, 0.07, hy, -0.04);
      const aimAt = camera.position.clone().add(new THREE.Vector3(-0.25 + br * 0.5, -0.24 + br * 0.7, 0.0));
      const dir = aimAt.sub(butt).normalize();
      gun.position.copy(butt).addScaledVector(dir, -rec * 0.07); gun.quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), dir);
      const mz = gun.position.clone().addScaledVector(dir, 1.34);
      flash.g.position.copy(mz); flash.set(t >= FIRE && t < FIRE + 0.1 ? 1 : 0, t, 0.3); flash.light.intensity = t >= FIRE && t < FIRE + 0.1 ? 4 : 0;
      for (let i = 0; i < 40; i++) {const q = clamp((t - FIRE - i * 0.002) / 0.5); trail.set(i, {p: [mz.x + (rnd(i, 1) - 0.5) * 0.25 * q, mz.y + (rnd(i, 2) - 0.3) * 0.25 * q, mz.z + (rnd(i, 3) - 0.3) * 0.3 * q], s: 0.04 + q * 0.3, a: t >= FIRE ? 0.45 * (1 - q) : 0, rot: i, c: '#e8ddd0'});}
      for (let i = 40; i < 60; i++) trail.hide(i);
      for (let i = 0; i < 6; i++) glint.hide(i);
      fill.position.set(0.9, Y0 + 1.75, 0.0); fill.intensity = 1.1; back.position.set(-1.1, Y0 + 2, 1.8); back.intensity = 3;
      const pull = ramp(t, 45.75, 46.55);
      Object.assign(look, {focus: lerp(camera.position.distanceTo(mz) + 0.05, camera.position.distanceTo(onStick(F, camera, 0, 1.55)), pull), focusRange: lerp(0.08, 0.3, pull), dof: 1, exposure: 0.7, vignette: 0.75, flash: t >= FIRE && t < FIRE + 0.07 ? 0.05 : 0});
    } else if (shot !== 3) {for (let i = 0; i < 60; i++) trail.hide(i); for (let i = 0; i < 6; i++) glint.hide(i);}
    camera.updateProjectionMatrix();
    bk.update(t, shot === 2 ? 1 : 0);
    coast.update(t, camera, 1.2);
    booms.forEach((b) => b.update(t));
    for (let k = 0; k < 34; k++) {const u = (rnd(k, 1) + t * 0.018 * (0.6 + rnd(k, 5))) % 1; smoke.set(68 + k, {p: [-24 + u * 48, 0.4 + rnd(k, 2) * 3.4, -31 - rnd(k, 3) * 20], s: 6 + rnd(k, 4) * 6, a: shot === 2 ? 0 : 0.36 * Math.sin(Math.PI * u), rot: rnd(k, 6) * 6 + t * 0.04, c: '#c4b29c'});}
    // jirones de humo cercanos (dan velocidad a la bala y profundidad)
    for (let k = 0; k < 26; k++) {const u = (rnd(k, 11) + t * 0.05) % 1, x = -3.6 + u * 7.2; smoke.set(102 + k, {p: [x, S.y + 0.2 + rnd(k, 12) * 1.9, shot === 3 ? -14 - rnd(k, 13) * 9 : -26.6 - rnd(k, 13) * 4], s: 0.8 + rnd(k, 14) * 1.4, a: shot === 2 ? 0 : (shot === 3 ? 0.06 : 0.2) * Math.sin(Math.PI * u), rot: k + t * 0.1, c: '#e0d2c0'});}
    for (let j = 0; j < 3; j++) for (let i = 0; i < 18; i++) {const u = (i / 18 + t * 0.07) % 1, x = [-9, 8, -20][j], z = [-38, -44, -56][j]; smoke.set(128 + j * 18 + i, {p: [x + u * u * 5 + rnd(i, j), hAt(x, z) + u * 9, z], s: 0.9 + u * 4, a: shot === 2 ? 0 : 0.7 * Math.sin(Math.PI * Math.sqrt(u)), rot: rnd(i, j) * 6 + t * 0.2, c: '#4c4442'});}
    for (let i = 182; i < 250; i++) smoke.hide(i);
    for (let i = 6; i < 40; i++) glint.hide(i);
    tr.update(t, (i) => [-9 + rnd(i) * 18, 5 + rnd(i, 2) * 4, -4], (i) => [(rnd(i, 3) - 0.5) * 24, 0.2, -36 - rnd(i, 4) * 12], {rate: 6, speed: 60, len: 1.8, w: 0.03, on: shot < 2});
  }};
};
