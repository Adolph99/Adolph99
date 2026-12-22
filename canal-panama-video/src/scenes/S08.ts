import {Built, lerp, ramp} from '../engine';
import {Esclusas} from '../esclusas';
import {S, T, word} from '../timing';
import {av, mix} from './_x';
/** Se cierran las hojas detrás del barco. */
export const build = (): Built => {const e = new Esclusas({arboles: 1800}); return e.built({}, (t) => {const k = av('S08', t); e.sube(t, lerp(0.425, 0.55, ramp(t, S('S08').from + 0.1, T('e4').b + 0.45, (q) => q))); e.mira(mix([-15, 44, 62], [-9, 40, 48], k), [0, 5, -8], 46); e.sombra([0, 8, -20], 110);}, (h, t) => h.tag([0, 21, -3], 'Compuerta', {size: 58, a: ramp(t, word('e4', 'compuerta'), word('e4', 'compuerta') + 0.2), line: true, dx: 0, dy: -300}));};
