// «Así que, la próxima vez que mires el mar y lo veas plano… acuérdate de este barco.»  → termina EXACTAMENTE en el primer fotograma (bucle).
import {Built, Look, lerp, ramp, smooth} from '../engine';
import {DURATION, cue, span} from '../timing';
import {LOOK_MAPA, nivel, vista, zoom} from '../mapa';
import {dibujo, indico, real, ruta} from './_indico';
import {build as gancho} from './S01';
export const build = (): Built => {
  const K = indico(), {scene, camera, M} = K, G = gancho(); const [ini] = span('S13'), vea = cue('S13', 'veas'), pla = cue('S13', 'plano'), acu = cue('S13', 'acuérdate'), niv = nivel(scene, 200, 150, 5), mio: Partial<Look> = {...LOOK_MAPA};
  const out: Built = {scene, camera, look: mio, update: (t) => {
    if (t >= acu - 0.12) {out.scene = G.scene; out.camera = G.camera; G.camera.aspect = camera.aspect; G.camera.updateProjectionMatrix(); G.update(t - DURATION); out.look = G.look; return;}
    out.scene = scene; out.camera = camera; out.look = mio; const a = ramp(t, ini, vea, smooth), b = ramp(t, pla + 0.1, acu + 0.1, smooth), z = ramp(b, 0.34, 0.62); const p = M.p(...ruta(0.93)); M.set({t, ex: 0, rel: 0.1, col: 0, red: 0.5 * (1 - b), cerca: z});
    vista(camera, [lerp(lerp(6, 2, a), p[0], b), 0, lerp(lerp(8, 4, a), p[2], b)], zoom(lerp(74, 62, a), 0.7, b), lerp(lerp(8, 46, a), 48, b), lerp(lerp(-10, 12, a), 26, b), t, {sube: lerp(0.05, 0.02, b)}); M.set({}, camera); const qr = real(camera.userData.d); K.barco(0.93, t, qr); K.marca(0.93, dibujo(camera.userData.d)); niv.set(0.5 * ramp(t, vea - 0.3, pla) * (1 - ramp(b, 0, 0.4)), 2, 4, 40);
  }};
  return out;
};
