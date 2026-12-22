// «Tranquilo, no te estás hundiendo. Mira a tu alrededor: no hay ni una ola.»  La cámara da la vuelta al barco sobre un mar en calma.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, vista, zoom} from '../mapa';
import {indico} from './_indico';
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini, fin] = span('S02'), mir = cue('S02', 'mira'), hay = cue('S02', 'hay');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, (k) => k), g = ramp(t, mir - 0.3, fin, smooth), z = ramp(t, hay - 0.4, fin, smooth); M.set({t, ex: 0, cerca: 1, red: 0, col: 0}, camera);
    const p = K.barco(0.9 + 0.004 * a, 0.21, t); vista(camera, p, zoom(0.62 + 0.14 * g, 1.05, z), lerp(6, 40, ramp(t, ini, mir + 0.4, smooth)) - 26 * z, lerp(8, 130, g) + 5 * a, t, {sube: 0.03}); M.set({}, camera);
  }};
};
