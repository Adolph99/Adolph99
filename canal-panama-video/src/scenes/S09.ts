import {Built, lerp, ramp} from '../engine';
import {pon} from '../cintas';
import {Esclusas, FONDO, H, P, W} from '../esclusas';
import {S, T, word} from '../timing';
import {av, chorros, mix} from './_x';
/** La cámara se llena por el fondo y el barco sube. */
export const build = (): Built => {
  const e = new Esclusas({corte: true}), c = chorros(0), x = W / 2 + 0.5; e.scene.add(c); let y = 0;
  return e.built({}, (t) => {const k = av('S09', t), p = lerp(0.552, 0.9, ramp(t, T('e5').a, S('S09').to - 0.25, (q) => q)); e.sube(t, p); y = e.niveles[0]; pon(c, {t, a: ramp(t, T('e5').a, T('e5').a + 0.3) * (1 - ramp(t, S('S09').to - 0.4, S('S09').to))}); e.mira(mix([215, 46, 30], [205, 42, 12], k), [0, 12, -P / 2 - 2], 47); e.sombra([0, 8, -P / 2], 130);},
    (h, t) => {const a = ramp(t, word('e5', 'agua') - 0.2, word('e5', 'agua')); for (const z of [-36, -P / 2, -P + 36]) {const q = Math.sin(t * 6 + z) * 0.6, A = h.xy([x, -8 + q, z]), B = h.xy([x, 2 + q + y * 0.6, z]); h.line([A, B], {w: 12, a}); h.line([{x: B.x - 24, y: B.y + 28}, B, {x: B.x + 24, y: B.y + 28}], {w: 12, a});}
      const b = ramp(t, word('e6', 'subiendo') - 0.2, word('e6', 'subiendo')); h.cota([x, 0, -1], [x, Math.max(0.5, y), -1], {a: b, w: 6}); h.line([h.xy([x, 0, -1]), h.xy([x, 0, -P + 5])], {a: b * 0.8, dash: [14, 12], w: 3}); h.text(540, 330, `+${Math.round((y / H) * 26 / 3)} m`, {size: 130, a: b}); h.nota('Esquema ilustrativo, alturas exageradas');});
};
