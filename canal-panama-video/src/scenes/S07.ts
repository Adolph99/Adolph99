import {Built, ramp} from '../engine';
import {Esclusas, H, L, P, W, BORDE, FONDO} from '../esclusas';
import {DIA_S} from '../materiales';
import {S, T, word} from '../timing';
import {V3, av, mix} from './_x';
/** Entra a la esclusa: la caja se dibuja sola. */
export const build = (): Built => {
  const e = new Esclusas({dia: DIA_S}), y0 = 0.2, y1 = H + BORDE, z0 = -3, z1 = -P + 6, x = W / 2; const A: V3[][] = [[[-x, y1, z0], [-x, y1, z1], [x, y1, z1], [x, y1, z0], [-x, y1, z0]], [[-x, y0, z0], [-x, y0, z1], [x, y0, z1], [x, y0, z0]], [[-x, y0, z0], [-x, y1, z0]], [[x, y0, z0], [x, y1, z0]], [[-x, y0, z1], [-x, y1, z1]], [[x, y0, z1], [x, y1, z1]]];
  return e.built({}, (t) => {const k = av('S07', t); e.sube(t, 0.05 + 0.37 * ramp(t, S('S07').from - 0.5, S('S07').to - 0.5, (q) => q)); e.mira(mix([-58, 92, -196], [-54, 142, -204], k), mix([2, 4, -40], [-1, 4, -72], k), 42); e.sombra([0, 8, -50], 150);},
    (h, t) => {const a = word('e2', 'caja'), k = ramp(t, a, a + 0.8); for (const l of A) h.line(l.map((p) => h.xy(p)), {k, w: 6, a: 0.95}); h.text(540, 330, 'Esclusa', {size: 120, a: ramp(t, word('e3', 'esclusa') - 0.05, word('e3', 'esclusa') + 0.2)});});
};
