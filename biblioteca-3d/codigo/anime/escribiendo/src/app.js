import * as THREE from 'three'; import {Motor} from './motor.js'; import {creaPlanos} from './planos.js'; import {DUR, FPS, PLANOS} from './tiempos.js'; import {textos} from './textos.js';
let M, P, act = null, ult = -1;
window.iniciar = async (W, H) => {for (const [f, st] of [['fraunces-latin-wght-normal', 'normal'], ['fraunces-latin-wght-italic', 'italic']]) {const o = new FontFace('Fraunces', `url(/public/fonts/${f}.woff2)`, {weight: '100 900', style: st}); await o.load(); document.fonts.add(o);} M = new Motor(W, H); P = await creaPlanos(M);};
const cual = f => {let i = 0; PLANOS.forEach(([, a], k) => {if (f >= Math.round(a * FPS)) i = k;}); return i;};
/** Determinista: cada plano se simula desde su inicio. salta = no dibuja, solo avanza. */
const avanza = f => {const i = cual(f), [id, a] = PLANOS[i], f0 = Math.round(a * FPS), pl = P[id], dt = 1 / FPS;
  if (act !== id || f < ult) {pl.entra(); pl.pose(0, 0, a); pl.actores.forEach(x => x.reinicia()); for (let k = 0; k < 45; k++) pl.pose(0, dt, a); act = id; ult = f0; pl.pose(0, 0, a);}
  while (ult < f) {ult++; pl.pose((ult - f0) / FPS, dt, ult / FPS);}
  const b = PLANOS[i + 1]?.[1] ?? DUR, t = (f - f0) / FPS; return [pl, t, t / (b - a)];};
window.fotograma = (f, calidad = .93) => {const [pl, t, k] = avanza(f), o = pl.camara(t, k, f / FPS); M.g.clearRect(0, 0, M.W, M.H); textos(M.g, M.W, M.H, f / FPS); M.render(o.s, o.cam, {...o, t: f / FPS}); return M.r.domElement.toDataURL('image/jpeg', calidad);};
// Cámara de inspección (solo para revisar): encuadra un hueso desde un ángulo; sin desenfoque ni textos
window.espia = (f, quien, h, dir, dist = .55) => {const [pl, t, q] = avanza(f), o = pl.camara(t, q, f / FPS), A = P.elenco[quien], c = A.p(h), k = new THREE.PerspectiveCamera(32, 9 / 16, .02, 260); k.position.copy(dir === 'cam' ? o.cam.position.clone().sub(c).normalize().multiplyScalar(dist).add(c) : new THREE.Vector3(...dir).normalize().multiplyScalar(dist).add(c)); k.lookAt(c); M.g.clearRect(0, 0, M.W, M.H); M.render(o.s, k, {...o, foco: dist, ap: 0, mx: .0001, negro: 0, vi: 0, t: f / FPS}); return M.r.domElement.toDataURL('image/jpeg', .92);};
