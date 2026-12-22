// «Imagínate que vas en este barco. Ahora mismo estás bajando más de cien metros, y no te das cuenta.»
// Foto de satélite del barco → la cámara se aleja y se ve que navega hacia el fondo de un hueco.
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, linea, nivel, tiza, vista, zoom} from '../mapa';
import {indico, ruta} from './_indico';
export const U0 = (t: number) => {const a = cue('S01', 'bajando') - 0.2, b = cue('S01', 'metros', 0, true) + 0.2; return lerp(0, 0.93, ramp(t, a, b, smooth)) + 0.004 * t;};
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K; const [, fin] = span('S01'), aho = cue('S01', 'ahora'), baj = cue('S01', 'bajando'), met = cue('S01', 'metros', 0, true);
  const niv = nivel(scene, 130, 90, 2.5), r0 = tiza(scene, 'NIVEL NORMAL', 1.25), est = linea(scene, 90, 0.07, '#8ff4ff', 1.6), cae = linea(scene, 2, 0.05, '#ffffff', 1.3);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const z = ramp(t, aho - 0.1, met - 0.1, smooth), u = U0(t), e = ramp(t, baj - 0.5, met - 0.2, smooth); const d = zoom(0.62 - 0.02 * Math.min(t, 2), 34, z) - 1.2 * ramp(t, met, fin), L = zoom(0.21, 2.6, z);
    M.set({t, ex: 10 * e, rel: 0.16, cerca: 1 - ramp(z, 0.12, 0.45), flu: 0.9 * ramp(z, 0.3, 0.8), col: 0.8 * e, lin: 0.8 * e, red: 0.5 * z}, camera);
    const p = K.barco(u, L, t), sz = ramp(t, baj - 0.3, met, smooth); vista(camera, [p[0], lerp(p[1], p[1] * 0.4, sz), lerp(p[2], p[2] - 2, sz)], d, 52 * ramp(z, 0.25, 1, smooth), lerp(26, -24, z), t, {sube: lerp(0.02, 0.0, z)}); M.set({}, camera);
    const o = ramp(t, baj, met - 0.2); niv.set(0.62 * o, 0, 0, 34); r0.set([p[0] + 0.1, 0.05, p[2] - 3.2], ramp(t, met - 0.35, met + 0.15), 1, {az: -24});
    est.set((s) => {const v = Math.max(0.0, s * u), [la, lo] = ruta(v); return M.p(la, lo, 0.05);}, ramp(z, 0.75, 0.95), 0.95, {r: d * 0.0021}); cae.set((s) => [p[0], lerp(0, p[1] + 0.3, s), p[2]], ramp(t, met - 0.5, met), 0.8, {d: 0});
  }};
};
