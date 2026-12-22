// «Estás cruzando un hueco gigante en el mar, al sur de la India. Sí, un hueco. Porque el mar no es plano.»
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, zoom} from '../mapa';
import {indico} from './_indico';
import {UF} from './S01';
import {V2} from './S02';
export const build = (): Built => {
  const K = indico({pinta: true}), {scene, camera, M} = K; const [ini, fin] = span('S03'), gig = cue('S03', 'gigante', 0, true), ind = cue('S03', 'india'), h2 = cue('S03', 'hueco', 1), por = cue('S03', 'porque');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini - 0.05, gig, smooth), b = ramp(t, por - 0.2, fin, smooth), i = ramp(t, gig - 0.1, h2, smooth), d = zoom(zoom(zoom(V2.d, 196, a), 132, i), 300, b), u = UF + 0.01 + 0.02 * ramp(t, ini, fin);
    M.set({t, ex: lerp(2.5, 5, b), rel: 0.035, col: 1, cal: b, pk: ramp(t, ind - 0.35, ind + 0.25) * (1 - ramp(b, 0.1, 0.6))});
    K.mira(lerp(lerp(V2.lat, 7, a), 2, b) + 2 * i * (1 - b), lerp(lerp(V2.lon, 79, a), 104, b), d, lerp(lerp(V2.inc, 10, a) + 12 * i, 12, b), lerp(lerp(V2.az, 0, a), -5, b), t, {sube: 0.045}); K.marca(u, t, 1 - ramp(b, 0.15, 0.5));
  }};
};
