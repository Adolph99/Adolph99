import {Built, clamp, lerp, ramp, smooth} from '../engine';
import {pon} from '../cintas';
import {Esclusas, H, P, W} from '../esclusas';
import {Mapa} from '../mapa';
import {LOOK_T, ll} from '../tierra';
import {S, T, word} from '../timing';
import {V3, doble, mix, pista} from './_x';
/** Gancho: del espacio a Panamá y, de golpe, el barco subiendo los tres escalones en cámara rápida. */
export const build = (): Built => {
  const w = new Mapa({w: 7}), t0 = T('h2').a - 0.3, e = new Esclusas(); const esc: V3[] = [[-W / 2, 0.6, 46], [-W / 2, 0.6, 2], [-W / 2, H + 3.4, 2], [-W / 2, H + 3.4, -P], [-W / 2, 2 * H + 3.4, -P], [-W / 2, 2 * H + 3.4, -2 * P], [-W / 2, 3 * H + 3.4, -2 * P], [-W / 2, 3 * H + 3.4, -3 * P - 30]];
  const a: Built = {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const k = smooth(clamp(t / (t0 + 0.25))), d = Math.exp(lerp(Math.log(15500), Math.log(215), k)); w.u.t.value = t; w.mira(lerp(6, 9.14, Math.min(1, k * 1.3)), lerp(-83, -79.74, Math.min(1, k * 1.3)), d, lerp(0, 30, k), lerp(-8, 12, k)); pon(w.ruta, {a: 0}); pon(w.hecho, {hasta: ramp(t, word('h1', 'cruza') - 0.1, t0 - 0.35), a: 1}); const s = ramp(t, word('h1', 'cruza') - 0.1, t0 - 0.35); w.nave.visible = false; if (d < 1400) w.barcoEn(s * 0.98 + 0.01, 0.4, lerp(0.075, 0.12, ramp(d, 215, 900)));},
    hud: (h, t) => {const q = ramp(t, word('h1', 'Panamá') - 0.05, word('h1', 'Panamá') + 0.2) ; h.tag(ll(9.52, -80.02), 'Atlántico', {size: 48, w: 700, a: q, color: '#d8ecff'}); h.tag(ll(8.76, -79.42), 'Pacífico', {size: 48, w: 700, a: q, color: '#d8ecff'});}};
  const b = e.built({}, (t) => {const k = clamp((t - t0) / (S('S01').to - t0)); e.sube(t, pista(t, [[t0, 0.5], [S('S01').to - 0.35, 3.72]], (q) => q * (1.35 - 0.35 * q))); const g = e.barco.g.position; e.mira(mix([-88, 98, 132], [-80, 116, 74], k), [6, 6 + g.y * 0.6, -80 + g.z * 0.38], 44); e.sombra([20, g.y, g.z], 190);}, (h, t) => h.line(esc.map((p) => h.xy(p)), {k: ramp(t, t0 + 0.05, T('h2').b - 0.05), w: 9}));
  return doble(a, b, t0);
};
