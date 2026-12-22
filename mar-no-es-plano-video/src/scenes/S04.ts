// «A ti también te enseñaron que el nivel del mar es igual en todas partes, ¿verdad? Pues no.»  El globo entero con una cuadrícula lisa → aparecen las alturas reales.
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {geoide} from '../datos';
import {LOOK_MAPA, tiza} from '../mapa';
import {indico} from './_indico';
const P: [number, number][] = [[4.8, 78.8], [-8.2, 147.2]];
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini, fin] = span('S04'), niv = cue('S04', 'nivel'), pue = cue('S04', 'pues'), no = cue('S04', 'no');
  const re = P.map(([a, b]) => {const g = Math.round(geoide(a, b)); return tiza(scene, `${g > 0 ? '+' : '−'}${Math.abs(g)} m`, 9.5, '#f8f3e6');});
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, (k) => k), s = ramp(t, pue - 0.1, no + 0.32, easeOut); M.set({t, ex: 9 * s, rel: 0.09, col: s, red: 0.4, niv: ramp(t, niv - 0.45, niv + 0.35) * (1 - 0.8 * s)});
    K.mira(1, lerp(76, 112, ramp(a, 0, 1, smooth)), 344 - 12 * s, 6, -4, t, {sube: 0.03}); K.marca(0, 0); P.forEach(([la, lo], i) => {const [x, y, z] = M.p(la + 7, lo + [6, -6][i], 7); re[i].set([x, y, z], ramp(t, no - 0.05 + i * 0.05, no + 0.25 + i * 0.05), 1, {cam: camera});});
  }};
};
