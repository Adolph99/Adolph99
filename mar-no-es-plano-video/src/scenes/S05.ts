// «Vete a Panamá: si pudieras comparar los dos océanos, verías el Pacífico unos veinte centímetros más alto que el Caribe.»
import * as THREE from 'three';
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {D} from '../datos';
import {FONDO, LOOK_MAPA, Mapa, linea, pared, pintura, tiza, vista, zoom} from '../mapa';
const CX = -79.75, CY = 8.95;
export const panama = () => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.01, 900); scene.background = new THREE.Color(FONDO);
  const pin = pintura('panama', 3072, (c, ruta, X, Y) => {const [a, b, u, v] = [X(-83.1), X(-77.1), Y(9.75), Y(7.1)], w = (b - a) / 2, h = (v - u) / 2; const estr = (x: number, y: number, r: number, k: string) => {c.fillStyle = k; c.beginPath(); for (let i = 0; i < 10; i++) {const q = -Math.PI / 2 + (i * Math.PI) / 5, z = i % 2 ? r * 0.4 : r; c.lineTo(x + Math.cos(q) * z, y + Math.sin(q) * z);} c.fill();};
    D.PAN.forEach((q) => {ruta(q); c.save(); c.clip(); c.fillStyle = '#f2efe8'; c.fillRect(a, u, 2 * w, 2 * h); c.fillStyle = '#d3202c'; c.fillRect(a + w, u, w, h); c.fillStyle = '#123f9c'; c.fillRect(a, u + h, w, h); estr(a + w * 0.45, u + h * 0.62, 120, '#123f9c'); estr(a + w * 1.42, u + h * 1.25, 120, '#d3202c'); c.restore(); ruta(q); c.lineJoin = 'round'; c.lineWidth = 9; c.strokeStyle = '#fff'; c.stroke();});});
  const W = new Mapa(scene, 'mundo', {nx: 200, centro: [CX, CY], borde: 6, lift: -0.03, hoyo: 'panama'}), M = new Mapa(scene, 'panama', {nx: 700, centro: [CX, CY], pinta: pin, borde: 0.8}); return {scene, camera, W, M};
};
export const build = (): Built => {
  const {scene, camera, W, M} = panama(); const [ini, fin] = span('S05'), pan = cue('S05', 'panamá'), com = cue('S05', 'comparar'), oce = cue('S05', 'océanos', 0, true), ver = cue('S05', 'verías'), pac = cue('S05', 'pacífico'), vei = cue('S05', 'veinte'), alt = cue('S05', 'alto'), car = cue('S05', 'caribe');
  const LC = -79.72, P = pared(scene, M, 'lon', LC, 6.4, 11.8, -1.5, {batK: 0.34, modo: 1}); const rP = tiza(scene, 'PANAMÁ', 0.42), rp = tiza(scene, 'PACÍFICO', 0.5), rc = tiza(scene, 'CARIBE', 0.5), r2 = tiza(scene, '+20 cm', 0.34, '#ffe08a'), n0 = linea(scene, 2, 0.006, '#ffffff', 1.4), fl = linea(scene, 2, 0.012, '#ffd36b', 1.8), tr = linea(scene, 2, 0.008, '#8ff4ff', 1.8);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini - 0.1, pan + 0.35, smooth), q = ramp(t, ver - 0.15, pac + 0.45, smooth), s = ramp(t, vei - 0.4, vei + 0.35, easeOut); const salto = 0.13 * s;
    M.set({t, rel: lerp(0.05, 0.075, q), flu: 0.8, pk: ramp(t, pan - 0.15, pan + 0.4) * (1 - q), red: 0.2, salto}); W.set({t, flu: 0, red: 0.5}); W.mesh.visible = q < 0.55; M.corta('lon', LC, -1, q > 0.001 && t > ver); P.mesh.visible = q > 0.001; P.u.op.value = ramp(q, 0.05, 0.4); if (q > 0 && q < 0.4) M.corta('lon', lerp(-75.5, LC, ramp(q, 0, 0.4)), -1);
    vista(camera, [lerp(0, 0.0, q), lerp(0, -0.12, q), lerp(lerp(-0.2, 0.25, ramp(t, com, oce)), -0.12, q)], lerp(zoom(42, 11.2, a) - 0.5 * ramp(t, pan, ver), 7.4, q), lerp(0, 66, q), lerp(0, 88, q), t, {sube: lerp(0.03, 0.02, q)}); M.set({}, camera); W.set({}, camera);
    rP.set([0.1, 0.2, 1.05], ramp(t, pan - 0.05, pan + 0.4), 1 - ramp(t, com - 0.1, com + 0.2)); const o = 1 - ramp(t, ver - 0.1, ver + 0.15); rp.set([0, 0.05, 1.45], ramp(t, com, com + 0.45), o); rc.set([0.1, 0.05, -1.75], ramp(t, com + 0.35, oce), o);
    const x = LC - CX + 0.02, y1 = M.y(7.4, LC), y2 = M.y(10.9, LC); if (q > 0.9) {rp.set([x, y1 - 0.17, 0.66], ramp(t, pac + 0.35, pac + 0.7), 1, {cam: camera, s: 0.35}); rc.set([x, y2 - 0.17, -0.84], ramp(t, pac + 0.45, pac + 0.85), 1, {cam: camera, s: 0.35});}
    n0.set((k) => [x, y2, lerp(-1.4, 1.3, k)], s, 0.9, {d: 34}); fl.set((k) => [x + 0.02, lerp(y2, y1, k), 0.34], s); r2.set([x + 0.02, y1 + 0.17, 0.62], ramp(t, vei, alt), 1, {cam: camera, s: 0.7}); tr.set((k) => [0, 0.03, lerp(-1, 1, k)], 0, 0); void fin; void car;
  }};
};
