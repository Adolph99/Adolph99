// «Como patito en la bañera.»
import * as THREE from 'three';
import {Built, aim, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, normalTex, paint, point, sun} from '../kit';
import {Stick, stand} from '../stick';
import {S, word} from '../timing';
import {G, box, cyl, mat} from './_canal';
export const patito = () => {
  const y = mat('#ffd21f', 0.28), o = mat('#ff7a1c', 0.35), k = mat('#15110e', 0.2), w = mat('#ffffff', 0.4), nv = mat('#173a6b', 0.5); const sp = (r: number, m: THREE.Material, p: [number, number, number], s: [number, number, number] = [1, 1, 1]) => {const x = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 22), m); x.position.set(...p); x.scale.set(...s); x.castShadow = x.receiveShadow = true; return x;};
  const tail = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.34, 20), y); tail.position.set(-0.44, 0.3, 0); tail.rotation.z = 0.9;
  const g = G(sp(0.42, y, [0, 0.12, 0], [1.15, 0.8, 0.95]), tail, sp(0.29, y, [0.24, 0.6, 0]), sp(0.13, o, [0.53, 0.56, 0], [1.1, 0.42, 1.15]), sp(0.13, o, [0.5, 0.5, 0], [0.9, 0.3, 1])); for (const s of [-1, 1]) g.add(sp(0.05, k, [0.44, 0.68, s * 0.15]), sp(0.018, w, [0.48, 0.7, s * 0.155]), sp(0.2, y, [-0.06, 0.2, s * 0.36], [1.2, 0.7, 0.4]));
  const hat = G(cyl(0.2, 0.18, 0.1, nv, [0, 0, 0], [0, 0, 0], 28), cyl(0.27, 0.21, 0.12, w, [0, 0.1, 0], [0, 0, 0], 28), cyl(0.2, 0.2, 0.02, k, [0.09, -0.04, 0], [0, 0, -0.15], 28), sp(0.035, mat('#f2b632', 0.3, {metalness: 0.6}), [0.19, 0.03, 0])); hat.position.set(0.2, 0.89, 0); hat.rotation.z = 0.12; g.add(hat); return g;
};
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.05, 60); scene.background = new THREE.Color('#8fd3cf'); scene.add(new THREE.HemisphereLight('#fff6ea', '#e6b9a0', 1.9)); sun(scene, [0.6, 0.9, 0.9], '#fff0d2', 2.4, 4, [0, 1, 0], 2048); point(scene, [-1.6, 2.6, 1.4], '#ffd9a0', 5, 9);
  const tile = (a: string, b: string, rep: number) => {const t = paint(256, 256, (c) => {c.fillStyle = b; c.fillRect(0, 0, 256, 256); c.fillStyle = a; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {c.globalAlpha = 0.9 + 0.1 * rnd(i * 4 + j); c.beginPath(); c.roundRect(i * 64 + 3, j * 64 + 3, 58, 58, 6); c.fill();} c.globalAlpha = 1;}); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t;};
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(9, 7), mat('#fff', 0.25, {map: tile('#7ecac6', '#e9fbf8', 5)})); wall.position.set(0, 3.4, -1.5); wall.receiveShadow = true; const floor = new THREE.Mesh(new THREE.PlaneGeometry(9, 7).rotateX(-Math.PI / 2), mat('#fff', 0.3, {map: tile('#f7e6d2', '#d69a84', 5)})); floor.receiveShadow = true; scene.add(wall, floor, box(9, 0.14, 0.08, mat('#f2836b', 0.4), [0, 1.75, -1.46]));
  const RL = 1.55, RW = 0.85, ring = (k: number) => {const s = new THREE.Shape(); s.absellipse(0, 0, RL * k, RW * k, 0, Math.PI * 2, false, 0); return s;}; const porc = mat('#ffffff', 0.16, {side: THREE.DoubleSide});
  const pts = [[0.72, 0], [0.86, 0.1], [0.95, 0.5], [1, 0.95], [1.06, 1.02], [1.06, 1.08], [0.98, 1.1], [0.92, 1.04], [0.88, 0.6], [0.7, 0.2], [0, 0.16]].map(([a, b]) => new THREE.Vector2(a, b)); const tub = new THREE.Mesh(new THREE.LatheGeometry(pts, 72), porc); tub.scale.set(RL, 1, RW); tub.position.y = 0.16; tub.castShadow = tub.receiveShadow = true; scene.add(tub); const gold = mat('#e8b23a', 0.25, {metalness: 0.7}); for (const x of [-1, 1]) for (const z of [-0.45, 0.45]) scene.add(cyl(0.06, 0.1, 0.24, gold, [x, 0.1, z]));
  const n = normalTex('agua', 1, 4); n.repeat.set(1.4, 1.4); const water = new THREE.Mesh(new THREE.ShapeGeometry(ring(0.97), 60).rotateX(-Math.PI / 2), mat('#4fc6dc', 0.08, {normalMap: n, normalScale: new THREE.Vector2(0.35, 0.35), transparent: true, opacity: 0.88})); scene.add(water);
  scene.add(cyl(0.05, 0.05, 0.7, gold, [1.42, 1.5, -0.55]), cyl(0.05, 0.05, 0.55, gold, [1.2, 1.84, -0.4], [0.5, 0, 1.2]), cyl(0.06, 0.05, 0.16, gold, [0.97, 1.86, -0.28]), cyl(0.09, 0.09, 0.06, mat('#d94a3a', 0.3), [1.42, 1.9, -0.55])); const jet = cyl(0.045, 0.06, 1, mat('#c9f3fa', 0.1, {transparent: true, opacity: 0.85})); scene.add(jet);
  const duck = patito(); duck.scale.setScalar(0.74); scene.add(duck); const tu = new Stick('tu', 1, {ppm: 760}); scene.add(tu.mesh); const f = new Puffs(scene, 90, {light: '#ffffff', shade: '#dff4fb'}); const bub = Array.from({length: 16}, () => {const m = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 14), mat('#e9fbff', 0.05, {transparent: true, opacity: 0.4, metalness: 0.2})); scene.add(m); return m;});
  const {from, to} = S('S10'), w = word('e7', 'patito') - 0.1;
  return {scene, camera, look: {exposure: 1, ao: 0.8, aoRadius: 0.4, bloom: 0.2, tint: 0.1, sat: 1.12, contrast: 1.05, vignette: 0.32, grain: 0.02}, update(t) {
    const k = ramp(t, from - 0.1, to + 0.2, (x) => x), y = lerp(0.8, 1.17, k); water.position.y = y; n.offset.set(t * 0.05, t * 0.08); jet.position.set(0.97, (1.8 + y) / 2, -0.28); jet.scale.set(1 + Math.sin(t * 30) * 0.08, 1.8 - y, 1);
    duck.position.set(0.38 + noise1(t * 0.8) * 0.05, y + 0.02 + Math.sin(t * 5) * 0.022, 0.34); duck.rotation.set(Math.sin(t * 4.2) * 0.06, -0.62 + Math.sin(t * 1.5) * 0.15, Math.sin(t * 3.6) * 0.07);
    tu.set({...stand(t), face: 1, turn: 0.55, mood: t < w ? 'neutral' : 'sonrisa', look: [0.5, -0.9], head: 0.05 + Math.sin(t * 5) * 0.03, hF: [0.42, 0.98], hB: [-0.42, 1.02], hip: [0, 0.62]}, t).at(-0.42, y - 0.68, -0.25, camera, 0.98);
    const p = ramp(t, from, to + 0.2, easeOut); aim(camera, [lerp(1.0, 0.7, p), lerp(3.4, 3.0, p), lerp(5.0, 3.9, p)], [lerp(0, 0.06, p), lerp(1.2, 1.3, p), 0], t, 0.006);
    for (let i = 0; i < 90; i++) {const a = rnd(i, 1) * 6.28, r = i < 60 ? 0.78 + rnd(i, 2) * 0.16 : 0.15 * rnd(i, 2); if (i < 60) f.set(i, {p: [Math.cos(a) * RL * r, y + 0.04 + rnd(i, 3) * 0.07, Math.sin(a) * RW * r], s: 0.2 + rnd(i, 4) * 0.2, a: 0.95}); else {const u = (t * 2.2 + rnd(i, 5)) % 1; f.set(i, {p: [0.97 + Math.cos(a) * u * 0.3, y + 0.05 + u * 0.1, -0.28 + Math.sin(a) * u * 0.2], s: 0.12 + u * 0.16, a: 0.8 * (1 - u)});}}
    bub.forEach((b, i) => {const u = (t * (0.18 + rnd(i) * 0.15) + rnd(i, 1)) % 1; b.position.set((rnd(i, 2) - 0.5) * 2.6 + Math.sin(t * 2 + i) * 0.06, 1.2 + u * 2, (rnd(i, 3) - 0.4) * 1.1); b.scale.setScalar((0.03 + rnd(i, 4) * 0.06) * Math.min(1, (1 - u) * 6));});
  }};
};
