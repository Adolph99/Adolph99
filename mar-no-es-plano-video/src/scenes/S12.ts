// «Porque para el agua no hay ninguna bajada. Ella sigue a la gravedad, igual que tú. Por eso no sentiste nada.»
// La cámara se inclina con la pendiente local: para el agua, el mar siempre se ve horizontal. Al final el corte se cierra y se vuelve al primer plano del vídeo (bucle).
import {Built, easeOut, lerp, ramp, smooth} from '../engine';
import {DURATION, SCENES, cue, span} from '../timing';
import {LOOK_MAPA, linea, pared, vista} from '../mapa';
import {H0, indico} from './_indico';
import {U0, toma0} from './S01';
export const build = (): Built => {
  const K = indico({nx: 720}), {scene, camera, M} = K; const [ini, fin] = span('S12'), agu = cue('S12', 'agua'), nin = cue('S12', 'ninguna'), baj = cue('S12', 'bajada', 0, true), sig = cue('S12', 'sigue'), gra = cue('S12', 'gravedad'), tu = cue('S12', 'tú', 0, true), eso = cue('S12', 'eso');
  const LA = 3.6, z0 = H0.lat - LA + 0.12, P = pared(scene, M, 'lat', LA, 46, 116, -34, {batK: 0.42}), pl = Array.from({length: 13}, () => linea(scene, 20, 0.1, '#ffd98a', 1.6)), hz = linea(scene, 2, 0.05, '#ffffff', 1.4), rt = linea(scene, 90, 0.1, '#fff6e2', 1.15), bucle = SCENES[SCENES.length - 1].id === 'S12';
  return {scene, camera, look: {...LOOK_MAPA}, update: (t) => {
    const T = t - DURATION, A = toma0(bucle ? T : 0), g = ramp(t, agu - 0.35, nin + 0.15, smooth), r = ramp(t, sig - 0.15, gra + 0.2, smooth), n = ramp(t, eso - 0.1, fin - 0.35, smooth), u = ramp(t, ini, tu, smooth), c = ramp(n, 0, 0.42, smooth);
    M.set({t, ex: 15 * (1 - ramp(n, 0, 0.6, smooth)), rel: lerp(0.06, 0.035, n), col: 0.95 * (1 - ramp(n, 0.35, 0.95))}); M.corta('lat', lerp(LA, -88, c * c), 1, c < 1); P.mesh.visible = n < 0.3; P.u.op.value = 1 - ramp(n, 0.02, 0.28);
    const lo = lerp(64.5, 78.8, u), la = LA + 0.9, nn = K.normal(la, lo), an = Math.atan2(nn[0], nn[1]), k = g * (1 - r); M.globo(ramp(n, 0.1, 0.8, smooth), lerp(H0.lat - z0, A.lat, n), lerp(H0.lon + lerp(lerp(0, lo - H0.lon, g * 0.96), 0, r * 0.7), A.lon, n)); const tg = M.u.tg.value, y = M.y(la, lo);
    vista(camera, [tg.x - H0.lon, lerp(lerp(y * lerp(0.7, 1, g), y - 3.5, r), 0, n), H0.lat - tg.y], lerp(lerp(lerp(74, 40, g), 78, r), A.d, n), lerp(lerp(lerp(62, 72, g), 66, r), A.inc, n), A.az * n, bucle ? T : t, {sube: lerp(0.06, A.sube, n), roll: -an * k}); M.set({}, camera); K.at.set();
    // la ruta sigue la superficie del mar en el corte; al cerrarse, vuelve la ruta del principio
    rt.set((s) => {const x = lerp(50, 78.8, s); return [x - H0.lon, M.y(LA, x) + 0.12, z0];}, (lo - 0.6 - 50) / 28.8, 1 - ramp(n, 0.0, 0.16), {d: 26, r: 0.0009 * (camera.userData.d as number)}); if (n < 0.3) {K.tr.mesh.visible = false; K.barco(la, lo, 90, t, 1 - ramp(n, 0.02, 0.26), 1.1);} else K.marca(U0(T), T, ramp(n, 0.45, 0.85));
    const p = M.p(la, lo, 0.05); hz.set((x) => {const q = lerp(-7, 7, x); return [p[0] + Math.cos(an) * q, p[1] - Math.sin(an) * q + 0.12, z0];}, ramp(t, nin - 0.1, baj), 1 - ramp(t, sig - 0.3, sig), {d: 18});
    pl.forEach((l, i) => {const x = (i - 6) * 2.9, m = K.normal(LA, H0.lon + x), yy = M.y(LA, H0.lon + x); l.set((s) => [x - m[0] * lerp(-2.4, 9, s), yy - lerp(-2.4, 9, s), z0], ramp(t, sig - 0.1, gra + 0.2, easeOut), 1 - ramp(n, 0, 0.12), {cola: 2, f: t * 0.9 + i * 0.31});});
  }};
};
