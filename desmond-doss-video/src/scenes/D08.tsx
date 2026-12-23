// 26.2–29.45 · «Mayo de 1945. Okinawa.» Vuelo hacia el inmenso acantilado que cruza la isla: mar con la flota, columna en el barro, humo sobre la cresta, aviones.
import * as THREE from 'three';
import {Built, aim, clamp, lerp, ramp, rnd, smooth} from '../engine';
import {Puffs, Tracers, box, cyl, fbm, fog, ground, mat, muzzle, plume, sky, sun} from '../kit';
import {fill} from './_lib';
import {truck} from './_pie';

const H = 44, ZC = -112, XE = 24; // alto, z de la pared y x donde muere en el mar
const ss = (a: number, b: number, v: number) => smooth(clamp((v - a) / (b - a)));
/** z de la cara del acantilado: contrafuertes y barrancos. */
const faceZ = (x: number, y: number) => ZC + (fbm(x * 0.045 + 7, y * 0.012, 31, 4) - 0.5) * 30 + (fbm(x * 0.16, y * 0.05, 32, 4) - 0.5) * 8 + (fbm(x * 0.5, y * 0.35, 33, 3) - 0.5) * 2.2 + Math.pow(1 - clamp(y / H), 2.4) * 24;
const crestY = (x: number) => H + (fbm(x * 0.05, 3, 34, 4) - 0.5) * 9 + (fbm(x * 0.25, 5, 35, 3) - 0.5) * 2.4 - ss(XE - 9, XE + 3, x) * H * 0.5;
const roadX = (z: number) => -5 + Math.sin(z * 0.047 + 1.2) * 9 + Math.sin(z * 0.019) * 5;
const landH = (x: number, z: number) => (fbm(x * 0.06, z * 0.06, 36, 4) - 0.5) * 3.2 * ss(2, 9, Math.abs(x - roadX(z))) - ss(XE - 3, XE + 7, x + (fbm(z * 0.08, 1, 37, 3) - 0.5) * 12) * 4;

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(56, 0.5625, 1, 2000);
  const s = sky(scene, {top: '#4a5c78', mid: '#8a929a', horizon: '#d8b880', ground: '#5a5246', sunDir: [-0.55, 0.3, -0.75], sunColor: '#ffd28a', sunPower: 5, sunSize: 0.04, clouds: 0.84, cloudLight: '#f6dcae', cloudDark: '#465064'});
  fog(scene, '#a89e94', 0.0026);
  const l = sun(scene, [-0.75, 0.55, 0.35], '#ffd8a0', 3.6, 90, [-5, 10, -80], 2048); l.shadow.bias = -0.0008; l.shadow.normalBias = 0.3; fill(scene, [5, 4, 6], '#6488e0', 1.0);

  // ---------- acantilado ----------
  {const W = 230, x0 = XE + 4 - W, nx = 300, ny = 60, g = new THREE.PlaneGeometry(1, 1, nx, ny), P = g.attributes.position as THREE.BufferAttribute, col = new Float32Array(P.count * 3), c = new THREE.Color(), rock = new THREE.Color('#b8a684'), dk = new THREE.Color('#3c3a48'), green = new THREE.Color('#4e5630'), soil = new THREE.Color('#7a6040');
    for (let i = 0; i < P.count; i++) {const x = x0 + (P.getX(i) + 0.5) * W, v = P.getY(i) + 0.5, top = crestY(x), y = -3 + v * (top + 3); P.setXYZ(i, x, y, faceZ(x, y) - (v > 0.985 ? 2.5 : 0));
      const strata = (((y + fbm(x * 0.07, y * 0.1, 38, 3) * 7) / 5.2) % 1 + 1) % 1, vert = fbm(x * 0.35, y * 0.03, 39, 4);
      c.copy(dk).lerp(rock, clamp(vert * 2.6 - 0.75)).multiplyScalar(strata < 0.13 ? 0.55 : 0.85 + strata * 0.35); c.lerp(soil, ss(0.5, 0.7, fbm(x * 0.09, y * 0.11, 40, 3)) * 0.6); c.lerp(green, ss(0.52, 0.66, fbm(x * 0.2, y * 0.22, 41, 3)) * ss(0.25, 0.05, v) + ss(0.93, 1, v));
      col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;}
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({vertexColors: true, roughness: 1, flatShading: true, side: THREE.DoubleSide})); m.castShadow = m.receiveShadow = true; scene.add(m);}
  // meseta
  ground(scene, 230, 130, 150, (x, z) => {const edge = faceZ(x, H); return z > edge - 1 ? -6 : crestY(x) - 0.4 + (fbm(x * 0.08, z * 0.08, 42, 4) - 0.5) * 6 * ss(edge - 2, edge - 18, z);}, '#6c6444', {color2: '#3c4028', at: [XE + 4 - 115, 0, ZC - 62], rep: 30});
  // derrubios al pie y sobre la cresta
  const q = new THREE.Object3D(), c = new THREE.Color();
  const scatter = (n: number, geo: THREE.BufferGeometry, col: [string, string], f: (i: number) => [number, number, number, number, number, number], cast = true) => {const m = new THREE.InstancedMesh(geo, mat('#ffffff', 1, {flatShading: true}), n); for (let i = 0; i < n; i++) {const [x, y, z, sx, sy, sz] = f(i); q.position.set(x, y, z); q.rotation.set(rnd(i, 5) * 0.5, rnd(i, 6) * 6, rnd(i, 7) * 0.5); q.scale.set(sx, sy, sz); q.updateMatrix(); m.setMatrixAt(i, q.matrix); m.setColorAt(i, c.set(col[0]).lerp(new THREE.Color(col[1]), rnd(i, 8)));} m.castShadow = cast; m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return m;};
  const rock = new THREE.DodecahedronGeometry(1, 0);
  scatter(700, rock, ['#4a4448', '#8a7c62'], (i) => {const x = -130 + rnd(i, 1) * 158, out = rnd(i, 2) ** 2, z = faceZ(x, 1) + out * 12, k = 0.35 + rnd(i, 3) ** 4 * 2.6 * (1 - out * 0.6); return [x, Math.max(0, 1 - out * 3) * rnd(i, 4) * 3, z, k, k * 0.75, k];});
  scatter(420, rock, ['#3a3438', '#6a6050'], (i) => {const x = -130 + rnd(i, 11) * 155, z = faceZ(x, H) - 1 - rnd(i, 12) ** 2 * 14, k = 0.3 + rnd(i, 13) ** 3 * 1.5; return [x, crestY(x) - 0.3, z, k, k * 0.8, k];});
  // tocones y árboles rotos, en la meseta y el llano
  const trunk = new THREE.CylinderGeometry(0.08, 0.25, 1, 5); trunk.translate(0, 0.5, 0);
  scatter(230, trunk, ['#2c241e', '#4a3a2c'], (i) => {const up = i < 110, x = -110 + rnd(i, 21) * 130; let z = up ? faceZ(x, H) - 2 - rnd(i, 22) * 30 : -88 + rnd(i, 22) * 130; if (!up && Math.abs(x - roadX(z)) < 4) z += 9; return [x, up ? crestY(x) - 0.5 : landH(x, z) - 0.2, z, 1, 1.6 + rnd(i, 23) * 3.4, 1];});
  scatter(260, new THREE.IcosahedronGeometry(1, 0), ['#2e3a20', '#566030'], (i) => {const x = -110 + rnd(i, 31) * 128, z = -90 + rnd(i, 32) * 130, k = 0.5 + rnd(i, 33) * 1.4, far = Math.abs(x - roadX(z)) > 6 ? 1 : 0; return [x, landH(x, z), z, k * far, k * 0.55 * far, k * far];});

  // ---------- llano, camino y mar ----------
  ground(scene, 220, 210, 190, landH, '#6e6444', {color2: '#40442a', at: [-70, 0, -20], rep: 40});
  {const n = 110, g = new THREE.BufferGeometry(), p: number[] = [], idx: number[] = []; for (let i = 0; i <= n; i++) {const z = -96 + (i / n) * 165, x = roadX(z); for (const [dx, dy] of [[-2.6, 0.06], [-1.4, 0.2], [-0.8, 0.12], [0.8, 0.12], [1.4, 0.2], [2.6, 0.06]]) p.push(x + dx, landH(x, z) + dy, z); if (i < n) for (let k = 0; k < 5; k++) {const a = i * 6 + k; idx.push(a, a + 6, a + 1, a + 1, a + 6, a + 7);}} g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat('#4a3626', 0.55, {side: THREE.DoubleSide})); m.receiveShadow = true; scene.add(m);}
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(2400, 2400), new THREE.MeshStandardMaterial({color: '#2c4660', roughness: 0.32, metalness: 0.35})); sea.rotation.x = -Math.PI / 2; sea.position.y = -1.6; scene.add(sea);
  scatter(380, rock, ['#e8ecee', '#b8c4cc'], (i) => {const z = -100 + rnd(i, 41) * 150, shore = i < 200, x = shore ? XE + 4 - (fbm(z * 0.08, 1, 37, 3) - 0.5) * 12 + rnd(i, 42) * 2.5 : XE + 12 + rnd(i, 42) * 110; return [x, -1.55, shore ? z : -330 + rnd(i, 43) * 340, 0.3 + rnd(i, 44) * (shore ? 0.9 : 1.6), 0.08, 0.15 + rnd(i, 45) * 0.3];}, false);
  // flota
  const ship = (x: number, z: number, k: number, ry: number) => {const g = new THREE.Group(), m = mat('#242a34', 0.7), sh = new THREE.Shape(); sh.moveTo(-8, -1.3); sh.lineTo(5.5, -1.3); sh.lineTo(9, 0); sh.lineTo(5.5, 1.3); sh.lineTo(-8, 1.3); const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, {depth: 1.5, bevelEnabled: false}), m); hull.rotation.x = -Math.PI / 2; g.add(hull, box(5, 1.2, 1.8, m, [-0.8, 2.1, 0]), box(2.2, 1.3, 1.4, m, [-0.2, 3.3, 0]), cyl(0.35, 0.45, 1.6, m, [-2.6, 3.4, 0]), cyl(0.06, 0.08, 4, m, [0.6, 5.6, 0]), box(1.3, 0.6, 1, m, [3.4, 1.9, 0]), box(1.6, 0.12, 0.12, m, [4.4, 2.1, 0]), box(1.3, 0.6, 1, m, [-5, 1.9, 0]), box(20, 0.05, 2.2, mat('#d8e0e4', 1), [-4, 0.02, 0])); g.position.set(x, -1.5, z); g.rotation.y = ry; g.scale.setScalar(k); scene.add(g); return g;};
  const fleet = [[37, -16, 0.8, 2.15], [45, -62, 1.05, 2.3], [39, -112, 1.25, 2.0], [60, -150, 1.3, 2.3], [48, -215, 1.6, 2.1], [70, -265, 1.8, 2.25], [44, -320, 1.9, 2.05], [95, -330, 1.9, 2.2], [20, -520, 2.4, 2.1]].map(([x, z, k, ry]) => ship(x, z, k, ry));

  // ---------- la columna ----------
  const N = 170, sc = 1.6;
  const body = new THREE.CapsuleGeometry(0.3, 0.7, 3, 8); body.translate(0, 0.95, 0);
  const parts = [[body, '#77744a'], [new THREE.SphereGeometry(0.24, 10, 8).translate(0, 1.72, 0), '#d8b088'], [new THREE.SphereGeometry(0.3, 10, 6, 0, 7, 0, 1.6).translate(0, 1.78, 0), '#4c5230'], [new THREE.BoxGeometry(0.16, 0.7, 0.18).translate(0, 0.35, 0), '#3e3a24'], [new THREE.BoxGeometry(0.16, 0.7, 0.18).translate(0, 0.35, 0), '#3e3a24'], [new THREE.BoxGeometry(0.4, 0.5, 0.25).translate(0, 1.05, -0.34), '#5c5836']] as const;
  const men = parts.map(([g, col]) => {const m = new THREE.InstancedMesh(g, mat(col, 0.9), N); m.castShadow = true; m.frustumCulled = false; scene.add(m); return m;});
  const trucks = [-70, -44, -12, 14].map((z) => {const t = truck('#4a4e32'); t.scale.setScalar(1.0); scene.add(t); return {t, z};});
  const planes = [[-30, 87, -55, 16], [-44, 90, -66, 16], [-42, 84, -48, 16], [30, 101, -110, -13]].map(([x, y, z, v], i) => {const g = new THREE.Group(), m = mat('#2e3440', 0.5, {metalness: 0.5}); const f = cyl(0.55, 0.2, 7, m, [0, 0, 0], [0, 0, Math.PI / 2], 8); g.add(f, box(1.5, 0.12, 10.5, m, [0.7, -0.1, 0]), box(0.8, 0.1, 3.6, m, [-3, 0.1, 0]), box(0.9, 1.3, 0.1, m, [-3.1, 0.75, 0]), cyl(0.58, 0.58, 0.8, mat('#1a1c20', 0.6), [3.6, 0, 0], [0, 0, Math.PI / 2], 8)); if (v < 0) g.rotation.y = Math.PI; scene.add(g); return {g, x, y, z, v, i};});
  const smoke = new Puffs(scene, 190, {light: '#b8a890', shade: '#2a262c'}), cloud = new Puffs(scene, 90, {light: '#f0dcbc', shade: '#8890a0'});
  const booms = [-44, -18, 6].map((x, i) => {const m = muzzle(scene); m.g.position.set(x, crestY(x) + 1.5, faceZ(x, H) - 3); return {m, i};});
  const tr = new Tracers(scene, 12, '#ffd080', 4);

  const look = {exposure: 1.06, sun: s.sunPos, shafts: 0.35, shaftColor: '#ffd8a0', bloom: 0.45, aoRadius: 2.5, focus: 120, focusRange: 120, dof: 0.15, sat: 1.02, contrast: 1.2, shadows: '#24386c', highlights: '#ffdcaa', tint: 0.34, vignette: 0.5};
  return {scene, camera, look, update(t) {
    const k = ramp(t, 26.0, 29.6, (x) => x);
    aim(camera, [lerp(4, -3, k), lerp(62, 49, k), lerp(78, 30, k)], [lerp(3, -5, k), lerp(46, 38, k), -110], t, 0.004, lerp(-0.035, 0.015, k));
    const d = new THREE.Vector3();
    for (let i = 0; i < N; i++) {const z = 58 - ((i * 0.93 + rnd(i, 51) * 0.4 - (t - 26) * 1.6) % 150 + 150) % 150, side = (i % 2 ? 0.75 : -0.75) + (rnd(i, 52) - 0.5) * 0.3, x = roadX(z) + side, y = landH(roadX(z), z) + 0.14, a = Math.atan2(roadX(z - 1) - roadX(z), -1), step = Math.sin(t * 8 + i * 1.7), hide = trucks.some((tk) => Math.abs(z - (tk.z - (t - 26) * 1.6)) < 4) || z < -92;
      for (let p = 0; p < parts.length; p++) {q.position.set(x, y + Math.abs(step) * 0.07, z); q.rotation.set(0, a, 0); q.scale.setScalar(hide ? 0 : sc); if (p === 3 || p === 4) {const sd = p === 3 ? 1 : -1; d.set(sd * 0.15 * sc, 0, step * sd * 0.25).applyEuler(q.rotation); q.position.add(d);} q.updateMatrix(); men[p].setMatrixAt(i, q.matrix);}}
    men.forEach((m) => (m.instanceMatrix.needsUpdate = true));
    trucks.forEach(({t: g, z}) => {const zz = z - (t - 26) * 1.6, x = roadX(zz); g.position.set(x, landH(x, zz) + 0.1, zz); g.rotation.y = Math.atan2(-(-1), roadX(zz - 1) - x);});
    planes.forEach(({g, x, y, z, v, i}) => {g.position.set(x + v * (t - 27.5), y + Math.sin(t * 1.5 + i) * 0.4, z); g.rotation.x = Math.sin(t * 0.9 + i) * 0.08;});
    fleet.forEach((g, i) => (g.position.y = -1.5 + Math.sin(t * 0.8 + i) * 0.08));
    // humo negro sobre la cresta y polvo en el llano
    [[-52, 28, 9], [-28, 36, 10], [-9, 24, 7], [9, 31, 9], [-78, 32, 11]].forEach(([x, h, size], i) => plume(smoke, t, i * 30, 30, [x, crestY(x), faceZ(x, H) - 7 - i * 2], {h, size, color: i % 2 ? '#2e2a30' : '#453a3a', a: 0.8, wind: 0.8, speed: 0.04, seed: i * 7}));
    plume(smoke, t, 150, 22, [-20, 0, -60], {h: 13, size: 4.5, color: '#6a5a4c', a: 0.5, wind: 1.3, speed: 0.06, seed: 51}); plume(smoke, t, 172, 18, [14, 0, -30], {h: 9, size: 3, color: '#7a6a58', a: 0.4, wind: 1.2, speed: 0.07, seed: 63});
    for (let i = 0; i < 90; i++) {const low = i < 46, x = low ? -110 + ((rnd(i, 61) * 150 + t * 1.4) % 150) : -140 + ((rnd(i, 61) * 300 + t * 0.8) % 300); cloud.set(i, {p: low ? [x, 3 + rnd(i, 62) * 7, ZC + 18 + rnd(i, 63) * 20] : [x, 46 + rnd(i, 62) * 14, -250 - rnd(i, 63) * 120], s: low ? 7 + rnd(i, 64) * 9 : 22 + rnd(i, 64) * 30, a: low ? 0.2 : 0.3, rot: rnd(i, 65) * 6});}
    booms.forEach(({m, i}) => {const u = (t * 1.3 + i * 0.37) % 1; m.set(u < 0.18 ? 1 - u / 0.18 : 0, t + i, 16);});
    tr.update(t, (i) => [-60 + rnd(i, 2) * 70, H + 2, faceZ(0, H) - 8], (i) => [-60 + rnd(i, 3) * 80, H + 14 + rnd(i, 4) * 20, -60], {rate: 5, speed: 60, len: 4, w: 0.16});
  }};
};
