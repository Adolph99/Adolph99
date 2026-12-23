// 29.45–32.6 · «Frente a ellos, un acantilado. Arriba, el enemigo.» De espaldas al pie; él gira la cara; la cámara trepa la pared hasta la cresta que parpadea.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {CargoNet, Puffs, Tracers, box, burst, fbm, fog, footH, mat, mist, muzzle, plume, risco, sandbags, sky, stretcher, stump, sun} from '../kit';
import {Draw, Pose, Stick, back, front, girar, stand} from '../stick';
import {fill, motes} from './_lib';
import {crate, redCross, tent} from './_pie';

const SY = 2.3; // la pared se estira: vértigo
const fy = (x: number, z: number) => footH(x, z) * SY;

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(62, 0.5625, 0.2, 600);
  const s = sky(scene, {top: '#56657a', mid: '#8a8e8e', horizon: '#c4a87c', ground: '#5a5246', sunDir: [-0.85, 0.42, 0.15], sunColor: '#ffd28a', sunPower: 6, sunSize: 0.05, clouds: 0.86, cloudLight: '#f4dcae', cloudDark: '#4a5060'});
  fog(scene, '#96969c', 0.008);
  sun(scene, [-0.55, 0.62, 0.55], '#ffdcA8', 2.9, 17, [0, -14, 3], 2048); fill(scene, [5, -10, 8], '#7496ea', 1.5);
  const wallG = new THREE.Group(); wallG.scale.y = SY; scene.add(wallG);
  risco(wallG, {w: 60, top: false, rock: '#a9aaae', rock2: '#353a52', dirt: '#6c665c', dirt2: '#383a44', rubble: 200});
  const net = new CargoNet(wallG, -2.6, 2.6, 0.36); new CargoNet(wallG, 5.4, 2.4, 0.4);
  // estratos pintados y tallados en la propia pared (cornisas claras, grietas oscuras): dan escala
  wallG.traverse((o) => {const m = o as THREE.Mesh, g = m.geometry as THREE.PlaneGeometry; if (!m.isMesh || g?.type !== 'PlaneGeometry') return; const P = g.attributes.position as THREE.BufferAttribute, C = g.attributes.color as THREE.BufferAttribute | undefined; if (!C) return;
    for (let i = 0; i < P.count; i++) {const x = P.getX(i), y = P.getY(i), wob = fbm(x * 0.35, y * 0.2, 41, 3) * 1.4, u = (((y + wob) / 1.35) % 1 + 1) % 1, edge = u > 0.72 ? 1 : u / 0.72 * 0.25, crack = Math.max(0, 1 - Math.abs(fbm(x * 0.9, y * 0.22, 43, 4) - 0.5) * 16);
      P.setZ(i, P.getZ(i) + (u > 0.72 ? 0.13 : u < 0.12 ? -0.1 : 0)); const k = (u < 0.14 ? 0.45 : 0.82 + edge * 0.55) * (1 - crack * 0.5) * (0.8 + fbm(x * 0.15, y * 0.5, 44, 3) * 0.45); C.setXYZ(i, C.getX(i) * k, C.getY(i) * k, C.getZ(i) * k);}
    g.computeVertexNormals(); const mt = m.material as THREE.MeshStandardMaterial; if (mt.normalMap) {mt.normalMap.repeat.y *= SY; mt.map!.repeat.y *= SY;}});
  // cresta rota
  const dk = mat('#3a342e', 1);
  for (let i = 0; i < 80; i++) {const x = -22 + i * 0.56 + rnd(i) * 0.3, k = 0.18 + rnd(i, 2) ** 3 * 0.8; const r = new THREE.Mesh(new THREE.DodecahedronGeometry(k, 0), dk); r.position.set(x, -0.1, -0.2 - rnd(i, 3) * 0.6); r.rotation.set(i, i * 2, i * 3); scene.add(r);}
  for (const [x, h] of [[-9, 2.6], [-5.6, 1.9], [-2.6, 2.3], [3.4, 2.9], [6.8, 2], [10, 2.6]]) {const o = stump(h, x * 3); o.position.set(x, 0, -1.4); scene.add(o);}
  // derrumbe al pie: tapa la junta pared-suelo con tierra amontonada y piedra suelta irregular
  {const lumpy = (det: number, amp: number, seed: number) => {const g = new THREE.IcosahedronGeometry(1, det), P = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < P.count; i++) {const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = 1 + (fbm(x * 1.7 + z * 1.3 + seed, y * 1.9 - z, seed, 3) - 0.5) * amp; P.setXYZ(i, x * k, y * k, z * k);} g.computeVertexNormals(); return g;};
    const q = new THREE.Object3D(), c = new THREE.Color();
    for (let v = 0; v < 3; v++) {const N = 260, m = new THREE.InstancedMesh(lumpy(1, 1.3, 71 + v), mat('#ffffff', 1, {flatShading: true}), N); for (let i = 0; i < N; i++) {const j = i + v * 300, x = (rnd(j, 61) - 0.5) * 24, z = 0.8 + rnd(j, 62) ** 1.6 * 2.6, k = 0.05 + rnd(j, 63) ** 4 * 0.4; q.position.set(x, fy(x, z) + k * 0.3 + Math.max(0, 1.7 - z) * rnd(j, 64) * 0.9, z); q.rotation.set(j, j * 2.3, j * 0.7); q.scale.set(k * 1.3, k * 0.8, k); q.updateMatrix(); m.setMatrixAt(i, q.matrix); m.setColorAt(i, c.set('#3e3c44').lerp(new THREE.Color('#7c766c'), rnd(j, 65)));} m.castShadow = m.receiveShadow = true; scene.add(m);}
    const heap = lumpy(4, 0.9, 80), dm = mat('#565048', 1, {flatShading: true});
    for (let i = 0; i < 26; i++) {const x = -12 + i * 0.95 + rnd(i, 66), z = 0.9 + rnd(i, 67) * 0.7, d = new THREE.Mesh(heap, dm); d.position.set(x, fy(x, z) - 0.1, z); d.rotation.y = i * 1.9; d.scale.set(0.8 + rnd(i, 68) * 0.6, 0.4 + rnd(i, 69) * 0.9, 0.55); d.receiveShadow = d.castShadow = true; scene.add(d);}}
  // enseres al pie
  const put = <T extends THREE.Object3D>(o: T, x: number, z: number, ry = 0, dy = 0) => {o.position.set(x, fy(x, z) + dy, z); o.rotation.y = ry; scene.add(o); return o;};
  put(tent(1.6, 2.1, 2.4, 0.25), -4.6, 4.2, 0.5); put(tent(1.6, 2.1, 2.4, 0.25), 5.0, 3.6, -0.5); put(crate(0.7, true), 2.3, 4.2, -0.3); put(crate(0.55), 2.7, 4.9, 0.4); put(sandbags(2.6, 3, '#9a8a62', 3), -2.9, 4.2, 0.25); put(stretcher(), 1.9, 5.8, 1.1, 0.12); put(box(0.5, 0.35, 0.4, mat('#5a5a3a', 0.8)), -1.9, 6.9, 0.3, 0.2); put(redCross(0.3, [0, 0, 0]), -1.9, 7.12, 0.3, 0.2);
  // ---------- él y sus compañeros ----------
  const doss = new Stick('doss', 1, {ppm: 700, glow: 0.2}); doss.rim = {color: '#ffdca8', side: -1, k: 0.9}; scene.add(doss.mesh);
  const mates = ([['yanqui', 4, -0.98, 5.9], ['recluta', 7, 0.95, 5.55], ['yanqui', 12, -0.55, 4.0], ['yanqui', 9, 0.4, 3.4], ['yanqui', 15, -1.7, 3.6], ['yanqui', 17, 1.75, 4.4]] as const).map(([o, seed, x, z], i) => {const st = new Stick(o, seed, {ppm: 420}); st.rim = {color: '#ffdca8', side: -1, k: 0.8}; scene.add(st.mesh); return {st, x, z, i};});
  // ---------- enemigo: solo siluetas lejanas y fogonazos ----------
  for (let i = 0; i < 46; i++) {const k = 0.18 + rnd(i, 92) ** 2 * 0.42, r = new THREE.Mesh(new THREE.DodecahedronGeometry(k, 0), dk); r.position.set(-9 + i * 0.4 + rnd(i, 91) * 0.3, -0.15, 0.04 + rnd(i, 93) * 0.1); r.scale.y = 0.6; r.rotation.set(i, i * 1.7, i * 0.9); scene.add(r);}
  // soldados de cintura para arriba, a contraluz, asomados al borde con el fusil largo hacia abajo
  const FS = 4.3;
  const foes = [-4.6, -1.5, 1.6, 4.5].map((x, i) => {
    const st = new Stick('yanqui', 30 + i, {ppm: 280, box: [-1.05, 0.72, 1.25, 2.05], glow: 0}); st.rim = {color: '#ffd8a0', side: -1, k: 1};
    const mt = st.mesh.material; mt.color.set('#34303a'); mt.emissive.set('#000000');
    const g = new THREE.Group(); st.mesh.position.set(0, -0.72 * FS, 0); st.mesh.scale.setScalar(FS); g.add(st.mesh); scene.add(g);
    const m = muzzle(scene); return {st, g, m, x, i, face: (i < 2 ? -1 : 1) as 1 | -1};
  });
  const rifle: Draw = (c, j) => {const a: [number, number] = [-0.16, 1.43], b: [number, number] = [0.82, 0.86]; c.lineCap = 'round'; const seg = (p: [number, number], q: [number, number], w: number) => {c.strokeStyle = '#0c0a0a'; c.lineWidth = w; c.beginPath(); c.moveTo(...p); c.lineTo(...q); c.stroke();}; seg(a, [0.16, 1.24], 0.1); seg([0.16, 1.24], [0.52, 1.035], 0.065); seg([0.5, 1.047], b, 0.032); void j;};
  const tr = new Tracers(scene, 14, '#ffd080', 5);
  const smoke = new Puffs(scene, 150, {light: '#c8b8a0', shade: '#3a3436'}), dust = new Puffs(scene, 50, {add: true});

  const G = fy(0, 6.4);
  const look = {exposure: 1.05, sun: s.sunPos, shafts: 0.35, shaftColor: '#ffd8a0', bloom: 0.5, aoRadius: 0.8, focus: 4, focusRange: 2, dof: 0.5, sat: 1, contrast: 1.18, shadows: '#22366a', highlights: '#ffdcae', tint: 0.4, vignette: 0.55, flash: 0};
  return {scene, camera, look, update(t) {
    const k = ramp(t, 30.35, 31.55), push = ramp(t, 29.45, 32.8, (x) => x);
    const P: [number, number, number] = [lerp(0.25, 0.0, k) - push * 0.1, G + lerp(1.55, 2.3, k) + push * 0.2, lerp(10.3, 12.6, k) - push * 0.7];
    // inclinación: de los hombres a la cresta, barriendo toda la pared
    const pitch = lerp(-0.045, 0.9, smooth(k)) + ramp(t, 31.55, 32.8, (x) => x) * 0.035;
    aim(camera, P, [P[0] * 0.4, P[1] + Math.tan(pitch) * 8, P[2] - 8], t, 0.012);
    camera.fov = lerp(52, 66, k); camera.updateProjectionMatrix();
    look.focus = lerp(3.9, 24, ramp(t, 30.4, 30.9)); look.focusRange = lerp(1.2, 9, ramp(t, 30.4, 30.9)); look.dof = lerp(0.6, 0.25, k);
    // él: de espaldas mirando arriba → gira el perfil → nos mira
    const esp: Pose = {...back(t, 1), head: -0.06 + noise1(t * 0.7, 2) * 0.05};
    const perf: Pose = {...stand(t, 1), view: 'perfil', turn: 1, face: 1, head: -0.3, look: [0.4, 0.9], mood: 'asombro'};
    const fr: Pose = {...front(t, 1), head: 0.02, look: [0, t < 30.75 ? 0 : 0.6], mood: t < 30.6 ? 'serio' : 'miedo', hF: [0.2, 0.86 + Math.sin(t * 9) * 0.006], hB: [-0.2, 0.86]};
    const p = t < 30.0 ? girar(esp, perf, ramp(t, 29.72, 30.0)) : girar(perf, fr, ramp(t, 30.22, 30.48));
    doss.set(p, t).at(0, fy(0, 6.4), 6.4, camera);
    mates.forEach(({st, x, z, i}) => {
      const point = i === 1 ? ramp(t, 29.9, 30.4, easeOut) : 0, shift = Math.sin(t * 1.7 + i * 2) * 0.012;
      const q: Pose = {...back(t, i + 3), helmet: true, head: noise1(t * 0.6, i + 4) * 0.1, hip: [shift, 0.828 + Math.sin(t * 2 + i) * 0.006]};
      st.set({...q, hF: [lerp(q.hF[0], 0.42, point), lerp(q.hF[1], 1.72, point)]}, t).at(x, fy(x, z), z, camera);
    });
    net.update(t);
    camera.updateMatrixWorld();
    foes.forEach(({st, g, m, x, i, face}) => {
      const up = ramp(t, 31.02 + i * 0.07, 31.38 + i * 0.07, easeOut), bob = Math.sin(t * 4 + i * 2.1);
      const q: Pose = {...stand(t, i + 2), face, view: 'tres', turn: 0.6, helmet: true, hip: [0, 0.82], lean: 0.2 + bob * 0.07 + (i === 2 ? ramp(t, 31.6, 32.3) * 0.12 : 0), head: 0.2 + noise1(t * 1.6, i) * 0.12, hF: [0.4, 1.12 + bob * 0.015], hB: [0.02, 1.32], mood: 'serio', look: [0.8, -0.8], front: rifle};
      st.set(q, t);
      g.position.set(x + noise1(t * 0.8, i) * 0.3, -0.3 - (1 - up) * 3.6 + bob * 0.08 - (i % 2) * 0.12, 0.14 + (i % 2) * 0.06); g.lookAt(camera.position); g.updateMatrixWorld();
      const a = 31.38 + [0.02, 0.0, 0.22, 0.1][i], on = i % 3 === 0 && (Math.floor((t - a) / 0.22) + i / 3) % 3 !== 2;
      m.set(on ? burst(t, a, 33) : 0, t + i, 3.4); m.g.position.copy(g.localToWorld(new THREE.Vector3(face * 0.84 * FS, (0.93 - 0.72) * FS, 0.15)));
    });
    tr.update(t, (i) => [foes[i % 4].x + foes[i % 4].face * 3.4, 0.5, 0.8], (i) => [foes[i % 4].x * 0.3 + (rnd(i, 3) - 0.5) * 12, -14 - rnd(i, 4) * 6, 14 + rnd(i, 5) * 8], {rate: 12, speed: 75, len: 1.8, w: 0.05, on: t > 31.45});
    plume(smoke, t, 0, 34, [-7, 0, -2.5], {h: 17, size: 5, color: '#544842', a: 0.6, wind: 0.9}); plume(smoke, t, 34, 34, [6.5, 0, -3], {h: 19, size: 6, color: '#5a5048', a: 0.55, wind: 1.1, seed: 9}); plume(smoke, t, 68, 26, [1, 0.6, -1.2], {h: 9, size: 3, color: '#8a7a6c', a: 0.4, wind: 1.6, seed: 17});
    mist(smoke, t, {from: [-20, -9, 1.6], to: [20, -3, 3], size: 6, a: 0.13, color: '#d8c8a8', wind: 0.9, i0: 94, n: 30});
    mist(smoke, t, {from: [-9, G - 0.4, 1.2], to: [9, G + 1.0, 2.6], size: 2.2, a: 0.24, color: '#b0a89c', wind: 0.5, i0: 124, n: 26});
    motes(dust, t, [-2.5, G, 4], [2.5, G + 4, 9], '#ffc880', 0.5, 0.018);
  }};
};
