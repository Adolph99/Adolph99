// Playa con poste de medida (0–7 m): sirve para la marea del Atlántico y la del Pacífico.
import * as THREE from 'three';
import {clamp, rnd} from '../engine';
import {Foam, Sea, fbm, ground} from '../kit';
import {Stick} from '../stick';
import {box, cyl, dia, jungle, mat} from './_canal';
import {Birds, label} from './_lib';
export const playa = (kind: 'atl' | 'pac') => {
  const scene = new THREE.Scene(), atl = kind === 'atl'; dia(scene, atl ? [-0.55, 0.7, 0.55] : [0.6, 0.6, 0.55], 12, [0, 3, 0], {clouds: atl ? 0.42 : 0.55, seed: atl ? 15 : 21, ...(atl ? {} : {top: '#2a62ad', mid: '#5f9fd6', horizon: '#dfe9e6'})});
  const h = (x: number, z: number) => clamp((z + 2.5) * 0.05, -1.3, 1.2) - 0.12 + (fbm(x * 0.4 + 9, z * 0.4 + 30, 3, 3) - 0.45) * 0.16; ground(scene, 90, 60, 90, h, atl ? '#f3dfae' : '#c9ab7c', {color2: atl ? '#e8cd92' : '#a98a60', at: [0, 0, 6], rep: 18, rough: 0.9});
  const sea = new Sea(scene, 300, 300, [0, 0, -60], atl ? 0.07 : 0.16, atl ? '#1fb0bd' : '#1a6f9e', 130, 0.14); const foam = new Foam(scene, 60, 0, 0.06, 1.2, 3);
  // poste
  const P: [number, number] = [1.05, -0.35]; const PH = atl ? 2 : 7; for (let i = 0; i < PH * 2; i++) scene.add(cyl(0.11, 0.11, 0.5, mat(i % 2 ? '#fffaf0' : '#e0402c', 0.5), [P[0], 0.25 + i * 0.5, P[1]], [0, 0, 0], 20)); scene.add(cyl(0.16, 0.16, 0.1, mat('#f2b632', 0.5), [P[0], PH + 0.05, P[1]])); for (let m = 1; m <= Math.min(6, PH); m++) {const l = label(`${m} m`, 0.34, '#fffaf0', {stroke: 'rgba(20,40,60,.85)'}); l.position.set(P[0] + 0.62, m, P[1] + 0.12); scene.add(l, box(0.34, 0.05, 0.05, mat('#17120f'), [P[0] + 0.14, m, P[1] + 0.1]));}
  jungle(scene, 70, (i) => {const s = i % 2 ? 1 : -1; return [s * (13 + rnd(i, 1) * 26), 0, -26 - rnd(i, 2) * 30, 1.6 + rnd(i, 3) * 1.4];}, {palms: atl ? 0.7 : 0.2}); for (const s of [-1, 1]) {const m = new THREE.Mesh(new THREE.SphereGeometry(1, 30, 16), mat(atl ? '#7fae4a' : '#5d8a44', 0.95)); m.scale.set(18, 3.2, 14); m.position.set(s * 27, -0.8, -40); scene.add(m);}
  if (!atl) for (let i = 0; i < 14; i++) {const r = new THREE.Mesh(new THREE.DodecahedronGeometry(1, 1), mat('#5b5650', 0.9)); const k = 0.25 + rnd(i, 4) * 0.6; r.scale.set(k * 1.4, k * 0.8, k); r.position.set((i % 2 ? 1 : -1) * (2.6 + rnd(i, 5) * 5), 0.05, -1 - rnd(i, 6) * 5); r.rotation.y = i; r.castShadow = r.receiveShadow = true; scene.add(r);}
  const tu = new Stick('tu', 1, {ppm: 640}); scene.add(tu.mesh); const birds = new Birds(scene, 7, [-6, 6.5, -9], 11, 0.7); return {scene, sea, foam, tu, h, P, birds};
};
