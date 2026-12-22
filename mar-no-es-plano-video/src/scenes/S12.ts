// «Porque para el agua no hay ninguna bajada. Ella sigue a la gravedad, igual que tú. Por eso no sentiste nada.»
// La cámara se inclina con la pendiente local: desde el barco, el mar siempre se ve horizontal.
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAPA, linea, pared, tiza, vista, zoom} from '../mapa';
import {H0, indico} from './_indico';
export const build = (): Built => {
  const K = indico({nx: 720}), {scene, camera, M, N} = K; const [ini, fin] = span('S12'), agu = cue('S12', 'agua'), nin = cue('S12', 'ninguna'), baj = cue('S12', 'bajada', 0, true), sig = cue('S12', 'sigue'), gra = cue('S12', 'gravedad'), tu = cue('S12', 'tú', 0, true), eso = cue('S12', 'eso'), nad = cue('S12', 'nada');
  const LA = 3.6, z0 = H0.lat - LA + 0.12, P = pared(scene, M, 'lat', LA, 46, 116, -34, {batK: 0.42}), r0 = tiza(scene, '0° DE BAJADA', 0.78), rg = tiza(scene, 'GRAVEDAD', 3.0), pl = Array.from({length: 13}, () => linea(scene, 20, 0.1, '#ffd98a', 1.6)), hz = linea(scene, 2, 0.05, '#ffffff', 1.4);
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const g = ramp(t, agu - 0.35, nin + 0.15, smooth), r = ramp(t, sig - 0.15, gra + 0.2, smooth), n = ramp(t, eso - 0.05, nad + 0.1, smooth), u = ramp(t, ini, tu, smooth); const cerca = ramp(n, 0.72, 0.95), c = ramp(n, 0, 0.45, smooth); M.set({t, ex: 15 * (1 - ramp(n, 0.35, 0.85, smooth)), rel: 0.3, col: 0.95 * (1 - cerca), lin: 0.55 * (1 - n), flu: 0.6, red: 0.3 * (1 - n), cerca});
    M.corta('lat', LA, 1, n < 0.45); P.mesh.visible = n < 0.45; P.u.op.value = 1 - ramp(n, 0.25, 0.44); const lo = lerp(64.5, 78.8, u) + 0.1 * n, la = LA + 0.9, nn = K.normal(la, lo), p = M.p(la, lo, 0.05), an = Math.atan2(nn[0], nn[1]); const L = zoom(2.6, 0.21, n); N.set(p, L, 90, t, {n: nn, estela: lerp(0.55, 1, n)});
    const k = g * (1 - r); vista(camera, [lerp(lerp(0, p[0], Math.max(g * 0.96, c)), 0, r * (1 - c) * 0.7), lerp(p[1] * lerp(0.7, 1, g), p[1] - 3.5 * (1 - c), r), lerp(z0, p[2], c)], zoom(lerp(lerp(50, 21, g), 54, r), 0.56, n), lerp(lerp(62, 72, g), lerp(66, 12, n), Math.max(r, n)), lerp(0, 26, n), t, {sube: lerp(0.06, 0.03, n), roll: -an * k}); M.set({}, camera);
    r0.set([p[0] * 0.96 + 0.35 + Math.sin(an) * 2.9, p[1] + Math.cos(an) * 2.9, z0], ramp(t, nin - 0.05, baj), 1 - ramp(t, sig - 0.3, sig), {cam: camera}); hz.set((x) => {const q = lerp(-5, 5, x); return [p[0] + Math.cos(an) * q, p[1] - Math.sin(an) * q + 0.12, z0];}, ramp(t, nin - 0.1, baj), 1 - ramp(t, sig - 0.3, sig), {d: 18});
    pl.forEach((l, i) => {const x = (i - 6) * 2.9, m = K.normal(LA, H0.lon + x), y = M.y(LA, H0.lon + x); l.set((s) => [x - m[0] * lerp(-2.4, 9, s), y - lerp(-2.4, 9, s), z0], ramp(t, sig - 0.1, gra + 0.2, easeOut), 1 - ramp(n, 0, 0.35), {cola: 2, f: t * 0.9 + i * 0.31});}); rg.set([0, -21, z0], ramp(t, gra - 0.1, gra + 0.4), 1 - ramp(t, eso - 0.4, eso - 0.1), {cam: camera}); void fin;
  }};
};
