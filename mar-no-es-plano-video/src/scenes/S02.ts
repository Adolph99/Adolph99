// «Tranquilo, no te estás hundiendo. Mira a tu alrededor: no hay ni una ola.»  La cámara da la vuelta al barco sobre un mar en calma y se abre.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, zoom} from '../mapa';
import {indico, ruta} from './_indico';
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini, fin] = span('S02'), mir = cue('S02', 'mira');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, (k) => k), g = ramp(t, mir - 0.3, fin, smooth), u = 0.95 + 0.002 * a, [la, lo] = ruta(u); M.set({t, ex: 0, rel: 0, cerca: 1, red: 0, col: 0});
    K.mira(la, lo, zoom(1.05, 2.3, g), lerp(40, 60, ramp(t, ini, mir + 0.4, smooth)) - 26 * g, lerp(8, 96, g) + 5 * a, t, {sube: 0.03}); K.barco(u, t); K.marca(u, 0);
  }};
};
