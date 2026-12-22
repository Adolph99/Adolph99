// Monigote 2D articulado (cinemática inversa) pintado en un canvas y colocado como lámina dentro de la escena 3D: recibe luz, niebla, sombras y AO.
import * as THREE from 'three';
import {clamp, lerp, noise1, smooth} from './engine';

export type V2 = [number, number];
export type Outfit = 'viajero' | 'nino' | 'maestra' | 'granjero' | 'soldado' | 'abrigo' | 'anciano' | 'silva' | 'yanqui' | 'cura' | 'curaAnciano' | 'teniente' | 'compa';
export type Mood = 'neutral' | 'serio' | 'triste' | 'miedo' | 'dolor' | 'foco' | 'sonrisa' | 'cerrado' | 'asombro' | 'llanto';
/** Medidas en metros, mirando a la derecha (+x), origen entre los pies. Talla ≈1,8 m. */
export type Pose = {
  face: 1 | -1; hip: V2; lean: number; // lean>0 = tronco hacia delante (rad)
  head: number; turn: number; // inclinación de cabeza (rad) y giro del rostro −1..1 (1 = perfil hacia delante, 0 = de frente)
  hF: V2; hB: V2; fF: V2; fB: V2; // manos y pies (F = delante/cercano, B = detrás), absolutos
  mood: Mood; look: V2; talk: number; // mirada −1..1
  helmet: boolean; roll: number; // roll = giro de TODO el cuerpo alrededor de la cadera (caer, tumbarse)
  mid?: Draw; front?: Draw; // utilería detrás / delante del brazo cercano
};
export type Joints = {hF: V2; hB: V2; neck: V2; headC: V2; hip: V2; sh: V2; elF: V2; elB: V2; fF: V2; fB: V2};
export type Draw = (c: CanvasRenderingContext2D, j: Joints) => void;
const INK = '#17120f', SKIN = '#f4ead8';
type Fit = {coat: string; dark: string; pants: string; boots: string; hair: string | null; scarf?: string; helmet?: 'de' | 'us'; hat?: 'paja' | 'boina'; skirt: number; collar?: boolean; cross?: boolean; belt?: string; susp?: boolean; curls?: boolean; old?: boolean; bag?: boolean};
const RED = '#cf3f2b';
export const FITS: Record<Outfit, Fit> = {
  viajero: {coat: '#ffc928', dark: '#d98f12', pants: '#2c4a63', boots: '#e8503a', hair: '#3a2418', scarf: '#e8503a', skirt: 0.16},
  nino: {coat: '#ffc928', dark: '#d98f12', pants: '#2c4a63', boots: '#e8503a', hair: '#3a2418', skirt: 0.02},
  maestra: {coat: '#2f8f8a', dark: '#1d5f66', pants: '#24384a', boots: '#1d1814', hair: '#7a3b22', skirt: 0.42},
  granjero: {coat: '#e4d3ac', dark: '#b79f70', pants: '#5c4630', boots: '#3a2a1c', hair: '#e2b04a', scarf: RED, skirt: 0.02, susp: true},
  soldado: {coat: '#6f7a63', dark: '#4c5545', pants: '#4b5347', boots: '#1d1814', hair: '#e2b04a', scarf: RED, helmet: 'de', skirt: 0.2, belt: '#241d17'},
  abrigo: {coat: '#6b5540', dark: '#463627', pants: '#3b3630', boots: '#1d1814', hair: '#e2b04a', scarf: RED, skirt: 0.34},
  anciano: {coat: '#7a4f3a', dark: '#523324', pants: '#4a4640', boots: '#241b15', hair: '#eeeae2', scarf: RED, skirt: 0.12, old: true},
  silva: {coat: '#8a7f52', dark: '#5f5736', pants: '#6f6742', boots: '#4a3522', hair: '#2a1a12', helmet: 'us', skirt: 0.1, belt: '#c2b27a', cross: true, curls: true, bag: true},
  yanqui: {coat: '#7d7550', dark: '#575136', pants: '#686141', boots: '#46331f', hair: '#4a3020', helmet: 'us', skirt: 0.1, belt: '#c2b27a', bag: true},
  cura: {coat: '#221f24', dark: '#0f0d11', pants: '#1a171c', boots: '#0d0b0d', hair: '#2a1a12', skirt: 0.6, collar: true, cross: true, curls: true},
  curaAnciano: {coat: '#2b2830', dark: '#151318', pants: '#201d24', boots: '#0d0b0d', hair: '#cfcac4', skirt: 0.2, collar: true, cross: true, curls: true, old: true},
  teniente: {coat: '#7b8570', dark: '#545d4c', pants: '#4f584b', boots: '#1d1814', hair: '#4a3626', hat: 'boina', skirt: 0.24, belt: '#3a2a1c'},
  compa: {coat: '#69735d', dark: '#495142', pants: '#495145', boots: '#1d1814', hair: '#5a4632', helmet: 'de', skirt: 0.2, belt: '#241d17'},
};
const TH = 0.43, SHN = 0.43, UA = 0.29, FA = 0.29, TOR = 0.54, HR = 0.205;
export const HIP = 0.84;

// ---------- poses de base (combínalas con {...stand(t), mood:'miedo'}) ----------
export const stand = (t: number, s = 0): Pose => {
  const b = Math.sin(t * 2.1 + s) * 0.008, w = noise1(t * 0.5, s) * 0.02;
  return {face: 1, hip: [w, HIP - 0.012 + b * 0.5], lean: 0.02 + w * 0.5, head: noise1(t * 0.6, s + 3) * 0.05, turn: 0.5, hF: [0.13 + w, 0.8 + b], hB: [-0.14 + w, 0.8 + b], fF: [0.12, 0], fB: [-0.11, 0], mood: 'neutral', look: [0, 0], talk: 0, helmet: true, roll: 0};
};
const foot = (ph: number, S: number, lift: number, duty: number): V2 => {const u = ((ph % 1) + 1) % 1; if (u < duty) return [lerp(S / 2, -S / 2, u / duty), 0]; const k = (u - duty) / (1 - duty); return [lerp(-S / 2, S / 2, smooth(k)), Math.sin(Math.PI * k) * lift];};
/** Caminar. d = metros recorridos (haz avanzar el monigote la MISMA distancia y los pies no patinan). */
export const walk = (d: number, t = d, stride = 0.62): Pose => {
  const ph = (d * 0.62) / stride, a = Math.sin(ph * 2 * Math.PI);
  return {...stand(t), hip: [0, HIP - 0.035 + Math.abs(Math.cos(ph * 2 * Math.PI)) * 0.03], lean: 0.07, fF: foot(ph, stride, 0.12, 0.62), fB: foot(ph + 0.5, stride, 0.12, 0.62), hF: [-a * 0.24 + 0.05, 0.84 + Math.abs(a) * 0.05], hB: [a * 0.24 + 0.05, 0.84 + Math.abs(a) * 0.05], turn: 0.8};
};
export const run = (d: number, t = d, stride = 1.05): Pose => {
  const ph = (d * 0.42) / stride, a = Math.sin(ph * 2 * Math.PI), y = Math.abs(Math.sin(ph * 2 * Math.PI + 0.6)) * 0.07;
  return {...stand(t), hip: [0, HIP - 0.08 + y], lean: 0.32, head: -0.12, fF: foot(ph, stride, 0.34, 0.42), fB: foot(ph + 0.5, stride, 0.34, 0.42), hF: [0.2 - a * 0.34, 1.05 - a * 0.14], hB: [0.2 + a * 0.34, 1.05 + a * 0.14], turn: 0.9, mood: 'miedo'};
};
/** Sentado; seat = altura del asiento. */
export const sit = (t: number, seat = 0.46): Pose => ({...stand(t), hip: [-0.05, seat + 0.06], lean: 0.06 + Math.sin(t * 1.9) * 0.008, fF: [0.44, 0], fB: [0.36, 0], hF: [0.34, seat + 0.24], hB: [0.3, seat + 0.24]});
/** Rodilla en tierra apuntando con arma larga (usa front: rifle()). recoil 0..1 */
export const kneel = (t: number, recoil = 0): Pose => ({...stand(t), hip: [-0.06 - recoil * 0.03, 0.47], lean: 0.14 - recoil * 0.07, head: 0.12, fF: [0.3, 0], fB: [-0.42, 0.02], hF: [0.2 - recoil * 0.05, 0.93], hB: [0.52 - recoil * 0.05, 0.95], turn: 0.85, mood: 'foco'});
/** De pie tras un parapeto manejando la ametralladora: manos en la culata (la MG es un objeto 3D aparte). */
export const gunner = (t: number, fire = 0): Pose => {const j = fire * Math.sin(t * 95) * 0.014; return {...stand(t), hip: [-0.1, HIP - 0.06], lean: 0.24 + j, head: 0.06 + j, fF: [0.22, 0], fB: [-0.34, 0], hF: [0.32 + j, 1.24], hB: [0.4 + j, 1.18], turn: 0.85, mood: 'foco'};};
export const mix = (a: Pose, b: Pose, k: number): Pose => {const l = (p: V2, q: V2): V2 => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)]; const m = k < 0.5 ? a : b; return {...m, hip: l(a.hip, b.hip), lean: lerp(a.lean, b.lean, k), head: lerp(a.head, b.head, k), turn: lerp(a.turn, b.turn, k), hF: l(a.hF, b.hF), hB: l(a.hB, b.hB), fF: l(a.fF, b.fF), fB: l(a.fB, b.fB), look: l(a.look, b.look), roll: lerp(a.roll, b.roll, k)};};

// ---------- utilería ----------
const ln = (c: CanvasRenderingContext2D, p: V2[], w: number, col: string) => {c.strokeStyle = col; c.lineWidth = w; c.beginPath(); p.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke();};
/** Dibuja en un marco local: origen en la mano cercana, eje x hacia la otra mano. */
const alongHands = (c: CanvasRenderingContext2D, j: Joints, f: () => void) => {c.save(); c.translate(j.hF[0], j.hF[1]); c.rotate(Math.atan2(j.hB[1] - j.hF[1], j.hB[0] - j.hF[0])); f(); c.restore();};
export const rifle = (): Draw => (c, j) => alongHands(c, j, () => {ln(c, [[-0.34, -0.05], [-0.08, 0.0], [0.42, 0.035]], 0.075, INK); ln(c, [[-0.33, -0.05], [-0.08, 0.0], [0.42, 0.035]], 0.045, '#7a4d2b'); ln(c, [[0, 0.045], [0.78, 0.06]], 0.028, '#2b2b2e'); ln(c, [[0.02, 0.05], [0.02, -0.05]], 0.02, INK);});
export const suitcase = (): Draw => (c, j) => {const [x, y] = j.hF; c.fillStyle = INK; c.fillRect(x - 0.21, y - 0.38, 0.42, 0.32); c.fillStyle = '#8a5a35'; c.fillRect(x - 0.19, y - 0.36, 0.38, 0.28); c.fillStyle = '#5a3820'; c.fillRect(x - 0.12, y - 0.36, 0.04, 0.28); c.fillRect(x + 0.08, y - 0.36, 0.04, 0.28); ln(c, [[x - 0.07, y - 0.07], [x - 0.05, y], [x + 0.05, y], [x + 0.07, y - 0.07]], 0.025, INK);};
export const cane = (): Draw => (c, j) => ln(c, [[j.hF[0] - 0.09, j.hF[1] - 0.02], [j.hF[0] - 0.05, j.hF[1] + 0.03], [j.hF[0] + 0.02, j.hF[1] + 0.02], [j.hF[0] + 0.07, 0.01]], 0.032, '#3b2415');
export const letter = (): Draw => (c, j) => {c.save(); c.translate(j.hF[0] + 0.1, j.hF[1] + 0.09); c.rotate(0.15); c.fillStyle = INK; c.fillRect(-0.145, -0.095, 0.29, 0.19); c.fillStyle = '#fbf3df'; c.fillRect(-0.13, -0.08, 0.26, 0.16); ln(c, [[-0.13, 0.08], [0, -0.01], [0.13, 0.08]], 0.01, '#b9a988'); c.fillStyle = RED; c.fillRect(0.07, -0.065, 0.045, 0.05); c.restore();};
export const scythe = (): Draw => (c, j) => alongHands(c, j, () => {ln(c, [[-0.5, 0], [0.95, 0]], 0.045, INK); ln(c, [[-0.5, 0], [0.95, 0]], 0.028, '#9a6b3c'); c.fillStyle = '#c9d0d4'; c.strokeStyle = INK; c.lineWidth = 0.014; c.beginPath(); c.moveTo(0.95, 0.02); c.quadraticCurveTo(0.9, -0.42, 0.35, -0.62); c.quadraticCurveTo(0.78, -0.36, 0.84, 0); c.closePath(); c.fill(); c.stroke();});
export const pen = (): Draw => (c, j) => ln(c, [[j.hF[0] + 0.05, j.hF[1] - 0.05], [j.hF[0] - 0.05, j.hF[1] + 0.12]], 0.018, '#1b2b55');

// ---------- dibujo ----------
const ik = (a: V2, b: V2, l1: number, l2: number, dir: number): V2 => {const dx = b[0] - a[0], dy = b[1] - a[1]; const d = clamp(Math.hypot(dx, dy), 0.01, l1 + l2 - 0.002); const k = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); const A = Math.atan2(dy, dx) + dir * k; return [a[0] + Math.cos(A) * l1, a[1] + Math.sin(A) * l1];};
const reach = (a: V2, b: V2, L: number): V2 => {const d = Math.hypot(b[0] - a[0], b[1] - a[1]); return d <= L ? b : [a[0] + ((b[0] - a[0]) * L) / d, a[1] + ((b[1] - a[1]) * L) / d];};
const drawHelmet = (c: CanvasRenderingContext2D, k: 'de' | 'us') => {
  c.lineJoin = 'round'; c.strokeStyle = INK; c.lineWidth = 0.022; const g = c.createLinearGradient(-0.1, 0.27, 0.1, 0); const [a, b] = k === 'de' ? ['#7d8670', '#3e463a'] : ['#8d8558', '#4d4830']; g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.beginPath();
  if (k === 'de') {c.moveTo(-0.265, -0.05); c.quadraticCurveTo(-0.235, 0.02, -0.225, 0.08); c.bezierCurveTo(-0.2, 0.3, 0.19, 0.31, 0.215, 0.09); c.quadraticCurveTo(0.24, 0.07, 0.285, 0.05); c.quadraticCurveTo(0.2, 0.03, 0.1, 0.03); c.quadraticCurveTo(0.03, -0.09, -0.12, -0.09); c.quadraticCurveTo(-0.2, -0.085, -0.265, -0.05);}
  else {c.moveTo(-0.245, 0.02); c.bezierCurveTo(-0.24, 0.32, 0.23, 0.32, 0.24, 0.04); c.quadraticCurveTo(0.27, 0.03, 0.28, 0.01); c.quadraticCurveTo(0.02, 0.06, -0.245, 0.02);}
  c.closePath(); c.fill(); c.stroke();
  if (k === 'us') {c.save(); c.clip(); c.strokeStyle = 'rgba(30,26,12,.45)'; c.lineWidth = 0.007; for (let i = -9; i < 10; i++) {c.beginPath(); c.moveTo(i * 0.05, 0); c.lineTo(i * 0.05 + 0.2, 0.3); c.moveTo(i * 0.05, 0); c.lineTo(i * 0.05 - 0.2, 0.3); c.stroke();} c.restore(); ln(c, [[-0.2, 0], [-0.15, -0.16]], 0.012, INK);}
};
const drawFace = (c: CanvasRenderingContext2D, p: Pose, t: number, seed: number, old: boolean) => {
  const f = p.turn * 0.085, bl = noise1(Math.floor(t * 30) * 0 + 0, 0) * 0, cyc = (t + seed * 1.7) % 3.4; const blink = cyc < 0.13 ? Math.abs(cyc / 0.065 - 1) : 1; void bl;
  const m = p.mood, closed = m === 'cerrado'; const open = closed ? 0 : blink * (m === 'asombro' || m === 'miedo' ? 1.35 : m === 'foco' ? 0.65 : m === 'dolor' ? 0.6 : m === 'triste' || m === 'llanto' ? 0.8 : 1);
  const ey = 0.005, sx = 0.072 * (1 - Math.abs(p.turn) * 0.25);
  for (const s of [-1, 1]) {
    const x = f + s * sx;
    if (open < 0.2) {c.strokeStyle = INK; c.lineWidth = 0.014; c.beginPath(); c.arc(x, ey + 0.012, 0.026, Math.PI * 1.15, Math.PI * 1.85); c.stroke();}
    else {c.fillStyle = INK; c.beginPath(); c.ellipse(x + p.look[0] * 0.016, ey + p.look[1] * 0.014, 0.021, 0.034 * open, 0, 0, 7); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(x + p.look[0] * 0.016 + 0.007, ey + p.look[1] * 0.014 + 0.012 * open, 0.0065, 0, 7); c.fill();}
    const by = ey + 0.068, tl = {neutral: 0, serio: -0.012, triste: 0.022, miedo: 0.026, dolor: 0.03, foco: -0.022, sonrisa: 0.004, cerrado: 0.008, asombro: 0.012, llanto: 0.028}[m], up = m === 'asombro' || m === 'miedo' ? 0.022 : m === 'foco' ? -0.014 : m === 'dolor' ? -0.006 : 0;
    ln(c, [[x - s * 0.03, by + up + tl], [x + s * 0.032, by + up - tl]], 0.017, old ? '#8f8a82' : INK);
  }
  c.strokeStyle = INK; c.lineWidth = 0.015; const mx = f * 1.1, my = -0.088; c.beginPath();
  if (p.talk > 0.05) {c.fillStyle = '#3a1713'; c.ellipse(mx, my, 0.028, 0.008 + p.talk * 0.024, 0, 0, 7); c.fill();}
  else if (m === 'sonrisa') c.arc(mx, my + 0.035, 0.055, Math.PI * 1.2, Math.PI * 1.8);
  else if (m === 'triste' || m === 'llanto') c.arc(mx, my - 0.05, 0.05, Math.PI * 0.25, Math.PI * 0.75);
  else if (m === 'miedo' || m === 'asombro') c.ellipse(mx, my, 0.018, 0.024, 0, 0, 7);
  else if (m === 'dolor') {c.moveTo(mx - 0.045, my); c.lineTo(mx - 0.015, my + 0.014); c.lineTo(mx + 0.015, my - 0.01); c.lineTo(mx + 0.045, my + 0.008);}
  else {c.moveTo(mx - 0.032, my); c.lineTo(mx + 0.032, my + (m === 'serio' || m === 'foco' ? -0.004 : 0.004));}
  c.stroke();
  if (old) {c.strokeStyle = 'rgba(60,40,25,.45)'; c.lineWidth = 0.007; for (const s of [-1, 1]) {c.beginPath(); c.moveTo(f + s * 0.05, -0.05); c.quadraticCurveTo(f + s * 0.072, -0.075, f + s * 0.066, -0.11); c.moveTo(f + s * 0.115, 0.012); c.lineTo(f + s * 0.14, 0.026); c.moveTo(f + s * 0.115, 0.0); c.lineTo(f + s * 0.142, -0.004); c.stroke();}}
  if (m === 'llanto') {const k = (t * 0.55) % 1; c.fillStyle = '#9fd4f5'; c.beginPath(); c.ellipse(f + sx, -0.04 - k * 0.12, 0.011, 0.019, 0, 0, 7); c.fill();}
};
const drawFigure = (c: CanvasRenderingContext2D, o: Outfit, p: Pose, t: number, seed: number) => {
  const F = FITS[o]; c.lineCap = 'round'; c.lineJoin = 'round';
  c.save(); if (p.roll) {c.translate(p.hip[0], p.hip[1]); c.rotate(-p.roll); c.translate(-p.hip[0], -p.hip[1]);}
  const old = !!F.old, ln0 = p.lean + (old ? 0.13 : 0); const up: V2 = [Math.sin(ln0), Math.cos(ln0)], hip = p.hip;
  const neck: V2 = [hip[0] + up[0] * TOR, hip[1] + up[1] * TOR], sh: V2 = [neck[0] - up[0] * 0.07, neck[1] - up[1] * 0.07];
  const headC: V2 = [neck[0] + Math.sin(ln0 * 0.5 + p.head) * 0.2 + (old ? 0.05 : 0), neck[1] + 0.21];
  const hF = reach(sh, p.hF, UA + FA), hB = reach(sh, p.hB, UA + FA), fF = reach(hip, p.fF, TH + SHN), fB = reach(hip, p.fB, TH + SHN);
  const elF = ik(sh, hF, UA, FA, -1), elB = ik(sh, hB, UA, FA, -1), kF = ik(hip, fF, TH, SHN, 1), kB = ik(hip, fB, TH, SHN, 1);
  const J: Joints = {hF, hB, neck, headC, hip, sh, elF, elB, fF, fB};
  const limb = (a: V2, m: V2, b: V2, w: number, col: string, dk: boolean) => {ln(c, [a, m, b], w + 0.03, INK); ln(c, [a, m, b], w, col); if (dk) ln(c, [a, m, b], w, 'rgba(0,0,0,.32)');};
  const hand = (h: V2, dk: boolean) => {c.fillStyle = INK; c.beginPath(); c.arc(h[0], h[1], 0.048, 0, 7); c.fill(); c.fillStyle = dk ? '#c9bda8' : SKIN; c.beginPath(); c.arc(h[0], h[1], 0.034, 0, 7); c.fill();};
  const boot = (f: V2, k: V2, dk: boolean) => {const a = Math.atan2(f[1] - k[1], f[0] - k[0]) + Math.PI / 2; c.save(); c.translate(f[0], f[1]); c.rotate(a * 0.55); c.fillStyle = INK; c.beginPath(); c.ellipse(0.045, 0.04, 0.105, 0.05, 0, 0, 7); c.fill(); c.fillStyle = dk ? INK : F.boots; c.beginPath(); c.ellipse(0.045, 0.045, 0.085, 0.034, 0, 0, 7); c.fill(); c.restore(); ln(c, [[lerp(k[0], f[0], 0.55), lerp(k[1], f[1], 0.55)], [f[0], f[1] + 0.04]], 0.085, dk ? INK : F.boots);};
  limb(sh, elB, hB, 0.06, F.coat, true); hand(hB, true);
  limb(hip, kB, fB, 0.075, F.pants, true); boot(fB, kB, true); limb(hip, kF, fF, 0.075, F.pants, false); boot(fF, kF, false);
  // tronco y faldón
  const n: V2 = [up[1], -up[0]]; const at = (a: number, s: number): V2 => [hip[0] + up[0] * a + n[0] * s, hip[1] + up[1] * a + n[1] * s];
  const sw = Math.sin(t * 2.3 + seed) * 0.012 + (fF[0] + fB[0]) * 0.05; const q = (v: V2) => [v[0], v[1]] as const;
  const g = c.createLinearGradient(...q(at(0.3, -0.16)), ...q(at(0.3, 0.17))); g.addColorStop(0, F.dark); g.addColorStop(0.65, F.coat); g.addColorStop(1, F.coat);
  if (F.bag) {const [x, y] = at(0.33, -0.2); c.save(); c.translate(x, y); c.rotate(-ln0); c.fillStyle = INK; c.fillRect(-0.13, -0.18, 0.22, 0.36); c.fillStyle = '#9a8d5e'; c.fillRect(-0.112, -0.162, 0.184, 0.324); ln(c, [[-0.112, 0.05], [0.07, 0.05]], 0.012, '#5f5736'); c.restore();}
  c.beginPath(); const a1 = at(TOR - 0.01, -0.09), a2 = at(TOR - 0.1, -0.15), a3 = at(0.05, -0.13), a4: V2 = [hip[0] - 0.15 - F.skirt * 0.16 - sw, hip[1] - F.skirt], a5: V2 = [hip[0] + 0.15 + F.skirt * 0.16 - sw, hip[1] - F.skirt], a6 = at(0.05, 0.13), a7 = at(TOR - 0.1, 0.15), a8 = at(TOR - 0.01, 0.08);
  c.moveTo(...q(a1)); c.quadraticCurveTo(...q(a2), ...q(a3)); c.lineTo(...q(a4)); c.quadraticCurveTo(hip[0], hip[1] - F.skirt - 0.03, ...q(a5)); c.lineTo(...q(a6)); c.quadraticCurveTo(...q(a7), ...q(a8)); c.closePath();
  c.fillStyle = g; c.fill(); c.strokeStyle = INK; c.lineWidth = 0.022; c.stroke();
  if (F.belt) ln(c, [at(0.07, -0.125), at(0.07, 0.125)], 0.042, F.belt);
  if (F.susp) {ln(c, [at(0.02, 0.09), at(TOR - 0.05, 0.06)], 0.026, '#6b4526'); ln(c, [at(0.02, -0.07), at(TOR - 0.05, -0.05)], 0.026, '#6b4526');}
  else for (let i = 0; i < 3; i++) {const [x, y] = at(0.17 + i * 0.11, 0.05); c.fillStyle = 'rgba(0,0,0,.45)'; c.beginPath(); c.arc(x, y, 0.01, 0, 7); c.fill();}
  if (F.cross) {const [x, y] = at(0.27, 0.06); ln(c, [at(TOR - 0.06, 0), [x, y + 0.05]], 0.007, '#e8cf7a'); ln(c, [[x, y + 0.05], [x, y - 0.05]], 0.018, '#f0d37a'); ln(c, [[x - 0.028, y + 0.02], [x + 0.028, y + 0.02]], 0.018, '#f0d37a');}
  p.mid?.(c, J);
  // cabeza
  ln(c, [at(TOR - 0.04, 0), headC], 0.07, INK); ln(c, [at(TOR - 0.04, 0), headC], 0.045, SKIN);
  if (F.collar) {ln(c, [at(TOR + 0.01, -0.06), at(TOR + 0.01, 0.06)], 0.06, INK); ln(c, [at(TOR + 0.012, 0.01), at(TOR + 0.012, 0.055)], 0.04, '#fff');}
  if (F.scarf) {c.fillStyle = INK; const [x, y] = at(TOR + 0.005, 0.01); c.beginPath(); c.ellipse(x, y, 0.115, 0.058, -ln0, 0, 7); c.fill(); c.fillStyle = F.scarf; c.beginPath(); c.ellipse(x, y, 0.1, 0.043, -ln0, 0, 7); c.fill(); const w = Math.sin(t * 3.4 + seed) * 0.03; c.fillStyle = F.scarf; c.strokeStyle = INK; c.lineWidth = 0.012; for (const k of [0, 1]) {c.beginPath(); c.moveTo(x - 0.07, y); c.quadraticCurveTo(x - 0.15, y - 0.02 + w, x - 0.2 + k * 0.05, y - 0.07 - k * 0.06 + w * 1.6); c.quadraticCurveTo(x - 0.13, y - 0.08 - k * 0.03 + w, x - 0.05, y - 0.03); c.closePath(); c.fill(); c.stroke();}}
  c.save(); c.translate(headC[0], headC[1]); c.rotate(-(ln0 * 0.35 + p.head));
  c.fillStyle = SKIN; c.strokeStyle = INK; c.lineWidth = 0.024; c.beginPath(); c.ellipse(0, 0, HR * 0.95, HR, 0, 0, 7); c.fill(); c.stroke();
  const sg = c.createRadialGradient(0.06, 0.07, 0.05, 0, 0, HR); sg.addColorStop(0, 'rgba(120,80,50,0)'); sg.addColorStop(1, 'rgba(120,80,50,.28)'); c.fillStyle = sg; c.beginPath(); c.ellipse(0, 0, HR * 0.94, HR * 0.98, 0, 0, 7); c.fill();
  drawFace(c, p, t, seed, old);
  const hel = !!F.helmet && p.helmet;
  if (F.hair) {c.fillStyle = F.hair; c.strokeStyle = INK; c.lineWidth = 0.014;
    if (hel) {if (F.scarf) {c.beginPath(); c.moveTo(0.02, 0.06); c.quadraticCurveTo(0.09, -0.005 + 0.03, 0.15, 0.045); c.quadraticCurveTo(0.12, 0.09, 0.03, 0.09); c.closePath(); c.fill(); c.stroke();}}
    else if (F.curls) {// masa de rizos cortos: contorno único y volutas suaves dentro
      const B: [number, number, number][] = []; const n = 11; for (let i = 0; i < n; i++) {const a = 0.12 + (i / (n - 1)) * 2.95; B.push([Math.cos(a) * 0.178, 0.035 + Math.sin(a) * 0.158, 0.04 + 0.012 * Math.sin(i * 2.3)]);} for (let i = 0; i < 7; i++) {const a = 0.5 + (i / 6) * 2.1; B.push([Math.cos(a) * 0.125, 0.06 + Math.sin(a) * 0.115, 0.045]);}
      const hc = c.fillStyle; c.fillStyle = INK; for (const [x, y, r] of B) {c.beginPath(); c.arc(x, y, r + 0.011, 0, 7); c.fill();} c.fillStyle = hc; for (const [x, y, r] of B) {c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();}
      c.strokeStyle = old ? 'rgba(90,84,78,.5)' : 'rgba(255,220,180,.2)'; c.lineWidth = 0.008; for (const [x, y, r] of B) {c.beginPath(); c.arc(x, y, r * 0.55, 0.6, 3.6); c.stroke();}}
    else {c.beginPath(); c.moveTo(-0.205, -0.01); c.bezierCurveTo(-0.25, 0.2, -0.08, 0.265, 0.03, 0.235); c.bezierCurveTo(0.1, 0.28, 0.22, 0.2, 0.2, 0.07); c.quadraticCurveTo(0.16, 0.13, 0.1, 0.115); c.quadraticCurveTo(0.09, 0.15, 0.03, 0.115); c.quadraticCurveTo(-0.08, 0.15, -0.15, 0.09); c.quadraticCurveTo(-0.165, 0.04, -0.205, -0.01); c.closePath(); c.fill(); c.stroke();}}
  if (hel) drawHelmet(c, F.helmet!);
  if (F.hat === 'boina') {c.fillStyle = '#4e5746'; c.strokeStyle = INK; c.lineWidth = 0.02; c.beginPath(); c.moveTo(-0.22, 0.09); c.quadraticCurveTo(-0.27, 0.25, -0.05, 0.27); c.quadraticCurveTo(0.2, 0.31, 0.24, 0.19); c.lineTo(0.2, 0.09); c.closePath(); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.moveTo(0.02, 0.1); c.quadraticCurveTo(0.2, 0.12, 0.3, 0.05); c.quadraticCurveTo(0.15, 0.055, 0.02, 0.065); c.closePath(); c.fill();}
  c.restore();
  limb(sh, elF, hF, 0.062, F.coat, false); p.front?.(c, J); hand(hF, false);
  c.restore();
};

export type Rim = {color: string; side: 1 | -1; k: number}; // contraluz en un borde (side en pantalla: 1 = derecha)
/** Lámina con el monigote. `box` = región en metros [x0,y0,x1,y1]; `ppm` = píxeles por metro (sube en primeros planos: 420 normal, 800–1100 cara). */
export class Stick {
  mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshStandardMaterial>; private c: HTMLCanvasElement; private k: HTMLCanvasElement; private tex: THREE.CanvasTexture; rim: Rim | null = null;
  constructor(public outfit: Outfit, public seed = 0, {ppm = 420, box = [-1.05, -0.12, 1.25, 2.05] as [number, number, number, number], glow = 0.22} = {}) {
    const w = box[2] - box[0], h = box[3] - box[1]; this.box = box; this.ppm = ppm; this.c = document.createElement('canvas'); this.c.width = Math.round(w * ppm); this.c.height = Math.round(h * ppm); this.k = document.createElement('canvas'); this.k.width = this.c.width; this.k.height = this.c.height;
    this.tex = new THREE.CanvasTexture(this.c); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    const geo = new THREE.PlaneGeometry(w, h); geo.translate((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 0);
    // glow = luz propia mínima para que nunca se pierda en negro
    this.mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({map: this.tex, alphaTest: 0.45, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.95, emissive: '#ffffff', emissiveMap: this.tex, emissiveIntensity: glow}));
    this.mesh.castShadow = true;
  }
  private box: [number, number, number, number]; private ppm: number;
  /** Repinta con la pose. Llama en cada update. */
  set(p: Pose, t: number) {
    const x = this.c.getContext('2d')!; const S = this.ppm; x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, this.c.width, this.c.height);
    x.setTransform(S * p.face, 0, 0, -S, -this.box[0] * S, this.box[3] * S); drawFigure(x, this.outfit, p, t, this.seed);
    if (this.rim) {const o = this.rim, y = this.k.getContext('2d')!; y.setTransform(1, 0, 0, 1, 0, 0); y.globalCompositeOperation = 'source-over'; y.clearRect(0, 0, this.k.width, this.k.height); y.drawImage(this.c, 0, 0); y.globalCompositeOperation = 'source-in'; y.fillStyle = o.color; y.fillRect(0, 0, this.k.width, this.k.height); y.globalCompositeOperation = 'destination-out'; y.drawImage(this.c, -o.side * S * 0.022, S * 0.014); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-atop'; x.globalAlpha = o.k; x.drawImage(this.k, 0, 0); x.globalAlpha = 1;}
    this.tex.needsUpdate = true; return this;
  }
  /** Coloca los pies en (x,y,z) y gira la lámina hacia la cámara. */
  at(x: number, y: number, z: number, cam?: THREE.Camera, scale = 1) {this.mesh.position.set(x, y, z); this.mesh.scale.setScalar(scale); if (cam) this.mesh.rotation.y = Math.atan2(cam.position.x - x, cam.position.z - z); return this;}
}
/** Casco suelto como lámina (para la escena del casco). */
export const helmetTexture = (k: 'de' | 'us', px = 900) => {const c = document.createElement('canvas'); c.width = c.height = px; const x = c.getContext('2d')!; x.setTransform(px / 0.7, 0, 0, -px / 0.7, px / 2, px * 0.62); x.lineCap = 'round'; drawHelmet(x, k); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;};
