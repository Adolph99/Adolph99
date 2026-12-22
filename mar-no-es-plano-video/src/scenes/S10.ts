// «Su fondo se hundió en la Tierra, y eso habría hecho subir roca caliente y más ligera.»  Corte por el meridiano 79° E, visto desde el este.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, pared, vista} from '../mapa';
import {H0, indico} from './_indico';
export const build = (): Built => {
  const K = indico({nx: 640, pinta: true}), {scene, camera, M} = K; const [ini, fin] = span('S10'), fon = cue('S10', 'fondo'), hun = cue('S10', 'hundió'), tie = cue('S10', 'tierra', 0, true), sub = cue('S10', 'subir'), cal = cue('S10', 'caliente'), lig = cue('S10', 'ligera', 0, true);
  const P = pared(scene, M, 'lon', H0.lon, -30, 35.9, -42, {batK: 0.35});
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, tie + 0.5, smooth), b = ramp(t, tie + 0.5, lig + 1.2, smooth); M.set({t, ex: lerp(4, 9, b), rel: 0.06, col: 0.9, pk: 0.75}); M.corta('lon', H0.lon, -1); P.u.losa.value = ramp(t, hun - 0.35, tie + 1.5, (k) => k); P.u.plu.value = ramp(t, sub - 0.45, lig + 1.0, (k) => k);
    vista(camera, [0, lerp(-6, -13.5, a), lerp(-11, lerp(-8.5, -7.5, b), a)], lerp(118, lerp(118, 112, b), a), lerp(50, 68, a), lerp(64, 90, a), t, {sube: 0.065}); M.set({}, camera); void fin;
  }};
};
