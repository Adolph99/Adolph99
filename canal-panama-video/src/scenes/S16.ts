import {Built, clamp, lerp, ramp} from '../engine';
import {pon} from '../cintas';
import {Esclusas, H, P, W} from '../esclusas';
import {Mapa, latlon, sG, sM, sPM} from '../mapa';
import {LOOK_T, ll} from '../tierra';
import {S, T, word} from '../timing';
import {doble, mix, pista} from './_x';
/** Al revés: se vacía el agua y el barco baja hasta el mar. */
const baja = (): Built => {const e = new Esclusas({corte: true, segundo: false, semilla: 1}), x = W / 2 + 0.5; return e.built({}, (t) => {const v = T('n3').b - 0.1; e.sube(t, pista(t, [[T('n3').a - 0.2, 2.9], [v, 2.55], [S('S16').to + 0.1, 0.02]], (q) => q), true); const g = e.barco.g.position, c = ramp(t, v, S('S16').to); e.mira(mix([206, 86, -P * 2.1], [262, 84, 60], c), mix([0, 36, -P * 2.62], [0, 16, -P * 0.95], c), 47); e.sombra([0, g.y, g.z], 190);},
  (h, t) => {const a = ramp(t, word('n3', 'vacía') - 0.1, word('n3', 'vacía') + 0.1) * (1 - ramp(t, T('n3').b, T('n3').b + 0.2)), y = e.niveles[2]; for (const z of [-P * 2 - 36, -P * 2.5, -P * 3 + 36]) {const A = h.xy([x, y - 3, z]), B = h.xy([x, y - 14, z]); h.line([A, B], {w: 12, a}); h.line([{x: B.x - 24, y: B.y - 28}, B, {x: B.x + 24, y: B.y - 28}], {w: 12, a});} h.tag([x, -6, 60], 'Mar', {size: 60, a: ramp(t, word('n3', 'mar'), word('n3', 'mar') + 0.3)}); h.nota('Esquema ilustrativo, alturas exageradas');});};
/** Primero el mapa: el barco llega a las esclusas del lado Pacífico. */
export const build = (): Built => {const w = new Mapa({ex: 1.5, nave: 0.0085, w: 6}), t0 = T('n3').a - 0.12; return doble({scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const k = clamp((t - S('S16').from) / (t0 - S('S16').from)), q = 1 - (1 - k) ** 2, s = lerp(sPM - 0.16, sPM - 0.02, q), c = latlon(lerp(s + 0.02, sPM + 0.012, q)); w.u.t.value = t; w.mira(c[0], c[1], lerp(24, 15.5, q), lerp(56, 46, q), lerp(140, 158, q)); pon(w.ruta, {a: 0.75}); pon(w.hecho, {hasta: s, a: 1}); w.barcoEn(s, 0.12);},
  hud: (h, t) => {const a = ramp(t, word('n2', 'lo') - 0.2, word('n2', 'lo') + 0.1), b = ramp(t, word('n2', 'pero'), word('n2', 'pero') + 0.3); h.tag(ll(9.0175, -79.6125, 0.1), 'Pedro Miguel', {size: 54, a, line: true, dx: -150, dy: -230, sub: '1 escalón', subSize: 36}); h.tag(ll(8.9965, -79.5915, 0.1), 'Miraflores', {size: 54, a: b, line: true, dx: 190, dy: -190, sub: '2 escalones', subSize: 36});}}, baja(), t0);};
