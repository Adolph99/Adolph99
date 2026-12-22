// 69.4–74.65 · «Pero lo que volvía en sus pesadillas no era un número. Era un muchacho corriendo por la playa.»
import * as THREE from 'three';
import {Built, aim, clamp, easeOut, lerp, noise1, ramp, rnd} from '../engine';
import {Puffs, box, cyl, fog, hedgehog, mat, mist, normalTex, paint, point, room, ship, sky, spot, stake, sun, wood} from '../kit';
import {Draw, Pose, Stick, stand} from '../stick';
import {fill, halo, ln} from './_lib';

// ---------- el dormitorio ----------
const bedroom = (camera: THREE.PerspectiveCamera) => {
  const scene = new THREE.Scene(); room(scene, '#5a6ca8', '#14121c', 0.3); fog(scene, '#101630', 0.025);
  const wall = mat('#48526e', 0.95, {map: wood('#fff', 3).map}), wd = wood('#6a4830', 1), linen = mat('#c8ccdc', 0.95);
  const WZ = -1.55;
  scene.add(box(2.05, 3.4, 0.14, wall, [-1.55, 1.7, WZ]), box(2.05, 3.4, 0.14, wall, [1.55, 1.7, WZ]), box(1.06, 1.3, 0.14, wall, [0, 0.65, WZ]), box(1.06, 0.9, 0.14, wall, [0, 2.95, WZ]), box(0.14, 3.4, 5, wall, [-1.75, 1.7, 0.9]), box(0.14, 3.4, 5, wall, [1.75, 1.7, 0.9]), box(5, 0.1, 6, wood('#3a2a22', 3), [0, -0.05, 0.8]));
  // ventana: cristal con lluvia, luna y cruz
  const wc = document.createElement('canvas'); wc.width = 256; wc.height = 310; const wt = new THREE.CanvasTexture(wc); wt.colorSpace = THREE.SRGBColorSpace;
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.06, 1.2), new THREE.MeshBasicMaterial({map: wt, fog: false})); glass.position.set(0, 1.9, WZ - 0.06); glass.material.color.setScalar(1.15); scene.add(glass);
  const frame = wood('#8a7a68');
  for (const [w, h, x, y] of [[0.05, 1.2, 0, 1.9], [1.06, 0.05, 0, 1.92], [0.08, 1.28, -0.55, 1.9], [0.08, 1.28, 0.55, 1.9], [1.18, 0.08, 0, 2.52], [1.3, 0.08, 0, 1.29]]) scene.add(box(w, h, 0.09, frame, [x, y, WZ + 0.05]));
  const curtains = [-1, 1].map((s) => {const g = new THREE.PlaneGeometry(0.46, 1.65, 18, 12); const m = new THREE.Mesh(g, mat('#6a3848', 0.95, {side: THREE.DoubleSide})); m.position.set(s * 0.76, 1.78, WZ + 0.16); m.castShadow = m.receiveShadow = true; scene.add(m); return {m, s, b: (g.attributes.position.array as Float32Array).slice()};});
  scene.add(cyl(0.015, 0.015, 2.1, mat('#b08a48', 0.3, {metalness: 0.8}), [0, 2.64, WZ + 0.16], [0, 0, Math.PI / 2]));
  // cuadro, estante
  const pic = paint(128, 160, (c) => {c.fillStyle = '#c8b088'; c.fillRect(0, 0, 128, 160); c.fillStyle = '#e8a850'; c.fillRect(8, 8, 112, 90); c.fillStyle = '#8a6a28'; c.fillRect(8, 95, 112, 57); c.fillStyle = '#7a3a28'; c.fillRect(40, 70, 50, 34); c.beginPath(); c.moveTo(34, 72); c.lineTo(65, 48); c.lineTo(96, 72); c.fill();});
  scene.add(box(0.4, 0.5, 0.03, wd, [1.12, 1.85, WZ + 0.09]), box(0.34, 0.43, 0.01, mat('#fff', 0.9, {map: pic}), [1.12, 1.85, WZ + 0.11]));
  // cama
  scene.add(box(1.5, 0.26, 2.4, wd, [0, 0.22, 0.05]), box(1.38, 0.2, 2.3, linen, [0, 0.45, 0.05]), box(1.56, 1.05, 0.1, wd, [0, 0.55, -1.2]), box(1.66, 0.1, 0.14, wd, [0, 1.1, -1.2]), box(1.56, 0.6, 0.1, wd, [0, 0.33, 1.3]));
  for (const s of [-1, 1]) {scene.add(cyl(0.05, 0.05, 1.25, wd, [s * 0.8, 0.62, -1.2]), cyl(0.05, 0.05, 0.75, wd, [s * 0.77, 0.38, 1.3])); for (const [y, z] of [[1.28, -1.2], [0.8, 1.3]]) {const k = new THREE.Mesh(new THREE.SphereGeometry(0.07, 14, 10), wd); k.position.set(s * (z < 0 ? 0.8 : 0.77), y, z); scene.add(k);}}
  const pg = new THREE.SphereGeometry(0.5, 24, 16); const PP = pg.attributes.position as THREE.BufferAttribute; for (let i = 0; i < PP.count; i++) {const f = (v: number) => (Math.sign(v) * Math.pow(Math.abs(v) * 2, 0.6)) / 2; PP.setXYZ(i, f(PP.getX(i)), f(PP.getY(i)), f(PP.getZ(i)));} pg.computeVertexNormals();
  const pillow = new THREE.Mesh(pg, mat('#e8e8f0', 0.95)); pillow.scale.set(0.95, 0.3, 0.55); pillow.position.set(0, 0.68, -0.85); pillow.rotation.x = 0.45; pillow.receiveShadow = pillow.castShadow = true; scene.add(pillow);
  // mesilla, lámpara apagada, despertador, vaso
  scene.add(box(0.46, 0.6, 0.42, wd, [-1.2, 0.3, -0.85]), box(0.3, 0.02, 0.02, mat('#b08a48', 0.3, {metalness: 0.8}), [-1.2, 0.42, -0.63]), cyl(0.05, 0.08, 0.26, mat('#8a6a40', 0.4, {metalness: 0.6}), [-1.3, 0.73, -0.92]), cyl(0.1, 0.18, 0.2, mat('#b89868', 0.9, {side: THREE.DoubleSide}), [-1.3, 0.95, -0.92]));
  const clock = paint(128, 128, (c) => {c.fillStyle = '#e8f0d8'; c.beginPath(); c.arc(64, 64, 60, 0, 7); c.fill(); c.strokeStyle = '#181810'; c.lineWidth = 7; c.stroke(); for (const [a, l, w] of [[-0.5, 30, 8], [1.6, 46, 5]]) {c.lineWidth = w; c.beginPath(); c.moveTo(64, 64); c.lineTo(64 + Math.sin(a) * l, 64 - Math.cos(a) * l); c.stroke();}});
  const ck = new THREE.Mesh(new THREE.CircleGeometry(0.085, 24), new THREE.MeshStandardMaterial({map: clock, emissive: '#fff', emissiveMap: clock, emissiveIntensity: 0.25})); ck.position.set(-1.05, 0.7, -0.7); scene.add(ck, cyl(0.095, 0.095, 0.07, mat('#8a3a30', 0.4, {metalness: 0.5}), [-1.05, 0.7, -0.745], [Math.PI / 2, 0, 0]), cyl(0.035, 0.03, 0.12, mat('#a8c8e8', 0.1, {transparent: true, opacity: 0.45}), [-1.12, 0.66, -0.66]));
  scene.add(box(0.5, 0.05, 0.45, wd, [1.3, 0.48, -0.5]), box(0.42, 0.1, 0.36, mat('#6b5540', 1), [1.3, 0.56, -0.5]), box(0.05, 0.6, 0.45, wd, [1.55, 0.78, -0.5])); for (const [x, z] of [[1.09, -0.7], [1.09, -0.3], [1.51, -0.7], [1.51, -0.3]]) scene.add(box(0.05, 0.48, 0.05, wd, [x, 0.24, z]));
  // luces
  const moonL = spot(scene, [-0.55, 3.0, -2.9], [0.15, 0.55, 0.0], '#8fb0ff', 60, 0.34, 0.35);
  const fil = spot(scene, [1.2, 2.6, 1.7], [0, 0.8, -0.6], '#8890c8', 8, 0.6, 1, false);
  const warm = point(scene, [-1.0, 1.3, 0.5], '#ffb880', 0.9, 4);
  fill(scene, [0.5, 2, 3], '#6878b0', 0.45);
  const bm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: {k: {value: 1}}, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; uniform float k; void main(){float a=pow(sin(u.x*3.14159),2.)*u.y*u.y*0.09*k; gl_FragColor=vec4(.55,.7,1.,a);}'});
  for (const x of [-0.25, 0.25]) {const g = new THREE.PlaneGeometry(0.36, 2.3); const P = g.attributes.position; for (let i = 0; i < P.count; i++) if (P.getY(i) < 0) P.setX(i, P.getX(i) * 2); const m = new THREE.Mesh(g, bm); m.position.set(x + 0.08, 1.45, -0.65); m.rotation.set(-0.88, 0, x * 0.3); scene.add(m);}
  // manta
  const TILT = 0.36, feet = new THREE.Vector3(0, 0.6, 0.82), along = new THREE.Vector3(0, Math.sin(TILT), -Math.cos(TILT)), nrm = new THREE.Vector3(0, Math.cos(TILT), Math.sin(TILT));
  const bt = paint(256, 256, (c) => {c.fillStyle = '#5a6ca0'; c.fillRect(0, 0, 256, 256); c.fillStyle = 'rgba(220,210,190,.55)'; for (let i = 0; i < 256; i += 48) {c.fillRect(i, 0, 9, 256); c.fillRect(0, i + 20, 256, 9);} c.fillStyle = 'rgba(20,20,60,.35)'; for (let i = 24; i < 256; i += 48) {c.fillRect(i, 0, 4, 256); c.fillRect(0, i + 20, 256, 4);} c.fillStyle = '#c4c8d8'; c.fillRect(0, 0, 256, 22); c.fillStyle = '#8a92b0'; c.fillRect(0, 22, 256, 4);});
  const bg = new THREE.PlaneGeometry(1.6, 1.5, 50, 46), buv = (bg.attributes.position.array as Float32Array).slice();
  const blanket = new THREE.Mesh(bg, mat('#fff', 0.92, {map: bt, normalMap: normalTex('tela', 2, 0.7), side: THREE.DoubleSide})); blanket.castShadow = blanket.receiveShadow = true; blanket.frustumCulled = false; scene.add(blanket);
  const H = new Stick('abrigo', 1, {ppm: 560, glow: 0.12, box: [-1.25, -0.2, 1.25, 2.25]}); H.outfit = 'granjero'; H.mesh.material.color.set('#a8a8bc'); H.rim = {color: '#a8c4ff', side: 1, k: 0.9}; scene.add(H.mesh);
  const sweat = new Puffs(scene, 10, {add: true});
  return {scene, update(t: number) {
    const jerk = (t0: number, d = 0.55) => {const u = (t - t0) / d; return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0;};
    const toss = Math.sin((t - 69.4) * 2.7) * 0.17 + jerk(70.25) * 0.28 - jerk(71.05, 0.6) * 0.34, wake = ramp(t, 71.75, 71.98);
    const fling = ramp(t, 70.2, 70.5) * (1 - ramp(t, 70.95, 71.2)), grab = ramp(t, 71.0, 71.3);
    const k = ramp(t, 69.4, 72.4, (x) => x);
    camera.fov = 40; aim(camera, [lerp(0.5, 0.08, k), lerp(2.6, 2.35, k), lerp(2.75, 1.95, k)], [lerp(0.04, 0.0, k), lerp(1.02, 1.08, k), lerp(-0.55, -0.75, k)], t, 0.008, lerp(-0.035, 0.03, k) + toss * 0.02);
    const base = stand(t), sx = toss * 0.3;
    const pose: Pose = {...base, helmet: false, turn: toss * 1.6 * (1 - wake), hip: [sx * 0.4, 0.84], lean: toss * 0.25, head: toss * 0.75 * (1 - wake) + noise1(t * 6, 3) * 0.05,
      hF: [lerp(lerp(0.34, 0.55, fling), 0.17, grab) + sx * 0.3, lerp(lerp(1.0, 1.62, fling), 1.12, grab) + noise1(t * 5, 1) * 0.04 + wake * 0.05], hB: [lerp(lerp(-0.34, -0.14, fling), -0.18, grab) + sx * 0.3, lerp(lerp(1.02, 1.74, fling), 1.1, grab) + noise1(t * 5, 2) * 0.04],
      fF: [0.14 + sx, 0.04 + jerk(70.3) * 0.16], fB: [-0.13 + sx, jerk(71.1) * 0.18], mood: t < 70.2 ? 'cerrado' : t < 70.75 ? 'dolor' : t < 71.1 ? 'cerrado' : t < 71.75 ? 'dolor' : 'asombro', look: [0, -0.1], talk: jerk(70.4, 0.4) * 0.6,
      front: ((c, j) => {const [x, y] = j.headC; for (let i = 0; i < 4; i++) {const u = (t * 0.55 + i * 0.29) % 1; const dx = [-0.12, 0.13, -0.05, 0.15][i]; c.fillStyle = '#a8dcff'; c.beginPath(); c.ellipse(x + dx, y + 0.11 - u * 0.17, 0.011, 0.019 + u * 0.006, 0, 0, 7); c.fill();} if (wake > 0) {c.globalAlpha = wake; for (const s of [-1, 1]) ln(c, [[x + s * 0.24, y + 0.12], [x + s * 0.33, y + 0.18]], 0.018, '#e8f0ff'); c.globalAlpha = 1;}}) as Draw};
    H.set(pose, t); const tl = TILT + wake * 0.4; H.mesh.position.copy(feet).addScaledVector(along, 0.84).addScaledVector(new THREE.Vector3(0, Math.sin(tl), -Math.cos(tl)), -0.84).addScaledVector(nrm, 0.02); H.mesh.rotation.set(-(Math.PI / 2 - tl), 0, 0);
    // manta: cubre hasta la cintura y se mueve con las patadas
    const P = bg.attributes.position as THREE.BufferAttribute, v3 = new THREE.Vector3();
    const top = 0.93 - grab * 0.0;
    for (let i = 0; i < P.count; i++) {const u = buv[i * 3], w = buv[i * 3 + 1] / 1.5 + 0.5; const v = lerp(-0.45, top + Math.sin(u * 7 + t * 3) * 0.025 + u * toss * 0.25, w);
      const bulge = (x0: number, wid: number) => Math.exp(-(((u - x0) / wid) ** 2)), legs = (bulge(sx + 0.13, 0.13) + bulge(sx - 0.12, 0.13)) * 0.085 + bulge(sx, 0.3) * 0.055;
      const wr = Math.sin(u * 11 + v * 7 + toss * 6) * 0.018 + Math.sin(v * 15 - u * 6 + t * 1.5) * 0.013 * (1 + Math.abs(toss) * 3);
      let h = 0.045 + legs * clamp(v + 0.5) + wr + (jerk(70.3) * bulge(0.15, 0.2) + jerk(71.1) * bulge(-0.15, 0.2)) * 0.14 * Math.exp(-((v - 0.15) ** 2) * 9);
      const side = clamp((Math.abs(u) - 0.62) / 0.18); h -= side * side * 0.36;
      v3.copy(feet).addScaledVector(along, v).addScaledVector(nrm, Math.max(h, v < 0.05 ? 0.02 : 0.035)); P.setXYZ(i, u * (1 - side * 0.04), v3.y, v3.z);}
    P.needsUpdate = true; bg.computeVertexNormals();
    // lluvia y relámpagos
    const bolt = Math.max(0, 1 - Math.abs(t - 70.27) / 0.09) + Math.max(0, 1 - Math.abs(t - 70.45) / 0.06) * 0.7 + Math.max(0, 1 - Math.abs(t - 71.12) / 0.12);
    const c = wc.getContext('2d')!; const g = c.createLinearGradient(0, 0, 0, 310); g.addColorStop(0, bolt > 0.3 ? '#b8ccff' : '#101c48'); g.addColorStop(1, bolt > 0.3 ? '#8aa0d8' : '#34508a'); c.fillStyle = g; c.fillRect(0, 0, 256, 310);
    const mg = c.createRadialGradient(176, 82, 8, 176, 82, 90); mg.addColorStop(0, 'rgba(210,230,255,.9)'); mg.addColorStop(1, 'rgba(120,160,240,0)'); c.fillStyle = mg; c.fillRect(0, 0, 256, 310); c.fillStyle = '#f2f6ff'; c.beginPath(); c.arc(176, 82, 33, 0, 7); c.fill(); c.fillStyle = 'rgba(150,170,210,.45)'; for (const [x, y, r] of [[164, 74, 9], [186, 92, 7], [180, 68, 4]]) {c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();}
    c.fillStyle = '#0c1430'; c.beginPath(); c.moveTo(0, 310); for (let x = 0; x <= 256; x += 16) c.lineTo(x, 250 + Math.sin(x * 0.05) * 16 + rnd(x, 3) * 12); c.lineTo(256, 310); c.fill();
    c.strokeStyle = 'rgba(200,220,255,.55)'; c.lineWidth = 1.5; for (let i = 0; i < 90; i++) {const x = rnd(i, 1) * 300 - 20, y = ((rnd(i, 2) * 360 + t * (520 + rnd(i, 3) * 200)) % 360) - 30; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 7, y + 24); c.stroke();}
    c.fillStyle = 'rgba(225,238,255,.8)'; for (let i = 0; i < 26; i++) {const x = rnd(i, 5) * 256, sp = i % 4 === 0 ? 45 : 0, y = (rnd(i, 6) * 310 + t * sp) % 310; c.beginPath(); c.ellipse(x, y, 2, 3, 0, 0, 7); c.fill(); if (sp) c.fillRect(x - 0.7, y - 18, 1.4, 16);}
    wt.needsUpdate = true;
    moonL.intensity = 60 + bolt * 240; fil.intensity = 8 + bolt * 10; bm.uniforms.k.value = 1 + bolt * 2; warm.intensity = 0.9;
    for (const cu of curtains) {const Q = cu.m.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < Q.count; i++) {const x = cu.b[i * 3], y = cu.b[i * 3 + 1]; Q.setXYZ(i, x * (1 - 0.18 * Math.exp(-((y + 0.3) ** 2) * 6)), y, Math.sin(x * 38) * 0.03 + Math.sin(t * 2 + y * 2 + cu.s) * 0.035 * (0.6 - y * 0.6));} Q.needsUpdate = true; cu.m.geometry.computeVertexNormals();}
    for (let i = 0; i < 10; i++) {const u = (t * 0.25 + i / 10) % 1; sweat.set(i, {p: [(rnd(i, 1) - 0.5) * 1.2, 1.0 + u * 0.9, -0.9 + rnd(i, 2)], s: 0.012, a: 0.5 * Math.sin(Math.PI * u), c: '#a8c4ff', e: 2});}
    return {bolt, focus: camera.position.distanceTo(new THREE.Vector3(0, 1.1, -0.65))};
  }};
};

// ---------- el sueño ----------
const frontRun = (t: number, ph: number): Pose => {const a = Math.sin(ph * 2 * Math.PI), up = Math.abs(Math.cos(ph * 2 * Math.PI)); return {...stand(t), turn: 0.05, lean: 0.06, head: a * 0.05, hip: [a * 0.035, 0.76 + up * 0.07], fF: [0.14 - Math.max(0, a) * 0.04, Math.max(0, a) * 0.36], fB: [-0.14 + Math.max(0, -a) * 0.04, Math.max(0, -a) * 0.36], hF: [0.33 - a * 0.05, 1.04 - a * 0.22], hB: [-0.33 - a * 0.05, 1.04 + a * 0.22]};};
const dream = (camera: THREE.PerspectiveCamera) => {
  const scene = new THREE.Scene();
  const s = sky(scene, {top: '#060c28', mid: '#1c3468', horizon: '#7c9cc8', ground: '#0a1020', sunDir: [0.1, 0.16, -1], sunColor: '#d8e8ff', clouds: 0.5, cloudLight: '#8aa8d0', cloudDark: '#1c2c54', sunPower: 0, glow: 0.18, stars: 0.6, seed: 3, envK: 0.55});
  fog(scene, '#5c7aa8', 0.034); sun(scene, [-0.5, 0.6, 0.5], '#c0d4ff', 1.7, 6, [0, 0, 0]); fill(scene, [1, 1.5, 4], '#90a8e0', 0.5);
  // (sin contraluz direccional: su reflejo en el agua quemaba media pantalla)
  const moon = halo(scene, '#c8dcff', 22, 0.45, [4, 22, -150]); const disc = new THREE.Mesh(new THREE.CircleGeometry(5.2, 48), new THREE.MeshBasicMaterial({color: new THREE.Color('#eef4ff').multiplyScalar(1.0), fog: false})); disc.position.set(4, 22, -150); scene.add(disc);
  const refl = [halo(scene, '#8aa8e8', 22, 0.25, [4, -22, -150])]; refl[0].scale.set(14, 55, 1);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({color: '#060c1c', roughness: 0.14, metalness: 0.6, transparent: true, opacity: 0.74, depthWrite: false, normalMap: normalTex('agua', 1, 2), normalScale: new THREE.Vector2(0.12, 0.12)}));
  water.rotation.x = -Math.PI / 2; water.renderOrder = 1; scene.add(water); (water.material.normalMap as THREE.Texture).repeat.set(70, 70);
  const both = (o: THREE.Object3D) => {scene.add(o); const m = o.clone(); m.scale.y *= -1; m.position.y *= -1; scene.add(m); return o;};
  for (let i = 0; i < 26; i++) {const sd = i % 2 ? 1 : -1, z = 2 - i * 2.3 - rnd(i) * 2, x = sd * (1.9 + rnd(i, 1) * 3 + i * 0.22); const o = i % 4 === 3 ? stake(0.8) : hedgehog(0.6 + rnd(i, 2) * 0.35, mat('#10141e', 0.6, {metalness: 0.4})); o.position.set(x, -0.08, z); o.rotation.y = i * 1.7; both(o);}
  for (let i = 0; i < 6; i++) {const b = ship(i % 2 ? 'transporte' : 'destructor', '#142040'); b.position.set(-105 + i * 42, -0.5, -135 - rnd(i, 4) * 30); b.scale.setScalar(0.55); b.rotation.y = (rnd(i) - 0.5) * 0.5; both(b);}
  const Y = new Stick('yanqui', 9, {ppm: 520, glow: 0.2}); Y.rim = {color: '#d8ecff', side: 1, k: 1}; scene.add(Y.mesh);
  const R = new Stick('yanqui', 9, {ppm: 260, glow: 0.25}); R.mesh.material.side = THREE.DoubleSide; R.mesh.castShadow = false; R.mesh.material.color.set('#506088'); scene.add(R.mesh);
  const rings = Array.from({length: 8}, () => {const m = new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 48), new THREE.MeshBasicMaterial({color: '#bcd8ff', transparent: true, depthWrite: false})); m.rotation.x = -Math.PI / 2; m.renderOrder = 2; scene.add(m); return m;});
  const drops = new Puffs(scene, 90, {light: '#eaf6ff', shade: '#7898c8', order: 7}), haze = new Puffs(scene, 46, {light: '#b8d0f8', shade: '#3a5080'}), dustP = new Puffs(scene, 70, {add: true});
  return {scene, sunPos: new THREE.Vector3(8, 25, -150), update(t: number) {
    const k = ramp(t, 72.15, 74.85, (x) => x);
    // dolly-zoom: el muchacho no cambia de tamaño; el horizonte se aleja
    const d = lerp(8.2, 3.6, k), H = lerp(3.35, 3.05, k), fov = (2 * Math.atan(H / 2 / d) * 180) / Math.PI;
    camera.fov = fov; aim(camera, [lerp(0.25, -0.1, k), 1.0, d], [0, 0.93 + lerp(0.1, 0, k), 0], t, 0.006);
    const ph = (t - 72.2) * 0.82, z = Math.sin(t * 1.1) * 0.12;
    const p: Pose = {...frontRun(t, ph), mood: t < 73.7 ? 'miedo' : 'triste', look: [0, t < 73.7 ? 0 : -0.2], talk: 0};
    Y.set(p, t).at(noise1(t * 0.7, 2) * 0.05, -0.02, z, camera); R.set(p, t).at(Y.mesh.position.x + Math.sin(t * 2.2) * 0.012, 0.02, z - 0.01, camera); R.mesh.scale.set(1, -1, 1);
    rings.forEach((m, i) => {const step = Math.floor(ph * 2) - (i % 4), age = ph * 2 - step + (i > 3 ? -0.25 : 0); const sd = ((step % 2) + 2) % 2 ? 1 : -1; m.position.set(sd * 0.15, 0.006 + i * 0.001, z + 0.05); m.scale.set(0.15 + Math.max(0, age) * 0.45, 0.15 + Math.max(0, age) * 0.45, 1); m.material.opacity = age > 0 && step >= 0 ? clamp(0.75 - age * 0.2) : 0;});
    for (let i = 0; i < 90; i++) {const foot = i % 2 ? 1 : -1, c0 = (ph * 1 + (foot > 0 ? 0.5 : 0)) % 1, age = (c0 + rnd(i, 1) * 0.1) % 1; const vx = (rnd(i, 2) - 0.5) * 1.7 + foot * 0.45, vy = 0.9 + rnd(i, 3) * 2.4;
      drops.set(i, {p: [foot * 0.15 + vx * age * 0.8, vy * age - 2.9 * age * age, z + 0.08 + (rnd(i, 4) - 0.5) * age * 1.2], s: 0.018 + rnd(i, 5) * 0.05 * (1 - age), a: (1 - age) * 0.95 * clamp(age * 14), rot: i, sy: 1.6});}
    mist(haze, t, {from: [-14, 0.05, -34], to: [14, 1.5, -8], size: 4, a: 0.3, color: '#8cacdc', wind: 0.35});
    for (let i = 0; i < 70; i++) {const u = (rnd(i, 1) + t * 0.035) % 1; dustP.set(i, {p: [(rnd(i, 2) - 0.5) * 4 + Math.sin(t * 0.5 + i) * 0.15, u * 3, -3 + rnd(i, 3) * 5], s: 0.01 + rnd(i, 4) * 0.022, a: 0.6 * Math.sin(Math.PI * u), c: '#c8dcff', e: 2});}
    moon.material.opacity = 0.9 + noise1(t * 0.8) * 0.08;
    return {focus: camera.position.distanceTo(Y.mesh.position)};
  }};
};

export const build = (): Built => {
  const camera = new THREE.PerspectiveCamera(40, 0.5625, 0.1, 500);
  const A = bedroom(camera), B = dream(camera);
  const look = {exposure: 1.15, sun: null as THREE.Vector3 | null, shafts: 0, shaftColor: '#a8c0ff', bloom: 0.5, threshold: 1, ao: 1, aoRadius: 0.5, focus: 4, focusRange: 1.2, dof: 0.4, sat: 0.95, contrast: 1.1, shadows: '#182458', highlights: '#c8d8ff', tint: 0.4, vignette: 0.75, flash: 0, grain: 0.06};
  const built: Built = {scene: A.scene, camera, look, update(t) {
    const flash = Math.max(0, 1 - Math.abs(t - 72.2) / 0.22) * 0.55;
    if (t < 72.2) {
      built.scene = A.scene; const r = A.update(t);
      Object.assign(look, {exposure: 1.02, sun: null, shafts: 0, bloom: 0.45, focus: r.focus, focusRange: 0.9, dof: 0.45, flash: flash + r.bolt * 0.05, sat: 0.95, vignette: 0.75, shadows: '#182458', highlights: '#c8d8ff'});
    } else {
      built.scene = B.scene; const r = B.update(t);
      Object.assign(look, {exposure: 0.95, sun: B.sunPos, shafts: 0.3, bloom: 0.5, focus: r.focus, focusRange: 1.0, dof: 0.6, flash, sat: 0.82, vignette: 0.7, shadows: '#101c50', highlights: '#d8e8ff'});
    }
  }};
  return built;
};
void easeOut;
