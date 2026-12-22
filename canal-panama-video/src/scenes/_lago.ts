import {Built, lerp, ramp} from '../engine';
import {pon} from '../cintas';
import {Mapa, latlon, sG, sPM} from '../mapa';
import {LOOK_T, ll} from '../tierra';
import {S, T, word} from '../timing';
import {pista} from './_x';
/** Travesía del lago hasta las esclusas del Pacífico en un solo plano (S15 y el mapa de S16 comparten cámara: el cambio no se nota). */
export const LLEGA = () => T('n3').a - 0.45;
export const lago = (): Built => {
  const w = new Mapa({ex: 1.8, nave: 0.013, w: 6}), t0 = S('S15').from, tj = S('S16').from, t1 = LLEGA(), sJ = sPM - 0.16;
  return {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {
    const u = ramp(t, t0, tj, (x) => x), q = ramp(t, tj, t1 - 0.2, (x) => 1 - (1 - x) ** 2), v = ramp(t, tj, t1 - 0.2), s = t < tj ? lerp(sG + 0.03, sJ, u) : lerp(sJ, sPM - 0.02, q), e = lerp(0.013, 0.0085, v), c = latlon(lerp(s + lerp(0.03, 0.02, u), sPM + 0.012, v));
    w.u.t.value = t; w.mira(c[0], c[1], pista(t, [[t0, 24], [tj, 23], [t1, 15.5]]), pista(t, [[t0, 58], [tj, 57], [t1, 46]]), pista(t, [[t0, 150], [tj, 134], [t1, 158]])); pon(w.ruta, {a: 0.8, desde: s + e}); pon(w.hecho, {hasta: s - e, a: 1}); w.barcoEn(s, lerp(0.16, 0.12, v), e);
  }, hud: (h, t) => {h.text(540, 330, 'Lago Gatún', {size: 88, a: ramp(t, word('n1', 'lago') - 0.1, word('n1', 'lago') + 0.15) * (1 - ramp(t, tj - 0.9, tj - 0.4))});
    const a = ramp(t, word('n2', 'lo') - 0.2, word('n2', 'lo') + 0.1), b = ramp(t, word('n2', 'pero'), word('n2', 'pero') + 0.3); h.tag(ll(9.0185, -79.6136, 0.1), 'Pedro Miguel', {size: 54, a, line: true, dx: 300, dy: -70, sub: '1 escalón', subSize: 42}); h.tag(ll(8.9968, -79.5914, 0.1), 'Miraflores', {size: 54, a: b, line: true, dx: -270, dy: -110, sub: '2 escalones', subSize: 42});}};
};
