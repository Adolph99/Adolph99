// «Y ya sé lo que estás pensando: ¿por qué el agua no rellena el hueco?»  Las corrientes van hacia el hueco… y se paran en el borde.
import {Built, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, linea, tiza, vista} from '../mapa';
import {altura} from '../datos';
import {H0, indico} from './_indico';
export const build = (): Built => {
  const K = indico({nx: 720}), {scene, camera, M} = K; const [ini, fin] = span('S11'), por = cue('S11', 'por'), agu = cue('S11', 'agua'), rel = cue('S11', 'rellena', 0, true), hue = cue('S11', 'hueco'); const q = tiza(scene, '?', 13, '#ffe08a');
  const N = 30, mar = Array.from({length: N}, (_, i) => {const g = (i / N) * Math.PI * 2 + 0.1; return Array.from({length: 24}, (_, j) => j / 23).every((k) => {const r = lerp(27, 11.4, k), w = g + 0.35 * (1 - k) * (1 - k); return altura('indico', H0.lat - 1.5 + Math.sin(w) * r * 0.9, H0.lon + 1 + Math.cos(w) * r) < 0.02;});}), li = Array.from({length: N}, () => linea(scene, 46, 0.12, '#a5f8ff', 1.7)), aro = linea(scene, 120, 0.13, '#ff7a5c', 1.8);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, smooth), f = ramp(t, por, agu + 0.2), s = ramp(t, agu + 0.15, rel, easeOut); M.set({t, ex: 13, rel: 0.3, col: 1, lin: 0.55, flu: 0.6, red: 0.3}); vista(camera, [0.5, -5, 1.5], lerp(92, 78, a), lerp(26, 50, a), lerp(24, -16, a), t, {sube: 0.055}); M.set({}, camera); K.barco(0.97, 2.4, t);
    li.forEach((l, i) => {const g = (i / N) * Math.PI * 2 + 0.1; l.set((k) => {const r = lerp(27, 11.4, k), w = g + 0.35 * (1 - k) * (1 - k); return M.p(H0.lat - 1.5 + Math.sin(w) * r * 0.9, H0.lon + 1 + Math.cos(w) * r, 0.25);}, f, (mar[i] ? 1 : 0) * lerp(0.95, 0.6, s), {cola: 1.9, f: t * 0.75 + rnd(i, 3)});});
    aro.set((k) => {const g = k * Math.PI * 2; return M.p(H0.lat - 2.4 + Math.sin(g) * 7.6, H0.lon + 0.6 + Math.cos(g) * 9.6, 0.3);}, s, 0.95, {d: 34}); q.set([0.6, M.y(4.8, 78.8) + 7.5, 1], ramp(t, rel - 0.2, hue + 0.1), 1, {cam: camera, s: lerp(1.25, 1, ramp(t, rel - 0.2, hue, easeOut))});
  }};
};
