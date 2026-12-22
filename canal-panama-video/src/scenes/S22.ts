import {Built, lerp, ramp} from '../engine';
import {cintas, pon} from '../cintas';
import {Mapa, punto} from '../mapa';
import {LOOK_T, ll} from '../tierra';
import {S, T, word} from '../timing';
import {av} from './_x';
/** Cierre: la línea recta que uno imagina contra la escalera real; al final, el planeta. */
export const build = (): Built => {
  const w = new Mapa({perfil: 0.62, nave: 0.07, w: 5}), rec = cintas([Array.from({length: 80}, (_, i) => punto(i / 79, 0.5))], {w: 9, color: '#ff5a46', hdr: 1.4, depth: false, dash: 5}); w.scene.add(rec);
  return {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const s = S('S22'), k = av('S22', t), a = word('c6', 'directo'), z = ramp(t, T('c6').b + 0.6, s.to + 0.3, (q) => q * q); w.u.t.value = t; w.u.lago.value = 0.5; w.mira(9.12, -79.725, lerp(240, 226, ramp(k, 0, 0.7)) * Math.exp(z * 4.3), lerp(69, 15, z), lerp(34, 44, k) * (1 - z), 4); pon(w.ruta, {a: 0}); w.perfil(ramp(t, s.from - 0.1, T('c6').a + 0.2)); pon(rec, {a: ramp(t, a - 0.45, a - 0.2) * (1 - ramp(t, T('c6').b + 0.5, T('c6').b + 0.8)), hasta: ramp(t, a - 0.45, a + 0.35)}); w.barcoEn(lerp(0.03, 0.97, ramp(t, s.from, s.to - 0.5)));},
    hud: (h, t) => {const q = ramp(t, S('S22').from + 0.1, S('S22').from + 0.4) * (1 - ramp(t, S('S22').to - 0.9, S('S22').to - 0.5)); h.tag(punto(0, 0.3), 'Atlántico', {size: 46, w: 700, a: q, dy: 80, dx: 90}); h.tag(punto(1, 0.3), 'Pacífico', {size: 46, w: 700, a: q, dy: 80, dx: -95}); h.nota('Perfil ilustrativo, alturas exageradas', q);}};
};
