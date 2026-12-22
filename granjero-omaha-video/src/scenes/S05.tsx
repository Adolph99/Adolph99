// 15.95–20.7 · «Seis de junio de 1944. Normandía. Amanece.» Vuelo sobre la costa; el sol asoma en «Amanece» (19.87).
import * as THREE from 'three';
import {Built, aim, clamp, lerp, ramp, rnd} from '../engine';
import {Puffs, box, concrete, fog, mat, point, sandbags, sky, sun, wire} from '../kit';
import {Stick, stand} from '../stick';
import {Y0, hAt, makeCoast, pillbox, seaFog} from './_costa';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(55, 0.5625, 0.1, 1200);
  sky(scene, {top: '#1b2a4e', mid: '#62699a', horizon: '#f4a476', ground: '#3d4256', sunDir: [0.05, 0.02, -1], sunColor: '#ff9a5a', clouds: 0.55, cloudLight: '#ffb8a0', cloudDark: '#39406a', sunPower: 0, glow: 0.45, seed: 4, stars: 0.4, envK: 0.9});
  const fg = fog(scene, '#98849a', 0.0042);
  const sl = sun(scene, [-0.25, 0.22, -1], '#ffb377', 2, 30, [0, 3, -8], 1024);
  const fillL = new THREE.DirectionalLight('#8ea2e0', 0.7); fillL.position.set(20, 30, 20); scene.add(fillL);
  const coast = makeCoast(scene, {ships: 35, men: 0, craft: 0, obstacles: 70, grass: 3200, balloons: 8});
  // búnkeres en el alto
  for (const [x, z, r, k] of [[-2.75, -1.25, 0.12, 0.58], [15, -1.5, -0.2, 1.1], [-24, -1, 0.1, 1.2], [33, 1, -0.3, 1]]) {
    const b = pillbox(); b.position.set(x, hAt(x, z) - 0.6, z); b.rotation.y = r; b.scale.setScalar(k); scene.add(b);
    const s = sandbags(3.4, 3, '#98845c', Math.round(x)); if (x < -2 && x > -3) s.scale.setScalar(0.75); s.position.set(x + 4.4, hAt(x + 4.4, z - 0.5), z - 0.5); scene.add(s);
    const w = wire(9, 0.38); w.position.set(x + 2, hAt(x + 2, -7) - 0.1, -7); scene.add(w);
  }
  const post = concrete('#77736a', 1);
  for (let i = 0; i < 14; i++) {const x = 2.6 + i * 1.7, z = 0.4 + rnd(i, 2) * 0.3; scene.add(box(0.1, 1.1, 0.1, post, [x, hAt(x, z) + 0.45, z], [rnd(i, 3) * 0.2 - 0.1, 0, rnd(i, 4) * 0.2 - 0.1]));}
  // Heinrich
  const H = new THREE.Vector3(-0.75, 0, -0.9); H.y = hAt(H.x, H.z) - 0.02;
  const hein = new Stick('abrigo', 1, {ppm: 520, box: [-0.8, -0.1, 0.9, 2.05], glow: 0.2}); hein.rim = {color: '#ffc08a', side: 1, k: 1}; scene.add(hein.mesh);
  const face = point(scene, [H.x + 1, H.y + 1.7, H.z + 1.6], '#ffb484', 2, 6);
  // sol
  const disc = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 20), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffc47a').multiplyScalar(4.5), fog: false})); scene.add(disc);
  // gaviotas
  const gm = new THREE.MeshStandardMaterial({color: '#e8e6e4', roughness: 0.8, side: THREE.DoubleSide, emissive: '#4a4450'});
  const wingG = (s: number) => {const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.14, 0, 0, 0.14, s * 0.45, 0.04, -0.04, s * 0.45, 0.04, -0.04, 0, 0, 0.14, s * 0.95, 0, 0.12], 3)); g.computeVertexNormals(); return g;};
  const gulls = Array.from({length: 11}, (_, i) => {const g = new THREE.Group(), l = new THREE.Mesh(wingG(-1), gm), r = new THREE.Mesh(wingG(1), gm), body = new THREE.Mesh(new THREE.SphereGeometry(0.09, 8, 6), gm); body.scale.set(1, 0.8, 2.6); g.add(l, r, body); scene.add(g); return {g, l, r, i};});
  const haze = new Puffs(scene, 80, {light: '#ffc9b0', shade: '#6a678c'});
  // trayectoria
  const P = new THREE.CatmullRomCurve3([new THREE.Vector3(-46, 17, -40), new THREE.Vector3(-27, 15.5, -25), new THREE.Vector3(-6, 14.5, 6), new THREE.Vector3(0.1, Y0 + 2.35, 4.6)], false, 'centripetal');
  const L = new THREE.CatmullRomCurve3([new THREE.Vector3(-14, 8, -6), new THREE.Vector3(0, 9, -5), new THREE.Vector3(3, 10, -26), new THREE.Vector3(-0.05, Y0 + 2.4, -20)], false, 'centripetal');
  const look: Built['look'] = {exposure: 1, sun: null, shafts: 0, shaftColor: '#ffb070', bloom: 0.55, ao: 1, aoRadius: 1, dof: 0.25, focus: 9, focusRange: 30, sat: 1.02, contrast: 1.1, shadows: '#2a3466', highlights: '#ffc79a', tint: 0.4, vignette: 0.5};
  return {scene, camera, look, update(t) {
    const a = clamp((t - 15.95) / 3.9), k = 1 - Math.pow(1 - a, 1.7), push = ramp(t, 19.4, 21);
    const pos = P.getPoint(k), tg = L.getPoint(k);
    camera.fov = lerp(62, 52, k) - push * 3;
    aim(camera, [pos.x - push * 0.12, pos.y, pos.z - push * 0.4], [tg.x, tg.y, tg.z], t, lerp(0.12, 0.015, k), lerp(-0.07, 0, k));
    camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    const rise = ramp(t, 19.55, 20.75), sy = lerp(-17, 14, rise);
    disc.position.set(28, sy + 2, -520); disc.visible = true;
    look.sun = disc.position.clone().setY(Math.max(disc.position.y, 3)); look.shafts = 0.12 + ramp(t, 19.75, 20.2) * 0.65;
    look.exposure = lerp(0.95, 0.93, rise); look.flash = 0.04 * Math.max(0, 1 - Math.abs(t - 20.05) / 0.25);
    look.focusRange = lerp(40, 14, k); look.focus = lerp(35, 8, k);
    sl.intensity = 1.5 + rise * 2.4; fg.color.set('#8f7f9c').lerp(new THREE.Color('#d39a86'), rise);
    coast.update(t, camera, 1.6);
    hein.set({...stand(t), face: 1, turn: 0.85 - 0.15 * ramp(t, 20.0, 20.5), head: -0.03 - 0.07 * ramp(t, 19.8, 20.4), hF: [0.1, 0.78], hB: [-0.16, 0.8], fF: [0.17, 0], fB: [-0.13, 0], lean: -0.01 + Math.sin(t * 2) * 0.006, mood: 'neutral', look: [0.7, 0.1]}, t * 1.7).at(H.x, H.y, H.z, camera);
    face.intensity = 1.2 + rise * 3;
    gulls.forEach(({g, l, r, i}) => {const u = t * (0.55 + rnd(i, 1) * 0.3) + rnd(i, 2) * 6, near = i < 3;
      const cx = near ? [-24, -9, 1.5][i] : -12 + (rnd(i, 3) - 0.4) * 34, cy = near ? [17, 13, Y0 + 4][i] : 11 + rnd(i, 4) * 9, cz = near ? [-29, -13, -8][i] : -26 - rnd(i, 5) * 30, rad = near ? 2 : 4;
      g.position.set(cx + Math.cos(u) * rad + (near ? (t - 18) * 0.5 : 0), cy + Math.sin(u * 1.7) * 0.5, cz + Math.sin(u) * rad * 0.6); g.rotation.set(0, -u, Math.sin(u) * 0.15); g.scale.setScalar(near ? 0.55 : 0.8);
      const f = Math.sin(t * (7 + rnd(i, 6) * 3) + i) * 0.55 * (0.4 + 0.6 * Math.max(0, Math.sin(t * 0.9 + i * 2))); l.rotation.z = -f; r.rotation.z = f;});
    seaFog(haze, t, 0, 30, '#c9a6b4', 0.34, {x: 130, z0: -24, z1: -110, y: 0.4, size: 17});
    seaFog(haze, t, 30, 34, '#b9a0ba', 0.22, {x: 110, z0: -7, z1: -26, y: 0.9, size: 8});
    seaFog(haze, t, 64, 16, '#d8b0b0', 0.16, {x: 220, z0: -140, z1: -260, y: 3, size: 45});
    void mat;
  }};
};
