import {Built, ramp} from '../engine';
import {Esclusas, H, LAGO, P, W, zc} from '../esclusas';
import {S, T, word} from '../timing';
import {av, mix, pista} from './_x';
/** Los tres escalones, numerados. */
export const build = (): Built => {const e = new Esclusas({corte: true, segundo: false}), x = W / 2 + 0.4; return e.built({}, (t) => {const k = av('S12', t); e.sube(t, pista(t, [[S('S12').from - 0.2, 2.3], [word('e10', 'ya'), 3.0], [S('S12').to + 0.1, 3.95]], (q) => q)); const g = e.barco.g.position; e.mira(mix([215, 112, 262], [218, 122, 236], k), mix([0, -8, -138], [0, -2, -150], k), 54); e.sombra([0, 25, -230], 330);}, (h, t) => {const a = T('e10').a; [0, 1, 2].forEach((i) => {const b = ramp(t, a + i * 0.27, a + i * 0.27 + 0.18); h.tag([x, i * H - 5, (zc(i) + zc(i + 1)) / 2], String(i + 1), {size: 130 * (1.35 - 0.35 * b), a: b});}); h.tag([x, LAGO + 4, zc(3) - 40], '26 m', {size: 84, dx: -75, a: ramp(t, word('e10', 'arriba'), word('e10', 'arriba') + 0.2), dy: -190, line: true}); h.nota('Esquema ilustrativo, alturas exageradas');});};
