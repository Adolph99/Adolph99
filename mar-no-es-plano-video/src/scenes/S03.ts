// «Estás cruzando un hueco gigante en el mar, al sur de la India. Sí, un hueco. Porque el mar no es plano.»
import {Built, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, zoom} from '../mapa';
import {dibujo, indico, real, ruta} from './_indico';
export const build = (): Built => {
  const K = indico({pinta: true}), {scene, camera, M} = K; const [ini, fin] = span('S03'), hue = cue('S03', 'hueco'), gig = cue('S03', 'gigante', 0, true), ind = cue('S03', 'india'), h2 = cue('S03', 'hueco', 1), por = cue('S03', 'porque');
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini - 0.05, gig, smooth), b = ramp(t, por - 0.2, fin, smooth), i = ramp(t, gig - 0.1, h2, smooth), c = ramp(t, hue - 0.2, gig, smooth), d = zoom(zoom(zoom(2.3, 190, a), 128, i), 300, b), r = real(d), u = 0.952, [la, lo] = ruta(u), s = ramp(a, 0.4, 1, smooth);
    M.set({t, ex: lerp(6 * c, 8, b), rel: 0.09, cerca: 1 - ramp(a, 0.05, 0.24), col: c, red: 0.5 * a, pk: ramp(t, ind - 0.35, ind + 0.25) * (1 - ramp(b, 0.1, 0.6))});
    K.mira(lerp(lerp(la, 7, s), 2, b) + 3 * i * (1 - b), lerp(lerp(lo, 79, s), 104, b), d, lerp(lerp(34, 8, a) + 18 * i, 12, b), lerp(lerp(101, 0, ramp(a, 0, 0.85, smooth)), -5, b), t, {sube: 0.045}); K.barco(u, t, r); K.marca(u, dibujo(d) * (1 - ramp(b, 0.2, 0.6)));
  }};
};
