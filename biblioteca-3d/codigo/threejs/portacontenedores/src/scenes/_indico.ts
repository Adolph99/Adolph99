// Decorado común: el Índico desde arriba, con India pintada y la ruta del viaje hacia el centro del hueco.
import * as THREE from 'three';
import {Mapa, Vec, FONDO, atmosfera, linea, nave, pintura, vista} from '../mapa';
import {D} from '../datos';
import {geoide} from '../datos';
import {lerp} from '../engine';
/** Eslora del barco en grados de mapa: lo mínimo para que se distinga. Es fija, así que encoge al alejarse (a escala real, 400 m, no se vería). */
export const ESLORA = 1.6;
export const H0 = {lat: 4.8, lon: 78.8};
export const bandera = (r: 'indico') => pintura(r, 4096, (c, ruta, X, Y) => {
  const [x0, x1, y0, y1] = [X(68), X(97.4), Y(35.6), Y(6.7)]; D.IND.forEach((q) => {ruta(q); c.save(); c.clip(); const h = (y1 - y0) / 3; ['#ff8a1c', '#f3efe6', '#12813a'].forEach((k, i) => {c.fillStyle = k; c.fillRect(x0, y0 + h * i, x1 - x0, h + 1);}); const cx = X(79.4), cy = (y0 + y1) / 2, R = h * 0.4; c.strokeStyle = '#1c2f8f'; c.lineWidth = 10; c.beginPath(); c.arc(cx, cy, R, 0, 7); c.stroke(); c.lineWidth = 3.5; for (let i = 0; i < 24; i++) {const a = (i * Math.PI) / 12; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); c.stroke();} c.restore(); ruta(q); c.lineJoin = 'round'; c.lineWidth = 8; c.strokeStyle = '#ffffff'; c.stroke();});
});
/** Ruta del viaje: u=0 lejos (mar «normal») → u=1 centro del hueco. */
export const ruta = (u: number): [number, number] => [lerp(-15.5, H0.lat, u) , lerp(66.5, H0.lon, u) + Math.sin(u * Math.PI) * 1.6];
export const indico = ({pinta = false, nx = 620} = {}) => {
  const W0 = {centro: [H0.lon, H0.lat] as [number, number]}; const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 0.5625, 0.01, 500); scene.background = new THREE.Color(FONDO);
  const M = new Mapa(scene, 'indico', {nx, centro: [H0.lon, H0.lat], pinta: pinta ? bandera('indico') : undefined}), N = nave(scene), W = new Mapa(scene, 'mundo', {nx: 540, borde: 5, lift: -0.06, hoyo: 'indico', ...W0}); W.mesh.renderOrder = -1;
  const s0 = M.set.bind(M); M.set = (o, c) => {s0(o, c); const {pk, cerca, ...r} = o; void pk; void cerca; W.set(r, c);}; const g0 = M.globo.bind(M); M.globo = (...a) => {g0(...a); W.globo(...a);}; const at = atmosfera(scene, M), tr = linea(scene, 160, 0.1, '#fff6e2', 1.15); tr.mesh.visible = N.g.visible = false; const c0 = M.corta.bind(M); M.corta = (...a) => {c0(...a); W.corta(...a);};
  const normal = (la: number, lo: number): Vec => {const e = 0.4, k = M.u.ex.value / 107; return [(-k * (geoide(la, lo + e) - geoide(la, lo - e))) / (2 * e) - (0.4 * (M.bulto(la, lo + e) - M.bulto(la, lo - e))) / (2 * e), 1, (k * (geoide(la + e, lo) - geoide(la - e, lo))) / (2 * e)];};
  /** Barco diminuto en (la, lo); `L` = eslora en grados. */
  const barco = (la: number, lo: number, rumbo: number, t: number, op = 1, L = ESLORA) => {const p = M.p(la, lo, 0.012 * L), q = M.p(la, lo, 0.012 * L + 1), n = normal(la, lo); N.set(p, L, rumbo, t, {op, n: [q[0] - p[0] + n[0], q[1] - p[1], q[2] - p[2] + n[2]], estela: 0.8, largo: 1.7});};
  /** Ruta discontinua que avanza hasta `u` (los trazos no se mueven, se van dibujando), con el barquito en la punta. Llamar después de `mira`/`vista`. */
  const marca = (u: number, t: number, op = 1, desde = -0.75, L = ESLORA) => {
    tr.set((s) => {const [x, y] = ruta(lerp(desde, 1, s)); return M.p(x, y, 0.05);}, (u - 0.022 * L - desde) / (1 - desde), op, {d: Math.round(20 * (1 - desde)), r: (camera.userData.d as number) * 0.001}); const [la, lo] = ruta(u), [a, b] = ruta(u + 0.01); barco(la, lo, (Math.atan2(b - lo, a - la) * 180) / Math.PI, t, op, L);
  };
  /** Cámara sobre el globo: mira (lat, lon) desde `d`. */
  const mira = (lat: number, lon: number, d: number, inc: number, az: number, t: number, o: Parameters<typeof vista>[6] = {}) => {M.globo(1, lat, lon); vista(camera, [lon - H0.lon, ((1 - M.u.papa.value) * M.u.ex.value * geoide(lat, lon)) / 107, H0.lat - lat], d, inc, az, t, o); M.set({}, camera); at.set();};
  return {scene, camera, W, M, N, tr, at, marca, barco, mira, normal};
};
