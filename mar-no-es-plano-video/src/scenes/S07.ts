// «Pero eso no te explica un hueco de cien metros. Eso lo hace la gravedad.»
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, linea, nivel, pared, tiza, vista} from '../mapa';
import {H0, indico} from './_indico';
export const build = (): Built => {
  const K = indico({nx: 720}), {scene, camera, M} = K; const [ini, fin] = span('S07'), hue = cue('S07', 'hueco'), cie = cue('S07', 'cien'), met = cue('S07', 'metros', 0, true), eso = cue('S07', 'eso', 1), gra = cue('S07', 'gravedad');
  const LA = 4.0, P = pared(scene, M, 'lat', LA, 46, 116, -34, {batK: 0.42}), niv = nivel(scene, 130, 90, 5), bar = linea(scene, 2, 0.13, '#ffe08a', 1.6), r1 = tiza(scene, '106 m', 3.4, '#ffe9a8'), r2 = tiza(scene, '20 cm', 1.7), rg = tiza(scene, 'GRAVEDAD', 3.2), l2 = linea(scene, 2, 0.07, '#ffffff', 1.4), tick = Array.from({length: 5}, () => linea(scene, 2, 0.08, '#ffe08a', 1.4)), pl = Array.from({length: 15}, () => linea(scene, 24, 0.09, '#9ff2ff', 1.5));
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const e = ramp(t, ini, hue + 0.1, smooth), d = ramp(t, hue - 0.3, met, smooth), g = ramp(t, eso - 0.1, gra + 0.4, smooth); M.set({t, ex: lerp(3, 15, d), rel: 0.3, col: 0.9, lin: 0.6, flu: 0.7, red: 0.3}); M.corta('lat', LA, 1); P.u.men.value = 0;
    const z0 = H0.lat - LA + 0.12; vista(camera, [0, lerp(-3, -10, g), z0], lerp(lerp(52, 45, e), 56, g), lerp(48, 66, d), lerp(-16, 0, d) + 4 * g, t, {sube: 0.06}); M.set({}, camera); niv.set(0.5 * ramp(t, hue - 0.3, hue + 0.3) * (1 - g), 0, 0, 30);
    const y = M.y(LA, H0.lon), q = ramp(t, cie - 0.2, met, easeOut), o = 1 - ramp(t, eso, eso + 0.35); bar.set((k) => [0, lerp(0, y, k), z0], q, o); tick.forEach((l, i) => {const yy = (y * (i + 1)) / 5; l.set((k) => [lerp(0, i === 4 ? 1.7 : 1.0, k), yy, z0], ramp(q, (i + 0.6) / 5, (i + 1) / 5), o);}); r1.set([-0.2, 2.6, z0], ramp(t, cie - 0.1, met), o, {cam: camera});
    const a = ramp(t, ini + 0.15, ini + 0.5) * (1 - ramp(t, hue - 0.1, hue + 0.2)); l2.set((k) => [lerp(-1.2, 1.2, k), M.y(LA, H0.lon) + 0.3, z0], a); r2.set([0, M.y(LA, H0.lon) + 2.0, z0], a, a, {cam: camera});
    pl.forEach((l, i) => {const x = (i - 7) * 2.6; l.set((k) => [x, M.y(LA, H0.lon + x) + lerp(5.5, -11, k), z0], ramp(t, eso - 0.05, gra + 0.1), 0.9, {cola: 2.4, f: t * 0.9 + i * 0.37});}); rg.set([0, -17.4, z0], ramp(t, gra - 0.1, gra + 0.4), 1, {cam: camera}); void fin;
  }};
};
