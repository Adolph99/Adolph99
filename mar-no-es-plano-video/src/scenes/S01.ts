// «Vas en este barco. Ahora mismo estás bajando más de cien metros, y no te das cuenta.»
// El mundo desde arriba: una línea discontinua con un barco diminuto que avanza hacia el fondo del hueco mientras la cámara se aleja.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, zoom} from '../mapa';
import {indico} from './_indico';
/** Hasta dónde llega la ruta. */
export const UF = 0.94;
export const U0 = (t: number) => {const a = cue('S01', 'bajando') - 0.5, b = cue('S01', 'metros', 0, true) + 0.6; return lerp(0, UF - 0.02, ramp(t, a, b, smooth)) + 0.004 * t;};
/** Primer plano del vídeo (t puede ser negativo: el final enlaza con él). */
export const toma0 = (t: number) => ({lat: -3, lon: 74, d: 176 + 1.5 * t, inc: 20, az: 8 - 1.2 * t, sube: 0.04});
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [, fin] = span('S01'), aho = cue('S01', 'ahora'), baj = cue('S01', 'bajando'), met = cue('S01', 'metros', 0, true);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const z = ramp(t, aho - 0.2, met + 0.35, smooth), e = ramp(t, baj, met, smooth), A = toma0(t), d = zoom(A.d, 262, z) * (1 + 0.05 * ramp(t, met, fin));
    M.set({t, ex: 2.5 * e, rel: 0.035, col: e}); K.mira(lerp(A.lat, 7, z), lerp(A.lon, 79, z), d, lerp(A.inc, 14, z), lerp(A.az, -8, z), t, {sube: lerp(A.sube, 0.05, z)}); K.marca(U0(t), t);
  }};
};
