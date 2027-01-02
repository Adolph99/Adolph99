import * as THREE from 'three'; import {Motor} from './motor.js'; import {creaPlanos} from './planos.js'; import {DUR, FPS, PLANOS} from './tiempos.js'; import {textos} from './textos.js';
let M, P, act = null, ult = -1;
window.iniciar = async (W, H) => { for (const [f, st] of [['fraunces-latin-wght-normal', 'normal'], ['fraunces-latin-wght-italic', 'italic']]) { const o = new FontFace('Fraunces', `url(/public/fonts/${f}.woff2)`, {weight: '100 900', style: st}); await o.load(); document.fonts.add(o); } M = new Motor(W, H); P = await creaPlanos(M); };
const cual = (f) => { let i = 0; PLANOS.forEach(([, a], k) => { if (f >= Math.round(a * FPS)) i = k; }); return i; };
window.fotograma = (f, calidad = .93) => { // determinista: cada plano se simula desde su inicio
  const i = cual(f), [id, a] = PLANOS[i], f0 = Math.round(a * FPS), b = PLANOS[i + 1]?.[1] ?? DUR, pl = P[id], dt = 1 / FPS;
  if (act !== id || f < ult) { pl.entra?.(); pl.pose(0, 0, a); P.actores.forEach((x) => x.reinicia()); for (let k = 0; k < 45; k++) pl.pose(0, dt, a); pl.fija?.(); act = id; ult = f0; pl.pose(0, 0, a); }
  while (ult < f) { ult++; pl.pose((ult - f0) / FPS, dt, ult / FPS); }
  const t = (f - f0) / FPS, o = pl.camara(t, t / (b - a), f / FPS); M.g.clearRect(0, 0, M.W, M.H); textos(M.g, M.W, M.H, f / FPS); M.render(o.s, o.cam, {...o, t: f / FPS}); return M.r.domElement.toDataURL('image/jpeg', calidad);
};
window.THREE = THREE; window.P_ = () => P; window.PLANOS_ = {PLANOS, DUR};
// Cámara de inspección (solo para revisar): encuadra un hueso desde un ángulo; sin desenfoque ni textos
window.espia = (f, quien, hueso, dir, dist = .55) => { window.fotograma(f); const i = cual(f), [id, a] = PLANOS[i], o = P[id].camara((f - Math.round(a * FPS)) / FPS, .5, f / FPS), A = P.actores[{abu: 0, nie: 1, vec: 2}[quien]], c = A.p(hueso), k = new THREE.PerspectiveCamera(32, 9 / 16, .02, 260); A.r.visible = true; k.position.copy(dir === 'cam' ? o.cam.position.clone().sub(c).normalize().multiplyScalar(dist).add(c) : new THREE.Vector3(...dir).normalize().multiplyScalar(dist).add(c)); k.lookAt(c); M.g.clearRect(0, 0, M.W, M.H); M.render(o.s, k, {...o, cam: k, foco: dist, ap: 0, mx: .0001, negro: 0, vi: 0, ex: 1.25, t: f / FPS}); return M.r.domElement.toDataURL('image/jpeg', .92); };
