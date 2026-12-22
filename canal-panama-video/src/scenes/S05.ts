import {Built, clamp, lerp, ramp} from '../engine';
import {pon} from '../cintas';
import {Esclusas, H} from '../esclusas';
import {Mapa, punto, sG} from '../mapa';
import {LOOK_T} from '../tierra';
import {S, T, word} from '../timing';
import {doble, mix} from './_x';
/** El perfil del canal se levanta sobre el mapa: el lago está arriba. Luego, la compuerta cerrada. */
export const build = (): Built => {
  const w = new Mapa({perfil: 0.36, nave: 0.026}), e = new Esclusas({corte: true, segundo: false}), t0 = T('l4').a - 0.45, sL = sG + 0.05;
  const a: Built = {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const k = clamp((t - S('S05').from) / (t0 - S('S05').from)); w.u.t.value = t; w.u.lago.value = 0.75; w.mira(9.258, -79.862, lerp(74, 62, k), lerp(56, 63.5, k), lerp(52, 62, k), 3); pon(w.ruta, {a: 0.5}); w.perfil(ramp(t, S('S05').from + 0.35, word('l3', 'arriba') + 0.2) * 0.7); w.barcoEn(lerp(0.05, 0.10, k), 0.32);},
    hud: (h, t) => {const q = ramp(t, word('l3', 'arriba') - 0.1, word('l3', 'arriba') + 0.2), A = punto(sL, w.h0), B = punto(sL, w.alto(sL)), c = h.xy(A), d = h.xy(B); h.cota(A, B, {a: q, w: 7}); h.text((c.x + d.x) / 2 + 150, (c.y + d.y) / 2, '26 m', {size: 92, a: ramp(t, word('l3', 'esos') - 0.05, word('l3', 'esos') + 0.15)}); h.tag(punto(sL + 0.075, w.alto(sL)), 'Lago', {size: 62, a: q, dy: -90}); h.tag(punto(0.035, w.h0), 'Mar', {size: 62, a: ramp(t, S('S05').from + 0.2, S('S05').from + 0.45), dy: -130}); h.nota('Perfil ilustrativo, alturas exageradas');}};
  const b = e.built({}, (t) => {const k = clamp((t - t0) / (S('S05').to - t0)); e.pon(t, {n: [0.6, H, 2 * H], g: [0, 0, 0, 0], z: lerp(98, 68, ramp(t, t0, word('l4', 'no'), (q) => 1 - (1 - q) ** 2)), y: 0}); e.mira(mix([196, 58, 128], [172, 48, 112], k), [0, 11, 14], 47); e.sombra([0, 20, -20], 170);},
    (h, t) => {const n = ramp(t, word('l4', 'no') - 0.05, word('l4', 'no') + 0.18); if (n > 0) {const q = h.xy([0, 12, 4]), r = 78 * (1.5 - 0.5 * n); for (const s of [-1, 1]) h.line([{x: q.x - r, y: q.y - r * s}, {x: q.x + r, y: q.y + r * s}], {w: 28, color: '#ff4638', a: n});}});
  return doble(a, b, t0);
};
