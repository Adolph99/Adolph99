// «Vas en este barco. Ahora mismo estás bajando más de cien metros, y no te das cuenta.»
// El barco desde el aire → alejamiento enorme: el barco real se desvanece, queda su ruta discontinua, y se acaba viendo la curva de la Tierra.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, zoom} from '../mapa';
import {dibujo, indico, real, ruta} from './_indico';
export const D0 = (t: number) => 1.12 - 0.04 * Math.min(t, 2); // distancia de la cámara en el primer plano
export const U0 = (t: number) => {const a = cue('S01', 'bajando') - 0.2, b = cue('S01', 'metros', 0, true) + 0.5; return lerp(0, 0.95, ramp(t, a, b, smooth)) + 0.002 * t;};
export const build = (): Built & {K: ReturnType<typeof indico>} => {
  const K = indico(), {scene, camera, M} = K; const [, fin] = span('S01'), aho = cue('S01', 'ahora'), baj = cue('S01', 'bajando'), met = cue('S01', 'metros', 0, true);
  return {K, scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const z = ramp(t, aho - 0.35, met + 0.35, smooth), u = U0(t), e = ramp(t, baj, met, smooth), d = zoom(D0(t), 205, z) * (1 + 0.05 * ramp(t, met, fin)), r = real(d), s = ramp(z, 0.45, 1, smooth);
    M.set({t, ex: 7 * e, rel: 0.09, cerca: 1 - ramp(z, 0.17, 0.37), col: e, red: 0.5 * z}); const [la, lo] = ruta(u);
    K.mira(lerp(la, 11, s), lerp(lo, 80, s), d, lerp(50, 14, ramp(z, 0, 0.45, smooth)) + 22 * ramp(z, 0.6, 1, smooth), lerp(26, -12, z), t, {sube: lerp(0.02, 0.05, z)}); K.barco(u, t, r); K.marca(u, dibujo(d));
  }};
};
