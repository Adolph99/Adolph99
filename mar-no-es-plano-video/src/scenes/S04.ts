// «A ti también te enseñaron que el nivel del mar es igual en todas partes, ¿verdad? Pues no.»  El globo entero con el mar de un solo azul → aparecen las alturas reales → toda la Tierra se abolla: el geoide.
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
    const a = ramp(t, ini, no + 1.9, (k) => k), p = ramp(t, no + 1.7, no + 3.1, smooth), gi = ramp(t, no + 1.9, fin + 0.9, smooth), s = ramp(t, pue - 0.1, no + 1.0, smooth); M.set({t, ex: lerp(5.5 * s, 9.62, p) /* 9,62 = ×10.000 */, papa: ramp(p, 0, 0.8), rel: 0.035, col: s, cal: 1, niv: ramp(t, niv - 0.45, niv + 0.7) * (1 - s)});
    K.mira(lerp(1, 10, gi), lerp(76, 112, ramp(a, 0, 1, smooth)) - 125 * gi, 344 - 12 * s + 14 * p, 6, -4, t, {sube: 0.03}); K.tr.mesh.visible = false; P.forEach(([la, lo], i) => {const [x, y, z] = M.p(la + 7, lo + [6, -6][i], 7); re[i].set([x, y, z], ramp(t, no + 0.2 + i * 0.25, no + 0.6 + i * 0.25), 1 - ramp(t, no + 1.6, no + 1.95), {cam: camera});});
  }};
};
