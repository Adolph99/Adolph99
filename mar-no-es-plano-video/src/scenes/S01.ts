// «Vas en este barco. Ahora mismo estás bajando más de cien metros, y no te das cuenta.»
// Desde el primer fotograma se ve el globo: el barco navega hacia el fondo del hueco y la cámara se aleja aún más.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, zoom} from '../mapa';
import {indico, ruta} from './_indico';
/** Hasta dónde llega el barco en su ruta (más allá taparía Sri Lanka). */
export const UF = 0.72;
export const U0 = (t: number) => {const a = cue('S01', 'bajando') - 0.5, b = cue('S01', 'metros', 0, true) + 0.6; return lerp(0, UF - 0.02, ramp(t, a, b, smooth)) + 0.004 * t;};
/** Primer plano del vídeo (t puede ser negativo: el final enlaza con él). */
export const toma0 = (t: number) => {const [la, lo] = ruta(U0(t)); return {lat: la + 5, lon: lo + 1.5, d: 108 + 1.5 * t, inc: 46, az: 20 - 1.2 * t, sube: 0.03, k: 1.75};};
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [, fin] = span('S01'), aho = cue('S01', 'ahora'), baj = cue('S01', 'bajando'), met = cue('S01', 'metros', 0, true);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const z = ramp(t, aho - 0.2, met + 0.35, smooth), e = ramp(t, baj, met, smooth), A = toma0(t), d = zoom(A.d, 205, z) * (1 + 0.05 * ramp(t, met, fin));
    M.set({t, ex: 7 * e, rel: 0.09, col: e}); K.mira(lerp(A.lat, 9, z), lerp(A.lon, 79, z), d, lerp(A.inc, 34, z), lerp(A.az, -12, z), t, {sube: lerp(A.sube, 0.05, z)}); K.marca(U0(t), t, {k: lerp(A.k, 1.15, z)});
  }};
};
