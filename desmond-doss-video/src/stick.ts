// Monigote 2D articulado (cinemática inversa) pintado en un canvas y colocado como lámina dentro de la escena 3D: recibe luz, niebla, sombras y AO.
import * as THREE from 'three';
import {clamp, lerp, noise1, smooth} from './engine';

export type V2 = [number, number];
export type Outfit = 'doss' | 'dossCampo' | 'dossGala' | 'yanqui' | 'recluta' | 'burlon' | 'capitan' | 'capitanOficina' | 'sargento' | 'presidente';
/** Vista del cuerpo. 'tres' = tres cuartos; 'perfil' = lateral (un ojo, nariz); 'frente' y 'espalda' = cuerpo simétrico: F es el lado derecho de la PANTALLA y B el izquierdo (pon manos/pies con x>0 y x<0). Sin indicar: perfil si turn ≥ 0.78, si no tres cuartos. */
export type View = 'tres' | 'perfil' | 'frente' | 'espalda';
export type Mood = 'neutral' | 'serio' | 'triste' | 'miedo' | 'dolor' | 'foco' | 'sonrisa' | 'cerrado' | 'asombro' | 'llanto';
/** Medidas en metros, mirando a la derecha (+x), origen entre los pies. Talla ≈1,8 m. */
export type Pose = {
  face: 1 | -1; hip: V2; lean: number; // lean>0 = tronco hacia delante (rad)
  head: number; turn: number; // inclinación de cabeza (rad) y giro del rostro −1..1 (1 = perfil hacia delante, 0 = de frente)
  hF: V2; hB: V2; fF: V2; fB: V2; // manos y pies (F = delante/cercano, B = detrás), absolutos
  mood: Mood; look: V2; talk: number; // mirada −1..1
  helmet: boolean; roll: number; // roll = giro de TODO el cuerpo alrededor de la cadera (caer, tumbarse)
  medal?: number; view?: View; sx?: number; /* sx = estrechamiento horizontal para girar */ mid?: Draw; front?: Draw; // utilería detrás / delante del brazo cercano
};
export type Joints = {hF: V2; hB: V2; neck: V2; headC: V2; hip: V2; sh: V2; elF: V2; elB: V2; fF: V2; fB: V2};
export type Draw = (c: CanvasRenderingContext2D, j: Joints) => void;
const INK = '#17120f', SKIN = '#f4ead8';
type Fit = {coat: string; dark: string; pants: string; boots: string; hair: string | null; scarf?: string; helmet?: 'de' | 'us'; hat?: 'paja' | 'boina' | 'cuartel' | 'campana'; skirt: number; collar?: boolean; cross?: boolean; belt?: string; susp?: boolean; curls?: boolean; old?: boolean; bag?: boolean; medic?: boolean; arm?: string; band?: boolean; mus?: boolean; glasses?: boolean; bars?: boolean; tie?: string; under?: boolean; hue?: string};
const RED = '#cf3f2b';
export const FITS: Record<Outfit, Fit> = {
  // Protagonista: siempre bolsa de sanitario con cruz roja, brazalete y mechón castaño claro. NUNCA lleva arma.
  doss: {coat: '#8b8a55', dark: '#5d5c36', pants: '#747242', boots: '#4a3522', hair: '#6b3f1e', helmet: 'us', skirt: 0.1, belt: '#c9b985', medic: true, band: true},
  dossCampo: {coat: '#a39f6e', dark: '#77744a', pants: '#8a8558', boots: '#4a3522', hair: '#6b3f1e', skirt: 0.06, belt: '#6b5a34'},
  dossGala: {coat: '#6d6238', dark: '#463e22', pants: '#8a7b52', boots: '#2a1c12', hair: '#6b3f1e', hat: 'cuartel', skirt: 0.06, belt: '#3b3018', tie: '#b5a676'},
  yanqui: {coat: '#6f6c45', dark: '#4b492d', pants: '#5f5c39', boots: '#3e2d1b', hair: '#4a3020', helmet: 'us', skirt: 0.1, belt: '#b5a672', bag: true},
  recluta: {coat: '#8f8b5e', dark: '#66633f', pants: '#7a764d', boots: '#3e2d1b', hair: '#3a2618', skirt: 0.06, belt: '#6b5a34'},
  burlon: {coat: '#e6e0cf', dark: '#b8b09a', pants: '#7a764d', boots: '#3e2d1b', hair: '#dcb45c', skirt: 0.0, belt: '#6b5a34', under: true},
  capitan: {coat: '#66683f', dark: '#434529', pants: '#575a37', boots: '#3e2d1b', hair: '#2a1a12', helmet: 'us', skirt: 0.1, belt: '#3a2a1c', mus: true, bars: true},
  capitanOficina: {coat: '#8f7d4c', dark: '#64562f', pants: '#8a7b52', boots: '#2a1c12', hair: '#2a1a12', skirt: 0.06, belt: '#3b3018', mus: true, tie: '#5d5230', bars: true},
  sargento: {coat: '#8f8b5e', dark: '#66633f', pants: '#7a764d', boots: '#3e2d1b', hair: '#5a4632', hat: 'campana', skirt: 0.06, belt: '#4a3a1c'},
  presidente: {coat: '#3a4152', dark: '#232836', pants: '#333949', boots: '#0d0b0d', hair: '#c9c7c2', skirt: 0.14, tie: '#8c2f2f', glasses: true},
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
/** Tumbado. back=true boca arriba (cabeza hacia −x), false boca abajo (cabeza hacia +x). El origen queda bajo la cadera. Manos/pies en coordenadas de pie (antes del giro). */
export const lie = (t: number, back = true, s = 0): Pose => {const b = Math.sin(t * 2.2 + s) * 0.012; return {...stand(t, s), hip: [0, 0.17], lean: 0, roll: back ? -1.45 : 1.42, fF: [0.1, -0.66], fB: [-0.06, -0.64], hF: [back ? 0.2 : 0.3, 0.55 + b], hB: [back ? 0.16 : 0.34, 0.42 + b], turn: back ? 0.15 : 0.7, mood: 'dolor', helmet: true};};
/** Arrastra a alguien andando hacia ATRÁS: mira a +x (hacia el herido) y retrocede hacia −x. d = metros retrocedidos; las manos agarran en (0.42, 0.55). */
export const drag = (d: number, t = d): Pose => {const ph = -d * 0.95, k = Math.sin(d * 0.95 * 4 * Math.PI); return {...stand(t), hip: [-0.2, 0.66 + k * 0.02], lean: 0.34 - k * 0.07, head: 0.05, fF: foot(ph, 0.42, 0.08, 0.6), fB: foot(ph + 0.5, 0.42, 0.08, 0.6), hF: [0.44 + k * 0.02, 0.52], hB: [0.5 + k * 0.02, 0.56], turn: 0.75, mood: 'dolor'};};
/** El herido arrastrado de los hombros: boca arriba, cabeza hacia −x (junto a las manos de drag), talones por el suelo. Ponlo ≈0.95 m a la derecha de quien arrastra. */
export const dragged = (t: number, s = 0): Pose => {const w = Math.sin(t * 6 + s) * 0.03; return {...lie(t, true, s), hip: [0, 0.2], roll: -1.12 + w * 0.4, fF: [0.2, -0.58 + w], fB: [0.12, -0.6 - w], hF: [0.24, 0.46], hB: [0.12, 0.5]};};
/** Cuerpo a tierra reptando hacia +x. d = metros avanzados. */
export const crawl = (d: number, t = d): Pose => {const a = Math.sin(d * 2 * Math.PI * 1.4); return {...lie(t, false), hip: [0, 0.17 + Math.abs(a) * 0.015], roll: 1.36, fF: [0.16 + a * 0.16, -0.5 + Math.max(0, a) * 0.16], fB: [-0.02 - a * 0.14, -0.52 + Math.max(0, -a) * 0.16], hF: [0.18, 0.78 + a * 0.2], hB: [0.18, 0.78 - a * 0.2], head: -0.55, turn: 0.8, mood: 'dolor'};};
/** De rodillas, sentado sobre los talones, manos juntas ante el pecho. */
export const pray = (t: number): Pose => {const b = Math.sin(t * 1.8) * 0.008; return {...stand(t), hip: [-0.08, 0.42 + b], lean: 0.1, head: 0.3, fF: [-0.44, 0.03], fB: [-0.5, 0.03], hF: [0.25, 0.83 + b], hB: [0.27, 0.84 + b], turn: 0.7, mood: 'cerrado', look: [0, -0.4]};};
/** Arrodillado atendiendo a alguien tumbado a su derecha: manos trabajando a la altura (0.42, 0.34). */
export const treat = (t: number): Pose => ({...stand(t), hip: [-0.1, 0.45], lean: 0.42 + Math.sin(t * 2) * 0.02, head: 0.12, fF: [0.26, 0], fB: [-0.5, 0.03], hF: [0.44 + Math.sin(t * 7) * 0.035, 0.38 + Math.cos(t * 5) * 0.03], hB: [0.5 + Math.cos(t * 6) * 0.03, 0.36 + Math.sin(t * 8) * 0.025], turn: 0.7, mood: 'foco'});
/** Trepar por la red (de perfil, pared a +x). d = metros subidos: sube la lámina lo mismo. */
export const climb = (d: number, t = d): Pose => {const u = (k: number) => {const p = ((d / 0.7 + k) % 1 + 1) % 1; return p < 0.62 ? lerp(0.175, -0.175, p / 0.62) : lerp(-0.175, 0.175, smooth((p - 0.62) / 0.38));}; return {...stand(t), hip: [-0.12, 0.84], lean: 0.16, head: -0.3, fF: [0.26, 0.27 + u(0)], fB: [0.26, 0.3 + u(0.5)], hF: [0.34, 1.62 + u(0.5)], hB: [0.34, 1.66 + u(0)], turn: 0.75, look: [0.2, 0.8], mood: 'foco'};};
/** Sentado en el borde frenando la cuerda con los pies apoyados: echa el cuerpo atrás. pull = fase de la cuerda (m). Manos en (0.42, 0.62). */
export const belay = (t: number, pull = 0): Pose => {const a = Math.sin(pull * 5); return {...stand(t), hip: [-0.22, 0.2], lean: -0.3 + a * 0.05, head: 0.1, fF: [0.5, 0.14], fB: [0.54, 0.2], hF: [0.3 + a * 0.09, 0.6], hB: [0.38 - a * 0.09, 0.62], turn: 0.7, mood: 'dolor'};};
/** De frente a cámara, quieto y respirando. */
export const front = (t: number, s = 0): Pose => {const p = stand(t, s), b = Math.sin(t * 2.1 + s) * 0.01; return {...p, view: 'frente', turn: 0, lean: noise1(t * 0.5, s) * 0.02, hF: [0.27, 0.8 + b], hB: [-0.27, 0.8 + b], fF: [0.13, 0], fB: [-0.13, 0]};};
export const back = (t: number, s = 0): Pose => ({...front(t, s), view: 'espalda'});
/** Caminar (k≈0.12) o correr (k≈0.3) hacia la cámara; o alejarse con view:'espalda'. d = metros recorridos en profundidad. */
export const frontGo = (d: number, t = d, k = 0.12): Pose => {const f = k > 0.2 ? 0.95 : 1.24, ph = (d / f) * 2 * Math.PI, a = Math.sin(ph), run = k > 0.2; return {...front(t), hip: [a * 0.025, HIP - 0.03 + Math.abs(Math.cos(ph)) * (run ? 0.06 : 0.025)], lean: a * 0.03, fF: [0.11, Math.max(0, a) * k * 1.3], fB: [-0.11, Math.max(0, -a) * k * 1.3], hF: run ? [0.3 - Math.max(0, -a) * 0.14, 1.02 + Math.max(0, -a) * 0.26 - Math.max(0, a) * 0.12] : [0.26 + a * 0.03, 0.82 + Math.max(0, -a) * 0.12], hB: run ? [-0.3 + Math.max(0, a) * 0.14, 1.02 + Math.max(0, a) * 0.26 - Math.max(0, -a) * 0.12] : [-0.26 + a * 0.03, 0.82 + Math.max(0, a) * 0.12], mood: run ? 'foco' : 'neutral'};};
/** Rezar de rodillas visto de frente. */
export const prayFront = (t: number): Pose => {const b = Math.sin(t * 1.8) * 0.008; return {...front(t), hip: [0, 0.42 + b], head: 0, fF: [0.17, 0.02], fB: [-0.17, 0.02], hF: [0.03, 0.86 + b], hB: [-0.03, 0.86 + b], mood: 'cerrado', look: [0, -0.4]};};
/** Giro del cuerpo entre dos vistas (p. ej. de perfil a frente): k 0..1. La lámina se estrecha a mitad y cambia de vista ahí. */
export const girar = (a: Pose, b: Pose, k: number): Pose => k <= 0 ? a : k >= 1 ? b : k < 0.5 ? {...a, sx: lerp(1, 0.5, smooth(k * 2))} : {...b, sx: lerp(0.5, 1, smooth(k * 2 - 1))};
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

/** Biblia pequeña abierta/cerrada en la mano cercana. */
export const bible = (open = false): Draw => (c, j) => {c.save(); c.translate(j.hF[0] + 0.05, j.hF[1] + 0.06); c.rotate(0.2); if (open) {c.fillStyle = INK; c.fillRect(-0.15, -0.1, 0.3, 0.19); c.fillStyle = '#f7ecd2'; c.fillRect(-0.135, -0.085, 0.13, 0.16); c.fillRect(0.005, -0.085, 0.13, 0.16); for (let i = 0; i < 5; i++) {ln(c, [[-0.12, 0.05 - i * 0.027], [-0.025, 0.05 - i * 0.027]], 0.005, '#8d7c5e'); ln(c, [[0.025, 0.05 - i * 0.027], [0.12, 0.05 - i * 0.027]], 0.005, '#8d7c5e');}} else {c.fillStyle = INK; c.fillRect(-0.085, -0.11, 0.17, 0.22); c.fillStyle = '#5a2a1c'; c.fillRect(-0.07, -0.095, 0.14, 0.19); ln(c, [[0, -0.04], [0, 0.055]], 0.014, '#e8cf7a'); ln(c, [[-0.028, 0.022], [0.028, 0.022]], 0.014, '#e8cf7a');} c.restore();};
/** Rollo de venda blanco en la mano cercana con un cabo suelto hasta la otra. */
export const bandage = (): Draw => (c, j) => {ln(c, [j.hF, [(j.hF[0] + j.hB[0]) / 2, Math.min(j.hF[1], j.hB[1]) - 0.05], j.hB], 0.05, INK); ln(c, [j.hF, [(j.hF[0] + j.hB[0]) / 2, Math.min(j.hF[1], j.hB[1]) - 0.05], j.hB], 0.032, '#fbf7ec'); c.fillStyle = INK; c.beginPath(); c.arc(j.hF[0] + 0.03, j.hF[1] + 0.05, 0.06, 0, 7); c.fill(); c.fillStyle = '#fbf7ec'; c.beginPath(); c.arc(j.hF[0] + 0.03, j.hF[1] + 0.05, 0.046, 0, 7); c.fill();};
/** Venda ya puesta: en la frente ('cabeza') o en brazo/pierna. */
export const wrapped = (where: 'cabeza' | 'brazo' | 'pierna'): Draw => (c, j) => {const W = '#f6f0e2'; if (where === 'cabeza') {const [x, y] = j.headC; ln(c, [[x - 0.19, y + 0.07], [x + 0.19, y + 0.09]], 0.08, INK); ln(c, [[x - 0.185, y + 0.07], [x + 0.185, y + 0.09]], 0.058, W);} else {const [a, b] = where === 'brazo' ? [j.elF, j.hF] : [j.hip, j.fF]; const p = (k: number): V2 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; ln(c, [p(0.25), p(0.7)], 0.125, INK); ln(c, [p(0.25), p(0.7)], 0.1, W); for (const k of [0.35, 0.48, 0.61]) {const q = p(k); ln(c, [[q[0] - 0.035, q[1] - 0.03], [q[0] + 0.035, q[1] + 0.03]], 0.008, '#b9ad93');}}};
/** Brazo cercano entablillado con la culata de un fusil (sin cañón). Dibuja sobre el antebrazo. */
export const splint = (): Draw => (c, j) => {const a = Math.atan2(j.hF[1] - j.elF[1], j.hF[0] - j.elF[0]); c.save(); c.translate(j.elF[0], j.elF[1]); c.rotate(a); c.fillStyle = INK; c.beginPath(); c.moveTo(-0.24, -0.1); c.lineTo(-0.24, 0.075); c.lineTo(0.02, 0.055); c.lineTo(0.34, 0.045); c.lineTo(0.34, -0.03); c.lineTo(0.02, -0.04); c.closePath(); c.fill(); c.fillStyle = '#8a5630'; c.beginPath(); c.moveTo(-0.222, -0.082); c.lineTo(-0.222, 0.058); c.lineTo(0.02, 0.038); c.lineTo(0.322, 0.028); c.lineTo(0.322, -0.014); c.lineTo(0.02, -0.022); c.closePath(); c.fill(); for (const x of [-0.1, 0.04, 0.18]) {ln(c, [[x, -0.07], [x + 0.015, 0.075]], 0.062, INK); ln(c, [[x, -0.066], [x + 0.015, 0.07]], 0.042, '#fbf7ec');} c.restore();};

// ---------- dibujo ----------
const ik = (a: V2, b: V2, l1: number, l2: number, dir: number): V2 => {const dx = b[0] - a[0], dy = b[1] - a[1]; const d = clamp(Math.hypot(dx, dy), 0.01, l1 + l2 - 0.002); const k = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); const A = Math.atan2(dy, dx) + dir * k; return [a[0] + Math.cos(A) * l1, a[1] + Math.sin(A) * l1];};
const reach = (a: V2, b: V2, L: number): V2 => {const d = Math.hypot(b[0] - a[0], b[1] - a[1]); return d <= L ? b : [a[0] + ((b[0] - a[0]) * L) / d, a[1] + ((b[1] - a[1]) * L) / d];};
const drawHelmet = (c: CanvasRenderingContext2D, k: 'de' | 'us', v: View = 'tres') => {
  const sym = v === 'frente' || v === 'espalda';
  c.lineJoin = 'round'; c.strokeStyle = INK; c.lineWidth = 0.022; const g = c.createLinearGradient(-0.1, 0.27, 0.1, 0); const [a, b] = k === 'de' ? ['#7d8670', '#3e463a'] : ['#8d8558', '#4d4830']; g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.beginPath();
  if (k === 'de') {c.moveTo(-0.265, -0.05); c.quadraticCurveTo(-0.235, 0.02, -0.225, 0.08); c.bezierCurveTo(-0.2, 0.3, 0.19, 0.31, 0.215, 0.09); c.quadraticCurveTo(0.24, 0.07, 0.285, 0.05); c.quadraticCurveTo(0.2, 0.03, 0.1, 0.03); c.quadraticCurveTo(0.03, -0.09, -0.12, -0.09); c.quadraticCurveTo(-0.2, -0.085, -0.265, -0.05);}
  else if (sym) {const y = v === 'espalda' ? -0.045 : 0.03; c.moveTo(-0.252, y); c.bezierCurveTo(-0.245, 0.335, 0.245, 0.335, 0.252, y); c.quadraticCurveTo(0, y + (v === 'espalda' ? -0.05 : 0.035), -0.252, y);}
  else {c.moveTo(-0.245, 0.02); c.bezierCurveTo(-0.24, 0.32, 0.23, 0.32, 0.24, 0.04); c.quadraticCurveTo(0.27, 0.03, 0.28, 0.01); c.quadraticCurveTo(0.02, 0.06, -0.245, 0.02);}
  c.closePath(); c.fill(); c.stroke();
  if (k === 'us') {c.save(); c.clip(); c.strokeStyle = 'rgba(30,26,12,.45)'; c.lineWidth = 0.007; for (let i = -9; i < 10; i++) {c.beginPath(); c.moveTo(i * 0.05, 0); c.lineTo(i * 0.05 + 0.2, 0.3); c.moveTo(i * 0.05, 0); c.lineTo(i * 0.05 - 0.2, 0.3); c.stroke();} c.restore(); if (v === 'frente') for (const s of [-1, 1]) ln(c, [[s * 0.2, 0.03], [s * 0.135, -0.155]], 0.012, INK); else if (v !== 'espalda') ln(c, [[-0.2, 0], [-0.15, -0.16]], 0.012, INK);}
};
const drawFace = (c: CanvasRenderingContext2D, p: Pose, t: number, seed: number, old: boolean, v: View) => {
  const pf = v === 'perfil', f = pf ? 0.112 : v === 'frente' ? 0 : p.turn * 0.085, bl = noise1(Math.floor(t * 30) * 0 + 0, 0) * 0, cyc = (t + seed * 1.7) % 3.4; const blink = cyc < 0.13 ? Math.abs(cyc / 0.065 - 1) : 1; void bl;
  const m = p.mood, closed = m === 'cerrado'; const open = closed ? 0 : blink * (m === 'asombro' || m === 'miedo' ? 1.35 : m === 'foco' ? 0.65 : m === 'dolor' ? 0.6 : m === 'triste' || m === 'llanto' ? 0.8 : 1);
  const ey = 0.005, sx = pf ? 0 : 0.072 * (1 - (v === 'frente' ? 0 : Math.abs(p.turn)) * 0.25);
  for (const s of pf ? [1] : [-1, 1]) {
    const x = f + s * sx;
    if (open < 0.2) {c.strokeStyle = INK; c.lineWidth = 0.014; c.beginPath(); c.arc(x, ey + 0.012, 0.026, Math.PI * 1.15, Math.PI * 1.85); c.stroke();}
    else {c.fillStyle = INK; c.beginPath(); c.ellipse(x + p.look[0] * 0.016, ey + p.look[1] * 0.014, 0.021, 0.034 * open, 0, 0, 7); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(x + p.look[0] * 0.016 + 0.007, ey + p.look[1] * 0.014 + 0.012 * open, 0.0065, 0, 7); c.fill();}
    const by = ey + 0.068, tl = {neutral: 0, serio: -0.012, triste: 0.022, miedo: 0.026, dolor: 0.03, foco: -0.022, sonrisa: 0.004, cerrado: 0.008, asombro: 0.012, llanto: 0.028}[m], up = m === 'asombro' || m === 'miedo' ? 0.022 : m === 'foco' ? -0.014 : m === 'dolor' ? -0.006 : 0;
    ln(c, [[x - s * 0.03, by + up + tl], [x + s * 0.032, by + up - tl]], 0.017, old ? '#8f8a82' : INK);
  }
  c.strokeStyle = INK; c.lineWidth = 0.015; const mx = pf ? 0.135 : f * 1.1, my = -0.088; c.save(); if (pf) {c.translate(mx, 0); c.scale(0.62, 1); c.translate(-mx, 0);} c.beginPath();
  if (p.talk > 0.05) {c.fillStyle = '#3a1713'; c.ellipse(mx, my, 0.028, 0.008 + p.talk * 0.024, 0, 0, 7); c.fill();}
  else if (m === 'sonrisa') c.arc(mx, my + 0.035, 0.055, Math.PI * 1.2, Math.PI * 1.8);
  else if (m === 'triste' || m === 'llanto') c.arc(mx, my - 0.05, 0.05, Math.PI * 0.25, Math.PI * 0.75);
  else if (m === 'miedo' || m === 'asombro') c.ellipse(mx, my, 0.018, 0.024, 0, 0, 7);
  else if (m === 'dolor') {c.moveTo(mx - 0.045, my); c.lineTo(mx - 0.015, my + 0.014); c.lineTo(mx + 0.015, my - 0.01); c.lineTo(mx + 0.045, my + 0.008);}
  else {c.moveTo(mx - 0.032, my); c.lineTo(mx + 0.032, my + (m === 'serio' || m === 'foco' ? -0.004 : 0.004));}
  c.stroke(); c.restore();
  if (pf) {c.strokeStyle = 'rgba(60,40,25,.55)'; c.lineWidth = 0.011; c.beginPath(); c.arc(-0.045, -0.015, 0.032, Math.PI * 0.35, Math.PI * 1.75); c.stroke();}
  if (old) {c.strokeStyle = 'rgba(60,40,25,.45)'; c.lineWidth = 0.007; for (const s of [-1, 1]) {c.beginPath(); c.moveTo(f + s * 0.05, -0.05); c.quadraticCurveTo(f + s * 0.072, -0.075, f + s * 0.066, -0.11); c.moveTo(f + s * 0.115, 0.012); c.lineTo(f + s * 0.14, 0.026); c.moveTo(f + s * 0.115, 0.0); c.lineTo(f + s * 0.142, -0.004); c.stroke();}}
  if (m === 'llanto') {const k = (t * 0.55) % 1; c.fillStyle = '#9fd4f5'; c.beginPath(); c.ellipse(f + sx, -0.04 - k * 0.12, 0.011, 0.019, 0, 0, 7); c.fill();}
};
const drawFigure = (c: CanvasRenderingContext2D, o: Outfit, p: Pose, t: number, seed: number) => {
  const F = FITS[o], vw: View = p.view ?? (Math.abs(p.turn) >= 0.78 ? 'perfil' : 'tres'), fr = vw === 'frente', bk = vw === 'espalda', sym = fr || bk; c.lineCap = 'round'; c.lineJoin = 'round';
  c.save(); if (p.roll) {c.translate(p.hip[0], p.hip[1]); c.rotate(-p.roll); c.translate(-p.hip[0], -p.hip[1]);}
  const old = !!F.old, ln0 = p.lean + (old ? 0.13 : 0); const up: V2 = [Math.sin(ln0), Math.cos(ln0)], hip = p.hip;
  const neck: V2 = [hip[0] + up[0] * TOR, hip[1] + up[1] * TOR], sh: V2 = [neck[0] - up[0] * 0.07, neck[1] - up[1] * 0.07];
  const headC: V2 = [neck[0] + Math.sin(ln0 * 0.5 + p.head) * 0.2 + (old ? 0.05 : 0), neck[1] + 0.21];
  const off = (q: V2, d: number): V2 => (sym ? [q[0] + d * up[1], q[1] - d * up[0]] : q), shF = off(sh, 0.135), shB = off(sh, -0.135), hpF = off(hip, 0.075), hpB = off(hip, -0.075);
  const hF = reach(shF, p.hF, UA + FA), hB = reach(shB, p.hB, UA + FA), fF = reach(hpF, p.fF, TH + SHN), fB = reach(hpB, p.fB, TH + SHN);
  const out = (a: V2, b: V2, s: number): V2 => {const x = ik(a, b, UA, FA, 1), y = ik(a, b, UA, FA, -1); const e = x[0] * s - x[1] * 0.7 > y[0] * s - y[1] * 0.7 ? x : y, m: V2 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; return [lerp(e[0], m[0], 0.4), lerp(e[1], m[1], 0.4)];};
  // de frente la rodilla se dobla hacia la cámara: la pierna se ve recta o acortada
  const kn = (a: V2, b: V2, s: number): V2 => [(a[0] + b[0]) / 2 + s * 0.012, (a[1] + b[1]) / 2 + 0.02];
  const elF = sym ? out(shF, hF, 1) : ik(sh, hF, UA, FA, -1), elB = sym ? out(shB, hB, -1) : ik(sh, hB, UA, FA, -1), kF = sym ? kn(hpF, fF, 1) : ik(hip, fF, TH, SHN, 1), kB = sym ? kn(hpB, fB, -1) : ik(hip, fB, TH, SHN, 1);
  const J: Joints = {hF, hB, neck, headC, hip, sh, elF, elB, fF, fB};
  const limb = (a: V2, m: V2, b: V2, w: number, col: string, dk: boolean) => {ln(c, [a, m, b], w + 0.03, INK); ln(c, [a, m, b], w, col); if (dk) ln(c, [a, m, b], w, 'rgba(0,0,0,.32)');};
  const hand = (h: V2, dk: boolean) => {c.fillStyle = INK; c.beginPath(); c.arc(h[0], h[1], 0.048, 0, 7); c.fill(); c.fillStyle = dk ? '#c9bda8' : SKIN; c.beginPath(); c.arc(h[0], h[1], 0.034, 0, 7); c.fill();};
  const boot = (f: V2, k: V2, dk: boolean) => {if (sym) {const x = f[0] + (f[0] > hip[0] ? 0.012 : -0.012); c.fillStyle = INK; c.beginPath(); c.ellipse(x, f[1] + 0.045, 0.078, 0.055, 0, 0, 7); c.fill(); c.fillStyle = F.boots; c.beginPath(); c.ellipse(x, f[1] + 0.05, 0.06, 0.04, 0, 0, 7); c.fill(); ln(c, [[lerp(k[0], f[0], 0.55), lerp(k[1], f[1], 0.55)], [f[0], f[1] + 0.07]], 0.085, F.boots); return;} const a = Math.atan2(f[1] - k[1], f[0] - k[0]) + Math.PI / 2; c.save(); c.translate(f[0], f[1]); c.rotate(a * 0.55); c.fillStyle = INK; c.beginPath(); c.ellipse(0.045, 0.04, 0.105, 0.05, 0, 0, 7); c.fill(); c.fillStyle = dk ? INK : F.boots; c.beginPath(); c.ellipse(0.045, 0.045, 0.085, 0.034, 0, 0, 7); c.fill(); c.restore(); ln(c, [[lerp(k[0], f[0], 0.55), lerp(k[1], f[1], 0.55)], [f[0], f[1] + 0.04]], 0.085, dk ? INK : F.boots);};
  const armB = () => {limb(shB, elB, hB, 0.06, F.under ? SKIN : F.coat, !sym); if (sym && F.under) ln(c, [shB, [lerp(shB[0], elB[0], 0.4), lerp(shB[1], elB[1], 0.4)]], 0.075, F.coat); hand(hB, !sym);};
  const armF = () => {limb(shF, elF, hF, 0.062, F.under ? SKIN : F.coat, false);
    if (F.under) ln(c, [shF, [lerp(shF[0], elF[0], 0.4), lerp(shF[1], elF[1], 0.4)]], 0.075, F.coat);
    if (F.band) {const m = (k: number): V2 => [lerp(shF[0], elF[0], k), lerp(shF[1], elF[1], k)]; ln(c, [m(0.42), m(0.78)], 0.1, INK); ln(c, [m(0.44), m(0.76)], 0.078, '#fbf7ec'); const q = m(0.6); ln(c, [[q[0] - 0.024, q[1]], [q[0] + 0.024, q[1]]], 0.017, RED); ln(c, [[q[0], q[1] - 0.024], [q[0], q[1] + 0.024]], 0.017, RED);}
    p.front?.(c, J); hand(hF, false);};
  if (!sym) armB(); if (bk) {armB(); armF();}
  const cuff = (f: V2, k: V2): V2 => {const L = Math.hypot(k[0] - f[0], k[1] - f[1]) || 1, q = Math.min(0.06, L * 0.5) / L; return [f[0] + (k[0] - f[0]) * q, f[1] + (k[1] - f[1]) * q];};
  limb(hpB, kB, cuff(fB, kB), 0.075, F.pants, !sym); boot(fB, kB, !sym); limb(hpF, kF, cuff(fF, kF), 0.075, F.pants, false); boot(fF, kF, false);
  // tronco y faldón
  const n: V2 = [up[1], -up[0]], W = sym ? 1.2 : vw === 'perfil' ? 0.86 : 1; const at = (a: number, s: number): V2 => [hip[0] + up[0] * a + n[0] * s * W, hip[1] + up[1] * a + n[1] * s * W];
  const sw = Math.sin(t * 2.3 + seed) * 0.012 + (fF[0] + fB[0]) * 0.05; const q = (v: V2) => [v[0], v[1]] as const;
  const g = c.createLinearGradient(...q(at(0.3, -0.16)), ...q(at(0.3, 0.17))); g.addColorStop(0, F.dark); g.addColorStop(0.65, F.coat); g.addColorStop(1, F.coat);
  const pack = (x: number, y: number, k = 1) => {c.save(); c.translate(x, y); c.rotate(-ln0); c.scale(k, 1); c.fillStyle = INK; c.fillRect(-0.13, -0.18, 0.26, 0.36); c.fillStyle = '#9a8d5e'; c.fillRect(-0.112, -0.162, 0.224, 0.324); ln(c, [[-0.112, 0.05], [0.112, 0.05]], 0.012, '#5f5736'); c.restore();};
  if (F.bag && !sym) {const [x, y] = at(0.33, -0.2); c.save(); c.translate(x, y); c.rotate(-ln0); c.fillStyle = INK; c.fillRect(-0.13, -0.18, 0.22, 0.36); c.fillStyle = '#9a8d5e'; c.fillRect(-0.112, -0.162, 0.184, 0.324); ln(c, [[-0.112, 0.05], [0.07, 0.05]], 0.012, '#5f5736'); c.restore();}
  c.beginPath(); const a1 = at(TOR - 0.01, sym ? -0.12 : -0.09), a2 = at(TOR - 0.1, sym ? -0.165 : -0.15), a3 = at(0.05, -0.13), a4: V2 = [hip[0] - 0.15 - F.skirt * 0.16 - sw, hip[1] - F.skirt], a5: V2 = [hip[0] + 0.15 + F.skirt * 0.16 - sw, hip[1] - F.skirt], a6 = at(0.05, 0.13), a7 = at(TOR - 0.1, sym ? 0.165 : 0.15), a8 = at(TOR - 0.01, sym ? 0.12 : 0.08);
  c.moveTo(...q(a1)); c.quadraticCurveTo(...q(a2), ...q(a3)); c.lineTo(...q(a4)); c.quadraticCurveTo(hip[0], hip[1] - F.skirt - 0.03, ...q(a5)); c.lineTo(...q(a6)); c.quadraticCurveTo(...q(a7), ...q(a8)); c.closePath();
  c.fillStyle = g; c.fill(); c.strokeStyle = INK; c.lineWidth = 0.022; c.stroke();
  if (F.belt) ln(c, [at(0.07, -0.125), at(0.07, 0.125)], 0.042, F.belt);
  if (F.susp) {ln(c, [at(0.02, 0.09), at(TOR - 0.05, 0.06)], 0.026, '#6b4526'); ln(c, [at(0.02, -0.07), at(TOR - 0.05, -0.05)], 0.026, '#6b4526');}
  else for (let i = 0; i < 3; i++) {if (bk) break; const [x, y] = at(0.17 + i * 0.11, fr ? 0 : 0.05); c.fillStyle = 'rgba(0,0,0,.45)'; c.beginPath(); c.arc(x, y, 0.01, 0, 7); c.fill();}
  if (F.bag && fr) for (const q of [-0.09, 0.09]) {ln(c, [at(TOR - 0.03, q), at(0.1, q * 1.15)], 0.03, '#9a8d5e');} if (F.bag && bk) {const [x, y] = at(0.31, 0); pack(x, y, 1.05);}
  if (F.medic) {const m = bk ? -1 : 1, tp = at(TOR - 0.04, (sym ? 0.1 : 0.05) * m), bt = at(0.06, (sym ? -0.13 : -0.12) * m); ln(c, [tp, bt], 0.05, INK); ln(c, [tp, bt], 0.03, '#cdbd88'); const [x, y] = at(-0.02, (sym ? -0.19 : -0.15) * m), w = Math.sin(t * 5 + seed) * 0.03 + (fF[0] + fB[0]) * 0.1; c.save(); c.translate(x, y); c.rotate(-ln0 * 0.6 + w); c.fillStyle = INK; c.fillRect(-0.15, -0.14, 0.27, 0.24); c.fillStyle = '#cdbd88'; c.fillRect(-0.132, -0.122, 0.234, 0.204); c.fillStyle = '#b3a26c'; c.fillRect(-0.132, 0.02, 0.234, 0.062); c.fillStyle = '#fbf7ec'; c.beginPath(); c.arc(-0.015, -0.035, 0.066, 0, 7); c.fill(); ln(c, [[-0.015, -0.077], [-0.015, 0.007]], 0.028, RED); ln(c, [[-0.057, -0.035], [0.027, -0.035]], 0.028, RED); c.restore();}
  if (F.tie && !bk) {const q = fr ? 0 : 0.05; ln(c, [at(TOR - 0.03, q * 0.8), at(0.24, q)], 0.05, INK); ln(c, [at(TOR - 0.03, q * 0.8), at(0.24, q)], 0.032, F.tie);}
  if (p.medal && !bk) {const k = p.medal; const q0 = at(TOR - 0.03, fr ? -0.075 : -0.06), q1 = at(TOR - 0.03, fr ? 0.075 : 0.09), [x, y] = at(0.31, fr ? 0 : 0.055); ln(c, [q0, [x, y + 0.05]], 0.032, '#6fa8dc'); ln(c, [q1, [x, y + 0.05]], 0.032, '#6fa8dc'); c.save(); c.translate(x, y); c.rotate(Math.sin(t * 2.6) * 0.06); c.scale(k, k); c.beginPath(); for (let i = 0; i < 10; i++) {const r = i % 2 ? 0.028 : 0.068, a = -Math.PI / 2 + (i * Math.PI) / 5; c[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r);} c.closePath(); c.fillStyle = '#f5cf5a'; c.fill(); c.strokeStyle = INK; c.lineWidth = 0.01; c.stroke(); c.restore();}
  if (F.cross) {const [x, y] = at(0.27, 0.06); ln(c, [at(TOR - 0.06, 0), [x, y + 0.05]], 0.007, '#e8cf7a'); ln(c, [[x, y + 0.05], [x, y - 0.05]], 0.018, '#f0d37a'); ln(c, [[x - 0.028, y + 0.02], [x + 0.028, y + 0.02]], 0.018, '#f0d37a');}
  p.mid?.(c, J);
  // cabeza
  ln(c, [at(TOR - 0.04, 0), headC], 0.07, INK); ln(c, [at(TOR - 0.04, 0), headC], 0.045, SKIN);
  if (F.collar) {ln(c, [at(TOR + 0.01, -0.06), at(TOR + 0.01, 0.06)], 0.06, INK); ln(c, [at(TOR + 0.012, 0.01), at(TOR + 0.012, 0.055)], 0.04, '#fff');}
  if (F.scarf) {c.fillStyle = INK; const [x, y] = at(TOR + 0.005, 0.01); c.beginPath(); c.ellipse(x, y, 0.115, 0.058, -ln0, 0, 7); c.fill(); c.fillStyle = F.scarf; c.beginPath(); c.ellipse(x, y, 0.1, 0.043, -ln0, 0, 7); c.fill(); const w = Math.sin(t * 3.4 + seed) * 0.03; c.fillStyle = F.scarf; c.strokeStyle = INK; c.lineWidth = 0.012; for (const k of [0, 1]) {c.beginPath(); c.moveTo(x - 0.07, y); c.quadraticCurveTo(x - 0.15, y - 0.02 + w, x - 0.2 + k * 0.05, y - 0.07 - k * 0.06 + w * 1.6); c.quadraticCurveTo(x - 0.13, y - 0.08 - k * 0.03 + w, x - 0.05, y - 0.03); c.closePath(); c.fill(); c.stroke();}}
  c.save(); c.translate(headC[0], headC[1]); c.rotate(-(ln0 * 0.35 + p.head));
  if (vw === 'perfil') {c.fillStyle = SKIN; c.strokeStyle = INK; c.lineWidth = 0.022; c.beginPath(); c.moveTo(0.175, 0.012); c.quadraticCurveTo(0.236, -0.006, 0.234, -0.032); c.quadraticCurveTo(0.224, -0.058, 0.178, -0.052); c.closePath(); c.fill(); c.stroke();}
  c.fillStyle = SKIN; c.strokeStyle = INK; c.lineWidth = 0.024; c.beginPath(); c.ellipse(0, 0, HR * 0.95, HR, 0, 0, 7); c.fill(); c.stroke();
  const sg = c.createRadialGradient(0.06, 0.07, 0.05, 0, 0, HR); sg.addColorStop(0, 'rgba(120,80,50,0)'); sg.addColorStop(1, 'rgba(120,80,50,.28)'); c.fillStyle = sg; c.beginPath(); c.ellipse(0, 0, HR * 0.94, HR * 0.98, 0, 0, 7); c.fill();
  if (vw === 'perfil') {c.fillStyle = SKIN; c.beginPath(); c.moveTo(0.16, 0.004); c.quadraticCurveTo(0.224, -0.012, 0.222, -0.031); c.quadraticCurveTo(0.214, -0.047, 0.165, -0.042); c.closePath(); c.fill();}
  if (!bk) drawFace(c, p, t, seed, old, vw);
  const hel = !!F.helmet && p.helmet;
  if (F.hair && bk) {c.fillStyle = F.hair; c.strokeStyle = INK; c.lineWidth = 0.016; c.beginPath(); c.moveTo(-0.198, -0.02); c.bezierCurveTo(-0.25, 0.29, 0.25, 0.29, 0.198, -0.02); c.bezierCurveTo(0.192, -0.12, 0.13, -0.178, 0.075, -0.19); c.lineTo(0.03, -0.176); c.lineTo(0, -0.192); c.lineTo(-0.03, -0.176); c.lineTo(-0.075, -0.19); c.bezierCurveTo(-0.13, -0.178, -0.192, -0.12, -0.198, -0.02); c.closePath(); c.fill(); c.stroke();}
  else if (F.hair) {c.fillStyle = F.hair; c.strokeStyle = INK; c.lineWidth = 0.014;
    if (hel) {if (F.scarf || F.medic) {c.beginPath(); c.moveTo(0.02, 0.06); c.quadraticCurveTo(0.09, -0.005 + 0.03, 0.15, 0.045); c.quadraticCurveTo(0.12, 0.09, 0.03, 0.09); c.closePath(); c.fill(); c.stroke();}}
    else if (F.curls) {// masa de rizos cortos: contorno único y volutas suaves dentro
      const B: [number, number, number][] = []; const n = 11; for (let i = 0; i < n; i++) {const a = 0.12 + (i / (n - 1)) * 2.95; B.push([Math.cos(a) * 0.178, 0.035 + Math.sin(a) * 0.158, 0.04 + 0.012 * Math.sin(i * 2.3)]);} for (let i = 0; i < 7; i++) {const a = 0.5 + (i / 6) * 2.1; B.push([Math.cos(a) * 0.125, 0.06 + Math.sin(a) * 0.115, 0.045]);}
      const hc = c.fillStyle; c.fillStyle = INK; for (const [x, y, r] of B) {c.beginPath(); c.arc(x, y, r + 0.011, 0, 7); c.fill();} c.fillStyle = hc; for (const [x, y, r] of B) {c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();}
      c.strokeStyle = old ? 'rgba(90,84,78,.5)' : 'rgba(255,220,180,.2)'; c.lineWidth = 0.008; for (const [x, y, r] of B) {c.beginPath(); c.arc(x, y, r * 0.55, 0.6, 3.6); c.stroke();}}
    else {c.beginPath(); c.moveTo(-0.205, -0.01); c.bezierCurveTo(-0.25, 0.2, -0.08, 0.265, 0.03, 0.235); c.bezierCurveTo(0.1, 0.28, 0.22, 0.2, 0.2, 0.07); c.quadraticCurveTo(0.16, 0.13, 0.1, 0.115); c.quadraticCurveTo(0.09, 0.15, 0.03, 0.115); c.quadraticCurveTo(-0.08, 0.15, -0.15, 0.09); c.quadraticCurveTo(-0.165, 0.04, -0.205, -0.01); c.closePath(); c.fill(); c.stroke();}}
  if (F.mus && !bk) {const pf = vw === 'perfil', mx = pf ? 0.15 : fr ? 0 : p.turn * 0.0935, q = pf ? 0.03 : 0.05; ln(c, [[mx - q, -0.062], [mx, -0.05], [mx + q, -0.062]], 0.026, F.hair ?? INK);}
  if (F.glasses && vw === 'perfil') {c.strokeStyle = '#4a4238'; c.lineWidth = 0.011; c.beginPath(); c.ellipse(0.118, 0.005, 0.04, 0.05, 0, 0, 7); c.stroke(); ln(c, [[0.078, 0.01], [-0.05, 0.015]], 0.01, '#4a4238');}
  else if (F.glasses && !bk) {const f = fr ? 0 : p.turn * 0.085, sx = 0.072 * (1 - (fr ? 0 : Math.abs(p.turn)) * 0.25); c.strokeStyle = '#4a4238'; c.lineWidth = 0.011; for (const s of [-1, 1]) {c.beginPath(); c.arc(f + s * sx, 0.005, 0.05, 0, 7); c.stroke();} ln(c, [[f - sx + 0.05, 0.01], [f + sx - 0.05, 0.01]], 0.01, '#4a4238'); ln(c, [[f - sx - 0.05, 0.01], [-0.19, 0.02]], 0.01, '#4a4238');}
  if (hel) drawHelmet(c, F.helmet!, vw);
  if (hel && F.bars && !bk) {for (const x of fr ? [-0.018, 0.018] : [0.07, 0.105]) {ln(c, [[x, 0.115], [x + 0.003, 0.175]], 0.022, INK); ln(c, [[x, 0.118], [x + 0.003, 0.172]], 0.013, '#f2efe6');}}
  if (F.hat === 'cuartel' && p.helmet) {c.fillStyle = '#6d6238'; c.strokeStyle = INK; c.lineWidth = 0.02; c.beginPath(); c.moveTo(-0.2, 0.09); c.quadraticCurveTo(-0.17, 0.24, 0.0, 0.29); c.quadraticCurveTo(0.17, 0.27, 0.235, 0.1); c.quadraticCurveTo(0.02, 0.15, -0.2, 0.09); c.closePath(); c.fill(); c.stroke(); ln(c, [[-0.18, 0.12], [0.02, 0.185], [0.215, 0.13]], 0.012, '#3e3719');}
  if (F.hat === 'campana' && p.helmet) {c.fillStyle = '#9a8453'; c.strokeStyle = INK; c.lineWidth = 0.02; c.beginPath(); c.moveTo(-0.13, 0.12); c.quadraticCurveTo(-0.12, 0.33, 0.0, 0.33); c.quadraticCurveTo(0.13, 0.33, 0.14, 0.12); c.closePath(); c.fill(); c.stroke(); c.beginPath(); c.ellipse(0.01, 0.115, 0.32, 0.045, 0, 0, 7); c.fill(); c.stroke(); ln(c, [[-0.13, 0.155], [0.14, 0.155]], 0.03, '#4a3a1c');}
  if (F.hat === 'boina') {c.fillStyle = '#4e5746'; c.strokeStyle = INK; c.lineWidth = 0.02; c.beginPath(); c.moveTo(-0.22, 0.09); c.quadraticCurveTo(-0.27, 0.25, -0.05, 0.27); c.quadraticCurveTo(0.2, 0.31, 0.24, 0.19); c.lineTo(0.2, 0.09); c.closePath(); c.fill(); c.stroke(); c.fillStyle = INK; c.beginPath(); c.moveTo(0.02, 0.1); c.quadraticCurveTo(0.2, 0.12, 0.3, 0.05); c.quadraticCurveTo(0.15, 0.055, 0.02, 0.065); c.closePath(); c.fill();}
  c.restore();
  if (fr) armB(); if (!bk) armF();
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
    x.setTransform(S * p.face * (p.sx ?? 1), 0, 0, -S, -this.box[0] * S, this.box[3] * S); drawFigure(x, this.outfit, p, t, this.seed);
    if (this.rim) {const o = this.rim, y = this.k.getContext('2d')!; y.setTransform(1, 0, 0, 1, 0, 0); y.globalCompositeOperation = 'source-over'; y.clearRect(0, 0, this.k.width, this.k.height); y.drawImage(this.c, 0, 0); y.globalCompositeOperation = 'source-in'; y.fillStyle = o.color; y.fillRect(0, 0, this.k.width, this.k.height); y.globalCompositeOperation = 'destination-out'; y.drawImage(this.c, -o.side * S * 0.022, S * 0.014); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-atop'; x.globalAlpha = o.k; x.drawImage(this.k, 0, 0); x.globalAlpha = 1;}
    this.tex.needsUpdate = true; return this;
  }
  /** Coloca los pies en (x,y,z) y gira la lámina hacia la cámara. */
  at(x: number, y: number, z: number, cam?: THREE.Camera, scale = 1) {this.mesh.position.set(x, y, z); this.mesh.scale.setScalar(scale); if (cam) this.mesh.rotation.y = Math.atan2(cam.position.x - x, cam.position.z - z); return this;}
}
/** Casco suelto como lámina (para la escena del casco). */
export const helmetTexture = (k: 'de' | 'us', px = 900) => {const c = document.createElement('canvas'); c.width = c.height = px; const x = c.getContext('2d')!; x.setTransform(px / 0.7, 0, 0, -px / 0.7, px / 2, px * 0.62); x.lineCap = 'round'; drawHelmet(x, k); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;};
