import {Built, lerp, ramp, smooth} from '../engine';
import {pon} from '../cintas';
import {Mapa} from '../mapa';
import {LOOK_T, ll} from '../tierra';
import {S, T, word} from '../timing';
/** De Centroamérica al lago Gatún en un solo acercamiento (S03 y S04 comparten cámara). */
export const viaje = (): Built => {
  const w = new Mapa({w: 6}), t0 = S('S03').from, t1 = T('l1').a + 1.3, t2 = T('l2').a;
  return {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {
    const k = smooth(ramp(t, t0 - 0.3, t1, (x) => x)), z = ramp(t, t1 - 0.5, S('S04').to, (x) => x * (2 - x)); const d = Math.exp(lerp(Math.log(3400), Math.log(165), k)) * lerp(1, 0.5, z);
    w.mira(lerp(lerp(10.2, 9.16, Math.min(1, k * 1.4)), 9.2, z), lerp(lerp(-81.5, -79.78, Math.min(1, k * 1.4)), -79.87, z), d, lerp(24, 22, k) + 26 * z, lerp(-12, 2, k) + 16 * z); w.u.t.value = t; w.u.lago.value = ramp(t, word('l1', 'lago') - 0.1, word('l1', 'lago') + 0.4) * (0.82 + 0.18 * Math.sin(t * 5)); pon(w.ruta, {hasta: ramp(t, word('l1', 'medio') - 0.2, word('l1', 'lago') + 0.1), a: 0.9});
  }, hud: (h, t) => {const a = ramp(t, T('l1').a, T('l1').a + 0.3) * (1 - ramp(t, t2 - 0.4, t2 - 0.1)); h.tag(ll(9.47, -79.83), 'Atlántico', {size: 48, w: 700, a, color: '#d8ecff'}); h.tag(ll(8.84, -79.47), 'Pacífico', {size: 48, w: 700, a, color: '#d8ecff'}); const b = ramp(t, t2 - 0.05, t2 + 0.25); h.tag(ll(9.2, -79.9, 0.1), 'Lago Gatún', {size: 92, a: b, line: true, dx: 0, dy: -430 - 20 * (1 - b), sub: 'lago artificial', subSize: 42});}};
};
