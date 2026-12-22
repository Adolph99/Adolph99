import {Built, lerp, ramp} from '../engine';
import {Esclusas} from '../esclusas';
import {S, T, word} from '../timing';
import {av, mix} from './_x';
/** Se cierran las hojas detrás del barco. */
export const build = (): Built => {const e = new Esclusas({arboles: 1800}); return e.built({}, (t) => {const k = av('S08', t); e.sube(t, lerp(0.425, 0.55, ramp(t, S('S08').from + 0.1, T('e4').b + 1.5, (q) => q))); e.mira(mix([-52, 74, 74], [-40, 66, 62], k), mix([4, 4, -34], [2, 5, -26], k), 45); e.sombra([0, 8, -40], 150);}, (h, t) => h.tag([0, 8, 1.5], 'Compuerta', {size: 60, a: ramp(t, word('e4', 'compuerta'), word('e4', 'compuerta') + 0.2)}));};
