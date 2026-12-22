// Decorado común: el Índico desde arriba, con India pintada y el barco navegando hacia el centro del hueco.
import * as THREE from 'three';
import {Mapa, Vec, FONDO, nave, pintura} from '../mapa';
import {D} from '../datos';
import {geoide} from '../datos';
import {lerp} from '../engine';
export const H0 = {lat: 4.8, lon: 78.8};
export const bandera = (r: 'indico') => pintura(r, 4096, (c, ruta, X, Y) => {
  const [x0, x1, y0, y1] = [X(68), X(97.4), Y(35.6), Y(6.7)]; D.IND.forEach((q) => {ruta(q); c.save(); c.clip(); const h = (y1 - y0) / 3; ['#ff8a1c', '#f3efe6', '#12813a'].forEach((k, i) => {c.fillStyle = k; c.fillRect(x0, y0 + h * i, x1 - x0, h + 1);}); const cx = X(79.4), cy = (y0 + y1) / 2, R = h * 0.4; c.strokeStyle = '#1c2f8f'; c.lineWidth = 10; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.stroke(); c.lineWidth = 3.5; for (let i = 0; i < 24; i++) {const a = (i * Math.PI) / 12; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); c.stroke();} c.restore(); ruta(q); c.lineJoin = 'round'; c.lineWidth = 8; c.strokeStyle = '#ffffff'; c.stroke();});
});
/** Ruta del barco: u=0 lejos (mar «normal») → u=1 centro del hueco. */
export const ruta = (u: number): [number, number] => [lerp(-15.5, H0.lat, u) , lerp(66.5, H0.lon, u) + Math.sin(u * Math.PI) * 1.6];
export const indico = ({pinta = false, nx = 620} = {}) => {
  const W0 = {centro: [H0.lon, H0.lat] as [number, number]}; const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.01, 500); scene.background = new THREE.Color(FONDO);
  const M = new Mapa(scene, 'indico', {det: 'hueco', nx, centro: [H0.lon, H0.lat], pinta: pinta ? bandera('indico') : undefined}), N = nave(scene), W = new Mapa(scene, 'mundo', {nx: 360, borde: 5, lift: -0.06, hoyo: 'indico', ...W0}); W.mesh.renderOrder = -1;
  const s0 = M.set.bind(M); M.set = (o, c) => {s0(o, c); const {pk, cerca, fk, ...r} = o; void pk; void cerca; void fk; W.set(r, c);}; const c0 = M.corta.bind(M); M.corta = (...a) => {c0(...a); W.corta(...a);};
  const normal = (la: number, lo: number): Vec => {const e = 0.4, k = M.u.ex.value / 107; return [(-k * (geoide(la, lo + e) - geoide(la, lo - e))) / (2 * e), 1, (k * (geoide(la + e, lo) - geoide(la - e, lo))) / (2 * e)];};
  const barco = (u: number, L: number, t: number, op = 1) => {const [la, lo] = ruta(u), [a, b] = ruta(u + 0.01), p = M.p(la, lo, 0.02 * L); N.set(p, L, (Math.atan2(b - lo, a - la) * 180) / Math.PI, t, {op, n: normal(la, lo), estela: L > 1 ? 0.55 : 1}); return p;};
  return {scene, camera, W, M, N, barco, normal};
};
