// 2D de tiza en un aula 2.5D: «A ti también te enseñaron que el nivel del mar es igual en todas partes, ¿verdad? Pues no.»
import * as THREE from 'three';
import {Built, Look, aim, clamp, easeOut, lerp, noise1, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {box, cyl, mat, point, room, spot, wood} from '../kit';
import {Stick, sit} from '../stick';
type P = [number, number];
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(34, 0.5625, 0.1, 60); const look: Partial<Look> = {exposure: 1.12, ao: 1, aoRadius: 0.5, bloom: 0.35, threshold: 1.2, shadows: '#173a4a', highlights: '#ffe0b0', tint: 0.3, sat: 1.08, vignette: 0.5, grain: 0.03};
  const [ini, fin] = span('S04'), niv = cue('S04', 'nivel'), mar = cue('S04', 'mar', 0, true), igu = cue('S04', 'igual'), par = cue('S04', 'partes', 0, true), ver = cue('S04', 'verdad'), pue = cue('S04', 'pues'), no = cue('S04', 'no');
  room(scene, '#ffe9c8', '#2a3b44', 0.34); spot(scene, [-1.5, 5.2, 4], [0, 2.1, 0], '#ffe2b4', 90, 0.75, 0.8); point(scene, [2.6, 1.5, 2.6], '#ffb870', 6, 8);
  const pared = box(14, 9, 0.2, mat('#c9b48c', 0.95), [0, 3, -0.25]), suelo = box(14, 0.2, 10, wood('#8a5c38', 4), [0, -0.1, 4]); scene.add(pared, suelo, box(14, 0.35, 0.08, wood('#5e3d26'), [0, 0.18, -0.1]));
  // pizarra: lienzo 2D que se repinta en cada fotograma
  const W = 1240, H = 1040, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d')!, tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  const base = document.createElement('canvas'); base.width = W; base.height = H; {const b = base.getContext('2d')!; b.fillStyle = '#1f4a43'; b.fillRect(0, 0, W, H); for (let i = 0; i < 260; i++) {b.fillStyle = `rgba(210,235,225,${0.012 + rnd(i, 1) * 0.02})`; b.save(); b.translate(rnd(i, 2) * W, rnd(i, 3) * H); b.rotate(rnd(i, 4) - 0.5); b.fillRect(-160, -20, 320, 14 + rnd(i, 5) * 34); b.restore();}}
  const piz = new THREE.Mesh(new THREE.PlaneGeometry(3.1, 2.6), new THREE.MeshStandardMaterial({map: tx, roughness: 0.9, emissive: '#fff', emissiveMap: tx, emissiveIntensity: 0.22})); piz.position.set(0, 2.55, -0.08); piz.receiveShadow = true; const marco = wood('#7a4d2c'); scene.add(piz, box(3.36, 0.13, 0.12, marco, [0, 3.91, -0.08]), box(3.36, 0.13, 0.12, marco, [0, 1.19, -0.08]), box(0.13, 2.85, 0.12, marco, [-1.61, 2.55, -0.08]), box(0.13, 2.85, 0.12, marco, [1.61, 2.55, -0.08]), box(1.2, 0.04, 0.14, marco, [0.3, 1.12, 0.02]), box(0.16, 0.05, 0.05, mat('#fff'), [0.5, 1.16, 0.03]), box(0.22, 0.08, 0.09, mat('#3b5f8a'), [0.05, 1.18, 0.03]));
  const tiza = (pts: P[], k: number, col: string, w = 9, seed = 0) => {const n = Math.floor(clamp(k) * (pts.length - 1)); if (n < 1) return; c.lineCap = 'round'; for (let pas = 0; pas < 3; pas++) {c.strokeStyle = col; c.globalAlpha = 0.5; c.lineWidth = w * (0.55 + pas * 0.22); c.beginPath(); for (let i = 0; i <= n; i++) {const x = pts[i][0] + noise1(i * 1.7, seed + pas) * w * 0.28, y = pts[i][1] + noise1(i * 1.3, seed + pas + 9) * w * 0.28; if (i && rnd(i, seed + pas + 40) > 0.07) c.lineTo(x, y); else c.moveTo(x, y);} c.stroke();} c.globalAlpha = 1;};
  const txt = (s: string, x: number, y: number, px: number, k: number, col = '#f6f3e6') => {if (k <= 0) return; c.save(); c.font = `700 ${px}px Tiza`; c.textAlign = 'center'; const w = c.measureText(s).width; c.beginPath(); c.rect(x - w / 2 - 20, y - px, (w + 40) * clamp(k), px * 1.5); c.clip(); c.fillStyle = col; c.globalAlpha = 0.94; c.fillText(s, x, y); c.restore();};
  const lin = (f: (u: number) => P, n = 90): P[] => Array.from({length: n + 1}, (_, i) => f(i / n));
  // pupitre, niño y maestra
  const mesa = new THREE.Group(); mesa.add(box(1.15, 0.05, 0.6, wood('#b27a45'), [0, 0.68, 0]), cyl(0.025, 0.025, 0.68, mat('#39464d', 0.5), [-0.5, 0.34, 0.22]), cyl(0.025, 0.025, 0.68, mat('#39464d', 0.5), [0.5, 0.34, 0.22]), box(0.3, 0.03, 0.22, mat('#e8503a'), [0.2, 0.72, 0.05], [0, 0.3, 0]), box(0.26, 0.02, 0.2, mat('#fff8ea'), [-0.22, 0.715, 0.08], [0, -0.2, 0])); mesa.position.set(-0.35, 0, 2.15); scene.add(mesa);
  scene.add(box(0.42, 0.05, 0.42, wood('#8a5c38'), [-0.92, 0.42, 1.95]), box(0.05, 0.5, 0.42, wood('#8a5c38'), [-1.13, 0.68, 1.95]));
  const nino = new Stick('nino', 5, {ppm: 620, glow: 0.26}); nino.rim = {color: '#fff0cc', side: -1, k: 0.6}; scene.add(nino.mesh);
  return {scene, camera, look, update: (t) => {
    const k0 = ramp(t, ini + 0.1, niv + 0.2), kd = ramp(t, no - 0.12, no + 0.4, easeOut), YL = 560;
    c.drawImage(base, 0, 0); txt('NIVEL DEL MAR', W / 2, 165, 120, ramp(t, niv - 0.15, mar + 0.1), '#ffe08a');
    // el mar «plano» que al final se dobla: bulto y hueco
    const y = (x: number) => YL + kd * (190 * Math.exp(-(((x - 820) / 170) ** 2)) - 150 * Math.exp(-(((x - 370) / 170) ** 2)));
    c.fillStyle = 'rgba(70,170,200,.30)'; c.beginPath(); c.moveTo(70, H); for (let x = 70; x <= 70 + 1100 * k0; x += 10) c.lineTo(x, y(x)); c.lineTo(70 + 1100 * k0, H - 60); c.lineTo(70, H - 60); c.closePath(); c.fill();
    for (let i = 0; i < 4; i++) tiza(lin((u) => {const x = 110 + u * 1010; return [x, y(x) + 70 + i * 72 + Math.sin(u * 40 + i * 2 + t * 2) * 8];}, 70), k0 * 1.2 - i * 0.07, 'rgba(150,215,230,.5)', 5, i);
    tiza(lin((u) => {const x = 70 + u * 1100; return [x, y(x)];}, 140), k0, '#dff8ff', 15, 3);
    // barquitos de tiza y marcas «=» 
    for (const [i, x] of [[0, 370], [1, 820]] as const) {const q = ramp(t, igu - 0.55 + i * 0.25, igu - 0.1 + i * 0.25), yy = y(x) - 8; tiza([[x - 66, yy - 34], [x - 44, yy], [x + 44, yy], [x + 66, yy - 34], [x - 66, yy - 34]].flatMap((p, j, a) => (j < a.length - 1 ? lin((u) => [lerp(p[0], a[j + 1][0], u), lerp(p[1], a[j + 1][1], u)], 8) : [])) as P[], q, '#fff', 8, 20 + i); tiza(lin((u) => [x, yy - 34 - u * 92], 8), q, '#fff', 7, 24 + i); tiza(([[x + 6, yy - 122], [x + 56, yy - 56], [x + 6, yy - 52]] as P[]).flatMap((p, j, a) => (j < 2 ? lin((u) => [lerp(p[0], a[j + 1][0], u), lerp(p[1], a[j + 1][1], u)], 8) : [])), q, '#ffd36b', 7, 28 + i);}
    const ig = ramp(t, igu, igu + 0.3) * (1 - ramp(t, pue, no)); if (ig > 0) {c.globalAlpha = 1; txt('=', 595, YL - 40, 190, ig, '#ffe08a');}
    tiza(lin((u) => [70 + u * 1100, YL], 80).filter((_, i) => i % 9 < 5), kd * 1.1, 'rgba(255,224,138,.8)', 7, 50);
    // tachón rojo sobre el título
    const x1 = ramp(t, no - 0.1, no + 0.12), x2 = ramp(t, no + 0.1, no + 0.3); tiza(lin((u) => [150 + u * 940, 60 + u * 150], 40), x1, '#ff6a55', 22, 60); tiza(lin((u) => [1090 - u * 940, 66 + u * 146], 40), x2, '#ff6a55', 22, 61); tx.needsUpdate = true;
    const golpe = ramp(t, no, no + 0.06) * (1 - ramp(t, no + 0.06, no + 0.4)), z = ramp(t, ini, ver, smooth), z2 = ramp(t, pue - 0.1, no + 0.25, easeOut);
    aim(camera, [lerp(lerp(-1.5, -0.6, z), -0.1, z2), lerp(lerp(1.35, 1.7, z), 2.15, z2), lerp(lerp(8.0, 7.7, z), 7.4, z2)], [lerp(-0.12, -0.05, z2), lerp(lerp(1.75, 1.95, z), 2.35, z2), 0], t, 0.01 + golpe * 0.05);
    const as = ramp(t, no, no + 0.15);
    nino.set({...sit(t, 0.46), turn: 0.75, look: [0.6, 0.5], head: -0.14, mood: as > 0.5 ? 'asombro' : t > ver - 0.1 ? 'neutral' : 'sonrisa', hF: [0.36, 0.78], hB: [0.44, 0.79 + 0.5 * ramp(t, ver - 0.1, ver + 0.2) * (1 - as)]}, t); nino.at(-0.95, 0, 2.05, camera, 0.86);
    void fin; void par;
  }};
};
