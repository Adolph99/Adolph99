// Decorado de a bordo, compartido por el gancho, el «tranquilo», la pregunta y el cierre.
import * as THREE from 'three';
import {Look, aim, noise1} from '../engine';
import {fog, sky, sun} from '../kit';
import {CUBIERTA, Mar, barco, estela} from '../mar';
import {Pose, Stick, stand} from '../stick';
export const LOOK_MAR: Partial<Look> = {exposure: 1.02, ao: 0.7, aoRadius: 0.4, bloom: 0.42, threshold: 1.25, shadows: '#123a5c', highlights: '#ffd6a0', tint: 0.3, sat: 1.12, contrast: 1.08, vignette: 0.42, grain: 0.03};
export const abordo = (ppm = 520) => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(36, 0.5625, 0.1, 1200);
  const s = sky(scene, {top: '#071a3f', mid: '#1b5f92', horizon: '#ff9d6e', ground: '#062a44', sunDir: [0.62, 0.1, -1], sunColor: '#ffb070', clouds: 0.46, cloudLight: '#ffc3a0', cloudDark: '#2c4f7c', sunPower: 7, sunSize: 0.045, glow: 0.42, envK: 0.95, seed: 4, stars: 0.5});
  fog(scene, '#c98a78', 0.0019); sun(scene, [-0.55, 0.42, 0.55], '#ffe2c0', 3.3, 6, [0, 1, 0], 1024);
  scene.add(new THREE.HemisphereLight('#ffd9c8', '#2a6f94', 0.9)); const mar = new Mar(scene, 0.035, '#06607c'), b = barco(), es = estela(scene); scene.add(b.g);
  const yo = new Stick('viajero', 3, {ppm, box: [-0.85, -0.1, 0.95, 2.05], glow: 0.3}); yo.rim = {color: '#ffe2b0', side: 1, k: 0.75}; b.g.add(yo.mesh);
  /** v = velocidad aparente (m/s); x = lugar del personaje en cubierta. */
  const paso = (t: number, p: Partial<Pose>, x = 1.05, v = 2.4) => {mar.update(t, v); es.update(t, 1); b.g.position.y = mar.h(v * t, 0, t) * 0.6 - 0.02; b.flota(t); yo.set({...stand(t, 3), ...p}, t); yo.mesh.position.set(x, CUBIERTA + (x > 1.4 ? 0.02 : 0), 0.12); yo.mesh.rotation.y = Math.atan2(camera.position.x - x, camera.position.z);};
  return {scene, camera, mar, b, es, yo, paso, sky: s, aim, noise1};
};
export const agarrado = {hF: [0.34, 0.98] as [number, number], hB: [0.4, 0.96] as [number, number]};
