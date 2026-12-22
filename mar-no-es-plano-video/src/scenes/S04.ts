// «A ti también te enseñaron que el nivel del mar es igual en todas partes, ¿verdad? Pues no.»  «0 m» por todo el mapa → aparecen las alturas reales.
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {geoide} from '../datos';
import {LOOK_MAPA, linea, nivel, tiza, vista} from '../mapa';
import {H0, indico} from './_indico';
const P: [number, number][] = [[4.8, 78.8], [-8.2, 147.2], [22, 128], [-26, 100]];
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini, fin] = span('S04'), niv = cue('S04', 'nivel'), par = cue('S04', 'partes'), pue = cue('S04', 'pues'), no = cue('S04', 'no');
  const pl = nivel(scene, 260, 190, 5), ti = tiza(scene, 'NIVEL DEL MAR', 7); const ce = P.map(() => tiza(scene, '0 m', 6.4)), re = P.map(([a, b]) => {const g = Math.round(geoide(a, b)); return tiza(scene, `${g > 0 ? '+' : '−'}${Math.abs(g)} m`, 7, g > 0 ? '#ffd9a0' : '#cfe0ff');}), li = P.map(() => linea(scene, 2, 0.16, '#ffffff', 1.2));
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, par, smooth), s = ramp(t, pue - 0.1, no + 0.32, easeOut); M.set({t, ex: 15 * s, rel: 0.3, col: s, lin: 0.8 * s, flu: 0.8, red: 0.6}, camera);
    vista(camera, [34, 0, -5], lerp(268, 256, a) - 6 * s, lerp(8, 26, a) + 16 * s, lerp(0, -7, a), t, {sube: 0.055}); M.set({}, camera); pl.set(0.75 * ramp(t, niv - 0.4, niv + 0.4), 32, 5, 75);
    ti.set([32, 0.4, 36], ramp(t, niv - 0.05, niv + 0.6), 1 - ramp(t, pue - 0.25, pue), {az: -7}); P.forEach(([la, lo], i) => {const x = lo - H0.lon, xt = x + [7, -9, 0, 0][i], z = H0.lat - la, y = M.y(la, lo), k0 = cue('S04', 'igual') + i * 0.24; ce[i].set([xt, 0.4, z], ramp(t, k0, k0 + 0.25), 1 - ramp(t, pue - 0.1, pue + 0.08)); re[i].set([xt, Math.max(y, 0) + 4.5, z], ramp(t, no - 0.05 + i * 0.05, no + 0.25 + i * 0.05), 1, {cam: camera}); li[i].set((k) => [x, lerp(0, y, k), z], s, 0.9);}); void fin;
  }};
};
