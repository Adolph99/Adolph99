// Costa compartida del lote A: acantilado con hierba (y≈9, z>0), playa (z −12…−45), mar (z<−45), obstáculos, lanchas, flota y soldados lejanos.
import * as THREE from 'three';
import {clamp, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {Foam, Puffs, Sea, Wheat, balloon, fbm, grimeTex, hedgehog, landingCraft, mat, normalTex, ship, stake, wire} from '../kit';
import {Stick, rifle, run} from '../stick';

export const Y0 = 9;
/** Altura del terreno. */
export const hAt = (x: number, z: number) => {
  const top = Y0 + (fbm(x * 0.09 + 3, z * 0.09, 2, 4) - 0.5) * 1.6 * clamp((Math.abs(x) - 3) / 6 + (z - 4) / 8);
  const zz = z + (fbm(x * 0.07, 0.5, 7, 3) - 0.5) * 9 * clamp((Math.abs(x) - 5) / 8);
  if (zz >= -1.6) return top;
  if (zz > -13) {const k = smooth(clamp((-1.6 - zz) / 11.4)); return lerp(top, 0.95, k) + (fbm(x * 0.35, z * 0.35, 9, 4) - 0.5) * 2.2 * Math.sin(Math.PI * k);}
  if (zz > -48) return lerp(0.95, -0.25, (-13 - zz) / 35) + (fbm(x * 0.3, z * 0.3, 12, 3) - 0.5) * 0.18;
  return lerp(-0.25, -2.5, clamp((-48 - zz) / 30));
};

export type CoastOpt = {ships?: number; men?: number; obstacles?: number; grass?: number; craft?: number; balloons?: number; seaColor?: string; far?: number};
export const makeCoast = (scene: THREE.Object3D, o: CoastOpt = {}) => {
  const root = new THREE.Group(); scene.add(root);
  const g = new THREE.PlaneGeometry(220, 120, 170, 150); g.rotateX(-Math.PI / 2); g.translate(0, 0, -20);
  const P = g.attributes.position as THREE.BufferAttribute, col = new Float32Array(P.count * 3), c = new THREE.Color();
  const grass = new THREE.Color('#59642f'), dry = new THREE.Color('#8c7d44'), rock = new THREE.Color('#70675a'), sand = new THREE.Color('#a68f69'), wet = new THREE.Color('#665a48'), earth = new THREE.Color('#6b543a');
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), z = P.getZ(i), y = hAt(x, z); P.setY(i, y); const n = fbm(x * 0.22, z * 0.22, 4, 4), n2 = fbm(x * 0.9, z * 0.9, 6, 3);
    if (y > 2.2) {c.copy(grass).lerp(dry, clamp(n * 3 - 1.1)); const steep = Math.abs(hAt(x, z + 0.6) - hAt(x, z - 0.6)) / 1.2; c.lerp(n2 > 0.5 ? rock : earth, clamp((steep - 0.75) * 2.2) * clamp(n2 * 3 - 0.8)); c.multiplyScalar(0.75 + n2 * 0.5);}
    else {c.copy(wet).lerp(sand, clamp((y - 0.05) * 2.6)).lerp(dry, clamp((y - 1.3) * 1.4) * 0.8); c.multiplyScalar(0.84 + n * 0.32);}
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  const nm = normalTex('arena', 1, 2), gm = grimeTex('arena', 1, 0.66); nm.repeat.set(40, 22); gm.repeat.set(40, 22);
  const land = new THREE.Mesh(g, new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.93, normalMap: nm, map: gm})); land.receiveShadow = true; root.add(land);
  // rocas del acantilado y de su pie
  const rg = new THREE.IcosahedronGeometry(1, 1), RP = rg.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < RP.count; i++) {const v = new THREE.Vector3().fromBufferAttribute(RP, i), k = 0.7 + fbm(v.x * 2 + 3, v.y * 2 + v.z * 2 + 3, 3, 3) * 0.65; RP.setXYZ(i, v.x * k, v.y * k, v.z * k);} rg.computeVertexNormals();
  const rocks = new THREE.InstancedMesh(rg, mat('#7a6f60', 0.95, {normalMap: normalTex('cemento', 2, 4), map: grimeTex('cemento', 2, 0.55), flatShading: true}), 240), ro = new THREE.Object3D();
  for (let i = 0; i < 240; i++) {let x = (rnd(i, 91) - 0.5) * 150; const z = -3 - rnd(i, 92) ** 0.8 * 11; if (Math.abs(x) < 7 && z > -8) x += x < 0 ? -8 : 8; const k = 0.25 + rnd(i, 93) ** 3 * 1.7; ro.position.set(x, hAt(x, z) - k * 0.25, z); ro.rotation.set(rnd(i, 94) * 6, rnd(i, 95) * 6, rnd(i, 96) * 6); ro.scale.set(k, k * 0.65, k * 0.8); ro.updateMatrix(); rocks.setMatrixAt(i, ro.matrix);}
  rocks.castShadow = rocks.receiveShadow = true; root.add(rocks);
  const sea = new Sea(root, 1300, 600, [0, 0, -343], 0.34, o.seaColor ?? '#2b4a55', 110, 0.24), foam = new Foam(root, 160, -43.5, 0.05, 4, 4);
  // obstáculos
  const iron = mat('#463830', 0.6, {metalness: 0.55});
  for (let i = 0; i < (o.obstacles ?? 46); i++) {
    const x = (rnd(i, 31) - 0.5) * (i < 24 ? 36 : 90), z = -15 - rnd(i, 32) * 30;
    const h = i % 3 === 2 ? stake(1.1) : hedgehog(1.15, iron); h.position.set(x, hAt(x, z) - 0.12, z); h.rotation.y = rnd(i, 33) * 6; root.add(h);
  }
  for (let i = 0; i < 6; i++) {const w = wire(11, 0.4); const x = -30 + i * 12 + rnd(i, 5) * 2; w.position.set(x, hAt(x, -13.5) - 0.05, -13.5 - rnd(i, 6)); root.add(w);}
  // hierba del alto
  const gh = (x: number, z: number) => hAt(x, z) - 0.05;
  const tufts = o.grass ?? 2600;
  const wheat = tufts ? new Wheat(root, tufts, [-26, -7], [26, 16], gh, '#94a04e', (x, z) => Math.abs(x) < 3.6 && z > -2.2 && z < 5, 3, 0.42) : null;
  // lanchas
  const craft = Array.from({length: o.craft ?? 9}, (_, i) => {const b = landingCraft(); root.add(b); const x = (i - ((o.craft ?? 9) - 1) / 2) * 9 + (rnd(i, 41) - 0.5) * 5; return {b, x, z: -49 - rnd(i, 42) * 26, i};});
  // flota
  const nS = o.ships ?? 14; const fleet = new THREE.Group(); root.add(fleet);
  const shipProto = [ship('destructor', '#4d5a63'), ship('transporte', '#55616a')];
  for (let i = 0; i < nS; i++) {const s = shipProto[i % 3 === 1 ? 1 : 0].clone(); const row = Math.floor(i / 7), col = i % 7; s.position.set((col - 3) * (26 + row * 9) + (rnd(i, 51) - 0.5) * 16 + (row % 2) * 13, -1.5, -112 - row * 40 - rnd(i, 52) * 24); s.rotation.y = (rnd(i, 53) - 0.5) * 1.1; s.scale.setScalar(0.5 + rnd(i, 54) * 0.22); s.traverse((m) => {m.castShadow = false;}); fleet.add(s);}
  const blProto = balloon('#7f898f');
  for (let i = 0; i < (o.balloons ?? 7); i++) {const b = blProto.clone(); b.position.set((i - 3) * 26 + (rnd(i, 61) - 0.5) * 18, rnd(i, 62) * 12 - 8, -130 - rnd(i, 63) * 110); b.scale.setScalar(0.8); b.traverse((m) => {m.castShadow = false;}); root.add(b);}
  // soldados lejanos (vivos, avanzando entre los obstáculos)
  const men = Array.from({length: o.men ?? 14}, (_, i) => {const k = new Stick(i % 5 === 4 ? 'silva' : 'yanqui', i + 3, {ppm: 90, box: [-0.9, -0.1, 1.1, 2.05], glow: 0.14}); k.mesh.castShadow = i < 8; root.add(k.mesh); return {k, x: (rnd(i, 71) - 0.5) * (i < 9 ? 18 : 46), z: -20 - rnd(i, 72) * 22, v: 0.9 + rnd(i, 73) * 1.4, face: (i % 2 ? 1 : -1) as 1 | -1, i};});
  return {
    root, sea, fleet, men,
    update(t: number, cam: THREE.Camera, wind = 1) {
      sea.update(t); foam.update(t); wheat?.update(t, wind);
      for (const q of craft) {const y = sea.h(q.x, q.z, t); q.b.position.set(q.x, y - 0.4, q.z); q.b.rotation.set(Math.sin(t * 1.3 + q.i) * 0.035, Math.sin(q.i * 7) * 0.18, Math.sin(t * 1.1 + q.i) * 0.04); (q.b.userData.ramp as THREE.Group).rotation.x = 1.7;}
      for (const m of men) {const d = (t * m.v + m.i * 3.7) % 9, x = m.x + (d - 4.5) * 0.55 * m.face, z = m.z + d * 0.5; const p = run(t * m.v * 2.6 + m.i, t + m.i); m.k.set({...p, face: m.face, front: rifle(), hF: [0.12, 1.0], hB: [0.46, 1.12]}, t).at(x, hAt(x, z), z, cam, 1.3);}
      void ramp; void easeOut;
    },
  };
};
/** Niebla rasante / bancos: usa un Puffs propio. */
export const seaFog = (p: Puffs, t: number, i0: number, n: number, color: string, a: number, box: {x: number; z0: number; z1: number; y: number; size: number}) => {
  for (let k = 0; k < n; k++) {const u = ((rnd(k, 81) + t * 0.006 * (0.5 + rnd(k, 82))) % 1 + 1) % 1; p.set(i0 + k, {p: [(u - 0.5) * box.x, box.y + rnd(k, 83) * 1.6, lerp(box.z0, box.z1, rnd(k, 84))], s: box.size * (0.6 + rnd(k, 85) * 0.9), a: a * Math.sin(Math.PI * u), rot: rnd(k, 86) * 6 + t * 0.03, sy: 0.45, c: color});}
};

/** Búnker de hormigón con perfil achaflanado y tronera oscura mirando a −z. Unos 6×3×4 m. */
export const pillbox = () => {
  const g = new THREE.Group();
  const m = mat('#98958a', 0.95, {map: grimeTex('cemento', 1, 0.6), normalMap: normalTex('cemento', 1, 2), flatShading: true}); m.map!.repeat.set(0.35, 0.35); m.normalMap!.repeat.set(0.35, 0.35);
  const slab = (pts: [number, number][], w: number, x: number) => {const s = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b))); const e = new THREE.ExtrudeGeometry(s, {depth: w, bevelEnabled: true, bevelSize: 0.14, bevelThickness: 0.14, bevelSegments: 2}); e.rotateY(-Math.PI / 2); e.translate(x + w / 2, 0, 0); const me = new THREE.Mesh(e, m); me.castShadow = me.receiveShadow = true; return me;};
  g.add(slab([[-2.4, 0], [2, 0], [2, 1.2], [-1.9, 1.2]], 6, 0), slab([[-1.9, 1.2], [1.8, 1.2], [1.8, 1.9], [-1.5, 1.9]], 1.6, -2.2), slab([[-1.9, 1.2], [1.8, 1.2], [1.8, 1.9], [-1.5, 1.9]], 1.6, 2.2), slab([[-2.3, 1.9], [2.1, 1.9], [1.4, 2.8], [-1.4, 2.8]], 6.2, 0));
  const dark = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.75, 1), mat('#07070a', 1)); dark.position.set(0, 1.55, -0.6); g.add(dark);
  return g;
};
