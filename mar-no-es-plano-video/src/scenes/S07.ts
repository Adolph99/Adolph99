// «Pero eso no te explica un hueco de cien metros. Eso lo hace la gravedad.»
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {box, mat, paint} from '../kit';
import {Flechas, rotulo, trazo} from '../mar';
import {LOOK_CORTE, corte} from './_corte';
export const build = (): Built => {
  const K = corte(8.2), {scene, camera, C} = K; const look = {...LOOK_CORTE};
  const [ini, fin] = span('S07'), hue = cue('S07', 'hueco'), cien = cue('S07', 'cien'), met = cue('S07', 'metros', 0, true), eso = cue('S07', 'eso', 1), gra = cue('S07', 'gravedad');
  // edificio de 35 pisos (≈106 m) dentro del hueco
  const fach = paint(512, 1024, (c, w, h) => {c.fillStyle = '#e8d3b4'; c.fillRect(0, 0, w, h); for (let y = 0; y < 35; y++) for (let x = 0; x < 9; x++) {const on = rnd(y * 9 + x, 5) > 0.45; c.fillStyle = on ? '#ffd36b' : '#27506b'; c.fillRect(14 + x * 55, 8 + y * 29, 42, 18);}});
  const luz = paint(512, 1024, (c, w, h) => {c.fillStyle = '#000'; c.fillRect(0, 0, w, h); for (let y = 0; y < 35; y++) for (let x = 0; x < 9; x++) if (rnd(y * 9 + x, 5) > 0.45) {c.fillStyle = '#ffb84a'; c.fillRect(14 + x * 55, 8 + y * 29, 42, 18);}});
  const HE = 4.6, ed = new THREE.Group(); const m = mat('#ffffff', 0.7, {map: fach, emissive: '#ffffff', emissiveMap: luz, emissiveIntensity: 0.7}); ed.add(box(1.35, HE, 1.1, m, [0, HE / 2, 0]), box(0.5, 0.2, 0.5, mat('#138a92'), [0.2, HE + 0.1, 0]), box(1.45, 0.08, 1.2, mat('#fbf3e2'), [0, HE, 0])); scene.add(ed);
  const cota = trazo([[-1.35, 0, 0], [-1.35, -2.3, 0], [-1.35, -4.6, 0]], 0.03, '#ffe08a', 1.7, {sobre: true}), niv = trazo([[-6, 0, 0], [0, 0, 0], [6, 0, 0]], 0.02, '#8ffbf0', 1.6, {dash: 46, sobre: true}); scene.add(cota.mesh, niv.mesh);
  const r1 = rotulo('106 m', 0.72, {color: '#ffe08a', glow: 1.3}), rg = rotulo('GRAVEDAD', 1.02, {color: '#fff8ea', glow: 1.35}), r2 = rotulo('20 cm', 0.34, {color: '#dbeaff', glow: 1.2}); scene.add(r1.mesh, rg.mesh, r2.mesh);
  const fl = new Flechas(scene, 26, '#8ffbf0', 1.4, 0.045), chico = new Flechas(scene, 1, '#dbeaff', 1.4, 0.03);
  return {scene, camera, look, update: (t) => {
    const k = ramp(t, hue - 0.5, met - 0.1, easeOut), g = ramp(t, eso - 0.1, gra + 0.35, smooth); C.b[0] = {c: 0, w: 2.05, a: -4.75 * k}; C.update(t, [[0, -13.2, 2.8, -0.8 * g]]);
    aim(camera, [lerp(0.7, 0, g), lerp(lerp(1.7, 0.2, k), -7.4, g), lerp(lerp(13, 17.5, k), 19.5, g)], [0, lerp(lerp(0.35, -1.6, k), -7.6, g), 0], t, 0.012);
    K.nave.visible = false; // aquí solo importa la escala
    const cae = ramp(t, cien - 0.35, cien + 0.25, easeOut); ed.position.set(0.25, lerp(7, -4.72, cae), -0.5); ed.visible = cae > 0;
    cota.set(ramp(t, cien, met + 0.1), 1 - g * 0.8); niv.set(ramp(t, hue - 0.2, cien), 1 - g); r1.set(ramp(t, cien + 0.05, met + 0.05), 1 - g); r1.mesh.position.set(0.1, 1.1, 0.4);
    const o2 = ramp(t, ini + 0.1, ini + 0.4) * (1 - ramp(t, hue - 0.55, hue - 0.2)); r2.set(ramp(t, ini + 0.1, ini + 0.5), o2); r2.mesh.position.set(0.95, 0.42, 0.3); chico.set(0, [0.25, 0.02, 0.3], [0, 1, 0], Math.max(0.0001, 0.42 * o2));
    rg.set(ramp(t, gra - 0.1, gra + 0.45)); rg.mesh.position.set(0, -6.1, 1.4); for (let i = 0; i < 26; i++) {const x = ((i % 13) - 6) * 0.62, u = (t * 0.55 + rnd(i, 1)) % 1; fl.set(i, [x, -7.3 - (i < 13 ? 0 : 1.9) - u * 1.5, 0.3], [-x * 0.05, -1, 0], Math.max(0.0001, 0.85 * g * Math.sin(Math.PI * u)));} void fin;
  }};
};
