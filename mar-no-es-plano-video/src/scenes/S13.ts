// «Así que, la próxima vez que mires el mar y lo veas plano… acuérdate de este barco.»  → termina EXACTAMENTE en el primer fotograma (bucle).
import {Built, lerp, ramp, smooth} from '../engine';
import {DURATION, cue, span} from '../timing';
import {LOOK_MAPA} from '../mapa';
import {indico} from './_indico';
import {U0, toma0} from './S01';
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [ini] = span('S13'), acu = cue('S13', 'acuérdate');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const A = toma0(t - DURATION), b = ramp(t, ini, acu + 0.6, smooth), o = ramp(b, 0.4, 0.8); M.set({t, ex: 0, rel: 0.09, col: 0, niv: 1 - b});
    K.mira(lerp(2, A.lat, b), lerp(90, A.lon, b), lerp(320, A.d, b), lerp(8, A.inc, b), lerp(-6, A.az, b), t - DURATION, {sube: A.sube}); K.marca(U0(t - DURATION), t - DURATION, {k: A.k, op: o});
  }};
};
