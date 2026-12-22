import {Built, clamp, lerp, ramp, smooth} from '../engine';
import {Esclusas, H, P, W} from '../esclusas';
import {S, T, word} from '../timing';
import {av, mix} from './_x';
/** La cámara se llena por el fondo y el barco sube con ella, sin moverse de sitio: «como patito en la bañera». */
export const build = (): Built => {
  const e = new Esclusas({corte: true, segundo: false}), x = W / 2 + 0.5; let y = 0;
  return e.built({}, (t) => {const s = S('S09'), a = word('e5', 'entrar'), k = av('S09', t), f = ramp(t, a, s.to - 0.5, (q) => q); e.sube(t, 0.552 + 0.348 * f); y = e.niveles[0]; const g = smooth(clamp(k * 1.15)); e.mira(mix([236, 54, 34], [214, 58, -6], g), [0, lerp(10, 16, k), -P / 2 - 2], 47); e.sombra([0, 8, -P / 2], 130);},
    (h, t) => {const a0 = word('e5', 'agua'), a = ramp(t, a0 - 0.1, a0 + 0.2) * (1 - ramp(t, T('e7').a - 0.5, T('e7').a - 0.1)); for (const z of [-38, -P / 2 - 2, -P + 34]) {const q = Math.sin(t * 3 + z) * 1.1, A = h.xy([x, -9 + q, z]), B = h.xy([x, -1 + q + y * 0.5, z]); h.line([A, B], {w: 11, a}); h.line([{x: B.x - 22, y: B.y + 26}, B, {x: B.x + 22, y: B.y + 26}], {w: 11, a});}
      const b = ramp(t, word('e6', 'subiendo') - 0.2, word('e6', 'subiendo') + 0.1); h.line([h.xy([x, 0, -3]), h.xy([x, 0, -P + 5])], {a: b * 0.85, dash: [16, 13], w: 4}); h.text(540, 330, `+${Math.round((y / H) * 26 / 3)} m`, {size: 130, a: b}); h.nota('Esquema ilustrativo, alturas exageradas');});
};
