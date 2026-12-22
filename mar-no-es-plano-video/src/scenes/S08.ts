// «Piénsalo así: donde la Tierra tiene más masa, atrae más agua, y el mar se levanta. Donde tiene menos, se hunde. Y debajo de tu barco, falta masa.»
import {Built, aim, easeOut, lerp, ramp, rnd, smooth} from '../engine';
import {cue, span} from '../timing';
import {Flechas, rotulo} from '../mar';
import {stand} from '../stick';
import {LOOK_CORTE, corte} from './_corte';
export const build = (): Built => {
  const K = corte(2.6), {scene, camera, C} = K; const look = {...LOOK_CORTE}; const A = -4.6, B = 4.6, Y = -6.9;
  const [ini, fin] = span('S08'), mas = cue('S08', 'más'), masa = cue('S08', 'masa', 0, true), atr = cue('S08', 'atrae'), lev = cue('S08', 'levanta', 0, true), men = cue('S08', 'menos'), don = cue('S08', 'donde', 1), hun = cue('S08', 'hunde', 0, true), deb = cue('S08', 'debajo'), bar = cue('S08', 'barco'), fal = cue('S08', 'falta');
  const r1 = rotulo('MÁS MASA', 0.62, {color: '#fff3d6', glow: 1.3}), r2 = rotulo('MENOS MASA', 0.6, {color: '#d9f6ff', glow: 1.25}), r3 = rotulo('FALTA MASA', 0.72, {color: '#ffffff', glow: 1.45}); scene.add(r1.mesh, r2.mesh, r3.mesh);
  const agua = new Flechas(scene, 14, '#c8fff8', 1.4, 0.05), tira = new Flechas(scene, 10, '#ffd36b', 1.4, 0.045), sube = new Flechas(scene, 1, '#ffffff', 1.4, 0.07), baja = new Flechas(scene, 1, '#ffffff', 1.4, 0.07);
  return {scene, camera, look, update: (t) => {
    const m = ramp(t, mas - 0.25, masa, easeOut), s = ramp(t, atr, lev, smooth), n = ramp(t, don, men + 0.2, easeOut), h = ramp(t, men + 0.1, hun, smooth), v = ramp(t, lev + 0.02, don + 0.3, smooth), f = ramp(t, deb - 0.1, bar + 0.2, smooth), q = ramp(t, bar, fal + 0.3, smooth);
    C.b[0] = {c: A, w: 2.7, a: 1.75 * s * (1 - h)}; C.b[1] = {c: B, w: 2.6, a: -1.75 * h}; C.u.borde.value = Math.max(ramp(t, fal - 0.15, fal + 0.3), 0); C.update(t, [[A, Y, 2.0, m], [B, Y, 2.2, -1.05 * n]]);
    const x = lerp(lerp(lerp(0, A, ramp(t, ini, mas, smooth)), B, v), B, f); aim(camera, [x, lerp(lerp(-1.6, -1.4, f), -4.0, q), lerp(lerp(24, 22, m), lerp(18, 20.5, q), f)], [x, lerp(lerp(-3.4 + 0.3 * s * (1 - v), -2.6, f), -3.9, q), 0], t, 0.015);
    // el barco cruza de la loma al hueco
    const xb = lerp(lerp(A - 1.6, A + 0.4, ramp(t, ini, lev, (k) => k)), B, ramp(t, lev, deb + 0.3, smooth)); K.navega(xb, t); K.yo.set({...stand(t, 3), turn: 0.4, look: [0, -0.8 * f], mood: q > 0.4 ? 'asombro' : 'neutral', head: 0.14 * f}, t);
    r1.set(ramp(t, mas - 0.05, masa)); r1.mesh.position.set(A, Y + 2.0, 0.5); r2.set(ramp(t, don + 0.15, men + 0.25), 1 - ramp(t, deb - 0.3, deb + 0.05)); r2.mesh.position.set(B, Y + 1.9, 0.5); r3.set(ramp(t, fal - 0.1, fal + 0.45)); r3.mesh.position.set(B, Y + 1.45, 0.5);
    const ka = ramp(t, atr - 0.2, atr + 0.2) * (1 - v); for (let i = 0; i < 14; i++) {const l = i % 2 ? 1 : -1, u = (t * 0.6 + rnd(i, 2)) % 1; const X = A + l * lerp(3.2, 0.8, u); agua.set(i, [X, C.h(X) - 0.55 - ((i >> 1) % 3) * 0.55, 0.2], [-l, 0.12 * s, 0], Math.max(0.0001, 0.75 * ka * Math.sin(Math.PI * u)));}
    for (let i = 0; i < 10; i++) {const a = Math.PI * (0.22 + (0.56 * i) / 9), u = (t * 0.8 + rnd(i, 4)) % 1, R = lerp(3.9, 2.7, u); tira.set(i, [A + Math.cos(a) * R * 1.1, Y + Math.sin(a) * R, 0.25], [-Math.cos(a), -Math.sin(a), 0], Math.max(0.0001, 0.7 * m * (1 - v) * Math.sin(Math.PI * u)));}
    sube.set(0, [A + 1.75, C.h(A + 1.75) + 0.35, 0.3], [0, 1, 0], Math.max(0.0001, 1.25 * ramp(t, atr + 0.4, lev) * (1 - v))); baja.set(0, [B - 1.9, 1.15, 0.3], [0, -1, 0], Math.max(0.0001, 1.3 * h * (1 - f))); void fin;
  }};
};
