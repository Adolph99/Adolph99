// «Su fondo se hundió en la Tierra, y eso habría hecho subir roca caliente y más ligera.»  Corte por el meridiano 79° E, visto desde el este.
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, pared, tiza, vista} from '../mapa';
import {H0, indico} from './_indico';
export const build = (): Built => {
  const K = indico({nx: 640, pinta: true}), {scene, camera, M} = K; const [ini, fin] = span('S10'), fon = cue('S10', 'fondo'), hun = cue('S10', 'hundió'), tie = cue('S10', 'tierra', 0, true), sub = cue('S10', 'subir'), cal = cue('S10', 'caliente'), lig = cue('S10', 'ligera', 0, true);
  const P = pared(scene, M, 'lon', H0.lon, -30, 35.9, -42, {batK: 0.35}); const r1 = tiza(scene, 'FONDO DEL TETIS', 2.0, '#d5fbff'), r2 = tiza(scene, 'ROCA CALIENTE', 1.6, '#ffe9b8'), ri = tiza(scene, 'INDIA', 2.4);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, tie, smooth), b = ramp(t, tie, lig, smooth); M.set({t, ex: lerp(4, 9, b), rel: 0.32, col: 0.9, lin: 0.5, flu: 0.7, red: 0.3, pk: 0.75}); M.corta('lon', H0.lon, -1); P.u.losa.value = ramp(t, hun - 0.35, tie + 0.9, (k) => k); P.u.plu.value = ramp(t, sub - 0.45, lig + 0.1, (k) => k);
    vista(camera, [0, lerp(-6, -13.5, a), lerp(-11, lerp(-8.5, -7.5, b), a)], lerp(80, lerp(98, 94, b), a), lerp(50, 68, a), lerp(64, 90, a), t, {sube: 0.065}); M.set({}, camera); r1.set([0.3, -8.6, -7], ramp(t, fon + 0.1, hun + 0.4), 1 - ramp(t, sub - 0.5, sub - 0.1), {cam: camera}); r2.set([0.3, -15.6, -7.2], ramp(t, cal - 0.6, cal + 0.1), 1, {cam: camera}); ri.set([0, 0, 0], 0); void fin;
  }};
};
