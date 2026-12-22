import {Built, clamp, lerp, ramp} from '../engine';
import {LOOK_T, Tierra, ll} from '../tierra';
import {S, T, word} from '../timing';
import {mareas} from './_mareas';
import {doble} from './_x';
/** Los dos océanos sobre el mapa y, luego, la diferencia de nivel. */
export const build = (): Built => {
  const w = new Tierra(), t0 = T('o2').a - 0.45;
  const a: Built = {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const k = clamp((t - S('S17').from) / (t0 - S('S17').from)); w.u.t.value = t; w.mira(7.5, -80.0, lerp(1500, 1000, k), 36, lerp(-6, 8, k));}, hud: (h, t) => {const q = ramp(t, word('o1', 'los'), word('o1', 'los') + 0.25); h.tag(ll(11.3, -79.2), 'Atlántico', {size: 76, a: q}); h.tag(ll(6.75, -79.9), 'Pacífico', {size: 76, a: ramp(t, word('o1', 'océanos'), word('o1', 'océanos') + 0.25)});}};
  const b = mareas(), fin = S('S18').from - 0.001; // se queda quieta en los 20 cm mientras entra la siguiente
  return doble(a, {...b, update: (t) => b.update(Math.min(t, fin))}, t0);
};
