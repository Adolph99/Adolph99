// «Y ya sé lo que estás pensando: ¿por qué el agua no rellena el hueco?»  El agua va hacia el hueco… y se para en el borde.
import {Built, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, linea} from '../mapa';
import {altura} from '../datos';
import {H0, indico} from './_indico';
import {UF} from './S01';
const N = 30, punto = (i: number, k: number): [number, number] => {const g = (i / N) * Math.PI * 2 + 0.1, r = lerp(29, 13, k); return [H0.lat - 1.5 + Math.sin(g) * r * 0.9, H0.lon + 1 + Math.cos(g) * r];};
export const build = (): Built => {
  const K = indico({nx: 720}), {scene, camera, M} = K; const [ini, fin] = span('S11'), por = cue('S11', 'por'), agu = cue('S11', 'agua'), rel = cue('S11', 'rellena', 0, true);
  const mar = Array.from({length: N}, (_, i) => Array.from({length: 24}, (_, j) => j / 23).every((k) => altura('indico', ...punto(i, k)) < 0.02)), li = Array.from({length: N}, () => linea(scene, 24, 0.12, '#bfeaff', 1.4));
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, smooth), f = ramp(t, por, agu + 0.2), s = ramp(t, agu + 0.15, rel, easeOut); M.set({t, ex: 7, rel: 0.09, col: 1}); K.mira(lerp(8, 5, a), lerp(74, 80, a), lerp(185, 150, a), lerp(8, 34, a), lerp(12, -8, a), t, {sube: 0.05}); K.marca(UF + 0.02, t, {k: 1.3});
    li.forEach((l, i) => l.set((k) => M.p(...punto(i, k), 0.2), f, (mar[i] ? 1 : 0) * lerp(0.95, 0.6, s), {cola: 1.9, f: t * 0.75 + rnd(i, 3)}));
  }};
};
