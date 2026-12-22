// «Así que, la próxima vez que mires el mar y lo veas plano… acuérdate de este barco.»  → termina EXACTAMENTE en el primer fotograma (bucle).
import * as THREE from 'three';
import {Built, Look, aim, easeOut, lerp, ramp, smooth} from '../engine';
import {DURATION, cue, span} from '../timing';
import {Foam, fog, ground, fbm, sky, sun} from '../kit';
import {Mar, barco, trazo} from '../mar';
import {Stick, stand} from '../stick';
import {LOOK_MAR} from './_abordo';
import {build as gancho} from './S01';
export const build = (): Built => {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, 0.5625, 0.1, 1200); const G = gancho(); const mio: Partial<Look> = {...LOOK_MAR};
  const [ini, fin] = span('S13'), mir = cue('S13', 'mires'), vea = cue('S13', 'veas'), pla = cue('S13', 'plano'), acu = cue('S13', 'acuérdate');
  sky(scene, {top: '#071a3f', mid: '#1b5f92', horizon: '#ff9d6e', ground: '#062a44', sunDir: [0.62, 0.1, -1], sunColor: '#ffb070', clouds: 0.46, cloudLight: '#ffc3a0', cloudDark: '#2c4f7c', sunPower: 5, sunSize: 0.045, glow: 0.42, envK: 0.95, seed: 7, stars: 0.5}); fog(scene, '#c98a78', 0.0019); sun(scene, [-0.5, 0.5, 0.45], '#ffe2c0', 3, 7, [0, 0.5, 0], 1024); scene.add(new THREE.HemisphereLight('#ffd9c8', '#2a6f94', 0.8));
  const mar = new Mar(scene, 0.012, '#06607c'); mar.mesh.material.normalScale.set(0.09, 0.09); mar.mesh.position.set(0, 0, -4); const suelo = (x: number, z: number) => 0.16 * (z + 1.6) + fbm(x * 0.6, z * 0.6, 2, 4) * 0.14 - 0.07; ground(scene, 40, 16, 110, suelo, '#e0b483', {rep: 9, at: [0, 0, 5.2], color2: '#c99a6a', nk: 0.8}); const es = new Foam(scene, 40, -0.9, 0.05, 1.3, 3);
  const b = barco(); b.g.scale.setScalar(1.5); scene.add(b.g); const yo = new Stick('viajero', 3, {ppm: 520, glow: 0.28}); yo.rim = {color: '#ffd2a4', side: -1, k: 0.85}; scene.add(yo.mesh);
  const lin = trazo([[-60, 0, -210], [0, 0, -210], [60, 0, -210]], 0.24, '#8ffbf0', 1.5, {sobre: true}); scene.add(lin.mesh);
  const out: Built = {scene, camera: cam, look: mio, update: (t) => {
    if (t >= acu - 0.12) {out.scene = G.scene; out.camera = G.camera; G.camera.aspect = cam.aspect; G.camera.updateProjectionMatrix(); G.update(t - DURATION); out.look = G.look; return;}
    out.scene = scene; out.camera = cam; out.look = mio; const z = ramp(t, ini, acu, smooth);
    mar.update(t, 0.1); es.update(t); aim(cam, [lerp(1.5, 0.7, z), lerp(2.15, 1.95, z), lerp(10.6, 8.0, z)], [lerp(0.2, 0.0, z), lerp(1.75, 2.0, z), -3], t, 0.014);
    const p = ramp(t, vea - 0.25, vea + 0.1, easeOut) * (1 - ramp(t, pla + 0.55, pla + 0.9)); yo.set({...stand(t, 3), face: 1, turn: lerp(0.3, 0.85, ramp(t, mir - 0.2, mir + 0.2)), look: [0.7, 0.35], head: -0.05, mood: t > mir ? 'sonrisa' : 'neutral', hF: [lerp(0.15, lerp(0.42, 0.56, ramp(t, vea, pla + 0.3)), p), lerp(0.84, 1.42, p)], hB: [-0.15, 0.84]}, t); yo.at(0.05, suelo(0.05, 2.6) + 0.02, 2.6, cam, 1.05);
    b.g.position.set(lerp(6.2, 3.4, ramp(t, ini, acu, (k) => k)), 0, -62); b.g.rotation.y = Math.PI * 0.94; b.flota(t, 0.5); lin.set(ramp(t, vea - 0.05, pla + 0.3), 1 - ramp(t, pla + 0.6, pla + 0.95)); lin.mesh.position.y = 0.6; void fin;
  }};
  return out;
};
