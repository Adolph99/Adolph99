import {Built, clamp, lerp, ramp, smooth} from '../engine';
import {pon} from '../cintas';
import {Mapa} from '../mapa';
import {LOOK_T, ll} from '../tierra';
import {S, T, word} from '../timing';
/** Todo el cruce sobre el mapa real, con el reloj corriendo. */
export const build = (): Built => {
  const w = new Mapa({nave: 0.062, w: 6}); let k = 0;
  return {scene: w.scene, camera: w.camera, look: LOOK_T, update: (t) => {const s = S('S20'); k = ramp(t, s.from + 0.1, T('c1').b + 0.15, (q) => lerp(q, smooth(q), 0.6)); const z = ramp(t, T('c2').a, s.to + 0.2), g = lerp(-0.62, 0.95, k); w.u.sol.value.set(-Math.sin(g) * 0.95, Math.max(0.12, Math.cos(g) * 0.95), -0.25).normalize(); w.u.t.value = t; pon(w.hecho, {hasta: k}); pon(w.ruta, {a: 0.6}); w.barcoEn(k * 0.985 + 0.008, 0.4); w.mira(9.15, -79.735, lerp(172, 158, ramp(t, s.from, T('c2').a)) * Math.exp(z * 0.5), 30, 12);},
    hud: (h, t) => {const C = h.c; h.tag(ll(9.44, -79.93), 'Atlántico', {size: 44, w: 700, dx: 130, dy: -40}); h.tag(ll(8.86, -79.51), 'Pacífico', {size: 44, w: 700, dx: -150, dy: 60});
      const X = 500, Y = 330, R = 112, hr = k * 9; C.save(); C.translate(X - 190, Y); C.shadowColor = 'rgba(0,8,20,.7)'; C.shadowBlur = 18; C.lineWidth = 11; C.strokeStyle = 'rgba(255,255,255,.35)'; C.beginPath(); C.arc(0, 0, R, 0, 7); C.stroke(); C.strokeStyle = '#7fe3ff'; C.beginPath(); C.arc(0, 0, R, -Math.PI / 2, -Math.PI / 2 + (hr / 12) * Math.PI * 2); C.stroke(); C.strokeStyle = '#fff'; C.lineCap = 'round'; for (const [q, l, g] of [[(hr / 12) * 6.283, 52, 12], [hr * 6.283, 82, 7]]) {C.lineWidth = g; C.beginPath(); C.moveTo(0, 0); C.lineTo(Math.sin(q) * l, -Math.cos(q) * l); C.stroke();} C.restore(); const e = ramp(t, word('c1', '8') - 0.05, word('c1', '8') + 0.2); h.text(X + 170, Y, e > 0.01 ? '8–10 h' : `${Math.round(hr)} h`, {size: 122});}};
};
