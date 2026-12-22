// 60.15–62.95 · «y no volvió a casa hasta 1947.» El rótulo «1947» va en y=300–480 (lo pone otro).
import * as THREE from 'three';
import {Built, aim, clamp, easeIn, lerp, noise1, ramp, rnd} from '../engine';
import {box, paint, point, spot, wood} from '../kit';
import {Draw, Stick, stand, suitcase, walk} from '../stick';
import {farm, pathX} from './_granja';
import {Birds, Card, INK, aldeano, halo, ln} from './_lib';

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(31, 0.5625, 0.1, 500);
  const HX = 0.9, HZ = -17;
  const F = farm(scene, 'otono', {house: [HX, HZ], ry: -0.12, wheatN: 2200});
  F.house.updateMatrixWorld();
  const door = F.house.localToWorld(new THREE.Vector3(-1, 0, 3.12));
  // hueco encendido y hoja que se abre
  const inside = new THREE.Mesh(new THREE.PlaneGeometry(1.12, 2.12), new THREE.MeshBasicMaterial({fog: false, color: new THREE.Color(1.0, 0.82, 0.6), map: paint(64, 128, (c) => {const g = c.createRadialGradient(32, 50, 4, 32, 64, 90); g.addColorStop(0, '#fff0c0'); g.addColorStop(0.5, '#f2a850'); g.addColorStop(1, '#7a3c1c'); c.fillStyle = g; c.fillRect(0, 0, 64, 128);})}));
  inside.position.set(-1, 1.06, 3.125); F.house.add(inside);
  const hinge = new THREE.Group(); hinge.position.set(-1.57, 0, 3.15); hinge.add(box(1.1, 2.1, 0.06, wood('#7a4a28'), [0.56, 1.05, 0])); F.house.add(hinge);
  F.house.add(box(1.5, 0.14, 0.7, wood('#6a5038'), [-1, 0.05, 3.4]), box(1.45, 0.14, 0.14, wood('#4a2f1f'), [-1, 2.2, 3.12]));
  const spill = spot(scene, [door.x, 2.3, door.z - 0.4], [door.x - 0.4, 0, door.z + 3.5], '#ffb060', 0, 0.75, 0.8, false);
  const glow = point(scene, [door.x, 1.6, door.z + 0.9], '#ffa850', 0, 8), bloom = halo(scene, '#ffb060', 3.2, 0.28, [door.x, 1.3, door.z + 0.1]);
  const mom = new Card([-0.75, -0.05, 0.75, 2.05], aldeano('madre', {old: true, arms: (t) => ramp(t, 61.55, 62.0)}), 420, 0.05); mom.mesh.material.color.set('#b0a090'); scene.add(mom.mesh);
  const H = new Stick('abrigo', 1, {ppm: 480, glow: 0.22}); H.rim = {color: '#ffc080', side: -1, k: 0.95}; scene.add(H.mesh);
  const caseDraw: Draw = (c) => suitcase()(c, {hF: [0, 0.38]} as never);
  const dropped = new Card([-0.3, -0.05, 0.3, 0.5], (c) => caseDraw(c, null as never), 420); scene.add(dropped.mesh);
  // hojas de otoño
  const leafT = paint(128, 128, (c) => {c.fillStyle = '#fff'; c.beginPath(); c.moveTo(64, 6); c.quadraticCurveTo(118, 34, 100, 80); c.quadraticCurveTo(90, 104, 66, 108); c.quadraticCurveTo(30, 106, 24, 72); c.quadraticCurveTo(14, 36, 64, 6); c.fill(); c.strokeStyle = '#8a6a50'; c.lineWidth = 4; c.beginPath(); c.moveTo(64, 14); c.lineTo(64, 124); c.stroke();});
  const N = 170, leaves = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.11, 0.11), new THREE.MeshStandardMaterial({map: leafT, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.9, emissive: '#5a2808', emissiveIntensity: 0.5}), N);
  const col = ['#d8782a', '#c04a20', '#e0a838', '#8a4a20'], o = new THREE.Object3D(), c3 = new THREE.Color();
  for (let i = 0; i < N; i++) leaves.setColorAt(i, c3.set(col[i % 4])); leaves.frustumCulled = false; leaves.castShadow = true; scene.add(leaves);
  const birds = new Birds(scene, 13, [-7, 9.5, -40], 9, 0.8, '#2a1c22');
  const look = {exposure: 1.02, sun: F.sunPos, shafts: 0.45, shaftColor: '#ffa868', bloom: 0.45, threshold: 1.05, ao: 1, aoRadius: 0.6, focus: 7, focusRange: 3, dof: 0.45, sat: 0.95, contrast: 1.1, shadows: '#30365c', highlights: '#ffd0a8', tint: 0.4, vignette: 0.65};
  return {scene, camera, look, update(t) {
    const k = ramp(t, 60.15, 63.15, (x) => x), warm = ramp(t, 61.2, 62.4);
    F.update(t, 1.4); birds.update(t, 1.3, 61);
    const easeOutL = (x: number) => 1 - (1 - x) * (1 - x); const camZ = door.z + lerp(14, 11, easeOutL(k)), camX = door.x - lerp(0.75, 0.35, k);
    camera.fov = 36; aim(camera, [camX, lerp(2.25, 1.8, k), camZ], [door.x - lerp(0.45, 0.3, k), lerp(1.55, 1.55, k), door.z + 2], t, 0.008);
    // avanza, se detiene y suelta la maleta
    const prog = clamp((t - 59.9) / 1.35), eased = prog < 0.75 ? prog : 0.75 + (prog - 0.75) - ((prog - 0.75) ** 2) * 2, s = (eased / 0.875) * 1.3;
    const stop = ramp(t, 61.0, 61.25), hz = door.z + 6.1 - s * 0.9, hx = door.x - 1.3 + s * 0.3;
    const w = walk(s, t), still = {...stand(t), turn: 0.75};
    const reach = ramp(t, 61.75, 62.3), drop = t >= 61.38;
    const p = prog < 1 ? {...w, hF: [w.hF[0] * 0.3 + 0.12, 0.8] as [number, number]} : still;
    H.set({...p, face: 1, turn: lerp(0.9, 0.55, ramp(t, 62.1, 62.6)), helmet: false,
      hip: [p.hip[0], p.hip[1] - ramp(t, 61.25, 61.38) * 0.07 * (1 - ramp(t, 61.45, 61.8))], lean: lerp(0.09, 0.2, ramp(t, 61.2, 61.38)) - ramp(t, 61.5, 62.0) * 0.12,
      hF: drop ? [lerp(0.16, 0.42, reach), lerp(0.6, 1.14, reach)] : t < 61.05 ? p.hF : [lerp(p.hF[0], 0.18, stop), lerp(p.hF[1], 0.56, ramp(t, 61.2, 61.38))],
      hB: drop ? [lerp(-0.14, 0.36, reach), lerp(0.82, 1.02, reach)] : p.hB,
      head: -0.06 * reach + noise1(t, 2) * 0.02, mood: t < 61.55 ? 'triste' : t < 62.0 ? 'asombro' : 'llanto', look: [0.7, 0.1], mid: drop ? undefined : suitcase()}, t).at(hx, 0.02, hz, camera);
    const fall = ramp(t, 61.38, 61.52, easeIn);
    dropped.set(t).at(drop ? hx + 0.22 : 0, drop ? lerp(0.18, 0.02, fall) : -20, hz + 0.02, camera); dropped.mesh.rotation.z = -Math.sin(clamp((t - 61.52) / 0.3) * Math.PI) * 0.09;
    const open = ramp(t, 61.05, 61.5);
    hinge.rotation.y = -open * 2.0; inside.visible = true;
    const come = ramp(t, 61.3, 61.75);
    mom.set(t).at(door.x + 0.02, t < 61.3 ? -20 : 0.12, door.z + lerp(0.05, 0.55, come), camera);
    spill.intensity = 8 + open * 40; glow.intensity = 1 + open * 2.2; bloom.material.opacity = 0.3 + open * 0.25;
    for (let i = 0; i < N; i++) {const v = 0.35 + rnd(i, 1) * 0.35, u = (((rnd(i, 2) * 4.2 - (t - 60) * v) % 4.2) + 4.2) % 4.2; const near = i < 14;
      o.position.set((near ? camera.position.x - 1.2 + rnd(i, 3) * 2.4 : door.x - 6 + rnd(i, 3) * 11) + Math.sin(t * 1.8 + i) * 0.25 + (t - 61) * 0.3, u, near ? camZ - 2 - rnd(i, 4) * 2 : door.z + 0.5 + rnd(i, 4) * 8.5);
      o.rotation.set(t * (1 + rnd(i, 5) * 3) + i, t * 1.4 + i * 2, Math.sin(t * 2 + i)); o.scale.setScalar(0.6 + rnd(i, 6) * 0.7); if (u < 0.06) {o.position.y = 0.04; o.rotation.set(-1.57, 0, i);} o.updateMatrix(); leaves.setMatrixAt(i, o.matrix);}
    leaves.instanceMatrix.needsUpdate = true;
    look.focus = camZ - hz; look.focusRange = 4; look.dof = 0.4; look.exposure = 1.0 + warm * 0.06; look.tint = lerp(0.45, 0.3, warm); look.shadows = warm > 0.5 ? '#3a3458' : '#28386a'; look.sat = 0.86 + warm * 0.18;
  }};
};
void pathX; void ln; void INK;
