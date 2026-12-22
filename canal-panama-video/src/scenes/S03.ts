// «Así es como lo hacen.» Vuelo que descubre las tres esclusas en escalera.
import * as THREE from 'three';
import {Built, aim, lerp, ramp} from '../engine';
import {S} from '../timing';
import {Canal, DIA, dia} from './_canal';
import {Birds} from './_lib';
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(48, 0.5625, 0.1, 600); dia(scene, [0.75, 0.7, 0.35], 42, [0, 4, -20]); const c = new Canal(scene, {trees: 520}), birds = new Birds(scene, 10, [-4, 13, -8], 14, 0.8);
  const {from, to} = S('S03');
  return {scene, camera, look: {...DIA}, update(t) {birds.update(t, 2.4); const k = ramp(t, from - 0.2, to + 0.4, (x) => 1 - (1 - x) ** 2); c.update(t, lerp(0.12, 0.3, k)); aim(camera, [lerp(-5, -13, k), lerp(4.5, 27, k), lerp(27, 21, k)], [lerp(0, 0.5, k), lerp(4, 3.5, k), lerp(-6, -21, k)], t, 0.03, lerp(0.05, 0, k));}};
};
