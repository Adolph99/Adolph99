import {Motor} from './motor.js'; import {creaPlanos} from './planos.js'; import {DUR, FPS, PLANOS} from './tiempos.js'; import {textos} from './textos.js'; import * as THREE from 'three';
let M, P, act = null, ult = -1; const fotos = {};
window.iniciar = async (W, H) => {for (const [n, f, o] of [['Fraunces', 'fraunces-latin-wght-normal', {weight: '100 900'}], ['Fraunces', 'fraunces-latin-wght-italic', {weight: '100 900', style: 'italic'}], ['Caveat', 'Caveat-700', {weight: '700'}]]) {const a = new FontFace(n, `url(/public/fonts/${f}.woff2)`, o); await a.load(); document.fonts.add(a);} M = new Motor(W, H); P = await creaPlanos(fotos);};
const entra = (pl, a) => {pl.entra(); pl.pose(0, 0, a); pl.actores.forEach(x => x.reinicia()); for (let k = 0; k < 45; k++) pl.pose(0, 1 / FPS, a); pl.pose(0, 0, a);};
const pinta = (o, tg, encima) => {M.g.clearRect(0, 0, M.W, M.H); encima?.(); M.render(o.s, o.cam, {...o, t: tg});};
/** Una foto es el plano detenido en el segundo t y recortado en cuadrado: se hace una vez y sirve para todas las escenas que la enseñan. */
const revela = id => {const {plano, t, q: [x, y, l]} = P.FOTOS[id], pl = P[plano], a = PLANOS.find(p => p[0] === plano)?.[1] ?? 5, k = M.W / 1080; entra(pl, a); const n = Math.round(t * FPS); for (let i = 1; i <= n; i++) pl.pose(i / FPS, 1 / FPS, a + i / FPS); pinta({...pl.camara(t, .5, a + t), negro: 0}, a + t); const c = document.createElement('canvas'); c.width = c.height = 1000; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(M.r.domElement, (x - l / 2) * k, (y - l / 2) * k, l * k, l * k, 0, 0, 1000, 1000); fotos[id] = c; act = null;};
const cual = f => {let i = 0; PLANOS.forEach(([, a], k) => {if (f >= Math.round(a * FPS)) i = k;}); return i;};
/** Determinista: cada plano se simula desde su inicio. */
const avanza = f => {const i = cual(f), [id, a] = PLANOS[i], f0 = Math.round(a * FPS), pl = P[id]; for (const q of pl.fotos ?? []) if (!fotos[q]) revela(q);
  if (act !== id || f < ult) {entra(pl, a); act = id; ult = f0;} while (ult < f) {ult++; pl.pose((ult - f0) / FPS, 1 / FPS, ult / FPS);}
  const b = PLANOS[i + 1]?.[1] ?? DUR, t = (f - f0) / FPS; return [pl, t, t / (b - a)];};
window.fotograma = (f, calidad = .93) => {const [pl, t, k] = avanza(f), tg = f / FPS; pinta(pl.camara(t, k, tg), tg, () => {pl.encima?.(M.g, M.W, M.H, t); textos(M.g, M.W, M.H, tg);}); return M.r.domElement.toDataURL('image/jpeg', calidad);};
/** Solo para revisar: encuadra un hueso desde una dirección, sin desenfoque ni textos. */
window.espia = (f, quien, h, dir, dist = .55) => {const [pl, t, q] = avanza(f), o = pl.camara(t, q, f / FPS), c = P.elenco[quien].p(h), k = new THREE.PerspectiveCamera(32, 9 / 16, .02, 260); k.position.copy(new THREE.Vector3(...dir).normalize().multiplyScalar(dist).add(c)); k.lookAt(c); pinta({...o, cam: k, foco: dist, ap: 0, mx: .0001, negro: 0, vi: 0}, f / FPS); return M.r.domElement.toDataURL('image/jpeg', .92);};
