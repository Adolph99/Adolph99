import {Built, lerp, ramp} from '../engine';
import {pon} from '../cintas';
import {Mapa, latlon, sG} from '../mapa';
import {LOOK_T} from '../tierra';
import {T, word} from '../timing';
import {av} from './_x';
/** Navegando entre las islas del lago, siguiendo la ruta real. */
export const build = (): Built => {const w = new Mapa({ex: 1.8, nave: 0.013, w: 6}); return {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const k = av('S15', t), s = lerp(sG + 0.03, sG + 0.3, k), q = latlon(s + 0.03); w.u.t.value = t; w.mira(q[0], q[1], lerp(24, 21, k), 58, lerp(150, 122, k)); pon(w.ruta, {a: 0.8, desde: s + 0.013}); pon(w.hecho, {hasta: s - 0.013, a: 1}); w.barcoEn(s, 0.16);}, hud: (h, t) => h.text(540, 330, 'Lago Gatún', {size: 88, a: ramp(t, word('n1', 'lago') - 0.1, word('n1', 'lago') + 0.15)})};};
