// «Tranquilo, no te estás hundiendo. Mira a tu alrededor: no hay ni una ola.»  El globo gira despacio, visto desde arriba, y la línea sigue avanzando.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA} from '../mapa';
import {indico} from './_indico';
import {UF} from './S01';
export const V2 = {lat: 3, lon: 78, d: 172, inc: 14, az: 22};
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini, fin] = span('S02'), mir = cue('S02', 'mira');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, fin, (k) => k), g = ramp(t, mir - 0.4, fin, smooth); M.set({t, ex: 2.5, rel: 0.035, col: 1});
    K.mira(V2.lat, V2.lon, lerp(200, V2.d, a), lerp(24, V2.inc, a), lerp(-10, V2.az, g) + 3 * (a - 1), t, {sube: 0.045}); K.marca(UF + 0.01 * a, t);
  }};
};
