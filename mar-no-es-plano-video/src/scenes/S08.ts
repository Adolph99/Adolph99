// «Donde la Tierra tiene más masa, atrae más agua, y el mar se levanta. Donde tiene menos, se hunde. Y debajo de tu barco, falta masa.»
// Corte REAL del planeta: la altura del mar es la del geoide a lo largo de esa línea, de Nueva Guinea a la India.
import {Built, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, Vec, linea, pared, tiza, vista} from '../mapa';
import {H0, indico} from './_indico';
export const build = (): Built => {
  const K = indico({nx: 720}), {scene, camera, M} = K; const [ini, fin] = span('S08'), pie = cue('S08', 'piénsalo'), don = cue('S08', 'donde'), mas = cue('S08', 'más'), masa = cue('S08', 'masa', 0, true), atr = cue('S08', 'atrae'), lev = cue('S08', 'levanta', 0, true), d2 = cue('S08', 'donde', 1), men = cue('S08', 'menos'), hun = cue('S08', 'hunde', 0, true), deb = cue('S08', 'debajo'), bar = cue('S08', 'barco'), fal = cue('S08', 'falta');
  const LA = -1.5, P = pared(scene, M, 'lat', LA, 46, 155, -30, {batK: 0.32}); const A = 141.5, B = 79; P.u.ma.value.set(A, -8.5, 12); P.u.me.value.set(B, -14.5, 13);
  const r1 = tiza(scene, 'MÁS MASA', 2.7, '#fff1cf'), r2 = tiza(scene, 'MENOS MASA', 2.5, '#dfe6ff'), r3 = tiza(scene, 'FALTA MASA', 2.9), rg = tiza(scene, 'NUEVA\nGUINEA', 2.0); const ag = Array.from({length: 11}, () => linea(scene, 40, 0.09, '#bdfcff', 1.5)), tir = Array.from({length: 9}, () => linea(scene, 24, 0.08, '#ffc46b', 1.6));
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const m = ramp(t, mas - 0.3, masa, easeOut), s = ramp(t, atr - 0.1, lev, smooth), v = ramp(t, lev + 0.02, men, smooth), n = ramp(t, d2, men + 0.25, easeOut), h = ramp(t, men, hun, smooth), f = ramp(t, deb - 0.2, bar, smooth), q = ramp(t, bar, fal + 0.3, smooth);
    const ex = 9.5 * Math.max(s * (1 - v) + v * h, lerp(0, h, v)); M.set({t, ex, rel: 0.3, col: 0.95 * Math.max(s * (1 - v), h, v * 0.4), lin: 0.5 * Math.max(s * (1 - v), h), flu: 0.7, red: 0.3}); M.corta('lat', LA, 1); P.u.mas.value = m * (1 - v); P.u.men.value = Math.max(n, 0);
    const lo = lerp(A, B, v); K.barco(0.97, 2.8, t, ramp(v, 0.5, 0.9)); vista(camera, [lo - H0.lon, lerp(lerp(-1.2, 2.6, s), lerp(-4.2, -5.2, q), v), H0.lat - LA], lerp(lerp(60, 55, m), lerp(54, 50, f), v), lerp(56, 60, v), lerp(lerp(9, 3, s), -3, v), t, {sube: 0.075}); M.set({}, camera);
    const z0 = H0.lat - LA + 0.1; ag.forEach((l, i) => {const g = Math.PI * (0.06 + (0.88 * i) / 10), R = 15; l.set((k) => {const r = lerp(R, 3.4, k), lo2 = A + Math.cos(g) * r * 0.9, la2 = LA + 0.2 + Math.sin(g) * r * 0.75; return M.p(la2, lo2, 0.25);}, ramp(t, atr - 0.2, atr + 0.35), 0.85 * (1 - v), {cola: 2.2, f: t * 0.9 + rnd(i, 2)});});
    tir.forEach((l, i) => {const g = Math.PI * (0.16 + (0.68 * i) / 8); l.set((k) => {const r = lerp(9.5, 5.6, k); return [A - H0.lon + Math.cos(g) * r * 1.15, -8.5 + Math.sin(g) * r * 0.72, z0] as Vec;}, m, 0.9 * m * (1 - v), {cola: 1.8, f: t * 0.8 + rnd(i, 5)});});
    rg.set([A - H0.lon + 1, 2.2 + M.y(-4, A), H0.lat + 5.0], 0, 0); r1.set([A - H0.lon, -7.4, z0], ramp(t, mas - 0.05, masa), 1 - v, {cam: camera}); r2.set([0, -10.6, z0], ramp(t, d2 + 0.2, men + 0.25), 1 - ramp(t, deb - 0.3, deb), {cam: camera}); r3.set([0, -13.2, z0], ramp(t, fal - 0.05, fal + 0.45), 1, {cam: camera}); void ini; void fin; void pie; void don;
  }};
};
