// «Tranquilo, no te estás hundiendo. Mira a tu alrededor: no hay ni una ola.»  La cámara rodea el barco sobre el mapa, con la curva de la Tierra al fondo.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA} from '../mapa';
import {indico, ruta} from './_indico';
import {UF} from './S01';
export const V2 = {d: 98, inc: 50, az: 52, k: 1.7};
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini, fin] = span('S02'), mir = cue('S02', 'mira');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, (k) => k), g = ramp(t, mir - 0.4, fin, smooth), u = UF + 0.01 * a, [la, lo] = ruta(u); M.set({t, ex: 7, rel: 0.09, col: 1});
    K.mira(la + 3, lo + 1, lerp(86, V2.d, g), lerp(58, V2.inc, g), lerp(-34, V2.az, g) + 5 * (a - 1), t, {sube: 0.03}); K.marca(u, t, {k: V2.k, desde: 0.2});
  }};
};
