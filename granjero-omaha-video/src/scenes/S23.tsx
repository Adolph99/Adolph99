// 104.9–112.4 · «En 2005 se reencontraron en Normandía. Dos ancianos, donde una vez fueron enemigos. Meses después, Heinrich murió.» Rótulo «2005» en y=300–480 (lo pone otro).
import * as THREE from 'three';
import {Built, aim, clamp, easeIn, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Foam, Puffs, Sea, Wheat, box, bunker, cyl, fbm, fog, ground, mat, mist, sky, sun, wood} from '../kit';
import {Draw, Pose, Stick, mix, sit, stand, walk} from '../stick';
import {Birds, Card, SKIN, dot, fill, halo, limb, ln, motes} from './_lib';

const skyOf = (scene: THREE.Scene, seed: number) => sky(scene, {top: '#1c2c60', mid: '#6c5888', horizon: '#f4a470', ground: '#8a6a50', sunDir: [0.2, 0.09, -1], sunColor: '#ffb060', clouds: 0.5, cloudLight: '#f0a888', cloudDark: '#7c5878', sunPower: 0, glow: 0.3, seed, envK: 0.75});
const sunDisc = (scene: THREE.Scene, r: number) => {const d = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffc870').multiplyScalar(3), fog: false})); scene.add(d); const h = halo(scene, '#ff9848', r * 9, 0.7); return {d, set: (x: number, y: number, z: number) => {d.position.set(x, y, z); h.position.set(x, y, z + 1);}, h};};
const boat = (scene: THREE.Object3D, x: number, z: number, s: number) => {const g = new THREE.Group(); const sail = new THREE.Shape(); sail.moveTo(0, 0.4); sail.lineTo(0, 5); sail.lineTo(2.4, 0.6); const jib = new THREE.Shape(); jib.moveTo(-0.15, 0.5); jib.lineTo(-0.15, 3.8); jib.lineTo(-1.6, 0.7); const m = mat('#fff4e0', 0.8, {emissive: '#806a50', side: THREE.DoubleSide}); g.add(new THREE.Mesh(new THREE.ShapeGeometry(sail), m), new THREE.Mesh(new THREE.ShapeGeometry(jib), m), box(3.6, 0.5, 0.8, mat('#3a2a38', 0.8), [0.2, 0.1, 0]), cyl(0.05, 0.05, 5, mat('#4a3a30'), [-0.07, 2.5, 0])); g.position.set(x, 0, z); g.scale.setScalar(s); scene.add(g); return g;};
/** mata de hierba de duna + amapolas instanciadas */
const poppies = (scene: THREE.Object3D, n: number, pos: (i: number) => [number, number, number]) => {
  const head = new THREE.InstancedMesh(new THREE.SphereGeometry(0.045, 8, 6), mat('#e0341c', 0.7, {emissive: '#7a1408'}), n), stem = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.004, 0.006, 1, 3), mat('#4a6a2a', 1), n), o = new THREE.Object3D(); head.frustumCulled = stem.frustumCulled = false; head.castShadow = true; scene.add(head, stem);
  return (t: number) => {for (let i = 0; i < n; i++) {const [x, y, z] = pos(i), H = 0.17 + rnd(i, 7) * 0.22, sw = (Math.sin(t * 1.9 + x * 2 + z) * 0.5 + 0.5) * 0.12 + Math.sin(t * 4 + i) * 0.015; o.scale.set(1, H, 1); o.position.set(x + sw * H, y + H / 2, z); o.rotation.set(0, 0, -sw); o.updateMatrix(); stem.setMatrixAt(i, o.matrix); o.position.set(x + sw * H * 2, y + H, z); o.scale.set(1, 0.6, 1).multiplyScalar(0.6 + rnd(i, 8) * 0.7); o.rotation.set(0.4, 0, -sw * 2); o.updateMatrix(); head.setMatrixAt(i, o.matrix);} head.instanceMatrix.needsUpdate = stem.instanceMatrix.needsUpdate = true;};
};

// ---------- A: el abrazo en la playa ----------
const beach = () => {
  const scene = new THREE.Scene(); const s = skyOf(scene, 2); fog(scene, '#d8a080', 0.008);
  const key = sun(scene, [0.55, 0.42, -0.55], '#ffb060', 3.0, 8, [0, 0, 0], 2048); fill(scene, [-2, 2, 5], '#ffd8c0', 1.0); void key;
  const h = (x: number, z: number) => (z < -5 ? (z + 5) * 0.06 : 0) + Math.sin(x * 0.7 + z * 0.5) * 0.025 - 0.02;
  ground(scene, 60, 40, 100, h, '#d8aa78', {color2: '#b08860', at: [0, 0, 6], rep: 18, rough: 0.7});
  const sea = new Sea(scene, 420, 300, [0, -0.3, -158], 0.14, '#38586c', 80, 0.18), foam = new Foam(scene, 60, -8.2, -0.17, 1.8, 3, '#fff0e0');
  const disc = sunDisc(scene, 4.2); disc.set(27, 16, -200);
  const boats = [boat(scene, -12, -70, 0.9), boat(scene, 6, -95, 1), boat(scene, -28, -110, 1.2)];
  // tablones, conchas y piedras
  for (let i = 0; i < 90; i++) {const p = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), mat(i % 3 ? '#e8d8c0' : '#6a5a50', 0.9)); const x = -5 + rnd(i, 1) * 10, z = -6 + rnd(i, 2) * 10; p.scale.set(0.02 + rnd(i) * 0.04, 0.012, 0.02 + rnd(i, 3) * 0.03); p.position.set(x, h(x, z) + 0.01, z); p.rotation.y = i; p.receiveShadow = true; scene.add(p);}
  scene.add(box(1.6, 0.09, 0.16, wood('#8a6a50'), [-2.4, 0.04, -2.6], [0, 0.5, 0]), box(0.9, 0.08, 0.13, wood('#8a6a50'), [2.2, 0.03, -3.6], [0, -0.4, 0]));
  const caneStuck = new THREE.Group(); caneStuck.add(cyl(0.016, 0.016, 0.9, wood('#4a2c18'), [0, 0.42, 0]), cyl(0.018, 0.018, 0.14, wood('#4a2c18'), [-0.05, 0.87, 0], [0, 0, Math.PI / 2])); scene.add(caneStuck);
  const kid = (col: string, sd: number) => new Card([-0.6, -0.05, 0.6, 1.4], (c, t) => {const run = Math.sin(t * 8 + sd), y = 0.5 + Math.abs(run) * 0.05; limb(c, [[0, y], [-0.14 * run, 0.27], [-0.22 * run, 0.02]], 0.07, '#4a3a50'); limb(c, [[0, y], [0.14 * run, 0.27], [0.22 * run, 0.02]], 0.07, '#4a3a50'); limb(c, [[0, y], [0.02, y + 0.32]], 0.16, col); limb(c, [[0.02, y + 0.28], [0.22, y + 0.42 + run * 0.08], [0.3, y + 0.65]], 0.045, col); limb(c, [[0.02, y + 0.28], [-0.2, y + 0.18 - run * 0.08]], 0.045, col); dot(c, 0.03, y + 0.52, 0.14, 0.14, SKIN);}, 160);
  const kids = [kid('#e8583c', 0), kid('#3c8ab8', 2)]; kids.forEach((k) => scene.add(k.mesh));
  const kite = new THREE.Mesh(new THREE.CircleGeometry(0.34, 4), mat('#e8402c', 0.6, {emissive: '#801808', side: THREE.DoubleSide})); scene.add(kite);
  const H = new Stick('anciano', 1, {ppm: 500, glow: 0.2}); H.rim = {color: '#ffc478', side: 1, k: 1}; const S = new Stick('curaAnciano', 2, {ppm: 500, glow: 0.26}); S.rim = {color: '#ffc478', side: 1, k: 1}; scene.add(H.mesh, S.mesh);
  const gulls = new Birds(scene, 9, [-9, 6.5, -30], 9, 1, '#fff4e8'), dust = new Puffs(scene, 90, {add: true}), steps = new Puffs(scene, 24, {light: '#f0d0a0', shade: '#a88058'}), haze = new Puffs(scene, 16, {light: '#ffd8b8', shade: '#c08888'});
  return {scene, sunPos: new THREE.Vector3(27, 16, -200), update(t: number, camera: THREE.PerspectiveCamera) {
    const k = ramp(t, 104.9, 107.4, (x) => x);
    const d = lerp(6.3, 4.75, ramp(t, 105.2, 107.4));
    camera.fov = 38; aim(camera, [lerp(-0.5, 0.15, k), lerp(1.5, 1.32, k), d], [0, lerp(1.12, 1.24, k), 0], t, 0.008);
    sea.update(t); foam.update(t); gulls.update(t, 1.5, 105); boats.forEach((b, i) => {b.position.x += 0; b.position.y = Math.sin(t * 1.2 + i * 2) * 0.12 - 0.2; b.rotation.z = Math.sin(t + i) * 0.04; b.rotation.y = 0.15 * i;});
    kids.forEach((kd, i) => {kd.set(t).at(-4.6 + i * 0.8 + (t - 105) * 0.5, -0.02, -7.2 - i * 0.5, camera);});
    kite.position.set(-3 + Math.sin(t * 1.7) * 0.25 + (t - 105) * 0.3, 3.5 + Math.sin(t * 2.6) * 0.15, -11); kite.rotation.z = Math.sin(t * 2.2) * 0.25; kite.scale.set(0.8, 1.2, 1);
    // caminan, aceleran un poco al final y se abrazan
    const p = clamp((t - 104.75) / 1.65), e = p < 0.8 ? p : 0.8 + (p - 0.8) - ((p - 0.8) ** 2) * 2.5, s = (e / 0.9) * 1.0;
    const hug = ramp(t, 106.15, 106.65), x = lerp(1.32, 0.27, s) - ramp(t, 106.4, 106.8) * 0.02;
    const pat = Math.max(0, Math.sin((t - 106.7) * 11)) * ramp(t, 106.7, 106.85) * 0.045, sway = Math.sin(t * 2.4) * 0.025 * ramp(t, 106.6, 107);
    const man = (sd: number): Pose => {const w = walk(1.05 - x * 0.8 + sd, t + sd, 0.46), a = p < 1 ? w : {...stand(t, sd), turn: 0.8};
      const open: Pose = {...a, hF: [0.45, 1.32], hB: [0.3, 0.95], lean: 0.02, turn: 0.7};
      const emb: Pose = {...stand(t, sd), hip: [sway, 0.82], turn: 0.55, lean: 0.0, head: 0.14 + sd * 0.05, fF: [0.12, 0], fB: [-0.14, 0], hF: [0.6 - pat, 1.17 + sd * 0.06], hB: [0.52, 1.34 - sd * 0.1]};
      return mix(mix(a, open, ramp(t, 105.7, 106.1)), emb, hug);};
    const pH = man(0), pS = man(1);
    const otherHand: Draw = (c) => {if (hug < 0.55) return; const hx = -0.13 - pat * 0.6, hy = 1.08 + pat; limb(c, [[0.02, 0.98], [hx + 0.03, hy - 0.01]], 0.06, '#2b2830'); dot(c, hx, hy, 0.042, 0.042, SKIN, 0.018);};
    const caneD: Draw = (c, j) => ln(c, [[j.hF[0] - 0.09, j.hF[1] - 0.02], [j.hF[0] - 0.05, j.hF[1] + 0.03], [j.hF[0] + 0.02, j.hF[1] + 0.02], [j.hF[0] + 0.09, 0.01]], 0.032, '#3b2415');
    const holding = t < 105.75;
    H.set({...pH, face: 1, helmet: false, hF: holding ? [0.3, 0.86] : pH.hF, mood: t < 105.6 ? 'neutral' : t < 106.2 ? 'asombro' : t < 106.75 ? 'llanto' : 'cerrado', look: [0.6, 0], mid: holding ? caneD : undefined, front: otherHand}, t).at(-x, 0, 0.03, camera);
    S.set({...pS, face: -1, helmet: false, mood: t < 105.5 ? 'neutral' : t < 106.55 ? 'sonrisa' : 'cerrado', look: [0.6, 0]}, t).at(x, 0, -0.03, camera);
    // el bastón queda clavado en la arena
    const drop = ramp(t, 105.75, 106.05, easeIn); caneStuck.visible = !holding; caneStuck.position.set(-lerp(1.32, 0.27, ((105.75 - 104.75) / 1.65 / 0.9)) - 0.12, -0.02, -0.2); caneStuck.rotation.z = -drop * 0.28;
    for (let i = 0; i < 24; i++) {const sd = i % 2 ? 1 : -1, born = 104.9 + Math.floor(i / 2) * 0.13, age = t - born; if (age < 0 || age > 0.8 || born > 106.2) {steps.hide(i); continue;} const bx = sd * lerp(1.32, 0.27, clamp((born - 104.75) / 1.5)); steps.set(i, {p: [bx + sd * age * 0.15, 0.05 + age * 0.12, 0.05], s: 0.1 + age * 0.3, a: 0.6 * (1 - age / 0.8), rot: i});}
    motes(dust, t, [-2.2, 0.1, -3], [2.2, 3, 2], '#ffd8a0', 0.55, 0.025); mist(haze, t, {from: [-30, 0.2, -90], to: [30, 3, -40], size: 14, a: 0.25, color: '#ffc8a8', wind: 0.8});
    return {focus: camera.position.length() - 0.8};
  }};
};

// ---------- B: el banco en la duna ----------
const dune = () => {
  const scene = new THREE.Scene(); const s = skyOf(scene, 5); const F = fog(scene, '#d89c80', 0.006);
  const key = sun(scene, [0.6, 0.45, -0.45], '#ffb060', 3.0, 7, [0, 0, -1], 2048), front = fill(scene, [-1.5, 2, 5], '#ffdcc8', 1.05);
  const h = (x: number, z: number) => {const fall = clamp((-z - 1.6) / 6); return -fall * fall * (3 - 2 * fall) * 3.2 + (fbm(x * 0.3, z * 0.3, 8, 3) - 0.5) * 0.5 * clamp((Math.hypot(x, z) - 1.2) / 2) + Math.max(0, x - 2.4) * 0.1 * clamp(-z / 3);};
  ground(scene, 60, 50, 150, h, '#c89a68', {color2: '#8a8448', at: [0, 0, -16], rep: 20});
  const sea = new Sea(scene, 500, 340, [0, -3.05, -200], 0.1, '#365a74', 80, 0.16), foam = new Foam(scene, 90, -30, -2.9, 2.4, 3, '#fff0e0');
  ground(scene, 90, 30, 40, (x, z) => -3.02 - clamp((-z - 24) / 8) * 0.3, '#d8a878', {at: [0, 0, -19], rep: 24});
  const disc = sunDisc(scene, 6);
  const boats = [boat(scene, -6, -90, 1.1), boat(scene, 13, -130, 1.3), boat(scene, -30, -150, 1.6)];
  const kids = [0, 1, 2].map((i) => {const k = new Card([-0.6, -0.05, 0.6, 1.4], (c, t) => {const run = Math.sin(t * 9 + i * 2), y = 0.5 + Math.abs(run) * 0.06; limb(c, [[0, y], [-0.22 * run, 0.02]], 0.08, '#3a2a40'); limb(c, [[0, y], [0.22 * run, 0.02]], 0.08, '#3a2a40'); limb(c, [[0, y], [0, y + 0.32]], 0.18, ['#e8583c', '#f0c040', '#3c8ab8'][i]); limb(c, [[-0.24, y + 0.14 + run * 0.12], [0, y + 0.26], [0.24, y + 0.14 - run * 0.12]], 0.05, SKIN); dot(c, 0, y + 0.5, 0.15, 0.15, SKIN);}, 100); scene.add(k.mesh); return k;});
  // búnker viejo cubierto de hierba
  const B = bunker('#8a8674'); B.position.set(4.6, -2.3, -11); B.rotation.y = -0.55; B.scale.setScalar(0.72); scene.add(B);
  const moss = new Wheat(scene, 420, [-2.4, -1.9], [2.4, 1.9], () => 0, '#98a040', () => false, 7, 0.4); moss.mesh.position.set(4.6, 0.02, -11); moss.mesh.rotation.y = -0.55;
  const nearBench = (x: number, z: number) => Math.abs(x) < 1.35 && z > -0.45 && z < 3.5;
  const grass = new Wheat(scene, 1500, [-5.5, -5], [5.5, 2.6], h, '#c0b060', (x, z) => nearBench(x, z) || (Math.abs(x) < 1.7 && z < -0.4 && z > -2.6 && rnd(Math.floor(x * 31 + z * 17)) > 0.15), 3, 0.42);
  const fore = new Wheat(scene, 90, [-1.9, 2.0], [1.9, 3.0], (x, z) => h(x, z) - 0.12, '#a89850', (x) => Math.abs(x) < 0.55, 9, 0.6);
  const pop = poppies(scene, 260, (i) => {let x = (rnd(i, 1) - 0.5) * 7; const z = -3.5 + rnd(i, 2) * 6; if (nearBench(x, z)) x = (x < 0 ? -1 : 1) * (1.35 + rnd(i, 3) * 0.6); return [x, h(x, z), z];});
  // banco
  const wd = wood('#9a6a42', 1), iron = mat('#2a2624', 0.5, {metalness: 0.7}); const bench = new THREE.Group();
  for (const [y, z] of [[0.44, -0.02], [0.44, 0.13], [0.44, -0.17]]) bench.add(box(1.9, 0.05, 0.13, wd, [0, y, z]));
  for (const y of [0.68, 0.85]) bench.add(box(1.9, 0.12, 0.04, wd, [0, y, -0.29], [-0.08, 0, 0]));
  for (const x of [-0.88, 0.88]) bench.add(box(0.06, 0.44, 0.06, iron, [x, 0.21, 0.14]), box(0.06, 0.92, 0.06, iron, [x, 0.45, -0.27], [-0.06, 0, 0]), box(0.06, 0.05, 0.5, iron, [x, 0.6, -0.05]), box(0.05, 0.18, 0.05, iron, [x, 0.52, 0.14]));
  scene.add(bench);
  const Sv = new Stick('curaAnciano', 2, {ppm: 520, glow: 0.24}); Sv.rim = {color: '#ffc070', side: 1, k: 1};
  const H = new Stick('anciano', 1, {ppm: 520, glow: 0.2}); H.rim = {color: '#ffc070', side: 1, k: 1}; scene.add(Sv.mesh, H.mesh);
  const hm = H.mesh.material; hm.transparent = true; hm.alphaToCoverage = false; hm.alphaTest = 0.02;
  // lo que queda: el bastón y el pañuelo rojo
  const cn = new THREE.Group(); const cw = wood('#4a2814'); cn.add(cyl(0.018, 0.016, 0.92, cw, [0, 0.46, 0]), cyl(0.02, 0.02, 0.15, cw, [-0.055, 0.93, 0], [0, 0, Math.PI / 2])); cn.position.set(0.78, 0, 0.27); cn.rotation.set(-0.16, 0, 0.14); scene.add(cn);
  const sg = new THREE.PlaneGeometry(0.5, 0.3, 20, 8), sb = (sg.attributes.position.array as Float32Array).slice(); const scarf = new THREE.Mesh(sg, mat('#d8301c', 0.8, {emissive: '#5a0c04', side: THREE.DoubleSide})); scarf.castShadow = true; scarf.frustumCulled = false; scene.add(scarf);
  const gulls = new Birds(scene, 11, [-5, 0.9, -26], 8, 0.8, '#fff4e8'), gold = new Puffs(scene, 130, {add: true}), air = new Puffs(scene, 80, {add: true}), haze = new Puffs(scene, 16, {light: '#ffd0b0', shade: '#b07880'});
  return {scene, update(t: number, camera: THREE.PerspectiveCamera) {
    const k = ramp(t, 107.4, 112.6, (x) => x), dusk = ramp(t, 109.9, 112.4);
    camera.fov = 36; aim(camera, [lerp(0.5, 0.05, k), lerp(1.75, 1.5, k), lerp(5.3, 4.55, k)], [lerp(0.08, 0.02, k), lerp(0.98, 0.93, k), 0], t, 0.006);
    sea.update(t); foam.update(t); grass.update(t, 0.8); fore.update(t, 0.8); moss.update(t, 0.5); pop(t); gulls.update(t, 0.9, 108);
    boats.forEach((b, i) => {b.position.y = -3.0 + Math.sin(t * 1.1 + i * 2) * 0.1; b.rotation.z = Math.sin(t * 0.9 + i) * 0.03;});
    kids.forEach((kd, i) => kd.set(t).at(-6 + i * 1.6 + Math.sin(t * 0.8 + i * 2) * 1.4, -3.02, -25 - i, camera));
    // puesta de sol
    const sy = lerp(9, -1.5, ramp(t, 107.4, 112.9, (x) => x)); disc.set(20, sy, -200); disc.d.material.color.set('#ffc870').lerp(new THREE.Color('#ff6030'), dusk).multiplyScalar(3 - dusk); disc.h.material.opacity = 0.9 - dusk * 0.25;
    key.intensity = 3 - dusk * 1.2; key.color.set('#ffb060').lerp(new THREE.Color('#ff7848'), dusk); front.intensity = 1.05 - dusk * 0.3; front.color.set('#ffdcc8').lerp(new THREE.Color('#b8b0e0'), dusk); scene.environmentIntensity = 0.75 - dusk * 0.3; F.color.set('#d89c80').lerp(new THREE.Color('#8a5c78'), dusk);
    (scene as any).backgroundIntensity = 1 - dusk * 0.35;
    // Heinrich señala el horizonte
    const point = ramp(t, 108.0, 108.55) * (1 - ramp(t, 109.55, 110.1));
    const base = sit(t, 0.46);
    const H0: Pose = {...base, hip: [-0.05, 0.54], fF: [0.36, 0], fB: [0.26, 0], turn: lerp(0.8, 0.95, point), lean: 0.02 + point * 0.06, hF: [lerp(0.3, 0.6, point), lerp(0.7, 1.33, point) + Math.sin(t * 3) * 0.012 * point], hB: [0.22, 0.68], head: -0.05 * point, mood: t < 108.3 ? 'neutral' : t < 110.6 ? 'sonrisa' : 'cerrado', look: [0.8, 0.2], talk: point * Math.max(0, Math.sin(t * 13)) * 0.5, helmet: false};
    const go = ramp(t, 111.05, 111.6);
    H.set(H0, t).at(0.34, 0, 0.0, camera); H.mesh.visible = go < 0.99; hm.opacity = 1 - go; hm.emissiveIntensity = 0.2 + ramp(t, 110.85, 111.3) * 1.6 * (1 - go * 0.5); H.mesh.castShadow = go < 0.5;
    // Silva mira, baja la cabeza y pone la mano sobre el pañuelo
    const notice = ramp(t, 111.3, 111.65), hand = ramp(t, 111.45, 112.05);
    const glance = ramp(t, 108.3, 108.7) * (1 - ramp(t, 109.3, 109.7));
    Sv.set({...base, hip: [-0.05 + hand * 0.13, 0.54], fF: [0.32, 0], fB: [0.2, 0], turn: lerp(0.85, 0.55, notice), lean: 0.02 + hand * 0.46, head: -glance * 0.06 + notice * 0.1 + hand * 0.12, helmet: false,
      hF: [lerp(0.27, 0.68, hand), lerp(0.7, 0.53, hand) + Math.sin(hand * Math.PI) * 0.2], hB: [0.18, 0.68], mood: t < 108.6 ? 'neutral' : t < 111.25 ? 'sonrisa' : t < 111.8 ? 'triste' : 'llanto', look: [lerp(0.7, 0.5, notice), lerp(0.1, -0.9, hand)]}, t).at(-0.52, 0, 0.02, camera);
    cn.visible = true; cn.position.x = 0.78;
    const P = sg.attributes.position as THREE.BufferAttribute, settle = hand;
    for (let i = 0; i < P.count; i++) {const u = sb[i * 3] + 0.25, v = sb[i * 3 + 1], free = clamp((u - 0.2) / 0.3), amp = 1 - settle * 0.6; P.setXYZ(i, u + Math.sin(u * 9 - t * 6) * 0.015 * free, Math.sin(u * 17 - t * 8.5 + v * 8) * 0.085 * free * amp + free * free * 0.05 * (0.5 + Math.sin(t * 3.1)) * amp + Math.sin(v * 30) * 0.008, -v * (1 - free * 0.25) + Math.sin(u * 11 - t * 7) * 0.03 * free);}
    P.needsUpdate = true; sg.computeVertexNormals(); scarf.position.set(0.06, 0.482, 0.08); scarf.visible = t > 111.15;
    // motas doradas que se lo llevan
    for (let i = 0; i < 130; i++) {const t0 = 110.95 + rnd(i, 1) * 0.55, a = t - t0; if (a < 0 || a > 2) {gold.hide(i); continue;} const y0 = 0.3 + rnd(i, 2) * 1.35; gold.set(i, {p: [0.38 + (rnd(i, 3) - 0.5) * 0.5 + Math.sin(a * 3 + i) * 0.1 * a + a * a * 0.22, y0 + a * (0.25 + rnd(i, 4) * 0.55), 0.1 + (rnd(i, 5) - 0.5) * 0.3], s: 0.018 + rnd(i, 6) * 0.045, a: Math.min(1, a * 6) * (1 - a / 2), c: i % 3 ? '#ffc860' : '#fff0c0', e: 3});}
    motes(air, t, [-2, 0.2, -3], [2, 2.4, 1.8], '#ffd090', 0.45, 0.018); mist(haze, t, {from: [-40, -2, -130], to: [40, 2, -60], size: 20, a: 0.25, color: '#f0b8a8', wind: 1});
    return {focus: camera.position.length() - 0.9, dusk, go};
  }};
};

export const build = (): Built => {
  const camera = new THREE.PerspectiveCamera(38, 0.5625, 0.1, 600);
  const A = beach(), B = dune();
  const look = {exposure: 1, sun: A.sunPos, shafts: 0.4, shaftColor: '#ffb060', bloom: 0.45, threshold: 1.05, ao: 1, aoRadius: 0.6, focus: 5, focusRange: 1.5, dof: 0.45, sat: 1.04, contrast: 1.1, shadows: '#3a3868', highlights: '#ffd09c', tint: 0.35, vignette: 0.6, flash: 0, grain: 0.045};
  const sunB = new THREE.Vector3(20, 9, -200);
  const built: Built = {scene: A.scene, camera, look, update(t) {
    const flash = Math.max(0, 1 - Math.abs(t - 107.4) / 0.25) * 0.5;
    if (t < 107.4) {built.scene = A.scene; const r = A.update(t, camera); Object.assign(look, {sun: A.sunPos, shafts: 0.4, focus: r.focus, focusRange: 1.3, dof: 0.45, flash, exposure: 0.95, sat: 1.04, shadows: '#3a3868', highlights: '#ffd09c', vignette: 0.6, bloom: 0.45});}
    else {built.scene = B.scene; const r = B.update(t, camera); sunB.y = lerp(9, -1.5, ramp(t, 107.4, 112.9, (x) => x)); Object.assign(look, {sun: sunB, shafts: 0.3, focus: r.focus, focusRange: 1.4, dof: 0.4, flash: flash + Math.sin(Math.PI * ramp(t, 110.95, 111.65)) * 0.05, exposure: 0.95 - r.dusk * 0.02, sat: 1.04 - r.go * 0.14, shadows: r.dusk > 0.5 ? '#30306c' : '#3a3868', highlights: '#ffd09c', vignette: 0.6 + r.dusk * 0.12, bloom: 0.45 + r.go * 0.1});}
  }};
  return built;
};
void easeOut; void noise1;
