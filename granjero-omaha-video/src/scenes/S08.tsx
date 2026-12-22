// 31.5–34.05 · «Y Heinrich aprieta el gatillo.» Primer plano: duda, traga saliva, aprieta (32.9) y le duele.
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, burst, fog, point, sky, sun} from '../kit';
import {Stick, gunner, helmetTexture} from '../stick';
import {Y0, makeCoast} from './_costa';
import {makeBunker} from './_bunkerInt';
import {Casings, flashFx, helmetUp, holdMG, makeMG, onStick} from './_arma';

const FIRE = 32.9;
export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(34, 0.5625, 0.05, 1200);
  sky(scene, {top: '#3f566c', mid: '#8a979c', horizon: '#eacb9c', ground: '#4b5258', sunDir: [0.3, 0.3, -1], sunColor: '#ffd098', clouds: 0.7, cloudLight: '#f2dcbc', cloudDark: '#55606a', sunPower: 7, glow: 0.55, envK: 0.34, seed: 3});
  fog(scene, '#b3a795', 0.003); sun(scene, [0.5, 0.42, -1], '#ffd6a4', 3.4, 5, [0, Y0 + 1, 1], 1024);
  const coast = makeCoast(scene, {ships: 14, men: 0, craft: 6, obstacles: 20, grass: 0, balloons: 3});
  const bk = makeBunker(scene);
  const mg = makeMG(); scene.add(mg.g);
  const hein = new Stick('soldado', 1, {ppm: 1000, box: [-0.55, 0.4, 0.75, 2.05], glow: 0.2}); scene.add(hein.mesh);
  const F = new THREE.Vector3(0.05, Y0, 0.66);
  const flash = flashFx(scene), key = point(scene, [1.2, Y0 + 1.75, -0.15], '#ffdcb0', 0.8, 4), rimL = point(scene, [-0.9, Y0 + 2, 1.6], '#6f9ad8', 2.4, 3.5), gun = point(scene, [0.45, Y0 + 1.75, -0.45], '#ffb870', 1, 2.5);
  const cas = new Casings(scene, 26, 1), smoke = new Puffs(scene, 30, {light: '#f0d8c0', shade: '#55525a'});
  const helm = helmetTexture('de').image as HTMLCanvasElement;
  const look: Built['look'] = {exposure: 1, sun: null, bloom: 0.35, ao: 1, aoRadius: 0.4, dof: 0.85, focusRange: 0.4, sat: 0.94, contrast: 1.12, shadows: '#1f3a55', highlights: '#ffd9a8', tint: 0.42, vignette: 0.72};
  return {scene, camera, look, update(t) {
    const f = burst(t, FIRE, 34.3), after = ramp(t, FIRE, FIRE + 0.2);
    const sw = Math.sin(Math.PI * clamp((t - 31.95) / 0.45)) ** 2; // tragar saliva
    const breath = Math.sin(t * 5.2) * 0.008 * (1 - after), tense = ramp(t, 32.35, 32.85);
    const push = ramp(t, 31.5, FIRE, (k) => k);
    const shake = f * 0.012 + (t > FIRE ? Math.exp(-(t - FIRE) * 6) * 0.025 : 0);
    camera.fov = 34 - after * 1.5;
    aim(camera, [lerp(2.6, 2.28, push) + after * 0.1, Y0 + 1.53, lerp(0.22, 0.3, push)], [0.14, Y0 + 1.41 + after * 0.02, lerp(0.52, 0.49, push)], t, 0.004 + shake, noise1(t * 30, 3) * shake * 0.8);
    camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    const p = gunner(t, f > 0.05 ? 1 : 0);
    const mood = t < 32.35 ? 'serio' : t < 33.4 ? 'foco' : 'dolor';
    const blink = t > 32.5 && t < 32.62;
    hein.rim = {color: f > 0.5 ? '#ffb45a' : '#ffdcae', side: 1, k: 0.75 + f * 0.25};
    hein.set({...p, hip: [-0.1, 0.78 + breath], head: 0.04 + sw * 0.1 - tense * 0.03 + (t > 33.4 ? 0.07 : 0), lean: p.lean + breath + tense * 0.03 - after * f * 0.03, turn: 0.68, helmet: false,
      mood: blink ? 'cerrado' : mood, look: [t < 32.2 ? lerp(0.9, 0.2, ramp(t, 31.75, 31.95)) : 0.85, -0.3],
      front: (c, j) => {
        // gotas de sudor
        for (let i = 0; i < 2; i++) {const u = clamp((t - (31.5 + i * 0.7)) / 1.5); if (u <= 0 || u >= 1) continue; const x = j.headC[0] + (i ? -0.1 : 0.14), y = j.headC[1] + 0.05 - u * u * 0.2; c.fillStyle = '#bfe6fa'; c.strokeStyle = '#2a4a60'; c.lineWidth = 0.005; c.beginPath(); c.moveTo(x, y + 0.034); c.quadraticCurveTo(x + 0.02, y, x, y - 0.012); c.quadraticCurveTo(x - 0.02, y, x, y + 0.034); c.fill(); c.stroke();}
        helmetUp(helm, c, j.headC, 0.095, 0.06 - tense * 0.04);
        // dedo en el gatillo
        const [x, y] = j.hF, k = ramp(t, 32.68, FIRE); c.strokeStyle = '#17120f'; c.lineWidth = 0.036; c.beginPath(); c.moveTo(x + 0.01, y); c.quadraticCurveTo(x + 0.09 - k * 0.025, y - 0.005, x + 0.075 - k * 0.04, y - 0.055); c.stroke(); c.strokeStyle = '#f4ead8'; c.lineWidth = 0.018; c.stroke();
      }}, t).at(F.x, F.y, F.z, camera);
    const hand = onStick(F, camera, p.hF[0] - f * 0.012, p.hF[1] - 0.02, 0.085);
    const {muzzle: m, port} = holdMG(mg.g, hand, new THREE.Vector3(-0.02 + noise1(t * 20, 2) * 0.004 * f, -0.03, -1)); mg.hot.emissiveIntensity = after * 0.8;
    flash.g.position.copy(m); flash.set(f, t, 0.6); flash.light.intensity = f * 5;
    gun.intensity = 1.1 + f * 3.2;
    cas.eject(t, 0, 26, FIRE, 40, 17, () => port, [0.55, 0.45], Y0 + 0.02);
    for (let i = 0; i < 30; i++) {const u = (t * 1.4 + i / 30) % 1; smoke.set(i, {p: [port.x + (rnd(i, 1) - 0.5) * 0.2 - u * 0.1, port.y + u * 0.55, port.z - 0.2 + (rnd(i, 2) - 0.5) * 0.3], s: 0.07 + u * 0.34, a: after * 0.3 * (1 - u) * clamp(u * 5), rot: i + t, c: '#e4d6c6'});}
    bk.update(t); coast.update(t, camera);
    look.focus = camera.position.distanceTo(onStick(F, camera, 0.15, 1.45));
    look.exposure = 0.92 + f * 0.04 - (t > 33.4 ? ramp(t, 33.4, 34) * 0.08 : 0); look.flash = f * 0.008 + (t >= FIRE && t < FIRE + 0.07 ? 0.05 : 0);
    look.sat = lerp(0.94, 0.8, ramp(t, 33.35, 33.9)); void easeOut;
  }};
};
