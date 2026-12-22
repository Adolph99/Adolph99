import {Built, clamp, lerp, ramp} from '../engine';
import {Esclusas, P, W, H, FONDO, zc} from '../esclusas';
import {LOOK_T, Tierra, ll} from '../tierra';
import {S, T, word} from '../timing';
import {chorros, doble, mix} from './_x';
/** Foto real de Gatún y, después, la cámara llenándose sin bombas. */
export const build = (): Built => {
  const w = new Tierra({ex: 1.4}), e = new Esclusas({corte: true}), t0 = T('b2').a - 0.15, c = chorros(1); e.scene.add(c);
  const a: Built = {scene: w.scene, camera: w.camera, look: {...LOOK_T, exposure: 0.95}, update: (t) => {const k = clamp((t - S('S13').from) / (t0 - S('S13').from)); w.u.t.value = t; w.mira(9.2705, -79.9225, lerp(8.2, 6.2, k), 46, lerp(150, 172, k));}, hud: (h, t) => {h.tag(ll(9.2722, -79.9232, 0.08), 'Esclusas de Gatún', {size: 62, a: ramp(t, S('S13').from + 0.2, S('S13').from + 0.5), line: true, dx: 0, dy: -420, sub: 'foto de satélite', subSize: 36});}};
  const b = e.built({}, (t) => {const k = clamp((t - t0) / (S('S13').to - t0)); e.sube(t, lerp(1.6, 1.86, k)); c.material.uniforms.t.value = t; e.mira(mix([205, 60, -P * 1.16], [185, 56, -P * 1.25], k), [0, 26, -P * 1.5], 45); e.sombra([0, 20, -P * 1.5], 130);}, (h, t) => {
    const n = word('b2', 'no'), q = ramp(t, n - 0.1, n + 0.15), X = 540, Y = 420, r = 118, C = h.c; if (q > 0) {C.save(); C.globalAlpha = q; C.translate(X, Y); C.shadowColor = 'rgba(0,8,20,.6)'; C.shadowBlur = 18; C.strokeStyle = C.fillStyle = '#fff'; C.lineWidth = 13; C.lineJoin = 'round'; C.beginPath(); C.arc(0, 0, 62, 0, 7); C.stroke(); C.strokeRect(-62, 34, 124, 46); C.beginPath(); C.moveTo(10, -62); C.lineTo(118, -62); C.lineTo(118, -18); C.lineTo(58, -18); C.stroke(); C.beginPath(); C.moveTo(-62, 0); C.lineTo(-122, 0); C.stroke(); C.rotate(t * 5); for (let i = 0; i < 3; i++) {C.rotate(2.094); C.beginPath(); C.ellipse(0, -24, 11, 22, 0.35, 0, 7); C.fill();} C.restore();}
    const z = ramp(t, word('b2', 'bombas'), word('b2', 'bombas') + 0.2); h.line([{x: X - r * 1.35, y: Y + r * 1.1}, {x: X + r * 1.35, y: Y - r * 1.1}], {w: 24, color: '#ff4638', k: z}); h.text(X, 610, 'Sin bombas', {size: 78, a: z}); h.nota('Esquema ilustrativo, alturas exageradas');});
  return doble(a, b, t0);
};
