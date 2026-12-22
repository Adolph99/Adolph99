// Auxiliares del lote B: láminas 2D propias, aldeanos, halos, pájaros, motas y poses de frente.
import * as THREE from 'three';
import {noise1, rnd} from '../engine';
import {Puffs, paint} from '../kit';
import {Pose, stand} from '../stick';

export const INK = '#17120f', SKIN = '#f4ead8';
type C = CanvasRenderingContext2D;
export const ln = (c: C, p: [number, number][], w: number, col: string) => {c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = col; c.lineWidth = w; c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();};
export const limb = (c: C, p: [number, number][], w: number, col: string) => {ln(c, p, w + 0.03, INK); ln(c, p, w, col);};
export const dot = (c: C, x: number, y: number, rx: number, ry: number, col: string, stroke = 0.022, rot = 0) => {c.fillStyle = col; c.beginPath(); c.ellipse(x, y, rx, ry, rot, 0, 7); c.fill(); if (stroke) {c.strokeStyle = INK; c.lineWidth = stroke; c.stroke();}};
export const poly = (c: C, p: [number, number][], col: string, stroke = 0.022) => {c.fillStyle = col; c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.closePath(); c.fill(); if (stroke) {c.strokeStyle = INK; c.lineWidth = stroke; c.stroke();}};

/** Lámina 2D propia (en metros, y hacia arriba), iluminada como los monigotes. */
export class Card {
  mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshStandardMaterial>; private cv: HTMLCanvasElement; private tex: THREE.CanvasTexture;
  constructor(private box: [number, number, number, number], private draw: (c: C, t: number) => void, private ppm = 300, glow = 0.22) {
    const w = box[2] - box[0], h = box[3] - box[1]; this.cv = document.createElement('canvas'); this.cv.width = Math.round(w * ppm); this.cv.height = Math.round(h * ppm);
    this.tex = new THREE.CanvasTexture(this.cv); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    const g = new THREE.PlaneGeometry(w, h); g.translate((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 0);
    this.mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: this.tex, alphaTest: 0.45, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.95, emissive: '#ffffff', emissiveMap: this.tex, emissiveIntensity: glow})); this.mesh.castShadow = true;
  }
  set(t: number) {const c = this.cv.getContext('2d')!; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.cv.width, this.cv.height); c.setTransform(this.ppm, 0, 0, -this.ppm, -this.box[0] * this.ppm, this.box[3] * this.ppm); this.draw(c, t); this.tex.needsUpdate = true; return this;}
  at(x: number, y: number, z: number, cam?: THREE.Camera) {this.mesh.position.set(x, y, z); if (cam) this.mesh.rotation.y = Math.atan2(cam.position.x - x, cam.position.z - z); return this;}
}

/** Padre o madre campesinos, de frente. wave = 0..1 (saluda), arms = 0..1 (abre/levanta los dos brazos). */
export const aldeano = (kind: 'padre' | 'madre', o: {old?: boolean; wave?: (t: number) => number; arms?: (t: number) => number} = {}) => (c: C, t: number) => {
  const w = o.wave?.(t) ?? 0, a = o.arms?.(t) ?? 0, m = kind === 'madre', br = Math.sin(t * 2.3 + (m ? 1 : 0)) * 0.008, sway = noise1(t * 0.7, m ? 5 : 9) * 0.02;
  const hair = o.old ? '#e8e4dc' : m ? '#8a5a2e' : '#6a4a2a', sh = 1.3 + br, coat = m ? '#4f6f8f' : '#8d9465';
  const arm = (s: number, raise: number, wav: number) => {
    const rest: [number, number] = [s * 0.27 + sway, 0.82], up: [number, number] = [s * (0.46 + Math.sin(t * 8 + s) * 0.04 * wav), 1.66 + br + Math.sin(t * 2.2) * 0.02];
    const open: [number, number] = [s * 0.52, 1.56 + Math.sin(t * 3.1 + s) * 0.03]; const k = Math.max(raise, wav);
    const h: [number, number] = [rest[0] + ((wav > raise ? up[0] : open[0]) - rest[0]) * k + (wav > raise ? Math.sin(t * 9) * 0.1 * wav : 0), rest[1] + ((wav > raise ? up[1] : open[1]) - rest[1]) * k];
    const el: [number, number] = [s * (0.27 + k * 0.1) + sway, 1.04 + k * 0.17];
    limb(c, [[s * 0.11 + sway, sh - 0.03], el, h], 0.07, coat); dot(c, h[0], h[1], 0.042, 0.042, SKIN, 0.016);
  };
  if (!m) {for (const s of [-1, 1]) {limb(c, [[s * 0.07 + sway, 0.82], [s * 0.11, 0.43], [s * 0.13, 0.05]], 0.085, '#4e3d2c'); dot(c, s * 0.15, 0.035, 0.1, 0.045, '#33241a');}}
  else {for (const s of [-1, 1]) dot(c, s * 0.11, 0.035, 0.085, 0.04, '#33241a');}
  if (m) {poly(c, [[-0.13 + sway, sh + 0.04], [0.13 + sway, sh + 0.04], [0.16 + sway, 0.95], [0.34, 0.08], [0, 0.05], [-0.34, 0.08], [-0.16 + sway, 0.95]], coat); poly(c, [[-0.11 + sway, 1.02], [0.11 + sway, 1.02], [0.2, 0.3], [-0.2, 0.3]], '#efe8d8', 0.012); ln(c, [[-0.16 + sway, 1.02], [0.16 + sway, 1.02]], 0.04, '#d8cfba');}
  else {poly(c, [[-0.17 + sway, sh + 0.04], [0.17 + sway, sh + 0.04], [0.15 + sway, 0.78], [-0.15 + sway, 0.78]], coat); poly(c, [[-0.17 + sway, sh + 0.02], [-0.04 + sway, 1.2], [-0.05 + sway, 0.8], [-0.15 + sway, 0.8]], '#5a3d28', 0.012); poly(c, [[0.17 + sway, sh + 0.02], [0.04 + sway, 1.2], [0.05 + sway, 0.8], [0.15 + sway, 0.8]], '#5a3d28', 0.012); ln(c, [[-0.15 + sway, 0.82], [0.15 + sway, 0.82]], 0.035, '#2e2116');}
  arm(-1, a, 0); arm(1, a, w);
  const hx = sway * 1.4, hy = 1.56 + br, tilt = noise1(t * 0.6, m ? 2 : 4) * 0.08;
  limb(c, [[sway, sh], [hx, hy - 0.1]], 0.05, SKIN);
  c.save(); c.translate(hx, hy); c.rotate(tilt);
  if (m) dot(c, 0, 0.02, 0.215, 0.215, hair);
  dot(c, 0, 0, 0.18, 0.19, SKIN);
  const blink = (t + (m ? 1.1 : 2.3)) % 3.1 < 0.12 ? 0.15 : 1;
  for (const s of [-1, 1]) {dot(c, s * 0.062, 0.0, 0.019, 0.029 * blink, INK, 0); ln(c, [[s * 0.03, 0.062 + a * 0.02], [s * 0.095, 0.06]], 0.014, o.old ? '#8f8a82' : INK); dot(c, s * 0.11, -0.05, 0.03, 0.02, 'rgba(210,110,80,.35)', 0);}
  if (a > 0.5) dot(c, 0, -0.082, 0.032, 0.028, '#3a1713', 0.012); else {c.strokeStyle = INK; c.lineWidth = 0.015; c.beginPath(); c.arc(0, -0.045, 0.055, Math.PI * 1.22, Math.PI * 1.78); c.stroke();}
  if (!m) ln(c, [[-0.065, -0.055], [0, -0.042], [0.065, -0.055]], 0.028, hair);
  if (m) {poly(c, [[-0.19, 0.06], [-0.13, 0.2], [0, 0.235], [0.13, 0.2], [0.19, 0.06], [0.09, 0.13], [-0.09, 0.13]], '#c8503c', 0.016);}
  else {dot(c, 0, 0.14, 0.31, 0.055, '#d8b45a'); poly(c, [[-0.16, 0.15], [-0.12, 0.31], [0.12, 0.31], [0.16, 0.15]], '#e2c272', 0.018); ln(c, [[-0.15, 0.18], [0.15, 0.18]], 0.04, '#8a3f2a');}
  c.restore();
};

/** Caminar de frente (hacia la cámara). ph en ciclos. */
export const frontWalk = (t: number, ph: number, k = 1): Pose => {const a = Math.sin(ph * 2 * Math.PI) * k; return {...stand(t), turn: 0.08, lean: 0.02, hip: [a * 0.025, 0.838 + Math.abs(Math.cos(ph * 2 * Math.PI)) * 0.02 * k], fF: [0.13, Math.max(0, a) * 0.13], fB: [-0.13, Math.max(0, -a) * 0.13], hF: [0.25 + a * 0.04, 0.84 + Math.max(0, -a) * 0.14], hB: [-0.25 + a * 0.04, 0.84 + Math.max(0, a) * 0.14]};};

const haloTex = () => paint(256, 256, (c) => {const g = c.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.12, 'rgba(255,255,255,.75)'); g.addColorStop(0.35, 'rgba(255,255,255,.18)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256);});
/** Halo aditivo (faros, llamas, sol). */
export const halo = (scene: THREE.Object3D, color: THREE.ColorRepresentation, size: number, k = 1, p: [number, number, number] = [0, 0, 0]) => {const s = new THREE.Sprite(new THREE.SpriteMaterial({map: haloTex(), color: new THREE.Color(color).multiplyScalar(k), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true})); s.scale.setScalar(size); s.position.set(...p); scene.add(s); return s;};

/** Luz de relleno sin sombras. */
export const fill = (scene: THREE.Object3D, from: [number, number, number], color: THREE.ColorRepresentation, k: number) => {const l = new THREE.DirectionalLight(color, k); l.position.set(...from); scene.add(l); return l;};

/** Bandada: siluetas en V que aletean y cruzan. */
export class Birds {
  g: THREE.Group[] = [];
  constructor(scene: THREE.Object3D, private n: number, private at: [number, number, number], private spread = 8, size = 0.5, color: THREE.ColorRepresentation = '#2a2018') {
    const m = new THREE.MeshBasicMaterial({color, side: THREE.DoubleSide, fog: true});
    for (let i = 0; i < n; i++) {const b = new THREE.Group(); for (const s of [-1, 1]) {const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, s * size * 0.5, size * 0.04, 0, 0, -size * 0.12, 0], 3)); b.add(new THREE.Mesh(geo, m));} scene.add(b); this.g.push(b);}
  }
  update(t: number, vx = 0.9, t0 = 0) {this.g.forEach((b, i) => {const f = Math.sin(t * (7 + rnd(i) * 3) + i * 2) * 0.7; b.children[0].rotation.z = -f; b.children[1].rotation.z = f; b.position.set(this.at[0] + (rnd(i, 1) - 0.5) * this.spread + (t - t0) * vx * (0.85 + rnd(i, 4) * 0.3), this.at[1] + (rnd(i, 2) - 0.5) * this.spread * 0.35 + Math.sin(t * 1.3 + i) * 0.15, this.at[2] + (rnd(i, 3) - 0.5) * this.spread);});}
}

/** Motas de polvo/polen flotando en una caja (usa Puffs aditivo). */
export const motes = (p: Puffs, t: number, from: [number, number, number], to: [number, number, number], color: THREE.ColorRepresentation, a = 0.7, size = 0.035) => {for (let i = 0; i < p.n; i++) {const u = (k: number) => rnd(i, k); const x = from[0] + u(1) * (to[0] - from[0]) + noise1(t * 0.35 + i, 2) * 0.5 + Math.sin(t * 0.3 + i) * 0.1; const h = to[1] - from[1]; const y = from[1] + ((((u(2) * h + t * (u(4) - 0.35) * 0.18) % h) + h) % h); const z = from[2] + u(3) * (to[2] - from[2]) + noise1(t * 0.3 + i, 7) * 0.3; p.set(i, {p: [x, y, z], s: size * (0.5 + u(5) * 1.3), a: a * (0.55 + 0.45 * Math.sin(t * 2 + i * 3)), c: color, e: 2});}};
