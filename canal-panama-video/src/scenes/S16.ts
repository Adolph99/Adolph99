// «Y del otro lado te toca lo mismo, pero al revés: se vacía el agua y vas bajando hasta el mar.» Dos planos: desde el lago y en corte.
import * as THREE from 'three';
import {Built, aim, lerp, ramp} from '../engine';
import {Stick, stand} from '../stick';
import {S, T, word} from '../timing';
import {Canal, TARDE, W, cyl, tarde} from './_canal';
import {Birds, fill, onShip} from './_lib';
export const build = (): Built => {
  const mk = (cut: boolean) => {const scene = new THREE.Scene(); const s = tarde(scene, cut ? [0.75, 0.42, 0.65] : [0.16, 0.2, 1], 34, [0, 4, -20]); fill(scene, [0.4, 0.8, -1], '#cfe0ff', 1.1); const c = new Canal(scene, {cut, trees: cut ? 420 : 520, seaColor: '#1c6484'}); const tu = new Stick('tu', 1, {ppm: 480}); tu.rim = {color: '#ffd9a0', side: 1, k: 0.7}; scene.add(tu.mesh); return {scene, s, c, tu, birds: new Birds(scene, 8, [-8, 15, -20], 14, 0.9, '#fff3df')};};
  const A = mk(false), B = mk(true), camera = new THREE.PerspectiveCamera(46, 0.5625, 0.1, 700); const yl = new THREE.MeshBasicMaterial({color: '#ffd34a'}), arr = [0, 1, 2].map(() => {const g = new THREE.Group(), a = cyl(0.13, 0.13, 1.1, yl), b = new THREE.Mesh(new THREE.ConeGeometry(0.36, 0.62, 18), yl); b.position.y = -0.8; b.rotation.x = Math.PI; g.add(a, b); B.scene.add(g); return g;});
  const {from, to} = S('S16'), cut = T('n3').a - 0.12, rv = word('n2', 'al revés'), look: Built['look'] = {...TARDE};
  const out: Built = {scene: A.scene, camera, look, update(t) {
    if (t < cut) {
      out.scene = A.scene; A.birds.update(t, 1.6); const s = A.c.update(t, lerp(3.2, 2.62, ramp(t, from - 0.2, cut + 0.1, (x) => x)), {rev: true}); const k = ramp(t, from - 0.2, cut + 0.2); camera.fov = 48; Object.assign(look, {sun: A.s.sunPos, shafts: 0.18, shaftColor: '#ffc983'});
      aim(camera, [lerp(-10, -6.5, k), lerp(19, 21.5, k), lerp(-80, -67, k)], [0, lerp(6, 3, k), lerp(-42, -27, k)], t, 0.02); const w = ramp(t, rv, rv + 0.3); A.tu.set({...stand(t), back: true, hF: [0.3, lerp(0.86, 1.6, w)], hB: [-0.3, 0.86]}, t); onShip(A.c.ship, A.tu, [0, 2.0, -6.2], camera, 0.7); void s;
    } else {
      out.scene = B.scene; B.birds.update(t, 1.6); const mar = word('n3', 'hasta'), u = ramp(t, cut, mar - 0.1, (x) => x), v = ramp(t, mar - 0.1, to + 0.1, (x) => x); const p = t < mar - 0.1 ? lerp(0.86, 0.44, u) : lerp(0.44, 0.02, 1 - (1 - v) ** 1.4), s = B.c.update(t, p, {rev: true}); camera.fov = 42; Object.assign(look, {sun: null, shafts: 0});
      const k = ramp(t, cut, to + 0.2); aim(camera, [lerp(25, 31, k), s.y + lerp(4, 7, k), s.z + lerp(9, 8, k)], [0, s.y + lerp(0.9, 1.4, k), s.z + lerp(3.4, 2.5, k)], t, 0.018); B.tu.set({...stand(t), face: -1, turn: 0.3, mood: 'sonrisa', look: [0.2, -0.6], hF: [0.3, 1.0], hB: [-0.4, 1.7 + Math.sin(t * 9) * 0.06]}, t); onShip(B.c.ship, B.tu, [0, 2.0, -6.2], camera, 0.75);
      arr.forEach((a, i) => {const q = (t * 0.9 + i / 3) % 1, on = s.boil[0] > 0.05 ? 1 : 0; a.position.set(W / 2 + 0.3, s.y + 0.1 - q * 2.2, s.z + 2.6 + (i - 1) * 2.6); a.scale.setScalar(Math.max(0.001, on * Math.sin(Math.PI * q) * 1.25));});
    }
  }};
  return out;
};
