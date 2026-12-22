// «Porque para el agua no hay ninguna bajada. Ella sigue a la gravedad, igual que tú. Por eso no sentiste nada.»
// La cámara gira con la pendiente local: desde el barco, el mar SIEMPRE se ve horizontal.
import {Built, aim, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {Flechas, rotulo} from '../mar';
import {stand} from '../stick';
import {LOOK_CORTE, corte} from './_corte';
export const build = (): Built => {
  const K = corte(4.4), {scene, camera, C, nave} = K; const look = {...LOOK_CORTE};
  const [ini, fin] = span('S12'), agu = cue('S12', 'agua'), nin = cue('S12', 'ninguna'), baj = cue('S12', 'bajada', 0, true), sig = cue('S12', 'sigue'), gra = cue('S12', 'gravedad'), tu = cue('S12', 'tú', 0, true), eso = cue('S12', 'eso'), nad = cue('S12', 'nada');
  const fl = new Flechas(scene, 13, '#ffd36b', 1.45, 0.05), mio = new Flechas(scene, 1, '#ff7d5f', 1.6, 0.075), rn = rotulo('0° de bajada', 0.42, {color: '#ffffff', glow: 1.5, sombra: 0.8}), rg = rotulo('GRAVEDAD', 0.62, {color: '#ffe08a', glow: 1.5, sombra: 0.8}); scene.add(rn.mesh, rg.mesh);
  return {scene, camera, look, update: (t) => {
    C.b[0] = {c: 0, w: 4.4, a: -3.0}; C.update(t, [[0, -12, 3, -0.7]]);
    const s = ramp(t, ini - 0.2, tu + 0.2, smooth), x = lerp(-5.4, 0.15, s) + 0.25 * ramp(t, tu, fin), y = C.h(x), p = C.pend(x); K.navega(x, t, -0.6);
    const g = ramp(t, agu - 0.2, nin + 0.1, smooth), n = ramp(t, eso - 0.1, nad, smooth), r = ramp(t, sig, gra + 0.2, smooth) * (1 - n); const d = lerp(lerp(lerp(19, 10.5, g), 17, r), 7.2, n), up = lerp(lerp(0.2, 0.55, g), 0.62, n), roll = -p * lerp(0, 1, g) * (1 - r);
    const lx = lerp(x, 0, r * 0.75), ly = lerp(lerp(y, 0, r * 0.35) + up - lerp(0.5, 0, n), y + 0.62, n); aim(camera, [lx, ly + lerp(0.9, 0.5, n), d], [lx, ly - 0.35 * r, 0], t, 0.012, -roll);
    K.yo.set({...stand(t, 3), turn: 0.15, mood: n > 0.3 ? 'sonrisa' : 'neutral', look: [0.1, 0], hF: [lerp(0.16, 0.42, n), lerp(0.84, 1.08, n)], hB: [lerp(-0.16, -0.4, n), lerp(0.84, 1.08, n)], head: 0.09 * n * Math.sin(t * 3)}, t);
    // plomadas: siempre perpendiculares al agua
    const f = ramp(t, sig - 0.15, gra + 0.1, easeOut) * (1 - n); for (let i = 0; i < 13; i++) {const X = (i - 6) * 0.95, q = C.pend(X); fl.set(i, [X, C.h(X) - 0.12, 0.25], [Math.sin(q), -Math.cos(q), 0], Math.max(0.0001, 1.15 * f * (0.92 + 0.08 * Math.sin(t * 5 + i))));}
    mio.set(0, [x + Math.sin(p) * 0.2 + 0.32, y + 0.05, 0.3], [Math.sin(p), -Math.cos(p), 0], Math.max(0.0001, 1.05 * ramp(t, tu - 0.4, tu) * (1 - n)));
    const kn = ramp(t, nin - 0.05, baj); rn.set(kn, 1 - ramp(t, sig - 0.25, sig + 0.05)); rn.mesh.position.set(x - Math.sin(p) * 1.75, y + Math.cos(p) * 1.75, 0.3); rn.mesh.rotation.z = p; rg.set(ramp(t, gra - 0.1, gra + 0.35), 1 - n); rg.mesh.position.set(0, C.h(0) + 2.7, 0.4);
    void nave;
  }};
};
