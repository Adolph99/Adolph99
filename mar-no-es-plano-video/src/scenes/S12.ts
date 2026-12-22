// «Porque para el agua no hay ninguna bajada. Ella sigue a la gravedad, igual que tú. Por eso no sentiste nada.»
// La cámara se inclina con la pendiente local: desde el barco, el mar siempre se ve horizontal.
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, linea, pared, vista, zoom} from '../mapa';
import {ESL, H0, dibujo, indico, real, ruta} from './_indico';
import {DURATION, SCENES} from '../timing';
import {D0, U0, build as gancho} from './S01';
export const build = (): Built => {
  const K = indico({nx: 720}), {scene, camera, M, N} = K; const [ini, fin] = span('S12'), agu = cue('S12', 'agua'), nin = cue('S12', 'ninguna'), baj = cue('S12', 'bajada', 0, true), sig = cue('S12', 'sigue'), gra = cue('S12', 'gravedad'), tu = cue('S12', 'tú', 0, true), eso = cue('S12', 'eso'), nad = cue('S12', 'nada');
  const LA = 3.6, z0 = H0.lat - LA + 0.12, P = pared(scene, M, 'lat', LA, 46, 116, -34, {batK: 0.42}), pl = Array.from({length: 13}, () => linea(scene, 20, 0.1, '#ffd98a', 1.6)), hz = linea(scene, 2, 0.05, '#ffffff', 1.4);
  // si la voz acaba aquí, el último plano se convierte en el primero del vídeo (bucle)
  const G = SCENES[SCENES.length - 1].id === 'S12' ? gancho() : null, [a0, o0] = ruta(0), [a1, o1] = ruta(0.01), RU = (Math.atan2(o1 - o0, a1 - a0) * 180) / Math.PI, mio = {...LOOK_MAPA};
  const out: Built = {scene, camera, look: mio, update: (t) => {
    const g = ramp(t, agu - 0.35, nin + 0.15, smooth), r = ramp(t, sig - 0.15, gra + 0.2, smooth), n = ramp(t, eso - 0.05, nad + 0.1, smooth), u = ramp(t, ini, tu, smooth); const cerca = ramp(n, 0.36, 0.62), c = ramp(n, 0, 0.45, smooth); M.set({t, ex: 15 * (1 - ramp(n, 0.3, 0.62, smooth)), rel: 0.12, col: 0.95 * (1 - cerca), cerca});
    M.corta('lat', LA, 1, n < 0.45); P.mesh.visible = n < 0.45; P.u.op.value = 1 - ramp(n, 0.25, 0.44); const lo = lerp(64.5, 78.8, u) + 0.1 * n, la = LA + 0.9, nn = K.normal(la, lo), p = M.p(la, lo, 0.05), an = Math.atan2(nn[0], nn[1]); const L = ESL;
    const k = g * (1 - r), d = zoom(lerp(lerp(74, 36, g), 78, r), D0(t - DURATION), n), qr = real(d), inc = lerp(lerp(62, 72, g), lerp(66, G ? 50 : 12, n), Math.max(r, n)), op = {sube: lerp(0.06, G ? 0.02 : 0.03, n), roll: -an * k};
    if (G && n > 0.64) {out.scene = G.scene; out.camera = G.camera; out.look = G.look; G.update(t - DURATION); const uG = U0(t - DURATION), [gl, go] = ruta(uG); G.K.M.globo(1, gl, go); G.K.barco(uG, t - DURATION, qr); vista(G.camera, [go - H0.lon, 0, H0.lat - gl], d, inc, 26 * n, t - DURATION, op); G.K.M.set({}, G.camera); G.K.marca(uG, dibujo(d), {raya: 0}); return;}
    out.scene = scene; out.camera = camera; out.look = mio; vista(camera, [lerp(lerp(0, p[0], Math.max(g * 0.96, c)), 0, r * (1 - c) * 0.7), lerp(p[1] * lerp(0.7, 1, g), p[1] - 3.5 * (1 - c), r), lerp(z0, p[2], c)], d, inc, 26 * n, t, op); M.set({}, camera); N.set(p, L, lerp(90, G ? RU : 90, ramp(n, 0.05, 0.6)), t, {n: nn, op: qr}); K.tr.mesh.visible = false; K.ic.set(p, 0.05 * d, dibujo(d), camera, -an - op.roll);
    hz.set((x) => {const q = lerp(-5, 5, x); return [p[0] + Math.cos(an) * q, p[1] - Math.sin(an) * q + 0.12, z0];}, ramp(t, nin - 0.1, baj), 1 - ramp(t, sig - 0.3, sig), {d: 18});
    pl.forEach((l, i) => {const x = (i - 6) * 2.9, m = K.normal(LA, H0.lon + x), y = M.y(LA, H0.lon + x); l.set((s) => [x - m[0] * lerp(-2.4, 9, s), y - lerp(-2.4, 9, s), z0], ramp(t, sig - 0.1, gra + 0.2, easeOut), 1 - ramp(n, 0, 0.35), {cola: 2, f: t * 0.9 + i * 0.31});}); void fin;
  }};
  return out;
};
