// Interior del búnker (S06, S08–S10): suelo en y=Y0, tronera en z∈[−0.6,0] mirando a −z (x ±2.2, y 1.05…2.1 sobre el suelo), sala x ±3, z 0…4.8.
import * as THREE from 'three';
import {noise1, rnd} from '../engine';
import {Puffs, box, concrete, cyl, grimeTex, mat, paint, point, sandbags, wood} from '../kit';
import {Y0} from './_costa';
import {Casings} from './_arma';

/** Caja de hormigón con UV en metros (sin estirones). */
const cb = (w: number, h: number, d: number, m: THREE.Material, p: [number, number, number] = [0, 0, 0], r: [number, number, number] = [0, 0, 0]) => {
  const x = box(w, h, d, m, p, r), uv = x.geometry.attributes.uv as THREE.BufferAttribute, S = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let i = 0; i < uv.count; i++) {const [a, b] = S[Math.floor(i / 4)]; uv.setXY(i, (uv.getX(i) * a) / 2.2 + rnd(i >> 2, 7), (uv.getY(i) * b) / 2.2);}
  return x;
};
export const makeBunker = (scene: THREE.Object3D) => {
  const g = new THREE.Group(); g.position.y = Y0; scene.add(g);
  const wall = concrete('#8c877a', 1), wall2 = concrete('#77736a', 1), floor = concrete('#5c564b', 1);
  g.add(cb(6.6, 0.1, 5.4, floor, [0, -0.045, 2.2]));
  // frente con tronera abocinada
  g.add(cb(6.8, 1.05, 0.62, wall, [0, 0.52, -0.31]), cb(6.8, 0.9, 0.62, wall, [0, 2.55, -0.31]), cb(1.2, 1.1, 0.62, wall, [-2.8, 1.58, -0.31]), cb(1.2, 1.1, 0.62, wall, [2.8, 1.58, -0.31]));
  g.add(cb(4.5, 0.09, 0.36, wall2, [0, 1.04, 0.1]), cb(4.6, 0.1, 0.2, wall2, [0, 2.12, 0.04]));
  for (const s of [-1, 1]) g.add(cb(0.12, 1.1, 0.52, wall2, [s * 2.2, 1.58, -0.24], [0, s * 0.55, 0]));
  g.add(cb(0.6, 3.4, 5.8, wall, [-3.3, 1.5, 2.2]), cb(0.6, 3.4, 5.8, wall, [3.3, 1.5, 2.2]), cb(6.8, 3.4, 0.5, wall, [0, 1.5, 5.05]));
  // techo aparte: se puede hacer invisible para la cámara sin dejar de dar sombra
  const roofM = [concrete('#77736a', 1), wood('#4a3524')];
  const roof = [cb(6.8, 0.55, 6.2, roofM[0], [0, 3.07, 1.9]), ...[1.25, 3.1].map((z) => box(6.1, 0.2, 0.26, roofM[1], [0, 2.71, z]))]; g.add(...roof);
  const openRoof = (open: boolean) => {for (const m of roofM) {m.colorWrite = !open; m.depthWrite = !open;} bulb.visible = !open;};
  for (const x of [-2.93, 2.93]) for (const z of [0.12, 2.2]) g.add(box(0.16, 2.8, 0.18, wood('#4a3524'), [x, 1.4, z]));
  // grietas y orificios de encofrado
  const dark = mat('#2c2924', 1);
  for (let i = 0; i < 30; i++) g.add(cyl(0.025, 0.025, 0.02, dark, [-2.995, 0.5 + (i % 3) * 0.75, 0.45 + Math.floor(i / 3) * 0.45], [0, 0, Math.PI / 2], 8));
  // sacos en los extremos de la tronera
  for (const s of [-1, 1]) {const b = sandbags(1.15, 3, '#9d8a62', 5 + s); b.position.set(s * 1.72, 1.07, -0.3); g.add(b);}
  // cajas de munición
  const olive = mat('#4a5436', 0.7), olive2 = mat('#2f3524', 0.7);
  const crate = (x: number, y: number, z: number, r: number, k = 1) => {const c = new THREE.Group(); c.add(box(0.5, 0.28, 0.26, olive), box(0.52, 0.035, 0.28, olive2, [0, 0.11, 0]), box(0.18, 0.02, 0.012, mat('#d6c796', 0.8), [0, -0.02, 0.137]), box(0.14, 0.035, 0.05, mat('#222', 0.5, {metalness: 0.7}), [0, 0.16, 0])); c.position.set(x, y, z); c.rotation.y = r; c.scale.setScalar(k); g.add(c);};
  crate(-2.55, 0.14, 0.55, 1.5, 1.25); crate(-2.55, 0.5, 0.6, 1.62, 1.25); crate(-2.55, 0.14, 1.25, 1.4, 1.25); crate(-2.2, 0.14, 1.8, 0.4); crate(1.75, 0.14, 0.55, 0.2); crate(1.85, 0.43, 0.55, -0.15); crate(2.55, 0.16, 1.4, 1.5, 1.2); crate(-1.3, 0.14, 0.3, -0.1);
  // estante con latas, botella, casco y quinqué
  g.add(box(0.34, 0.05, 1.9, wood('#5a4028'), [-2.84, 1.42, 1.85]));
  for (let i = 0; i < 5; i++) g.add(cyl(0.06, 0.06, 0.14 + rnd(i, 3) * 0.08, mat(['#6d7560', '#8a6a3c', '#59616b'][i % 3], 0.4, {metalness: 0.6}), [-2.82, 1.52, 1.15 + i * 0.22]));
  g.add(cyl(0.045, 0.05, 0.3, mat('#2f5a3a', 0.15, {metalness: 0.3}), [-2.8, 1.6, 2.4]), new THREE.Mesh(new THREE.SphereGeometry(0.15, 18, 10, 0, 7, 0, 1.6), mat('#58614c', 0.6, {metalness: 0.3}))); g.children[g.children.length - 1].position.set(-2.82, 1.45, 2.7);
  // mapa, cartel de sector y cable
  const map = paint(512, 384, (c, w, h) => {c.fillStyle = '#d8c79c'; c.fillRect(0, 0, w, h); c.fillStyle = '#8fb0bd'; c.beginPath(); c.moveTo(0, 0); c.lineTo(w, 0); c.lineTo(w, 90); c.bezierCurveTo(330, 150, 200, 80, 0, 170); c.fill(); c.strokeStyle = 'rgba(80,60,30,.55)'; c.lineWidth = 3; for (let i = 0; i < 9; i++) {c.beginPath(); c.moveTo(0, 190 + i * 22 + rnd(i, 1) * 20); c.bezierCurveTo(150, 160 + i * 25, 330, 240 + i * 18, w, 140 + i * 28); c.stroke();} c.strokeStyle = '#a5382a'; c.lineWidth = 6; for (let i = 0; i < 5; i++) {c.beginPath(); c.arc(80 + i * 92, 175 - i * 10, 14, 0, 7); c.stroke();} c.strokeStyle = '#5a4a30'; c.lineWidth = 10; c.strokeRect(0, 0, w, h);});
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.75), mat('#ffffff', 0.9, {map})); sheet.position.set(-2.98, 1.95, 3.35); sheet.rotation.y = Math.PI / 2; g.add(sheet);
  const cable = new THREE.CatmullRomCurve3([[-2.95, 2.45, 0.2], [-2.95, 2.3, 1.2], [-2.95, 2.5, 2.2], [-2.95, 2.25, 3.4], [-2.95, 2.55, 4.6]].map((p) => new THREE.Vector3(...(p as [number, number, number])))); g.add(new THREE.Mesh(new THREE.TubeGeometry(cable, 60, 0.018, 5), mat('#15130f', 0.6)));
  // fusil apoyado, banco y saco terrero suelto
  g.add(box(0.07, 0.75, 0.05, wood('#5a3820'), [-2.86, 0.4, 2.85], [0, 0, -0.12]), cyl(0.015, 0.015, 0.6, mat('#222428', 0.4, {metalness: 0.8}), [-2.92, 1.02, 2.85], [0, 0, -0.12]));
  g.add(box(0.4, 0.06, 1.4, wood('#6a4a2c'), [2.75, 0.45, 2.7]), box(0.06, 0.44, 0.06, wood('#4a3020'), [2.62, 0.22, 2.15]), box(0.06, 0.44, 0.06, wood('#4a3020'), [2.62, 0.22, 3.25]));
  const loose = sandbags(1.7, 2, '#8f7d58', 13); loose.position.set(-2.1, 0, 3.4); loose.rotation.y = 1.2; g.add(loose);
  // bombilla colgante
  const bulb = new THREE.Group(); bulb.position.set(-1.7, 2.75, 1.9);
  bulb.add(cyl(0.006, 0.006, 0.55, mat('#111', 1), [0, -0.27, 0]), cyl(0.04, 0.13, 0.1, mat('#3a4034', 0.5, {metalness: 0.6, side: THREE.DoubleSide}), [0, -0.57, 0]));
  const glass = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 8), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffc474').multiplyScalar(5)})); glass.position.y = -0.63; bulb.add(glass); g.add(bulb);
  const lamp = point(g, [-1.7, 2.05, 1.9], '#ffb060', 5, 8);
  const bounce = point(g, [0.3, 1.95, -0.3], '#e8d2b0', 2.2, 6);
  // casquillos viejos por el suelo
  const floorCas = new Casings(g, 140, 1);
  for (let i = 0; i < 140; i++) {const r = Math.sqrt(rnd(i, 22)), a = rnd(i, 23) * 6.3; floorCas.lay(i, 0.35 + Math.cos(a) * r * 1.3, 0.024, 1.0 + Math.sin(a) * r * 0.8);}
  const dust = new Puffs(scene, 70, {light: '#ffe8c8', shade: '#c0b098', order: 6});
  return {
    g, lamp, bounce, floorCas, openRoof,
    update(t: number, lampK = 1) {
      bulb.rotation.z = Math.sin(t * 2.2) * 0.04 + noise1(t * 3, 4) * 0.01; lamp.intensity = 5 * lampK * (1 + noise1(t * 14, 2) * 0.06);
      for (let i = 0; i < 70; i++) {const u = (rnd(i, 61) + t * 0.012 * (0.4 + rnd(i, 62))) % 1; dust.set(i, {p: [(rnd(i, 63) - 0.5) * 3.6 + noise1(t * 0.3 + i, 5) * 0.12, Y0 + 2.1 - u * 1.5 + noise1(t * 0.4 + i, 6) * 0.08, rnd(i, 64) * 1.8 + 0.1], s: 0.012 + rnd(i, 65) * 0.018, a: 0.5 * Math.sin(Math.PI * u), c: '#fff0d0', e: 1});}
    },
  };
};
void grimeTex;
