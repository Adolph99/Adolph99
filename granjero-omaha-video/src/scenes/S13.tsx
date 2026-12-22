// 58.9–60.15 · «A él lo capturaron.»
import * as THREE from 'three';
import {Built, aim, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, bunker, cyl, fog, ground, hedgehog, mat, mist, plume, sandbags, sky, spot, sun, tree, wire} from '../kit';
import {Draw, Stick, rifle, stand} from '../stick';
import {fill, halo, ln} from './_lib';

const jeep = () => {
  const g = new THREE.Group(), body = mat('#565c3c', 0.6, {metalness: 0.35}), dark = mat('#23261c', 0.8), tire = mat('#121110', 0.9);
  // morro hacia +z
  g.add(box(1.55, 0.5, 2.9, body, [0, 0.82, -0.2]), box(1.2, 0.3, 1.1, body, [0, 1.18, 0.75]), box(1.0, 0.52, 0.08, dark, [0, 0.95, 1.3]), box(1.75, 0.14, 0.14, dark, [0, 0.55, 1.42]));
  for (let i = -3; i <= 3; i++) g.add(box(0.05, 0.46, 0.04, body, [i * 0.13, 0.95, 1.36]));
  for (const s of [-1, 1]) {g.add(box(0.36, 0.08, 0.9, body, [s * 0.83, 1.02, 0.85]), box(0.07, 0.62, 0.07, body, [s * 0.72, 1.56, 0.12], [-0.12, 0, 0])); for (const z of [0.85, -1.15]) g.add(cyl(0.4, 0.4, 0.3, tire, [s * 0.86, 0.4, z], [0, 0, Math.PI / 2], 20), cyl(0.18, 0.18, 0.32, body, [s * 0.86, 0.4, z], [0, 0, Math.PI / 2])); const l = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), mat('#fff', 0.3, {emissive: '#fff0c8', emissiveIntensity: 8})); l.position.set(s * 0.6, 1.02, 1.37); g.add(l);}
  g.add(box(1.5, 0.06, 0.06, body, [0, 1.86, 0.08]), box(1.5, 0.06, 0.06, body, [0, 1.36, 0.14]), box(0.45, 0.55, 0.15, dark, [-0.3, 1.3, -0.8]), box(0.45, 0.55, 0.15, dark, [0.35, 1.3, -0.8]), cyl(0.36, 0.36, 0.22, tire, [0, 1.05, -1.78], [Math.PI / 2, 0, 0], 20), cyl(0.008, 0.008, 1.8, dark, [0.7, 2, -1.3], [0, 0, -0.15]));
  const sw = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.02, 8, 20), dark); sw.position.set(-0.35, 1.4, -0.1); sw.rotation.x = -0.5; g.add(sw);
  g.traverse((o) => {o.castShadow = o.receiveShadow = true;}); return g;
};

export const build = (): Built => {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42, 0.5625, 0.1, 500);
  sky(scene, {top: '#0c1228', mid: '#25304e', horizon: '#7a5060', ground: '#1c1a22', sunDir: [-0.4, 0.05, -1], sunColor: '#d06848', clouds: 0.85, cloudLight: '#6a5670', cloudDark: '#141828', sunPower: 0, stars: 0.5, seed: 12, envK: 0.8});
  fog(scene, '#28304a', 0.03); sun(scene, [-0.6, 0.6, -0.5], '#8aa4e0', 1.5, 9, [0, 0, -1]); fill(scene, [-2, 2, 5], '#6878b0', 0.5);
  ground(scene, 40, 40, 80, (x, z) => Math.sin(x * 0.9 + z * 0.6) * 0.05 + Math.max(0, Math.abs(x) - 4) * 0.2 - 0.02, '#5a5048', {color2: '#3a342e', at: [0, 0, -6], rep: 12});
  const B = bunker('#5a5860'); B.position.set(-4.6, 0, -13); B.rotation.y = 0.45; scene.add(B);
  for (const [x, z, s] of [[-2.6, -5, 1], [3.6, -8, 1.1], [-5, -8, 0.9]]) {const h = hedgehog(s); h.position.set(x, -0.1, z); h.rotation.y = x; scene.add(h);}
  const w = wire(9, 0.4); w.position.set(-1, 0, -6.6); scene.add(w);
  const sb = sandbags(2.6, 3, '#8a785c', 3); sb.position.set(-2.1, 0, -2.6); sb.rotation.y = 0.35; scene.add(sb);
  for (const [x, z] of [[-9, -18], [8, -16], [11, -9]]) {const t = tree(6, '#181c18', x, true); t.position.set(x, 0, z); scene.add(t);}
  const J = jeep(); J.position.set(0.2, 0.05, -3.0); J.rotation.y = -0.32; scene.add(J);
  const lamps = [-1, 1].map((s) => halo(J, '#ffe4b0', 1.2, 2.0, [s * 0.6, 1.02, 1.5]));
  const bm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, vertexShader: 'varying vec2 u; varying vec3 n,v; void main(){u=uv; vec4 m=modelViewMatrix*vec4(position,1.); n=normalMatrix*normal; v=-m.xyz; gl_Position=projectionMatrix*m;}', fragmentShader: 'varying vec2 u; varying vec3 n,v; void main(){float f=pow(abs(dot(normalize(n),normalize(v))),2.); gl_FragColor=vec4(1.,.86,.6,f*u.y*u.y*.11);}'});
  for (const s of [-1, 1]) {const c = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.8, 3.8, 24, 1, true), bm); c.rotation.x = -Math.PI / 2 + 0.06; c.position.set(s * 0.6, 0.9, 3.3); J.add(c);}
  const H = new Stick('soldado', 1, {ppm: 520, glow: 0.12}); H.rim = {color: '#ffdc9a', side: 1, k: 0.95}; scene.add(H.mesh);
  const Y = [0, 1].map((i) => {const s = new Stick('yanqui', i + 3, {ppm: 380, glow: 0.03}); s.rim = {color: i ? '#ffd890' : '#a8c0ff', side: i ? -1 : 1, k: 1}; s.mesh.material.color.set('#4c4c5a'); scene.add(s.mesh); return s;});
  const key = spot(scene, [1.3, 3, 3.2], [0, 1.1, 0], '#ffe2ae', 24, 0.34, 0.75);
  spot(scene, [1.4, 2.4, -2.5], [-0.1, 1, 0.2], '#ffd088', 40, 0.6, 0.7, false);
  const smoke = new Puffs(scene, 60, {light: '#8a7a90', shade: '#181828'}), haze = new Puffs(scene, 22, {light: '#d8c0a0', shade: '#38385a'}), spark = new Puffs(scene, 50, {add: true});
  const tear: Draw = (c, j) => {const a = j.elF, b = j.hF, p = (k: number): [number, number] => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)]; ln(c, [p(0.15), p(0.62)], 0.09, '#17120f'); ln(c, [p(0.15), p(0.62)], 0.064, '#e8e2d2'); c.fillStyle = 'rgba(150,60,40,.75)'; const q = p(0.4); c.beginPath(); c.arc(q[0], q[1], 0.018, 0, 7); c.fill(); const [x, y] = j.hip; ln(c, [[x + 0.02, y + 0.34], [x + 0.09, y + 0.27], [x + 0.05, y + 0.22]], 0.012, '#24221c');};
  const look = {exposure: 0.98, sun: new THREE.Vector3(), shafts: 0.4, shaftColor: '#ffd090', bloom: 0.42, threshold: 1, ao: 1, aoRadius: 0.7, focus: 5, focusRange: 1, dof: 0.6, sat: 0.92, contrast: 1.12, shadows: '#1a2858', highlights: '#ffd8a0', tint: 0.4, vignette: 0.75, flash: 0};
  return {scene, camera, look, update(t) {
    const k = ramp(t, 58.9, 60.35, (x) => x);
    aim(camera, [lerp(-0.3, 0.0, k), lerp(1.45, 1.35, k), lerp(5.6, 4.7, k)], [0.03, lerp(1.15, 1.18, k), 0], t, 0.012);
    const br = Math.sin(t * 7) * 0.012, shake = noise1(t * 14, 3) * 0.012;
    H.set({...stand(t), helmet: false, turn: 0.1, hip: [0.01, 0.79 + br * 0.5], lean: 0.05, head: 0.1 + noise1(t * 2, 7) * 0.05, fF: [0.2, 0], fB: [-0.2, 0], hF: [0.4 + shake, 1.7 + br - ramp(t, 59.5, 60.1) * 0.05], hB: [-0.38 - shake, 1.68 + br - ramp(t, 59.4, 60.0) * 0.08], mood: t < 59.45 ? 'miedo' : t < 59.85 ? 'cerrado' : 'triste', look: [0.1, -0.3], front: tear}, t).at(0, 0.02, 0, camera);
    Y.forEach((s, i) => {const side = i ? 1 : -1, d = ramp(t, 58.8, 60.3, (x) => x) * 0.55, ph = d * 2.2 + i * 0.5, a = Math.sin(ph * Math.PI * 2);
      const p = stand(t, i * 2);
      s.set({...p, face: (-side) as 1 | -1, turn: 1, lean: 0.14, head: 0.05, hip: [0, 0.79 + Math.abs(a) * 0.02], fF: [0.22 + a * 0.12, Math.max(0, a) * 0.08], fB: [-0.22 - a * 0.12, Math.max(0, -a) * 0.08], hF: [-0.02, 0.94], hB: [0.34, 0.97], mood: 'serio', mid: rifle()}, t).at(side * lerp(1.0, 0.86, k), 0.0, lerp(1.4, 0.95, k) - i * 0.15, camera);});
    lamps.forEach((l, i) => {l.material.opacity = 0.85 + noise1(t * 18, i) * 0.12;}); key.intensity = 24 * (1 + noise1(t * 7, 1) * 0.06);
    J.updateMatrixWorld(); J.localToWorld(look.sun.set(0, 1.1, 1.45));
    plume(smoke, t, 0, 30, [-4.8, 2.6, -13], {h: 8, size: 2.2, color: '#4a4458', a: 0.85, wind: 0.9, speed: 0.1}); plume(smoke, t, 30, 30, [6.5, 0.5, -15], {h: 9, size: 2.4, color: '#383448', a: 0.8, wind: -0.6, speed: 0.09, seed: 60});
    mist(haze, t, {from: [-5, 0.15, -6], to: [5, 1.6, 1], size: 2.6, a: 0.2, color: '#a89cb0', wind: 0.8});
    for (let i = 0; i < 50; i++) {const u = (rnd(i, 1) + t * (0.12 + rnd(i, 2) * 0.1)) % 1; spark.set(i, {p: [-4 + rnd(i, 3) * 8 + Math.sin(t * 2 + i) * 0.2, u * 3.4, -5 + rnd(i, 4) * 6], s: 0.015 + rnd(i, 5) * 0.02, a: Math.sin(Math.PI * u) * 0.9, c: '#ff9040', e: 4});}
    look.focus = camera.position.distanceTo(H.mesh.position); look.flash = Math.max(0, 1 - (t - 58.9) / 0.12) * 0.25;
  }};
};
void cyl;
