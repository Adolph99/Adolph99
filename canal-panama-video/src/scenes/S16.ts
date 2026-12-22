import {Built, lerp, ramp} from '../engine';
import {Esclusas, H, P, W} from '../esclusas';
import {S, T, word} from '../timing';
import {LLEGA, lago} from './_lago';
import {doble, pista} from './_x';
/** Al revés: se vacía el agua y el barco baja hasta el mar. */
const baja = (): Built => {const e = new Esclusas({corte: true, segundo: false, semilla: 1}), x = W / 2 + 0.5; return e.built({}, (t) => {const v = T('n3').b - 0.1; e.sube(t, pista(t, [[T('n3').a - 0.2, 2.9], [v, 2.55], [S('S16').to - 0.5, 0]], (q) => q), true); const g = e.barco.g.position, c = ramp(t, v, S('S16').to - 0.5); const zz = g.z + 14 * Math.min(1, c * 2); e.mira([lerp(236, 272, c), g.y + lerp(44, 52, c), zz + 62], [0, g.y + lerp(-2, -6, c), zz - 8], 47); e.sombra([0, g.y, g.z], 190);},
  (h, t) => {const a = ramp(t, word('n3', 'vacía') - 0.1, word('n3', 'vacía') + 0.1) * (1 - ramp(t, T('n3').b, T('n3').b + 0.2)), y = e.niveles[2]; for (const z of [-P * 2 - 36, -P * 2.5, -P * 3 + 36]) {const A = h.xy([x, y - 3, z]), B = h.xy([x, y - 14, z]); h.line([A, B], {w: 12, a}); h.line([{x: B.x - 24, y: B.y - 28}, B, {x: B.x + 24, y: B.y - 28}], {w: 12, a});} h.tag([x, -4, e.barco.g.position.z + 24], 'Mar', {size: 66, line: true, dx: 40, dy: 190, a: ramp(t, S('S16').to - 1.6, S('S16').to - 1.2)}); h.nota('Esquema ilustrativo, alturas exageradas');});};
/** Primero el mapa: el barco llega a las esclusas del lado Pacífico. */
export const build = (): Built => doble(lago(), baja(), LLEGA());
