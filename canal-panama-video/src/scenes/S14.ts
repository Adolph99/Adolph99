import {Built, lerp, ramp} from '../engine';
import {pon} from '../cintas';
import {Esclusas, H, LAGO, P, W, zc} from '../esclusas';
import {S, T, word} from '../timing';
import {av, galeria, mix} from './_x';
/** El agua baja sola del lago por una galería enterrada. */
export const build = (): Built => {
  const e = new Esclusas({corte: true}), G = galeria(); e.scene.add(G.g); const t0 = word('b3', 'baja');
  return e.built({}, (t) => {const k = av('S14', t); e.sube(t, lerp(2.552, 2.9, ramp(t, t0 + 0.55, S('S14').to - 0.5, (q) => q))); const f = ramp(t, t0 - 0.1, t0 + 0.9); pon(G.f1, {t, hasta: f, a: 1}); pon(G.f2, {t, a: ramp(t, t0 + 0.6, t0 + 1)}); e.mira(mix([416, 150, -P * 2.62], [396, 138, -P * 2.74], k), [0, 14, -P * 2.98], 46); e.sombra([0, 36, -P * 2.6], 150);},
    (h, t) => {h.tag([W / 2, LAGO + 1, zc(3) - 64], 'Lago', {size: 66, a: ramp(t, T('b3').a, T('b3').a + 0.2), line: true, dx: 0, dy: -250}); const a = ramp(t, word('b4', 'gravedad') - 0.05, word('b4', 'gravedad') + 0.2); const A = h.xy([W / 2, LAGO - 6, zc(3) - 84]), B = h.xy([W / 2, G.yb + 2, zc(3) - 84]), k = (t * 1.4) % 1; h.line([A, B], {w: 13, a}); h.line([{x: B.x - 30, y: B.y - 34}, B, {x: B.x + 30, y: B.y - 34}], {w: 13, a}); h.text(540, 330, 'Gravedad', {size: 120, a}); h.nota('Esquema ilustrativo, alturas exageradas');});
};
