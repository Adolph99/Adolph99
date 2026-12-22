// 7.4–14.25 · «Se llamaba Heinrich Severloh. Tenía veinte años y venía de una familia de granjeros alemanes. Lo suyo era el campo.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, paint} from '../kit';
import {Draw, Stick, stand} from '../stick';
import {farm, pathX} from './_granja';
import {Birds, Card, INK, aldeano, dot, frontWalk, limb, ln, motes, poly} from './_lib';

const WOOD = '#9a6b3c';
const blade = (c: CanvasRenderingContext2D, x: number, y: number, ang: number, s = 1) => {c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, 1); c.fillStyle = '#d5dde2'; c.strokeStyle = INK; c.lineWidth = 0.016; c.beginPath(); c.moveTo(0.02, 0.04); c.quadraticCurveTo(0.14, -0.34, -0.4, -0.56); c.quadraticCurveTo(-0.02, -0.28, -0.09, 0.0); c.closePath(); c.fill(); c.stroke(); c.restore();};
// guadaña apoyada en el hombro (la sostiene la mano de atrás, dibujada encima del tronco)
const shouldered: Draw = (c, j) => {
  const sx = j.sh[0] - 0.1, sy = j.sh[1] + 0.04, gx = j.sh[0] + 0.18, gy = j.sh[1] - 0.2, dx = sx - gx, dy = sy - gy, L = Math.hypot(dx, dy);
  const at = (k: number): [number, number] => [gx + (dx / L) * k, gy + (dy / L) * k];
  limb(c, [at(-0.28), at(1.0)], 0.032, WOOD); const e = at(1.0); blade(c, e[0], e[1], 0.15);
  limb(c, [[j.sh[0] - 0.02, j.sh[1] - 0.02], [j.sh[0] - 0.14, j.sh[1] - 0.22], [gx - 0.01, gy]], 0.055, '#e4d3ac'); dot(c, gx, gy, 0.04, 0.04, '#f4ead8', 0.018);
};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  // en la siega se despeja una calva delante de la cámara
  const F = farm(scene, 'verano', {house: [2.2, -17], clear: (x, z) => Math.hypot(x + 4.2, (z - 2) * 1.2) < 1.45 || (x > -6 && x < -2.4 && z > 2.1 && z < 8.5)});
  const H = new Stick('granjero', 1, {ppm: 520}); H.rim = {color: '#ffd48a', side: -1, k: 0.9}; scene.add(H.mesh);
  const dad = new Card([-0.75, -0.05, 0.75, 2.05], aldeano('padre', {wave: (t) => ramp(t, 10.35, 10.8) - ramp(t, 12.1, 12.5) * 0.2}), 360);
  const mom = new Card([-0.75, -0.05, 0.75, 2.05], aldeano('madre', {wave: (t) => ramp(t, 11.0, 11.45)}), 360); scene.add(dad.mesh, mom.mesh);
  const dust = new Puffs(scene, 150, {add: true}), chaff = new Puffs(scene, 70, {light: '#ffe9a8', shade: '#b8893c', order: 6});
  const birds = new Birds(scene, 11, [-6, 7.2, -26], 7, 0.75);
  // espigas en primer plano que caen con cada guadañazo
  const st = paint(128, 256, (c) => {c.lineCap = 'round'; for (let i = 0; i < 4; i++) {const x = 30 + i * 22 + rnd(i) * 8, tip = 30 + rnd(i, 2) * 50, bx = 64 + (i - 1.5) * 8; c.strokeStyle = '#c99a3e'; c.lineWidth = 4; c.beginPath(); c.moveTo(bx, 256); c.quadraticCurveTo(x, 150, x, tip + 40); c.stroke(); c.fillStyle = i % 2 ? '#e8b850' : '#f8da88'; for (let k = 0; k < 8; k++) {c.beginPath(); c.ellipse(x + (k % 2 ? 6 : -6), tip + k * 8, 5, 10, k % 2 ? 0.45 : -0.45, 0, 7); c.fill();}}});
  const sg = new THREE.PlaneGeometry(0.34, 0.8); sg.translate(0, 0.4, 0);
  const sm = new THREE.MeshStandardMaterial({map: st, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.9, emissive: '#ffd070', emissiveMap: st, emissiveIntensity: 0.05, color: '#d8b070'});
  const stalks = Array.from({length: 46}, (_, i) => {const m = new THREE.Mesh(sg, sm); m.castShadow = i % 2 === 0; scene.add(m); const x = -4.2 - 1.15 + (i / 46) * 1.5 + (rnd(i, 1) - 0.5) * 0.15, z = 1.95 + (rnd(i, 2) - 0.5) * 0.6; return {m, x: x + 1.15 + rnd(i, 8) * 0.6 - 0.2, z};});
  const PERIOD = 0.85, T0 = 12.62;
  /** posición del golpe: 0 = atrás (derecha), 1 = fin del barrido (izquierda) */
  const swing = (t: number) => {const u = ((((t - T0) / PERIOD) % 1) + 1) % 1; return u < 0.45 ? {k: easeOut(u / 0.45), cut: true, u} : {k: 1 - (0.5 - 0.5 * Math.cos(((u - 0.45) / 0.55) * Math.PI)), cut: false, u};};
  const look = {exposure: 1.02, sun: F.sunPos, shafts: 0.75, shaftColor: '#ffc270', bloom: 0.42, threshold: 1.05, ao: 1, aoRadius: 0.6, focus: 5, focusRange: 2.2, dof: 0.8, sat: 1.06, contrast: 1.08, shadows: '#4a3a5a', highlights: '#ffd598', tint: 0.35, vignette: 0.55};
  return {scene, camera, look, update(t) {
    F.update(t, 1);
    birds.update(t, 0.8, 9);
    for (const s of stalks) s.m.visible = t >= 12.55;
    let q = 0;
    look.shafts = 0.75; look.exposure = 1.02; look.bloom = 0.42; H.rim = {color: '#ffd48a', side: -1, k: 0.9};
    if (t < 9.9) {
      // A · camina hacia cámara, se seca la frente y sonríe
      const k = ramp(t, 7.4, 9.9, (x) => x), walking = 1 - ramp(t, 8.75, 9.15);
      const s = 1.55 * (Math.min(t, 9.0) - 7.4) - 0.0 , z = -1.4 + s * 1.0 + ramp(t, 9.0, 9.5, easeOut) * 0.25; const x = pathX(z) * 0.4;
      const d = lerp(5.9, 3.55, easeOut(k));
      camera.fov = 40; aim(camera, [lerp(0.55, -0.12, k), lerp(1.05, 1.42, k), z + d], [x, lerp(1.05, 1.2, k), z], t, 0.012);
      const w = frontWalk(t, s * 0.85, walking);
      const wipe = ramp(t, 8.0, 8.4) * (1 - ramp(t, 9.05, 9.35)), sw = ramp(t, 8.4, 9.0);
      const hf: [number, number] = [lerp(w.hF[0], lerp(0.2, -0.1, sw), wipe), lerp(w.hF[1], 1.705 + Math.sin(sw * 3.14) * 0.025, wipe)];
      H.set({...w, hF: hf, mid: shouldered, hB: [0.16, 1.05], head: wipe * -0.12 + noise1(t, 3) * 0.02, mood: t < 8.15 ? 'neutral' : t < 9.15 ? 'cerrado' : 'sonrisa', look: [0, 0]}, t).at(x, 0.02, z, camera);
      dad.at(0, -20, 0); mom.at(0, -20, 0);
      look.focus = d; look.focusRange = 1.2; look.dof = 0.75; look.sun.set(-58, 56, -290);
    } else if (t < 12.55) {
      // B · los padres a la puerta, él les devuelve el saludo
      const k = ramp(t, 9.9, 12.55, (x) => x);
      camera.fov = lerp(25, 22.5, k); aim(camera, [lerp(0.2, 0.6, k), lerp(1.75, 1.55, k), -1.0], [lerp(0.5, 0.75, k), lerp(1.2, 1.12, k), -11], t, 0.012);
      dad.set(t).at(1.55, 0.0, -11.2, camera); mom.set(t).at(0.55, 0.0, -10.9, camera);
      const wv = ramp(t, 10.9, 11.35);
      H.set({...stand(t), face: 1, turn: 0.55, hF: [lerp(0.2, 0.36, wv) + Math.sin(t * 8) * 0.07 * wv, lerp(0.85, 1.68, wv)], hB: [-0.2, 0.84], mood: 'sonrisa', head: -0.04 * wv, mid: undefined}, t).at(lerp(-0.28, -0.08, k), 0.0, -7.4, camera);
      look.focus = lerp(6.5, 9.9, ramp(t, 9.9, 10.5)); look.focusRange = 2.2; look.dof = 0.3; look.sun.set(-20, 62, -290);
    } else {
      // C · siega: cámara baja entre el trigo
      const {k, cut, u} = swing(t), cx = -4.2, cz = 2.0;
      const hx = lerp(0.42, -0.3, k), hy = 0.9 - Math.sin(k * Math.PI) * 0.14 + (cut ? 0 : 0.1 * Math.sin(k * Math.PI));
      const tipx = lerp(0.95, -0.95, k), tipy = cut ? 0.16 : 0.16 + Math.sin(k * Math.PI) * 0.35;
      const scy: Draw = (c, j) => {
        const gx = j.hF[0], gy = j.hF[1], dx = tipx - gx, dy = tipy - gy, L = Math.hypot(dx, dy);
        limb(c, [[gx - (dx / L) * 0.35, gy - (dy / L) * 0.35], [tipx, tipy]], 0.032, WOOD);
        blade(c, tipx, tipy, -Math.PI * 0.42 + k * 0.15, k < 0.5 ? 1 : 1);
        if (cut && k > 0.12 && k < 0.96) {c.globalAlpha = 0.7 * Math.sin(Math.PI * k); ln(c, [[tipx + 0.12, tipy - 0.02], [tipx + 0.32, tipy + 0.03], [tipx + 0.55, tipy + 0.14]], 0.02, '#fff6d8'); c.globalAlpha = 1;}
      };
      const c = ramp(t, 12.55, 14.45, (x) => x);
      camera.fov = 40; aim(camera, [cx + lerp(0.55, -0.25, c), lerp(0.66, 0.9, c), cz + lerp(4.0, 3.25, c)], [cx, lerp(0.92, 1.02, c), cz], t, 0.01);
      const p = stand(t);
      H.set({...p, face: 1, turn: lerp(0.55, -0.2, k), hip: [lerp(0.09, -0.11, k), 0.74 - Math.sin(k * Math.PI) * 0.02], lean: lerp(0.34, 0.2, k), head: lerp(0.06, -0.05, k), fF: [0.3, 0], fB: [-0.3, 0], hF: [hx, hy], hB: [hx - lerp(-0.1, 0.16, k), hy + 0.2], look: [lerp(0.8, -0.8, k), -0.5], mood: u > 0.45 ? 'sonrisa' : 'neutral', mid: scy}, t).at(cx, 0.0, cz, camera);
      dad.at(0, -20, 0); mom.at(0, -20, 0);
      look.focus = lerp(4.0, 3.25, c); look.focusRange = 0.8; look.dof = 0.9; look.sun.set(-75, 58, -290); look.shafts = 0.45; look.exposure = 0.88; look.bloom = 0.3; H.rim = {color: '#ffd48a', side: -1, k: 0.6};
      // espigas: cada golpe tumba las que alcanza el filo; en el siguiente hay otra hilera
      const n = Math.floor((t - T0) / PERIOD), ux = (((t - T0) % PERIOD) + PERIOD) % PERIOD;
      stalks.forEach((s, i) => {const row = i % 2; const hit = (clamp((1.0 - (s.x - cx)) / 2.0) * 0.45) * PERIOD; const age = ux - hit + (row === 0 ? 0 : PERIOD); const fresh = row === (((n % 2) + 2) % 2); const a = fresh ? ux - hit : age; const fall = a > 0 ? Math.min(1, a * a * 9) : 0;
        s.m.position.set(s.x - fall * 0.25, 0.02 + (a > 0 ? 0.05 : 0), s.z + (i % 3) * 0.04); s.m.rotation.set(fall * (rnd(i, 4) - 0.5) * 0.8, 0, fall * (1.35 + rnd(i, 5) * 0.2) + (a > 0 ? 0 : Math.sin(t * 3 + i) * 0.05)); s.m.scale.setScalar(0.65 + rnd(i, 6) * 0.25); s.m.visible = a < 0.6;
        if (i < 23) for (let j = 0; j < 3; j++) {const age2 = fresh ? ux - hit : -1; if (age2 > 0 && age2 < 0.55 && i % 1 === 0 && q < 70) chaff.set(q++, {p: [s.x - age2 * (0.8 + rnd(i, j) * 1.2), 0.45 + age2 * (1.2 + rnd(j, i) * 1.4) - age2 * age2 * 3, s.z + (rnd(i, j + 9) - 0.5) * 0.5 + 0.1], s: 0.035 + rnd(i, j + 2) * 0.03, a: 1 - age2 * 1.7, rot: i + age2 * 9, c: '#ffd878', sy: 0.45, e: 0.6});}});
    }
    for (; q < 70; q++) chaff.hide(q);
    const c = camera.position;
    motes(dust, t, [c.x - 2.5, 0.2, c.z - 8], [c.x + 2.5, 3.0, c.z - 1.6], '#ffd890', 0.65, 0.03);
  }};
};
void poly;
