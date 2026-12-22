// Auxiliares: rótulos 3D, personajes sobre el barco, pájaros, halos y mapas en relieve con costas reales.
import * as THREE from 'three';
import geo from '../geo.json';
import {clamp, lerp, noise1, rnd, smooth} from '../engine';
import {fbm, mat, normalTex, paint} from '../kit';
import {Stick} from '../stick';
import {V3} from './_canal';

/** Rótulo plano. h = alto del texto en metros. Mira a +z (gíralo con rotation). */
export const label = (text: string, h: number, color = '#fff6e4', o: {font?: string; stroke?: string; unlit?: boolean} = {}) => {
  const f = o.font ?? '850 200px FrauncesV', m = document.createElement('canvas').getContext('2d')!; m.font = f; const w = Math.ceil(m.measureText(text).width) + 60;
  const t = paint(w, 280, (c) => {c.font = f; c.textAlign = 'center'; c.textBaseline = 'middle'; if (o.stroke) {c.strokeStyle = o.stroke; c.lineWidth = 26; c.lineJoin = 'round'; c.strokeText(text, w / 2, 146);} c.fillStyle = color; c.fillText(text, w / 2, 146);});
  const p = {map: t, transparent: true, side: THREE.DoubleSide, depthWrite: false}; const me = new THREE.Mesh(new THREE.PlaneGeometry((h * w) / 200, (h * 280) / 200), o.unlit === false ? new THREE.MeshStandardMaterial({...p, roughness: 0.8}) : new THREE.MeshBasicMaterial({...p, fog: false})); me.renderOrder = 8; return me;
};
/** Coloca un monigote en coordenadas locales del barco. */
export const onShip = (ship: THREE.Object3D, k: Stick, p: V3, cam: THREE.Camera, scale = 0.62) => {ship.updateMatrixWorld(); const v = ship.localToWorld(new THREE.Vector3(...p)); k.at(v.x, v.y, v.z, cam, scale); return v;};

const haloTex = () => paint(256, 256, (c) => {const g = c.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.12, 'rgba(255,255,255,.75)'); g.addColorStop(0.35, 'rgba(255,255,255,.18)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256);});
export const halo = (scene: THREE.Object3D, color: THREE.ColorRepresentation, size: number, k = 1, p: V3 = [0, 0, 0]) => {const s = new THREE.Sprite(new THREE.SpriteMaterial({map: haloTex(), color: new THREE.Color(color).multiplyScalar(k), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true})); s.scale.setScalar(size); s.position.set(...p); scene.add(s); return s;};
export const fill = (scene: THREE.Object3D, from: V3, color: THREE.ColorRepresentation, k: number) => {const l = new THREE.DirectionalLight(color, k); l.position.set(...from); scene.add(l); return l;};
/** Bandada que aletea y cruza. */
export class Birds {
  g: THREE.Group[] = [];
  constructor(scene: THREE.Object3D, n: number, private at: V3, private spread = 8, size = 0.5, color: THREE.ColorRepresentation = '#ffffff') {const m = new THREE.MeshBasicMaterial({color, side: THREE.DoubleSide}); for (let i = 0; i < n; i++) {const b = new THREE.Group(); for (const s of [-1, 1]) {const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, s * size * 0.5, size * 0.04, 0, 0, -size * 0.12, 0], 3)); b.add(new THREE.Mesh(g, m));} scene.add(b); this.g.push(b);}}
  update(t: number, vx = 1.6) {this.g.forEach((b, i) => {const f = Math.sin(t * (7 + rnd(i) * 3) + i * 2) * 0.7; b.children[0].rotation.z = -f; b.children[1].rotation.z = f; b.position.set(this.at[0] + (rnd(i, 1) - 0.5) * this.spread + t * vx * (0.85 + rnd(i, 4) * 0.3), this.at[1] + (rnd(i, 2) - 0.5) * this.spread * 0.4 + Math.sin(t * 1.3 + i) * 0.15, this.at[2] + (rnd(i, 3) - 0.5) * this.spread);});}
}
/** Tubo que se «dibuja»: k 0..1. */
export const drawTube = (pts: V3[], r: number, m: THREE.Material, seg = 160) => {const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, 'catmullrom', 0.25), seg, r, 8), me = new THREE.Mesh(g, m); const n = g.index!.count; me.castShadow = true; return {me, set: (k: number) => {g.setDrawRange(0, Math.floor((n * clamp(k)) / 48) * 48); me.visible = k > 0.002;}, curve: (g.parameters.path as THREE.CatmullRomCurve3)};};

// ---------- mapas ----------
export const GATUN: [number, number][] = [[-79.92, 9.275], [-79.86, 9.255], [-79.83, 9.2], [-79.78, 9.195], [-79.72, 9.17], [-79.67, 9.13], [-79.72, 9.1], [-79.79, 9.115], [-79.84, 9.06], [-79.9, 9.045], [-79.96, 9.08], [-80.03, 9.08], [-80.07, 9.13], [-80.0, 9.17], [-79.98, 9.23]];
/** Relieve con costa real. box = [lon0, lon1, lat0, lat1]; w = ancho en metros. */
export const relief = (scene: THREE.Object3D, key: 'panama' | 'america', b: [number, number, number, number], w: number, o: {hill?: number; lake?: boolean; seg?: number; blur?: number; sea?: string; carve?: [number, number][]} = {}) => {
  const kx = Math.cos((((b[2] + b[3]) / 2) * Math.PI) / 180), d = (w * (b[3] - b[2])) / ((b[1] - b[0]) * kx), N = 768, M = Math.round((N * d) / w);
  const mask = (polys: number[][][], blur: number) => {const c = document.createElement('canvas'); c.width = N; c.height = M; const x = c.getContext('2d', {willReadFrequently: true})!; x.fillStyle = '#000'; x.fillRect(0, 0, N, M); x.filter = `blur(${blur}px)`; x.fillStyle = '#fff'; for (const p of polys) {x.beginPath(); p.forEach(([lo, la], i) => {const X = ((lo - b[0]) / (b[1] - b[0])) * N, Y = ((b[3] - la) / (b[3] - b[2])) * M; if (i) x.lineTo(X, Y); else x.moveTo(X, Y);}); x.closePath(); x.fill();} const D = x.getImageData(0, 0, N, M).data; return (u: number, v: number) => {const px = clamp(u * N - 0.5, 0, N - 1.01), py = clamp(v * M - 0.5, 0, M - 1.01), i = Math.floor(px), j = Math.floor(py), f = px - i, g = py - j, at = (a: number, q: number) => D[(q * N + a) * 4] / 255; return lerp(lerp(at(i, j), at(i + 1, j), f), lerp(at(i, j + 1), at(i + 1, j + 1), f), g);};};
  const land = mask(geo[key] as number[][][], o.blur ?? 2), inner = mask(geo[key] as number[][][], 26), lk = o.lake ? mask([GATUN], 2.5) : () => 0;
  const seg = o.seg ?? 260, g = new THREE.PlaneGeometry(w, d, seg, Math.round((seg * d) / w)); g.rotateX(-Math.PI / 2); const P = g.attributes.position as THREE.BufferAttribute, col = new Float32Array(P.count * 3), c = new THREE.Color(), A = new THREE.Color('#4f9a3a'), B = new THREE.Color('#9ccb55'), Sd = new THREE.Color('#f0dca4'), Dk = new THREE.Color('#2f7236');
  const cv = (o.carve ?? []).map(([lo, la]) => [((lo - b[0]) / (b[1] - b[0]) - 0.5) * w, -((la - b[2]) / (b[3] - b[2]) - 0.5) * d]); const near = (x: number, z: number) => {let m = 9; for (let i = 1; i < cv.length; i++) {const [ax, az] = cv[i - 1], [bx, bz] = cv[i], k = clamp(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)); m = Math.min(m, Math.hypot(x - lerp(ax, bx, k), z - lerp(az, bz, k)));} return m;};
  for (let i = 0; i < P.count; i++) {const x = P.getX(i), z = P.getZ(i), u = x / w + 0.5, v = z / d + 0.5, l = land(u, v), q = lk(u, v), n = fbm(x * 0.55 + 20, z * 0.55 + 20, 5, 5); const k = smooth(clamp((l - 0.35) / 0.3)); const hgt = k * (0.32 + smooth(clamp((inner(u, v) - 0.45) * 2)) * Math.max(0, n - 0.3) * (o.hill ?? 2.4) * (cv.length ? smooth(clamp((near(x, z) - 0.35) / 1.6)) : 1)) - (1 - k) * 0.6; const y = lerp(hgt, -0.1, smooth(clamp((q - 0.25) / 0.45))); P.setY(i, y); c.copy(B).lerp(A, clamp(n * 2 - 0.4)).lerp(Dk, clamp((n - 0.55) * 3)); if (l < 0.72 || (q > 0.12 && q < 0.6)) c.lerp(Sd, 0.8); col.set([c.r, c.g, c.b], i * 3);}
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat('#fff', 0.9, {vertexColors: true, normalMap: normalTex('tela', 22, 1.4)})); m.castShadow = m.receiveShadow = true; scene.add(m);
  const n = normalTex('agua', 1, 4); n.repeat.set(w / 3, d / 3); const sea = new THREE.Mesh(new THREE.PlaneGeometry(w * 4, d * 4).rotateX(-Math.PI / 2), mat(o.sea ?? '#137ea6', 0.2, {normalMap: n, normalScale: new THREE.Vector2(0.3, 0.3)})); n.repeat.multiplyScalar(4); sea.position.y = 0.08; sea.receiveShadow = true; scene.add(sea);
  return {d, at: (lon: number, lat: number, y = 0.2): V3 => [((lon - b[0]) / (b[1] - b[0]) - 0.5) * w, y, -((lat - b[2]) / (b[3] - b[2]) - 0.5) * d], update: (t: number) => n.offset.set(t * 0.02, t * 0.03), land: m};
};
export {noise1};
