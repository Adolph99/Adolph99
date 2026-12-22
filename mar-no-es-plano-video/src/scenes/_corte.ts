// Escenario común de los cortes 2.5D (S07, S08, S12)
import * as THREE from 'three';
import {Look} from '../engine';
import {fog, sky, sun} from '../kit';
import {Corte, barco} from '../mar';
import {Stick} from '../stick';
export const LOOK_CORTE: Partial<Look> = {exposure: 1.1, ao: 0, bloom: 0.5, threshold: 0.95, shadows: '#10304e', highlights: '#ffe2c0', tint: 0.22, sat: 1.12, contrast: 1.06, vignette: 0.42, grain: 0.025};
export const corte = (fondo = 3.2, W = 34) => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 0.5625, 0.1, 400);
  sky(scene, {top: '#061537', mid: '#17497c', horizon: '#dd7b6c', ground: '#06304a', sunDir: [0.4, 0.16, -1], sunColor: '#ffc08a', clouds: 0.42, cloudLight: '#e79a90', cloudDark: '#2c4f7c', sunPower: 0, glow: 0.1, envK: 0.95, seed: 9}); fog(scene, '#8d6a7c', 0.004); sun(scene, [-0.4, 0.8, 0.6], '#ffe6c8', 2.6, 6, [0, 0, 0], 1024);
  const C = new Corte(scene, W, 90, fondo, 17), b = barco(); b.g.scale.setScalar(0.3); const nave = new THREE.Group(); nave.add(b.g); scene.add(nave); const yo = new Stick('viajero', 3, {ppm: 420, box: [-0.85, -0.1, 0.95, 2.05], glow: 0.32}); yo.mesh.position.set(1.05, 0.52, 0.12); b.g.add(yo.mesh);
  /** Coloca el barco sobre el mar, perpendicular a la superficie. */
  const navega = (x: number, t: number, z = -0.75) => {nave.position.set(x, C.h(x) + 0.01, z); nave.rotation.z = C.pend(x); b.flota(t, 0.7);};
  return {scene, camera, C, b, nave, yo, navega};
};
