import {Built, lerp} from '../engine';
import {pon} from '../cintas';
import {Mapa, latlon, sG} from '../mapa';
import {LOOK_T} from '../tierra';
import {S, T, word} from '../timing';
import {ramp} from '../engine';
import {av} from './_x';
/** Vuelo real hacia Gatún: el barco del espectador entra por el Atlántico. */
export const build = (): Built => {const w = new Mapa({ex: 1.4, nave: 0.0036, w: 5}); return {scene: w.scene, camera: w.camera, look: {...LOOK_T, exposure: 0.95}, update: (t) => {const k = av('S06', t), s = sG - lerp(0.05, 0.0135, ramp(t, S('S06').from, S('S06').to - 0.3, (q) => 1 - (1 - q) ** 1.6)), q = latlon(s); w.u.t.value = t; w.mira(q[0] - 0.006, q[1], lerp(7.4, 5.2, k), lerp(52, 62, k), lerp(150, 176, k)); pon(w.ruta, {a: 0}); pon(w.hecho, {a: 0}); w.barcoEn(s, 0.045);}, hud: (h, t) => {const p = w.nave.position.clone(); h.tag(p, 'Tú', {size: 110, a: ramp(t, word('e1', 'tú') - 0.05, word('e1', 'tú') + 0.15), line: true, dx: 0, dy: -300});}};};
