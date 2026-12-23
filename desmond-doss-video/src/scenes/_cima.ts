// Lote A: la cima devastada del risco (decorado común), luz según la hora, escombros balísticos y utilería propia.
import * as THREE from 'three';
import {Built, clamp, lerp, noise1, rnd} from '../engine';
import {CargoNet, Puffs, Tracers, box, cyl, fog, grimeTex, mat, mist, normalTex, plume, risco, rifle3d, sandbags, sky, steelHelmet, stump, sun, topH, wire, wood} from '../kit';
import {Draw} from '../stick';
import {fill, halo, ln} from './_lib';

export type Vec = [number, number, number];
export type Hora = 'mediodia' | 'tarde' | 'ocaso' | 'noche';
type H = {
  top: string; mid: string; horizon: string; ground: string; sun: string; sunPower: number; sunSize: number; clouds: number; cl: string; cd: string; stars: number; envK: number;
  sunDir: Vec; fog: string; fd: number; key: string; kk: number; fillC: string; fk: number; light: string; shade: string; smoke: string; mist: string; glow: string; rim: string; look: Built['look'];
};
export const HORAS: Record<Hora, H> = {
  mediodia: {top: '#384a64', mid: '#848e9a', horizon: '#dcc098', ground: '#5a5040', sun: '#ffe2b0', sunPower: 5, sunSize: 0.05, clouds: 0.88, cl: '#f2e2c0', cd: '#4c5058', stars: 0, envK: 0.75,
    sunDir: [-0.45, 0.42, -0.8], fog: '#80848a', fd: 0.022, key: '#ffdfb4', kk: 2.5, fillC: '#6f9cf0', fk: 1.9, light: '#dcd0bc', shade: '#2c3244', smoke: '#484448', mist: '#a4a4a4', glow: '#ff9a40', rim: '#ffe4b0',
    look: {exposure: 1.02, bloom: 0.45, sat: 0.95, contrast: 1.1, shadows: '#33476a', highlights: '#ffe0b4', tint: 0.35}},
  tarde: {top: '#1f3560', mid: '#5c6684', horizon: '#e8a870', ground: '#33333e', sun: '#ffb864', sunPower: 9, sunSize: 0.055, clouds: 0.75, cl: '#f0bc94', cd: '#2e3450', stars: 0, envK: 0.65,
    sunDir: [-0.3, 0.17, -0.94], fog: '#6c6878', fd: 0.02, key: '#ffd2a4', kk: 2.3, fillC: '#5f8cff', fk: 2.4, light: '#e0b498', shade: '#232a44', smoke: '#38343e', mist: '#8a8090', glow: '#ff8a30', rim: '#ffd08a',
    look: {exposure: 1.0, bloom: 0.55, sat: 0.95, contrast: 1.12, shadows: '#1c3c80', highlights: '#ffdab4', tint: 0.45, shaftColor: '#ffb060'}},
  ocaso: {top: '#1e2148', mid: '#8a3c46', horizon: '#ff7e34', ground: '#3a241c', sun: '#ff8a30', sunPower: 9, sunSize: 0.09, clouds: 0.66, cl: '#ff8a50', cd: '#3a2244', stars: 0, envK: 0.55,
    sunDir: [-0.2, 0.08, -0.98], fog: '#9a4a38', fd: 0.018, key: '#ff9a54', kk: 2.8, fillC: '#5c6cd8', fk: 1.5, light: '#ff9c5c', shade: '#2c1c30', smoke: '#3c2830', mist: '#c4603c', glow: '#ff6a20', rim: '#ffb060',
    look: {exposure: 1.0, bloom: 0.6, sat: 1.0, contrast: 1.14, shadows: '#24285e', highlights: '#ffc490', tint: 0.4, shaftColor: '#ff8a40'}},
  noche: {top: '#03071a', mid: '#122350', horizon: '#2e5074', ground: '#0c121e', sun: '#bcd4ff', sunPower: 6, sunSize: 0.03, clouds: 0.42, cl: '#51709a', cd: '#0c1430', stars: 1, envK: 0.95,
    sunDir: [0.3, 0.38, -0.87], fog: '#1c3050', fd: 0.024, key: '#a8c4ff', kk: 2.2, fillC: '#ffa860', fk: 0.9, light: '#8fb0d8', shade: '#121a30', smoke: '#27324a', mist: '#4a6890', glow: '#ff7a30', rim: '#d8f0ff',
    look: {exposure: 1.12, bloom: 0.65, sat: 0.95, contrast: 1.1, shadows: '#1c3070', highlights: '#d8e8ff', tint: 0.4, shaftColor: '#8ab0ff'}},
};

export type CimaOpt = {
  seed?: number; key?: Vec; fillFrom?: Vec; sunDir?: Vec; center?: Vec; shadowR?: number; w?: number; wall?: boolean; valle?: boolean; lejos?: boolean;
  rubble?: number; clear?: (x: number, z: number) => boolean; net?: [number, number]; clutter?: number; smoke?: number; mistA?: number; fd?: number; mistY?: number;
};

/** Cresta lejana recortada (silueta) con tocones. z = profundidad, y0 = base. */
export const cresta = (scene: THREE.Object3D, z: number, w: number, hMin: number, hMax: number, color: string, seed = 0, y0 = -1.5, x0 = 0) => {
  const s = new THREE.Shape(); const n = 70; s.moveTo(-w / 2, -6);
  for (let i = 0; i <= n; i++) {const x = -w / 2 + (i / n) * w; s.lineTo(x, lerp(hMin, hMax, 0.5 + 0.5 * noise1(i * 0.19, seed)) + noise1(i * 0.9, seed + 1) * 0.25);}
  s.lineTo(w / 2, -6); s.closePath();
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({color, fog: true, side: THREE.DoubleSide})); m.position.set(x0, y0, z); scene.add(m);
  for (let i = 0; i < w / 4; i++) {const x = -w / 2 + rnd(i, seed + 2) * w, i2 = ((x + w / 2) / w) * n; const h = lerp(hMin, hMax, 0.5 + 0.5 * noise1(i2 * 0.19, seed)); const t = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.1, 0.8 + rnd(i, seed + 3) * 2, 4), m.material); t.position.set(x0 + x, y0 + h + 0.4, z + 0.05); t.rotation.z = (rnd(i, seed + 4) - 0.5) * 0.4; scene.add(t);}
  return m;
};

/** Cresta vista mirando a lo largo de x (plano en x = `x`). */
export const crestaX = (scene: THREE.Object3D, x: number, w: number, hMin: number, hMax: number, color: string, seed = 0, y0 = -3) => {const n = scene.children.length, m = cresta(scene, 0, w, hMin, hMax, color, seed); scene.remove(...scene.children.slice(n + 1)); m.rotation.y = -Math.PI / 2; m.position.set(x, y0, 0); return m;};

/** Caja de munición / víveres. */
export const caja = (w = 0.6, h = 0.32, d = 0.36, color = '#6b6a3e') => {const g = new THREE.Group(); const m = mat(color, 0.85, {map: grimeTex('madera', 1, 0.5)}), k = mat('#3a3926', 0.8); g.add(box(w, h, d, m, [0, h / 2, 0]), box(w + 0.02, 0.045, d + 0.02, k, [0, h - 0.04, 0]), box(0.05, h + 0.01, d + 0.02, k, [-w * 0.32, h / 2, 0]), box(0.05, h + 0.01, d + 0.02, k, [w * 0.32, h / 2, 0])); return g;};

export const cima = (scene: THREE.Scene, hora: Hora, o: CimaOpt = {}) => {
  const P = HORAS[hora], seed = o.seed ?? 3, c = o.center ?? [0, 0, -4];
  const sk = sky(scene, {top: P.top, mid: P.mid, horizon: P.horizon, ground: P.ground, sunDir: o.sunDir ?? P.sunDir, sunColor: P.sun, sunPower: P.sunPower, sunSize: P.sunSize, clouds: P.clouds, cloudLight: P.cl, cloudDark: P.cd, stars: P.stars, envK: P.envK, seed});
  fog(scene, P.fog, o.fd ?? P.fd);
  const key = sun(scene, o.key ?? [0.55, 0.6, 0.6], P.key, P.kk, o.shadowR ?? 9, c, 1024);
  const fil = fill(scene, o.fillFrom ?? [-6, 3, 5], P.fillC, P.fk);
  const back = fill(scene, o.sunDir ?? P.sunDir, P.sun, hora === 'noche' ? 1.2 : 1.8); // contraluz del astro
  const n0 = scene.children.length;
  risco(scene, {w: o.w ?? 40, wall: o.wall !== false, foot: false, rock: '#a89a82', rock2: '#4e4844', dirt: hora === 'noche' ? '#6a6660' : '#736656', dirt2: hora === 'noche' ? '#34343c' : '#34343c', rubble: o.rubble ?? 200});
  { // suelo de tierra removida (sin las ondas de arena de playa)
    const g = scene.children[n0] as THREE.Mesh<THREE.BufferGeometry, THREE.MeshStandardMaterial>, m = g.material, rep = (o.w ?? 40) / 3.2;
    m.normalMap = normalTex('cemento', 1, 3).clone(); m.map = grimeTex('cemento', 1, 0.45).clone(); m.normalMap.repeat.set(rep, rep); m.map.repeat.set(rep, rep); m.normalMap.needsUpdate = m.map.needsUpdate = true; m.normalScale.set(0.55, 0.55);
    // terrones y piedras menudas
    const N2 = 900, I = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), mat('#ffffff', 0.95, {flatShading: true}), N2), q = new THREE.Object3D(), col = new THREE.Color();
    for (let i = 0; i < N2; i++) {const x = (rnd(i, seed + 80) - 0.5) * 22, z = -0.15 - rnd(i, seed + 81) ** 1.3 * 18, k = 0.018 + rnd(i, seed + 82) ** 3 * 0.07; q.position.set(x, topH(x, z) + k * 0.2, z); q.rotation.set(i, i * 2.1, i * 0.7); q.scale.set(k * 1.3, k * 0.7, k); q.updateMatrix(); I.setMatrixAt(i, q.matrix); I.setColorAt(i, col.set(hora === 'noche' ? '#4a4c56' : '#625850').multiplyScalar(0.5 + rnd(i, seed + 83) * 0.9));}
    I.receiveShadow = true; I.frustumCulled = false; scene.add(I);
  }
  if (o.net) new CargoNet(scene, o.net[0], o.net[1]);
  const clear = o.clear ?? (() => false), N = o.clutter ?? 1;
  // tocones astillados
  for (let i = 0; i < 26 * N; i++) {const x = (rnd(i, seed + 10) - 0.5) * 30, z = -3 - rnd(i, seed + 11) * 26; if (clear(x, z)) continue; const s = stump(1 + rnd(i, seed + 12) * 2.6, i + seed); s.position.set(x, topH(x, z) - 0.12, z); s.rotation.set((rnd(i, seed + 13) - 0.5) * 0.35, i, (rnd(i, seed + 14) - 0.5) * 0.35); scene.add(s);}
  // cascos, fusiles, cajas, maderos
  for (let i = 0; i < 60 * N; i++) {const x = (rnd(i, seed + 20) - 0.5) * 18, z = -0.7 - rnd(i, seed + 21) ** 1.4 * 17; if (clear(x, z)) continue; const k = i % 6;
    const ob: THREE.Object3D = k === 0 ? steelHelmet() : k === 1 ? rifle3d() : k === 2 ? caja(0.4 + rnd(i) * 0.3, 0.24, 0.3) : box(0.9 + rnd(i) * 0.9, 0.07, 0.1, wood('#4a372a'));
    ob.position.set(x, topH(x, z) + (k === 0 ? 0.03 : k === 2 ? -0.04 : 0.05), z); ob.rotation.set((rnd(i, seed + 22) - 0.5) * 0.4, rnd(i, seed + 23) * 6, (rnd(i, seed + 24) - 0.5) * (k === 0 ? 1.2 : 0.35)); scene.add(ob);}
  // alambrada rota
  for (let i = 0; i < 7 * N; i++) {const x = (rnd(i, seed + 30) - 0.5) * 22, z = -6 - rnd(i, seed + 31) * 14; if (clear(x, z)) continue; const w = wire(3 + rnd(i) * 3, 0.34); w.position.set(x, topH(x, z) - 0.08, z); w.rotation.set(0, (rnd(i, seed + 32) - 0.5) * 1.1, (rnd(i, seed + 33) - 0.5) * 0.15); scene.add(w);}
  for (let i = 0; i < 5 * N; i++) {const x = (rnd(i, seed + 40) - 0.5) * 16, z = -4 - rnd(i, seed + 41) * 12; if (clear(x, z)) continue; const s = sandbags(1.8 + rnd(i) * 1.4, 1 + (i % 3), '#97825c', i); s.position.set(x, topH(x, z) - 0.05, z); s.rotation.y = (rnd(i, seed + 42) - 0.5) * 0.9; scene.add(s);}
  if (o.lejos !== false) {
    const col = new THREE.Color(P.smoke).multiplyScalar(0.55).getStyle();
    cresta(scene, -38, 110, 0.6, 4.2, col, seed + 5);
    cresta(scene, -75, 220, 3, 11, new THREE.Color(P.fog).multiplyScalar(0.55).getStyle(), seed + 9);
  }
  if (o.valle) { // al otro lado del borde: fondo del valle, colinas y mar
    const g = new THREE.Mesh(new THREE.PlaneGeometry(500, 260), mat(hora === 'noche' ? '#141c28' : '#4a4a34', 1, {map: grimeTex('arena', 40, 0.4)})); g.rotation.x = -Math.PI / 2; g.position.set(0, -12.6, 130); scene.add(g);
    const col = new THREE.Color(P.fog).multiplyScalar(0.5).getStyle(); cresta(scene, 46, 150, 1, 9, col, seed + 15, -13); cresta(scene, 110, 340, 6, 17, new THREE.Color(P.fog).multiplyScalar(0.72).getStyle(), seed + 17, -13);
  }
  // resplandores y fogonazos del enemigo, lejos en el humo
  const flashes = Array.from({length: 9}, (_, i) => halo(scene, '#ffd090', 1.6 + rnd(i, seed + 50) * 2, 4, [(rnd(i, seed + 51) - 0.5) * 34, 0.6 + rnd(i, seed + 52) * 2.4, -30 - rnd(i, seed + 53) * 6]));
  const glows = Array.from({length: 4}, (_, i) => halo(scene, P.glow, 9 + rnd(i, seed + 60) * 9, hora === 'mediodia' ? 0.5 : 0.8, [(i - 1.5) * 9 + rnd(i, seed + 61) * 4, 0.3, -35 - rnd(i, seed + 62) * 2]));
  const tr = new Tracers(scene, 18, hora === 'noche' ? '#ff9a6a' : '#ffd080', 5);
  const smoke = new Puffs(scene, 130, {light: P.light, shade: P.shade, order: 4});
  const cols: Vec[] = [[-9, 0, -20], [7, 0, -26], [15, 0, -13], [-16, 0, -9], [1, 0, -33]];
  return {
    P, sunPos: sk.sunPos, key, fill: fil, back, smoke, rim: P.rim,
    update(t: number) {
      const A = o.smoke ?? 1;
      cols.forEach((p, i) => plume(smoke, t + i * 3.7, i * 14, 14, p, {h: 13 + (i % 3) * 3, size: 3.6 + (i % 2), color: P.smoke, a: 0.72 * A, wind: i % 2 ? 0.5 : -0.4, speed: 0.09, seed: i * 20}));
      mist(smoke, t, {from: [-20, 0.1, -30], to: [20, o.mistY ?? 2.6, -6], size: 5.5, a: (o.mistA ?? 0.2) * A, color: P.mist, wind: 0.9, i0: 70, n: 60});
      flashes.forEach((f, i) => {const q = Math.floor(t * 12 + i * 3.3); const on = rnd(q, i + seed) > 0.72; f.material.opacity = on ? 0.5 + rnd(q, 7) * 0.5 : 0;});
      glows.forEach((g, i) => {g.material.opacity = 0.55 + 0.45 * noise1(t * 1.7 + i * 5, seed);});
      tr.update(t, (i) => [(rnd(i, seed + 70) - 0.5) * 30, 0.8 + rnd(i, seed + 71) * 1.2, -34], (i) => [(rnd(i, seed + 72) - 0.5) * 26, 1.8 + rnd(i, seed + 73) * 6, -2 + rnd(i, seed + 74) * 8], {rate: 9, speed: 55, len: 2.4, w: 0.03});
    },
  };
};

/** Escombros con vuelo balístico: rocas y terrones que salen de `at` en t0. */
export class Debris {
  private m: THREE.InstancedMesh; private o = new THREE.Object3D();
  constructor(scene: THREE.Object3D, private n: number, private t0: number, private at: Vec, private o2: {v?: number; up?: number; spread?: number; size?: number; vz?: number; floor?: number; seed?: number; dt?: number} = {}) {
    this.m = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), mat('#5a4a3a', 0.95, {flatShading: true}), n); this.m.frustumCulled = false; this.m.castShadow = true; scene.add(this.m);
  }
  update(t: number) {
    const q = this.o2, s = q.seed ?? 1;
    for (let k = 0; k < this.n; k++) {const d = t - this.t0 - rnd(k, s + 9) * (q.dt ?? 0.25); const a = rnd(k, s) * 6.283, v = (q.v ?? 3) * (0.25 + rnd(k, s + 1)); const vy = (q.up ?? 4) * (0.2 + rnd(k, s + 2));
      let y = this.at[1] + vy * d - 4.9 * d * d; const fl = q.floor ?? -20; const on = d > 0 && y > fl;
      this.o.position.set(this.at[0] + (rnd(k, s + 3) - 0.5) * (q.spread ?? 2) + Math.cos(a) * v * d, y, this.at[2] + Math.sin(a) * v * d * 0.5 + (q.vz ?? 0) * d * rnd(k, s + 4));
      this.o.rotation.set(a + d * 7 * (rnd(k, s + 5) - 0.5), d * 9 * rnd(k, s + 6), a); const z = (q.size ?? 0.09) * (0.3 + rnd(k, s + 7) ** 2 * 1.7); this.o.scale.set(on ? z : 0, on ? z * 0.75 : 0, on ? z : 0); this.o.updateMatrix(); this.m.setMatrixAt(k, this.o.matrix);}
    this.m.instanceMatrix.needsUpdate = true;
  }
}

/** Manos abiertas con dedos (para que se vea que van VACÍAS). Úsalo en `front` de la pose. */
export const manos = (open = 1, both = true): Draw => (c, j) => {
  // palma abierta sencilla: contorno único (tinta) y relleno de piel, con dedos cortos y redondeados
  const hand = (h: [number, number], e: [number, number]) => {const a = Math.atan2(h[1] - e[1], h[0] - e[0]); const P: [number, number] = [h[0] + Math.cos(a) * 0.02, h[1] + Math.sin(a) * 0.02];
    const F: [[number, number], [number, number]][] = [-0.62, 0, 0.62].map((d) => [P, [P[0] + Math.cos(a + d * open) * 0.092, P[1] + Math.sin(a + d * open) * 0.092]]); F.push([P, [P[0] + Math.cos(a + 1.6) * 0.072, P[1] + Math.sin(a + 1.6) * 0.072]]);
    for (const [w, col, r] of [[0.058, '#17120f', 0.055], [0.031, '#f4ead8', 0.042]] as const) {for (const f of F) ln(c, f, w, col); c.fillStyle = col; c.beginPath(); c.arc(P[0], P[1], r, 0, 7); c.fill();}};
  hand(j.hF, j.elF); if (both) hand(j.hB, j.elB);
};
/** De rodillas visto de frente: rótulas apoyadas en el suelo por delante de las botas. */
export const rodillas = (k = 1, pants = '#747242'): Draw => (c, j) => {if (k <= 0.05) return; const h = j.hip[1] - 0.05, y = 0.04 + (1 - k) * 0.2;
  // regazo: los muslos bajan juntos hasta las rodillas apoyadas
  for (const [col, g] of [['#17120f', 0.022], [pants, 0]] as const) {c.fillStyle = col; c.beginPath(); c.moveTo(-0.15 - g, h); c.lineTo(0.15 + g, h); c.quadraticCurveTo(0.22 + g, y + 0.2, 0.265 + g, y + 0.07); c.quadraticCurveTo(0.26 + g, y - g, 0.15, y - g); c.quadraticCurveTo(0.05, y - g, 0.0, y + 0.08 - g); c.quadraticCurveTo(-0.05, y - g, -0.15, y - g); c.quadraticCurveTo(-0.26 - g, y - g, -0.265 - g, y + 0.07); c.quadraticCurveTo(-0.22 - g, y + 0.2, -0.15 - g, h); c.closePath(); c.fill();}
  ln(c, [[0, y + 0.08], [0, h - 0.06]], 0.014, 'rgba(20,14,8,.6)'); for (const s of [-1, 1]) {c.fillStyle = 'rgba(255,235,190,.16)'; c.beginPath(); c.ellipse(s * 0.145, y + 0.09, 0.075, 0.045, 0, 0, 7); c.fill();}};
/** De rodillas de frente (como D05): dos muslos separados con contorno, rodilla marcada y botas asomando a los lados. */
export const muslos = (k = 1, pants = '#7d7950'): Draw => (c, j) => {if (k <= 0.05) return; const hx = j.hip[0], y = 0.1 + (1 - k) * 0.2;
  for (const q of [-1, 1]) {const a: [number, number] = [hx + q * 0.07, j.hip[1] - 0.04], b: [number, number] = [hx * 0.6 + q * 0.165, y];
    c.fillStyle = '#3e2d1b'; c.strokeStyle = '#17120f'; c.lineWidth = 0.022; c.beginPath(); c.ellipse(b[0] + q * 0.125, y - 0.05, 0.08, 0.045, 0, 0, 7); c.fill(); c.stroke();
    ln(c, [a, b], 0.175, '#17120f'); ln(c, [a, b], 0.145, pants); ln(c, [[b[0] - q * 0.04, y + 0.015], [b[0], y - 0.008], [b[0] + q * 0.04, y + 0.01]], 0.013, '#4f4c2e');}};
export const dibujos = (...d: (Draw | undefined)[]): Draw => (c, j) => d.forEach((f) => f?.(c, j));
/** Golpe de cámara que se apaga (0..1). */
export const punch = (t: number, t0: number, k = 7) => (t >= t0 ? Math.exp(-(t - t0) * k) : 0);
export const within = clamp;
void cyl;
