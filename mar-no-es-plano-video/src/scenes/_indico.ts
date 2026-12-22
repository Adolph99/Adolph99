// Decorado común: el Índico desde arriba, con India pintada y el barco navegando hacia el centro del hueco.
import * as THREE from 'three';
import {Mapa, Vec, FONDO, atmosfera, barquito, linea, nave, pintura, vista} from '../mapa';
import {D} from '../datos';
import {geoide} from '../datos';
import {clamp, lerp, smooth} from '../engine';
export const H0 = {lat: 4.8, lon: 78.8};
export const ESL = 0.21; // eslora del barco real en el mapa
/** Cuánto queda del barco real a una distancia de cámara. */
export const real = (d: number) => 1 - smooth(clamp((d - 2.4) / 3.6));
/** …y cuánto se ve ya del barquito dibujado. */
export const dibujo = (d: number) => smooth(clamp((d - 5) / 4));
export const bandera = (r: 'indico') => pintura(r, 4096, (c, ruta, X, Y) => {
  const [x0, x1, y0, y1] = [X(68), X(97.4), Y(35.6), Y(6.7)]; D.IND.forEach((q) => {ruta(q); c.save(); c.clip(); const h = (y1 - y0) / 3; ['#ff8a1c', '#f3efe6', '#12813a'].forEach((k, i) => {c.fillStyle = k; c.fillRect(x0, y0 + h * i, x1 - x0, h + 1);}); const cx = X(79.4), cy = (y0 + y1) / 2, R = h * 0.4; c.strokeStyle = '#1c2f8f'; c.lineWidth = 10; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.stroke(); c.lineWidth = 3.5; for (let i = 0; i < 24; i++) {const a = (i * Math.PI) / 12; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); c.stroke();} c.restore(); ruta(q); c.lineJoin = 'round'; c.lineWidth = 8; c.strokeStyle = '#ffffff'; c.stroke();});
});
/** Ruta del barco: u=0 lejos (mar «normal») → u=1 centro del hueco. */
export const ruta = (u: number): [number, number] => [lerp(-15.5, H0.lat, u) , lerp(66.5, H0.lon, u) + Math.sin(u * Math.PI) * 1.6];
export const indico = ({pinta = false, nx = 620} = {}) => {
  const W0 = {centro: [H0.lon, H0.lat] as [number, number]}; const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.01, 500); scene.background = new THREE.Color(FONDO);
  const M = new Mapa(scene, 'indico', {det: 'hueco', nx, centro: [H0.lon, H0.lat], pinta: pinta ? bandera('indico') : undefined}), N = nave(scene), W = new Mapa(scene, 'mundo', {nx: 540, borde: 5, lift: -0.06, hoyo: 'indico', ...W0}); W.mesh.renderOrder = -1;
  const s0 = M.set.bind(M); M.set = (o, c) => {s0(o, c); const {pk, cerca, ...r} = o; void pk; void cerca; W.set(r, c);}; const g0 = M.globo.bind(M); M.globo = (...a) => {g0(...a); W.globo(...a);}; const at = atmosfera(scene, M), ic = barquito(scene), tr = linea(scene, 160, 0.1, '#fff6e2', 1.15); ic.mesh.visible = tr.mesh.visible = N.g.visible = false; const c0 = M.corta.bind(M); M.corta = (...a) => {c0(...a); W.corta(...a);};
  const normal = (la: number, lo: number): Vec => {const e = 0.4, k = M.u.ex.value / 107; return [(-k * (geoide(la, lo + e) - geoide(la, lo - e))) / (2 * e), 1, (k * (geoide(la + e, lo) - geoide(la - e, lo))) / (2 * e)];};
  /** Barco REAL (eslora 0,21°). Al alejarse se desvanece y lo sustituyen la ruta y el barquito. */
  const barco = (u: number, t: number, op = 1, L = ESL) => {const [la, lo] = ruta(u), [a, b] = ruta(u + 0.01), p = M.p(la, lo, 0.02 * L); N.set(p, L, (Math.atan2(b - lo, a - la) * 180) / Math.PI, t, {op, n: normal(la, lo)}); return p;};
  /** Ruta discontinua + barquito, a tamaño constante en pantalla. Llamar después de `mira`/`vista`. */
  const marca = (u: number, op: number, {k = 1, desde = -0.75, raya = op}: {k?: number; desde?: number; raya?: number} = {}) => {const d = camera.userData.d as number, [la, lo] = ruta(u); ic.set(M.p(la, lo, 0.05), 0.046 * d * k, op, camera); tr.set((s) => {const [a, b] = ruta(lerp(desde, u, s)); return M.p(a, b, 0.05);}, 1, raya, {d: Math.round(24 * (u - desde)) + 0.62, r: d * 0.00115}); return M.p(la, lo);};
  /** Cámara sobre el globo: mira (lat, lon) desde `d`. */
  const mira = (lat: number, lon: number, d: number, inc: number, az: number, t: number, o: Parameters<typeof vista>[6] = {}) => {M.globo(1, lat, lon); vista(camera, [lon - H0.lon, (M.u.ex.value * geoide(lat, lon)) / 107, H0.lat - lat], d, inc, az, t, o); M.set({}, camera); at.set();};
  return {scene, camera, W, M, N, ic, tr, barco, marca, mira, normal};
};
