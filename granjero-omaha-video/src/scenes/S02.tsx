// 3.45–7.4 · «Años después, le escribió una carta a uno de los que sobrevivió.»
import * as THREE from 'three';
import {Built, aim, clamp, lerp, noise1, ramp} from '../engine';
import {box, cyl, grimeTex, mat, normalTex, paint} from '../kit';
import {Pose, Stick, mix, pen, sit} from '../stick';
import {DESK_Y, WIN, WALL_Z, despacho, farmPhoto, plane} from './_despacho';
import {handCard, paperBase} from './_carta';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 0.5625, 0.05, 60);
  const d = despacho(scene);
  const h = new Stick('abrigo', 1, {ppm: 720, box: [-0.75, -0.08, 0.95, 1.8], glow: 0.2}); h.rim = {color: '#ffc27a', side: 1, k: 0.85}; scene.add(h.mesh);
  // la carta sobre la mesa
  const base = paperBase(780, 1040), text = paint(780, 1040, (c) => c.drawImage(base, 0, 0));
  const P = {x: 0.5, z: 0.08, w: 0.26, h: 0.3467};
  const sheet = plane(P.w, P.h, new THREE.MeshStandardMaterial({map: text, roughness: 0.92, emissive: '#ffffff', emissiveMap: text, emissiveIntensity: 0.02}), [P.x, DESK_Y + 0.008, P.z], [-Math.PI / 2, 0, 0]); scene.add(sheet);
  const hand = handCard('#6b5540'), rest = handCard('#6b5540', {pen: false, flip: true}); scene.add(hand.mesh, rest.mesh);
  const closeSet = new THREE.Group(); scene.add(closeSet);
  const leather = mat('#1f3a2e', 0.6, {normalMap: normalTex('tela', 3, 4), map: grimeTex('tela', 2, 0.6)}), brass = mat('#c99a45', 0.3, {metalness: 0.85});
  closeSet.add(box(0.44, 0.004, 0.5, leather, [P.x, DESK_Y + 0.002, P.z]), box(0.02, 0.006, 0.5, brass, [P.x - 0.22, DESK_Y + 0.003, P.z]), box(0.02, 0.006, 0.5, brass, [P.x + 0.22, DESK_Y + 0.003, P.z]));
  closeSet.add(cyl(0.035, 0.045, 0.055, mat('#141a30', 0.12, {metalness: 0.4}), [P.x + 0.075, DESK_Y + 0.03, P.z - 0.235]), cyl(0.024, 0.024, 0.016, brass, [P.x + 0.075, DESK_Y + 0.065, P.z - 0.235]));
  const photo = plane(0.09, 0.115, new THREE.MeshStandardMaterial({map: farmPhoto(), roughness: 0.7}), [P.x - 0.075, DESK_Y + 0.012, P.z - 0.228], [-Math.PI / 2, 0, 0.22]); closeSet.add(photo);
  const env = box(0.17, 0.006, 0.11, mat('#d8c49a', 0.85), [P.x - 0.11, DESK_Y + 0.006, P.z + 0.225], [0, 0.3, 0]); closeSet.add(env, cyl(0.018, 0.018, 0.005, mat('#a12a1f', 0.4), [P.x - 0.11, DESK_Y + 0.012, P.z + 0.225]));
  const FONT = '600 124px CaveatV', X0 = 84, Y0 = 330;
  const m = text.image.getContext('2d')!; m.font = FONT; const TW = m.measureText('Querido David:').width;
  const write = (k: number) => {const c = text.image.getContext('2d')!; c.drawImage(base, 0, 0); c.save(); c.beginPath(); c.rect(0, 0, X0 + TW * k + 4, 480); c.clip(); c.font = FONT; c.fillStyle = '#1b2650'; c.fillText('Querido David:', X0, Y0); c.restore(); text.needsUpdate = true;};

  const look = {exposure: 1.12, sun: new THREE.Vector3(WIN.x, WIN.y + 0.2, WALL_Z), shafts: 0.18, shaftColor: '#8fa8e0', bloom: 0.45, threshold: 1, ao: 1, aoRadius: 0.35, focus: 3, focusRange: 0.8, dof: 0.6, sat: 0.95, contrast: 1.1, shadows: '#1c2a52', highlights: '#ffd49a', tint: 0.4, flash: 0, fade: 0, vignette: 0.65};
  return {scene, camera, look, update(t) {
    const bolt = (a: number) => (t > a ? Math.exp(-(t - a) * 11) : 0), fl = bolt(5.5) + bolt(5.72) * 0.7;
    d.update(t, {flash: fl});
    d.lampL.intensity = 1.25; d.lampS.intensity = 3.4; look.exposure = 1.12;
    look.flash = fl * 0.05;
    d.skyM.color.setRGB(1 + fl * 6, 1 + fl * (bolt(5.72) > 0.3 ? 3 : 6), 1 + fl * (bolt(5.72) > 0.3 ? 2 : 7));
    const close = t >= 6.12;
    h.mesh.visible = !close; hand.mesh.visible = rest.mesh.visible = closeSet.visible = close;
    if (!close) {
      // escribe, se detiene, levanta la vista hacia la ventana
      const stop = ramp(t, 4.95, 5.35), up = ramp(t, 5.1, 5.6);
      const line = (((t - 3.4) * 0.55) % 1 + 1) % 1, scrib = (1 - stop);
      const writing: Pose = {...sit(t, 0.48), lean: 0.2 + Math.sin(t * 2) * 0.008, head: 0.24, turn: 0.6, look: [0.35, -0.85], mood: 'neutral', hF: [0.43 + line * 0.1 + noise1(t * 13, 2) * 0.012 * scrib, 0.822 + noise1(t * 17, 3) * 0.012 * scrib], hB: [0.34, 0.79], mid: undefined};
      const gaze: Pose = {...writing, lean: 0.05, head: -0.17, turn: 0.62, look: [0.8, 0.75], hF: [0.4, 0.84], hB: [0.3, 0.79], mood: 'triste'};
      const p = mix(writing, gaze, up);
      if (fl > 0.25) p.mood = 'asombro'; else if (t > 5.2) p.mood = 'triste';
      p.lean -= fl * 0.05; p.front = pen();
      h.rim = {color: fl > 0.2 ? '#dfe8ff' : '#ffc27a', side: 1, k: 0.85}; h.set(p, t).at(0, 0, 0);
      write(clamp(line * 0.15));
      const k = ramp(t, 3.45, 6.12, (x) => 1 - (1 - x) * (1 - x));
      camera.fov = 40; aim(camera, [lerp(1.15, 0.55, k), lerp(1.85, 1.45, k), lerp(4.35, 2.92, k)], [lerp(0.18, 0.22, k), lerp(0.98, 1.05, k), 0], t, 0.008);
      look.focus = camera.position.distanceTo(new THREE.Vector3(0.2, 1.1, 0)); look.focusRange = 0.9; look.dof = 0.55; look.aoRadius = 0.35; look.shafts = 0.18;
    } else {
      d.lampL.intensity = 0.34; d.lampS.intensity = 1.0; look.exposure = 0.92;
      const k = ramp(t, 6.2, 7.12, (x) => x); write(k);
      const u = (X0 + TW * k) / 780, wob = k < 0.999 ? Math.sin(k * 95) * 0.0065 : 0;
      hand.at(P.x - P.w / 2 + u * P.w, DESK_Y + 0.03 + ramp(t, 7.12, 7.35) * 0.03, P.z - P.h / 2 + ((Y0 - 30) / 1040) * P.h + wob, 0.3);
      rest.at(P.x - 0.12, DESK_Y + 0.016, P.z + 0.12, 0.3);
      const c = ramp(t, 6.12, 7.4);
      camera.fov = 36; aim(camera, [lerp(0.47, 0.515, c), lerp(1.45, 1.37, c), lerp(0.56, 0.47, c)], [lerp(0.485, 0.515, c), DESK_Y, 0.045], t, 0.002);
      camera.rotateZ(0.05 - c * 0.03);
      look.focus = camera.position.distanceTo(sheet.position); look.focusRange = 0.1; look.dof = 0.8; look.aoRadius = 0.06; look.shafts = 0;
    }
  }};
};
