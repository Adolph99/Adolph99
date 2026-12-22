// «Tranquilo, no te estás hundiendo. Mira a tu alrededor: no hay ni una ola.»
import {Built, Look, aim, lerp, ramp, smooth} from '../engine';
import {cue, span} from '../timing';
import {LOOK_MAR, abordo} from './_abordo';
export const build = (): Built => {
  const A = abordo(900), {scene, camera} = A; const look: Partial<Look> = {...LOOK_MAR, focus: 5, focusRange: 5, dof: 0.6};
  const [ini, fin] = span('S02'), hun = cue('S02', 'hundiendo'), mira = cue('S02', 'mira'), ola = cue('S02', 'ola');
  return {scene, camera, look, update: (t) => {
    const g = ramp(t, mira - 0.1, ola + 0.2, smooth), an = lerp(1.15, -1.0, g), d = lerp(lerp(4.2, 3.7, ramp(t, ini, mira)), 8.6, ramp(t, mira + 0.2, ola + 0.2)), y = lerp(1.95, 2.9, g);
    aim(camera, [1.05 + Math.cos(an) * d, y, Math.sin(an) * d], [lerp(1.0, 0.5, g), lerp(1.62, 1.7, g), 0], t, 0.012);
    const s = ramp(t, ini, ini + 0.35) * (1 - ramp(t, hun - 0.1, hun + 0.35));
    A.paso(t, {mood: t < hun + 0.1 ? 'miedo' : t < mira ? 'sonrisa' : 'asombro', look: [s * 0.6 + 0.8 * Math.sin((t - mira) * 2.6) * ramp(t, mira, mira + 0.3), -s], head: 0.16 * s, turn: lerp(0.35, 0.6 * Math.sin((t - mira) * 2.2), ramp(t, mira, mira + 0.3)), lean: 0.02 + 0.12 * s, hF: [lerp(0.2, 0.36, s), lerp(0.85, 1.0, s)], hB: [lerp(-0.2, 0.42, s), lerp(0.85, 0.98, s)]}, 1.05, lerp(2.4, 1.2, g));
    A.mar.amp = 0.05 - 0.035 * g; look.dof = 0.6 * (1 - g); void fin;
  }};
};
