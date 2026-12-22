// «Estás cruzando un hueco gigante en el mar, al sur de la India. Sí, un hueco. Porque el mar no es plano.»
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, tiza, vista, zoom} from '../mapa';
import {indico} from './_indico';
export const build = (): Built => {
  const K = indico({pinta: true}), {scene, camera, M} = K; const [ini, fin] = span('S03'), hue = cue('S03', 'hueco'), gig = cue('S03', 'gigante', 0, true), ind = cue('S03', 'india'), h2 = cue('S03', 'hueco', 1), por = cue('S03', 'porque'), pla = cue('S03', 'plano');
  const rh = tiza(scene, '−106 m', 4.6), ri = tiza(scene, 'INDIA', 3.4), rg = tiza(scene, 'HUECO\nGIGANTE', 4.4);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const a = ramp(t, ini, gig, smooth), b = ramp(t, por - 0.15, pla + 0.3, smooth), c = ramp(t, hue - 0.3, gig, smooth), s = ramp(t, h2 - 0.4, h2 + 0.3, smooth) * (1 - b);
    M.set({t, ex: lerp(lerp(0, 9, c), 17, Math.max(b, s * 0.4)), rel: 0.28, col: c, lin: c, flu: 0.75, pk: ramp(t, ind - 0.35, ind + 0.25) * (1 - 0.6 * b), fk: ramp(t, gig - 0.2, gig + 0.2) * (1 - b)});
    K.barco(0.97, lerp(1.6, 2.6, a), t, 1 - b); vista(camera, [lerp(lerp(0, 1.5, c), 31, b), lerp(0, -3, b), lerp(lerp(0, -5.5, ramp(t, gig, ind, smooth)), 6, b)], lerp(zoom(9, 84, a), 150, b), lerp(lerp(0, 34, s), 52, b), lerp(lerp(0, 14, s), -10, b), t, {sube: lerp(0.045, 0.13, s)}); M.set({}, camera);
    rg.set([0, M.y(4.8, 78.8) + 0.2, 8], ramp(t, hue - 0.05, gig + 0.1), 1 - ramp(t, gig + 0.35, gig + 0.6)); rh.set([0, M.y(4.8, 78.8) + 0.2, 5.6], ramp(t, h2 - 0.1, h2 + 0.35), 1 - ramp(t, por, por + 0.3), {az: 14 * s}); ri.set([0.4, 1.0, -17.5], 0, 0, {az: 0}); void easeOut; void fin;
  }};
};
