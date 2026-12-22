import {Built, ramp} from '../engine';
import {Esclusas, H, P} from '../esclusas';
import {DIA_S} from '../materiales';
import {S, T, word} from '../timing';
import {av, mix, pista} from './_x';
/** Se abre la de adelante, pasa, y vuelta a empezar. */
export const build = (): Built => {const e = new Esclusas({semilla: 1, dia: DIA_S}); return e.built({}, (t) => {const k = av('S11', t); const p = pista(t, [[S('S11').from, 0.9], [T('e8').b + 0.6, 1.0], [word('e9', 'y') - 0.1, 1.42], [S('S11').to - 0.5, 2.42]], (q) => q); e.sube(t, p); const g = e.barco.g.position; e.mira(mix([-78, 128, -P - 205], [-92, 172, -2 * P - 225], ramp(k, 0.3, 1)), [2, 12 + g.y * 0.55, -P + 24 + Math.min(0, (g.z + P) * 1.06)], 43); e.sombra([0, g.y, g.z], 170);});};
