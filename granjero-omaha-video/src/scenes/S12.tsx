// 53.95–58.9 · «Esa tarde escapó, herido. Su teniente y la mayoría de sus compañeros murieron allí.»
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, Tracers, box, bunker, concrete, cyl, fog, ground, mat, mist, plume, point, room, sandbags, sky, spot, sun, tree, wire, wood} from '../kit';
import {Draw, Stick, run} from '../stick';
import {fill, halo, ln, poly} from './_lib';

// ---------- A: la trinchera y el búnker ardiendo ----------
const outside = (camera: THREE.PerspectiveCamera) => {
  const scene = new THREE.Scene();
  const s = sky(scene, {top: '#1c2038', mid: '#5c3c50', horizon: '#e8825a', ground: '#3a241c', sunDir: [-0.35, 0.1, -1], sunColor: '#ff7038', clouds: 0.8, cloudLight: '#ff9a60', cloudDark: '#2e2030', sunPower: 5, seed: 6, envK: 0.7, glow: 0.5});
  fog(scene, '#5c4450', 0.012); sun(scene, [-0.5, 0.35, -0.8], '#ffb080', 2.6, 12, [0, 0, -3]); fill(scene, [2, 2.5, 5], '#a8b0d8', 1.2);
  const h = (x: number, z: number) => clamp((Math.abs(x + 0.1) - 1.25) / 0.65) * 0.9 + Math.sin(x * 2.1 + z * 1.3) * 0.04 + (Math.abs(x) > 3 ? Math.sin(z * 0.6 + x) * 0.2 : 0);
  ground(scene, 40, 46, 130, h, '#64584a', {color2: '#3e342c', at: [0, 0, -10], rep: 14, kind: 'tela'});
  for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) {const b = sandbags(3.4, sd < 0 ? 3 : 2, '#b09068', i * 3 + sd); b.position.set(sd * (1.95 + i * 0.06), 0.86, 3 - i * 4.2); b.rotation.y = Math.PI / 2 + sd * 0.06; scene.add(b);}
  for (let i = 0; i < 24; i++) {const sd = i % 2 ? 1 : -1, z = 3.5 - i * 0.55; const p = box(0.12, 1.3, 0.09, wood('#4a3424'), [sd * (1.4 + rnd(i) * 0.1), 0.45, z], [(rnd(i, 1) - 0.5) * 0.15, 0, sd * -0.12]); scene.add(p);}
  // seto
  const ge = new THREE.IcosahedronGeometry(1, 1), I = new THREE.InstancedMesh(ge, mat('#fff', 1, {flatShading: true}), 110), o = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < 110; i++) {const sd = i % 2 ? 1 : -1; o.position.set(sd * (2.7 + rnd(i, 1) * 1.8), 1.0 + rnd(i, 2) * 0.8, 3 - rnd(i, 3) * 20); o.scale.setScalar(0.3 + rnd(i, 4) * 0.45); o.rotation.set(i, i * 2, 0); o.updateMatrix(); I.setMatrixAt(i, o.matrix); I.setColorAt(i, c.set('#46522c').multiplyScalar(0.5 + rnd(i, 5) * 0.8));} I.castShadow = true; scene.add(I);
  for (const [x, z, H] of [[-7, -16, 7], [8, -18, 6], [-10, -6, 6], [9, -5, 5.5]] as [number, number, number][]) {const t = tree(H, '#2e2a20', x, x < -8); t.position.set(x, 0.5, z); scene.add(t);}
  const w = wire(8, 0.36); w.position.set(-6.5, 1.0, -7); w.rotation.y = 0.5; scene.add(w); const w2 = wire(8, 0.36); w2.position.set(6, 1.0, -8); w2.rotation.y = -0.4; scene.add(w2);
  const B = bunker('#76706a'); B.position.set(0.3, 0, -10.5); B.rotation.y = -0.28; B.scale.set(0.68, 0.95, 0.68); scene.add(B);
  const fire = new Puffs(scene, 70, {add: true, order: 7}), smoke = new Puffs(scene, 80, {light: '#8a5a4a', shade: '#140e10'}), dirt = new Puffs(scene, 90, {light: '#e8b888', shade: '#4a2c1c', order: 6}), haze = new Puffs(scene, 18, {light: '#ffb890', shade: '#4a2a28'});
  const glow = point(scene, [0.4, 2, -6.8], '#ff7a28', 20, 14), glow2 = point(scene, [0.5, 4.5, -10], '#ff5a20', 30, 12);
  const flare = halo(scene, '#ff7a20', 3.5, 0.6, [0.3, 1.5, -9.8]);
  const tr = new Tracers(scene, 12, '#ffd28a', 7);
  return {scene, sunPos: s.sunPos, update(t: number) {
    for (let i = 0; i < 70; i++) {const u = (t * (0.9 + rnd(i) * 0.8) + rnd(i, 1)) % 1; const roof = i < 36; const at = roof ? [0.5 + (rnd(i, 2) - 0.5) * 3.2, 3.0, -10.8 + (rnd(i, 3) - 0.3) * 1.5] : i < 58 ? [0.3 + (rnd(i, 2) - 0.5) * 1.6, 1.2, -10.1] : [(i % 2 ? 1 : -1) * (2.2 + rnd(i, 2) * 1.5) + 0.3, 0.3, -7.7];
      fire.set(i, {p: [at[0] + noise1(t * 3 + i) * 0.2, at[1] + u * (roof ? 1.8 : 0.9), at[2]], s: (roof ? 0.8 : 0.5) * (1 - u * 0.6), a: Math.sin(Math.PI * u) * 0.6, rot: i + t, c: u < 0.4 ? '#ff9a30' : '#e8400c', e: 0.8, sy: 1.5});}
    plume(smoke, t, 0, 45, [1.2, 3.6, -10.5], {h: 9, size: 2.4, color: '#4a3430', a: 0.85, wind: 0.8, speed: 0.13}); plume(smoke, t, 45, 35, [-1.6, 2.6, -10], {h: 8, size: 1.8, color: '#2e2220', a: 0.75, wind: -0.3, speed: 0.11, seed: 90});
    mist(haze, t, {from: [-9, 0.3, -12], to: [9, 2.5, -4], size: 4.5, a: 0.3, color: '#c87858', wind: 0.8});
    glow.intensity = 20 + noise1(t * 11, 2) * 9; glow2.intensity = 30 + noise1(t * 9, 4) * 12; flare.material.opacity = 0.3 + noise1(t * 13) * 0.2;
    // impactos en la tierra
    for (let k = 0; k < 9; k++) {const t0 = 54.0 + k * 0.23, d = t - t0; const x = [-1.3, 1.2, -0.6, 1.5, -1.5, 0.9, 1.4, -1.1, 0.5][k], z = [-2.2, -0.8, -3.6, 0.6, 0.2, -2.6, 1.4, 1.6, -4.5][k];
      for (let j = 0; j < 10; j++) {if (d < 0 || d > 0.55) {dirt.hide(k * 10 + j); continue;} const v = 1.2 + rnd(j, k) * 2.6; dirt.set(k * 10 + j, {p: [x + (rnd(j, k + 3) - 0.5) * d * 1.8, Math.max(0.03, h(x, z) + v * d - 6 * d * d), z + (rnd(j, k + 7) - 0.5) * d], s: 0.09 + d * 0.55 + rnd(j, k + 1) * 0.08, a: 0.95 * (1 - d / 0.55), rot: j, sy: 1.5, c: j % 2 ? '#a87850' : '#6a4830'});}}
    tr.update(t, (i) => [(rnd(i, 1) - 0.5) * 6, 1.8 + rnd(i, 2), -9], (i) => [(rnd(i, 3) - 0.5) * 16, 0.4 + rnd(i, 4) * 3.5, 14], {rate: 7, speed: 42, len: 1.7, w: 0.022});
  }};
};
// ---------- B: dentro, vacío ----------
const helmet = () => {const m = mat('#5d6650', 0.45, {metalness: 0.55, side: THREE.DoubleSide}); const prof = [[0.2, -0.02], [0.175, 0.0], [0.158, 0.03], [0.153, 0.085], [0.135, 0.13], [0.095, 0.165], [0.05, 0.182], [0.0, 0.187]].map(([x, y]) => new THREE.Vector2(x, y)); const g = new THREE.Mesh(new THREE.LatheGeometry(prof, 28), m); g.castShadow = g.receiveShadow = true; return g;};
const cap = () => {
  const g = new THREE.Group(), f = mat('#56634a', 0.95), d = mat('#2a2218', 0.6), v = mat('#15120e', 0.35, {metalness: 0.2});
  const crown = new THREE.Mesh(new THREE.SphereGeometry(0.155, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), f); crown.scale.set(1.08, 0.45, 1.02); crown.position.set(0, 0.075, -0.015);
  const vis = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.012, 28, 1, false, -Math.PI / 2, Math.PI), v); vis.scale.z = 0.8; vis.position.set(0, 0.012, 0.085); vis.rotation.x = 0.16;
  g.add(cyl(0.13, 0.13, 0.075, f, [0, 0.037, 0], [0, 0, 0], 28), cyl(0.133, 0.133, 0.022, d, [0, 0.022, 0], [0, 0, 0], 28), crown, vis, box(0.19, 0.012, 0.012, mat('#c8b070', 0.3, {metalness: 0.8}), [0, 0.03, 0.134]));
  g.traverse((o) => {o.castShadow = o.receiveShadow = true;}); return g;
};
const inside = () => {
  const scene = new THREE.Scene(); room(scene, '#98a0b8', '#2a2220', 0.32); fog(scene, '#2a2220', 0.01);
  const wall = concrete('#908c82', 2), floor = concrete('#5e564c', 3), iron = mat('#2b2e2c', 0.5, {metalness: 0.7}), wd = wood('#6a4a2e'), olive = mat('#4a5240', 0.7, {metalness: 0.3});
  scene.add(box(7, 0.2, 7, floor, [0, -0.1, 0]), box(7, 1.6, 0.3, wall, [0, 0.8, -1.7]), box(2.45, 0.5, 0.3, wall, [-2.3, 1.85, -1.7]), box(3.35, 0.5, 0.3, wall, [1.85, 1.85, -1.7]), box(7, 1.6, 0.3, wall, [0, 2.9, -1.7]), box(0.3, 4, 7, wall, [-1.9, 2, 1]), box(0.3, 4, 7, wall, [1.9, 2, 1]), box(1.3, 0.1, 0.45, concrete('#a89c88'), [-0.45, 1.56, -1.6]));
  const skyM = new THREE.MeshBasicMaterial({color: new THREE.Color('#ff9a50').multiplyScalar(0.95), fog: false}); const win = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.55), skyM); win.position.set(-0.45, 1.85, -1.95); scene.add(win);
  // tubos, clavos, cartel de mapa (sin insignias)
  scene.add(cyl(0.035, 0.035, 4, iron, [0, 2.45, -1.5], [0, 0, Math.PI / 2]), cyl(0.028, 0.028, 2.4, iron, [1.45, 1.2, -1.5]));
  const map = box(0.62, 0.46, 0.02, mat('#c8b48a', 0.95), [0.75, 1.75, -1.53], [0, 0, -0.06]); scene.add(map); for (let i = 0; i < 6; i++) scene.add(box(0.3 + rnd(i) * 0.2, 0.008, 0.005, mat('#6a4a30'), [0.75 + (rnd(i, 1) - 0.5) * 0.2, 1.6 + i * 0.06, -1.515], [0, 0, (rnd(i, 2) - 0.5) * 0.7]));
  // mesa, radio, gorra y quinqué
  scene.add(box(1.25, 0.07, 0.66, wd, [0.08, 0.78, 0])); for (const x of [-0.45, 0.61]) for (const z of [-0.25, 0.25]) scene.add(box(0.07, 0.76, 0.07, wd, [x, 0.39, z]));
  scene.add(box(0.5, 0.3, 0.3, olive, [0.02, 0.965, -0.08]), box(0.44, 0.24, 0.01, mat('#2c3228', 0.6), [0.02, 0.965, 0.075]));
  for (const [x, y] of [[-0.11, 0.98], [0.02, 0.98]]) scene.add(cyl(0.035, 0.035, 0.03, iron, [x, y, 0.09], [Math.PI / 2, 0, 0]), box(0.006, 0.03, 0.006, mat('#ddd'), [x, y + 0.012, 0.108]));
  for (let i = 0; i < 6; i++) scene.add(box(0.1, 0.006, 0.006, iron, [0.15, 0.91 + i * 0.022, 0.082]));
  scene.add(cyl(0.004, 0.004, 0.6, iron, [0.24, 1.38, -0.18], [0, 0, -0.14]));
  const C = cap(); C.position.set(-0.02, 1.115, -0.02); C.rotation.set(0.2, -0.45, 0.03); C.scale.setScalar(1.32); scene.add(C);
  const paper = box(0.28, 0.004, 0.2, mat('#e8dcc0', 0.9), [-0.3, 0.818, 0.16], [0, 0.4, 0]); scene.add(paper);
  const brass = mat('#b0843a', 0.35, {metalness: 0.85}); const L = new THREE.Group(); L.add(cyl(0.085, 0.1, 0.04, brass, [0, 0.02, 0]), cyl(0.05, 0.075, 0.07, brass, [0, 0.075, 0]), cyl(0.03, 0.03, 0.04, brass, [0, 0.13, 0]));
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.055, 0.19, 18, 1, true), new THREE.MeshStandardMaterial({color: '#ffe8c0', transparent: true, opacity: 0.22, roughness: 0.08, metalness: 0.4, depthWrite: false, side: THREE.DoubleSide})); glass.position.y = 0.245; L.add(glass, cyl(0.036, 0.036, 0.012, brass, [0, 0.345, 0])); L.position.set(0.42, 0.815, 0.08); scene.add(L);
  const flame = halo(scene, '#ffb040', 0.2, 3, [0.42, 1.03, 0.09]), aura = halo(scene, '#ff8828', 1.1, 0.35, [0.42, 1.03, 0.1]);
  const lamp = point(scene, [0.42, 1.08, 0.2], '#ffa048', 2.6, 6);
  // sacos con los cascos
  const s1 = sandbags(1.15, 6, '#a89068', 4); s1.position.set(-0.85, 0, -0.75); s1.rotation.y = 0.18; scene.add(s1); const s2 = sandbags(1.15, 3, '#8c7452', 9); s2.position.set(1.15, 0, -1.0); s2.rotation.y = -0.2; scene.add(s2);
  for (const [x, y, z, rz, ry] of [[-0.82, 1.13, -0.74, 0.06, 0.4], [-0.47, 1.13, -0.66, -0.14, 1.9], [0.8, 0.6, -0.92, 0.1, 2.4], [-0.36, 0.835, 0.14, 0.02, 1.2]]) {const h = helmet(); h.position.set(x, y, z); h.rotation.set(0.06, ry, rz); h.scale.setScalar(1.06); scene.add(h);}
  const h4 = helmet(); h4.position.set(-0.62, 0.15, 0.45); h4.rotation.set(0.1, 0, 2.0); scene.add(h4);
  // cajas de munición, casquillos, silla volcada, fusil apoyado
  for (const [x, y, z, ry] of [[0.95, 0.14, -0.2, 0.3], [1.02, 0.39, -0.22, -0.1], [-1.15, 0.14, 0.1, -0.4]]) scene.add(box(0.46, 0.24, 0.26, olive, [x, y, z], [0, ry, 0]));
  for (let i = 0; i < 160; i++) scene.add(cyl(0.008, 0.008, 0.05, brass, [(rnd(i) - 0.5) * 2.6, 0.012, -0.9 + rnd(i, 1) * 2.4], [Math.PI / 2, 0, rnd(i, 2) * 6], 6));
  const chair = new THREE.Group(); chair.add(box(0.42, 0.05, 0.4, wd, [0, 0.42, 0]), box(0.42, 0.5, 0.05, wd, [0, 0.68, -0.18])); for (const x of [-0.18, 0.18]) for (const z of [-0.17, 0.17]) chair.add(box(0.045, 0.42, 0.045, wd, [x, 0.2, z])); chair.position.set(0.35, 0.21, 0.75); chair.rotation.set(-1.45, 0.5, 0); scene.add(chair);
  scene.add(box(0.07, 0.85, 0.07, wood('#7a4d2b'), [0.85, 0.75, -0.45], [0, 0, 0.2]), cyl(0.018, 0.018, 0.8, iron, [0.69, 1.5, -0.45], [0, 0, 0.2]));
  const shaft = spot(scene, [-1.3, 2.5, -2.4], [0.05, 0.85, 0], '#ffb878', 34, 0.34, 0.8);
  spot(scene, [0.9, 2.6, 1.8], [-0.1, 0.9, -0.2], '#a8c0f0', 14, 0.5, 1, false); spot(scene, [-0.6, 2.3, 0.9], [-0.02, 1.15, 0], '#ffe0c0', 4, 0.3, 0.9, true);
  // haz visible
  const beamM = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: {k: {value: 1}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; uniform float k; void main(){float a=pow(sin(u.x*3.14159),2.)*(0.6+0.4*sin(u.x*23.))*smoothstep(0.,.5,u.y)*0.11*k; gl_FragColor=vec4(1.,.66,.36,a);}'});
  const bg = new THREE.PlaneGeometry(0.62, 2.1); const bp = bg.attributes.position; for (let i = 0; i < bp.count; i++) if (bp.getY(i) < 0) bp.setX(i, bp.getX(i) * 1.8);
  const beam = new THREE.Mesh(bg, beamM); beam.position.set(-0.3, 1.45, -0.75); beam.rotation.set(-0.75, 0, 0.3); scene.add(beam);
  const ash = new Puffs(scene, 90, {light: '#e8c8a8', shade: '#6a5a54', order: 8}), motesP = new Puffs(scene, 80, {add: true}), wisp = new Puffs(scene, 14, {light: '#b8a8a0', shade: '#584c4a'});
  return {scene, winPos: new THREE.Vector3(-0.45, 1.85, -1.9), update(t: number) {
    const die = ramp(t, 57.75, 58.35); const fl = clamp(1 - die) * (0.85 + noise1(t * 14, 3) * 0.25 - (t > 57.2 && noise1(t * 23, 8) > 0.35 ? 0.5 : 0));
    lamp.intensity = 2.6 * fl; flame.material.opacity = clamp(fl); flame.scale.set(0.13 * (0.5 + fl * 0.5), 0.24 * fl + 0.01, 1); aura.material.opacity = clamp(fl * 0.9);
    shaft.intensity = 34 * (1 + noise1(t * 1.5, 2) * 0.12); beamM.uniforms.k.value = 1 + noise1(t * 2, 5) * 0.2;
    for (let i = 0; i < 90; i++) {const u = (rnd(i, 1) + t * (0.07 + rnd(i, 2) * 0.07)) % 1; ash.set(i, {p: [(rnd(i, 3) - 0.5) * 2.6 + Math.sin(t * 1.4 + i) * 0.09, 2.5 - u * 2.5, -1.3 + rnd(i, 4) * 2.6], s: 0.008 + rnd(i, 5) * 0.022, a: 0.85, rot: t * 2 + i, sy: 0.6, c: '#c8b8b0'});}
    for (let i = 0; i < 80; i++) {const u = rnd(i, 11), x = -0.55 + u * 0.75 + (rnd(i, 12) - 0.5) * 0.5 + Math.sin(t * 0.5 + i) * 0.05; motesP.set(i, {p: [x, 1.95 - u * 1.1 + Math.sin(t * 0.7 + i * 2) * 0.05, -1.5 + u * 1.6], s: 0.008 + rnd(i, 13) * 0.012, a: 0.5 + 0.4 * Math.sin(t * 2 + i), c: '#ffc080', e: 3});}
    for (let i = 0; i < 14; i++) {const u = (i / 14 + t * 0.5) % 1; wisp.set(i, {p: [0.42 + Math.sin(u * 7 + t * 2) * 0.05 * u, 1.14 + u * 0.55, 0.09], s: 0.03 + u * 0.16, a: ramp(t, 58.0, 58.35) * 0.5 * (1 - u), rot: i, c: '#a89890'});}
  }};
};

export const build = (): Built => {
  const camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 500);
  const A = outside(camera), B = inside();
  const H = new Stick('soldado', 1, {ppm: 520, glow: 0.26}); H.rim = {color: '#ff9a50', side: -1, k: 0.95}; A.scene.add(H.mesh);
  const extra: Draw = (c, j) => {
    // uniforme roto y manchado de hollín
    const [x, y] = j.hip; poly(c, [[x - 0.1, y + 0.3], [x - 0.02, y + 0.26], [x - 0.07, y + 0.21], [x - 0.01, y + 0.16], [x - 0.12, y + 0.19]], '#2c2a22', 0.008); ln(c, [[x + 0.04, y + 0.38], [x + 0.1, y + 0.32]], 0.012, '#2c2a22'); ln(c, [[x - 0.14, y - 0.1], [x - 0.08, y - 0.02], [x - 0.11, y - 0.19]], 0.014, '#23221c');
  };
  const bandage: Draw = (c, j) => {
    const a = j.elF, b = j.hF, p = (k: number): [number, number] => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
    ln(c, [p(0.2), p(0.68)], 0.092, '#17120f'); ln(c, [p(0.2), p(0.68)], 0.066, '#efe9da'); for (const k of [0.28, 0.4, 0.52, 0.62]) {const q = p(k); ln(c, [[q[0] - 0.025, q[1] + 0.02], [q[0] + 0.025, q[1] - 0.012]], 0.007, '#b5ab95');}
    
    const t0 = p(0.22); ln(c, [t0, [t0[0] - 0.09, t0[1] - 0.04], [t0[0] - 0.16, t0[1] - 0.01]], 0.022, '#efe9da');
  };
  const look = {exposure: 1, sun: A.sunPos as THREE.Vector3 | null, shafts: 0.5, shaftColor: '#ff8a48', bloom: 0.55, threshold: 1, ao: 1, aoRadius: 0.6, focus: 4, focusRange: 1.6, dof: 0.7, sat: 1, contrast: 1.12, shadows: '#3a2448', highlights: '#ffc088', tint: 0.25, vignette: 0.65, fade: 0};
  const built: Built = {scene: A.scene, camera, look, update(t) {
    if (t < 56) {
      built.scene = A.scene;
      const k = clamp((t - 53.95) / 2.05);
      // cojera: el avance y la cadera cargan sobre la pierna buena
      const tt = t - 53.95, f = 1.6, d = 2.6 * (tt + 0.11 * Math.sin(tt * f * 2 * Math.PI) / (f * 2 * Math.PI) * 4), lim = Math.sin(d * 0.42 / 1.05 * 2 * Math.PI);
      const z = lerp(-3.3, 0.75, k), x = lerp(-0.6, 0.12, k);
      aim(camera, [lerp(0.45, 0.15, k), lerp(2.15, 1.85, k), lerp(3.6, 5.3, k)], [lerp(-0.2, 0.08, k), lerp(1.35, 1.2, k), z - 0.8], t, 0.045, noise1(t * 2.2, 9) * 0.02);
      const g = run(d, t);
      const back = ramp(t, 54.75, 55.0) * (1 - ramp(t, 55.3, 55.5));
      H.set({...g, helmet: false, face: 1, turn: lerp(0.35, -0.75, back), head: lerp(0.02, -0.08, back), hip: [0, 0.74 + Math.max(0, lim) * 0.07 - Math.max(0, -lim) * 0.05], lean: 0.3 + Math.max(0, -lim) * 0.12, fB: [g.fB[0] * 0.6, g.fB[1] * 0.3], hF: [0.14 + lim * 0.02, 0.92 + Math.max(0, lim) * 0.05], hB: [0.34 + lim * 0.24, 1.1 + lim * 0.14], mood: back > 0.5 ? 'miedo' : 'dolor', look: [lerp(0.3, -0.8, back), 0], mid: extra, front: bandage}, t).at(x, 0.02, z, camera, 1.05);
      A.update(t);
      look.sun = A.sunPos; look.shafts = 0.25; look.shaftColor = '#ff8a48'; look.focus = camera.position.distanceTo(H.mesh.position); look.focusRange = 2.6; look.dof = 0.3; look.exposure = 1; look.bloom = 0.4; look.fade = 0;
    } else {
      built.scene = B.scene;
      const k = ramp(t, 56, 59.1, (x) => x);
      camera.fov = 42; aim(camera, [lerp(0.45, 0.1, k), lerp(1.85, 1.6, k), lerp(3.6, 2.45, k)], [lerp(0.0, 0.01, k), lerp(1.08, 1.1, k), 0], t, 0.006);
      B.update(t);
      look.sun = B.winPos; look.shafts = 0.3; look.shaftColor = '#ffa060'; look.focus = camera.position.length() - 1.05; look.focus = camera.position.distanceTo(new THREE.Vector3(0.05, 1.1, 0)); look.focusRange = 0.5; look.dof = 0.6; look.exposure = 1.12 - ramp(t, 58.1, 58.6) * 0.1; look.bloom = 0.35; look.fade = 0;
    }
  }};
  return built;
};
