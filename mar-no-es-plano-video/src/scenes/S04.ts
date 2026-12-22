// «A ti también te enseñaron que el nivel del mar es igual en todas partes, ¿verdad? Pues no.»  El globo entero con el mar de un solo azul → aparecen las alturas reales.
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {geoide} from '../datos';
import {LOOK_MAPA, tiza} from '../mapa';
import {indico} from './_indico';
const P: [number, number][] = [[4.8, 78.8], [-8.2, 147.2]];
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini, fin] = span('S04'), niv = cue('S04', 'nivel'), pue = cue('S04', 'pues'), no = cue('S04', 'no');
  const re = P.map(([a, b]) => {const v = geoide(a, b), g = v < 0 ? Math.trunc(v) : Math.round(v); /* −106 m, como en el gancho */ return tiza(scene, `${g > 0 ? '+' : '−'}${Math.abs(g)} m`, 9.5, '#f8f3e6');});
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, (k) => k), s = ramp(t, pue - 0.1, no + 1.5, smooth); M.set({t, ex: 5.5 * s, rel: 0.035, col: s, cal: 1, niv: ramp(t, niv - 0.45, niv + 0.7) * (1 - s)});
    K.mira(1, lerp(76, 112, ramp(a, 0, 1, smooth)), 344 - 12 * s, 6, -4, t, {sube: 0.03}); P.forEach(([la, lo], i) => {const [x, y, z] = M.p(la + 7, lo + [6, -6][i], 7); re[i].set([x, y, z], ramp(t, no + 0.35 + i * 0.5, no + 1.0 + i * 0.5), 1, {cam: camera});});
  }};
};
